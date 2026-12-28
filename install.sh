#!/bin/sh
# ABAYOS installer for Armbian/Debian (ARM64 STBs and x86_64).
#
# Usage:
#   sudo ./install.sh                   # GUI on port 80 (default)
#   sudo ABAYOS_PORT=8899 ./install.sh  # if port 80 is already in use
#
# Safe to re-run for upgrades: data in /opt/abayos/data is preserved.
# See README.md for requirements and the full installation guide.
set -eu

PORT="${ABAYOS_PORT:-80}"
INSTALL_DIR="${ABAYOS_INSTALL_DIR:-/opt/abayos}"
DATA_DIR="${ABAYOS_DATA:-$INSTALL_DIR/data}"
APPS_DIR="${ABAYOS_APPS:-/DATA/AppData/abayos}"
SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)

say() { printf '%s\n' "$*"; }
die() { printf 'ERROR: %s\n' "$*" >&2; exit 1; }

[ "$(id -u)" = "0" ] || die "Jalankan sebagai root: sudo ./install.sh"
case "$PORT" in ''|*[!0-9]*) die "ABAYOS_PORT harus angka, contoh ABAYOS_PORT=8899";; esac
[ "$PORT" -ge 1 ] && [ "$PORT" -le 65535 ] || die "Port harus 1-65535"
[ -f "$SCRIPT_DIR/abayos.py" ] && [ -d "$SCRIPT_DIR/static" ] || \
  die "abayos.py/static tidak ditemukan di samping install.sh. Clone repo dulu, lalu jalankan ./install.sh dari folder repo."

ARCH=$(uname -m)
case "$ARCH" in
  aarch64|arm64|x86_64|amd64) ;;
  *) say "Peringatan: arsitektur $ARCH belum teruji; ABAYOS dibuat untuk STB Armbian ARM64." ;;
esac
[ -r /etc/os-release ] && . /etc/os-release || true
case "${ID:-}" in
  debian|ubuntu|armbian) ;;
  *) say "Peringatan: distro ${ID:-tidak dikenal} belum teruji; installer mengasumsikan Debian/Armbian + systemd." ;;
esac
command -v systemctl >/dev/null 2>&1 || die "systemd tidak ditemukan; ABAYOS membutuhkan systemd."

# --- dependensi ---
need=""
command -v python3 >/dev/null 2>&1 || need="$need python3"
python3 -c 'import yaml' >/dev/null 2>&1 || need="$need python3-yaml"
command -v docker >/dev/null 2>&1 || need="$need docker.io"
command -v apparmor_parser >/dev/null 2>&1 || need="$need apparmor"
command -v openssl >/dev/null 2>&1 || need="$need openssl"
command -v smartctl >/dev/null 2>&1 || need="$need smartmontools"
# Automount USB: NTFS + exFAT agar flashdisk/HDD user langsung muncul.
command -v ntfs-3g >/dev/null 2>&1 || need="$need ntfs-3g"
command -v mount.exfat-fuse >/dev/null 2>&1 || [ -e /sbin/mount.exfat ] || need="$need exfat-fuse"
if [ -n "$need" ]; then
  command -v apt-get >/dev/null 2>&1 || die "Paket kurang:$need — pasang manual lalu jalankan lagi."
  say "Memasang dependensi:$need"
  apt-get update
  # shellcheck disable=SC2086
  DEBIAN_FRONTEND=noninteractive apt-get install -y $need || \
    die "Gagal memasang dependensi. Periksa koneksi apt, lalu jalankan lagi."
fi
# Docker Compose v2: paket docker-compose-v2 tidak ada di Debian lama
# (bullseye), jadi fallback ke binary plugin resmi.
if ! docker compose version >/dev/null 2>&1; then
  DEBIAN_FRONTEND=noninteractive apt-get install -y docker-compose-v2 >/dev/null 2>&1 || true
fi
if ! docker compose version >/dev/null 2>&1; then
  case "$(uname -m)" in
    aarch64|arm64) compose_arch=aarch64 ;;
    x86_64|amd64) compose_arch=x86_64 ;;
    *) compose_arch="" ;;
  esac
  if [ -n "$compose_arch" ]; then
    mkdir -p /usr/local/lib/docker/cli-plugins
    curl -fsSL "https://github.com/docker/compose/releases/download/v2.29.7/docker-compose-linux-$compose_arch" \
      -o /usr/local/lib/docker/cli-plugins/docker-compose && \
      chmod +x /usr/local/lib/docker/cli-plugins/docker-compose || true
  fi
fi
docker compose version >/dev/null 2>&1 || \
  say "Peringatan: Docker Compose v2 belum tersedia; install aplikasi akan gagal sampai terpasang."
systemctl enable --now docker >/dev/null 2>&1 || true
docker info >/dev/null 2>&1 || say "Peringatan: Docker belum menjawab; ABAYOS tetap dipasang, periksa 'systemctl status docker'."

# --- cek port (abaikan ABAYOS sendiri saat upgrade) ---
if command -v ss >/dev/null 2>&1; then
  holder=$(ss -tlnp "sport = :$PORT" 2>/dev/null | grep LISTEN || true)
  if [ -n "$holder" ] && ! printf '%s' "$holder" | grep -q 'python3'; then
    say "Port $PORT sudah dipakai:"
    say "$holder"
    die "Matikan aplikasi itu dulu, atau pasang di port lain: sudo ABAYOS_PORT=8899 ./install.sh"
  fi
fi

# --- pasang file (data lama dipertahankan) ---
mkdir -p "$INSTALL_DIR" "$DATA_DIR" "$APPS_DIR"
if [ -f "$INSTALL_DIR/abayos.py" ]; then
  cp "$INSTALL_DIR/abayos.py" "$INSTALL_DIR/abayos.py.bak-$(date +%Y%m%d%H%M%S)"
fi
cp "$SCRIPT_DIR/abayos.py" "$INSTALL_DIR/abayos.py"
rm -rf "$INSTALL_DIR/static"
cp -r "$SCRIPT_DIR/static" "$INSTALL_DIR/static"
chmod +x "$INSTALL_DIR/abayos.py"

# --- automount penyimpanan USB (udev + systemd) ---
# Colok flashdisk/HDD USB -> otomatis ter-mount ke /media/abayos/<label>
# dan tampil di ABAYOS. Disk yang sudah ter-mount (fstab) dilewati helper.
if [ -f "$SCRIPT_DIR/automount/abayos-automount" ]; then
  mkdir -p /usr/local/lib/abayos /media/abayos
  cp "$SCRIPT_DIR/automount/abayos-automount" /usr/local/lib/abayos/abayos-automount
  chmod +x /usr/local/lib/abayos/abayos-automount
  cp "$SCRIPT_DIR/automount/99-abayos-automount.rules" /etc/udev/rules.d/99-abayos-automount.rules
  cp "$SCRIPT_DIR/automount/abayos-automount@.service" /etc/systemd/system/abayos-automount@.service
  cp "$SCRIPT_DIR/automount/abayos-automount-scan.service" /etc/systemd/system/abayos-automount-scan.service
  udevadm control --reload-rules 2>/dev/null || true
  systemctl enable abayos-automount-scan >/dev/null 2>&1 || true
  say "Automount USB aktif: colok flashdisk/HDD USB, langsung muncul di ABAYOS (/media/abayos)."
fi

cat > /etc/systemd/system/abayos.service <<EOF
[Unit]
Description=ABAYOS cluster manager (controller)
After=network-online.target docker.service
Wants=network-online.target

[Service]
ExecStart=/usr/bin/python3 $INSTALL_DIR/abayos.py
WorkingDirectory=$INSTALL_DIR
Environment=ABAYOS_PORT=$PORT
Environment=ABAYOS_DATA=$DATA_DIR
Environment=ABAYOS_APPS=$APPS_DIR
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable abayos >/dev/null
systemctl start abayos-automount-scan 2>/dev/null || true
systemctl restart abayos

# --- tunggu GUI menjawab ---
i=0
while [ $i -lt 30 ]; do
  if python3 -c "import urllib.request,sys; urllib.request.urlopen('http://127.0.0.1:$PORT/',timeout=2)" 2>/dev/null; then
    break
  fi
  i=$((i+1)); sleep 1
done
systemctl is-active --quiet abayos || die "Service abayos gagal jalan. Lihat: journalctl -u abayos -n 50"

IP=$(hostname -I 2>/dev/null | awk '{print $1}')
[ -n "$IP" ] || IP="<IP-server>"
if [ "$PORT" = "80" ]; then URL="http://$IP"; else URL="http://$IP:$PORT"; fi
say ""
say "ABAYOS terpasang dan berjalan."
say "  Buka:        $URL"
say "  Langkah 1:   buat akun admin pertama di halaman itu (password min. 8 karakter)."
say "  Langkah 2:   login, lalu install aplikasi dari App Store."
say "  Tambah node: menu Node -> Buat Kode Pairing, lalu di STB lain jalankan agent (lihat README)."
say "  Data:        $DATA_DIR (tidak dihapus saat install ulang/upgrade)"
say "  Log:         journalctl -u abayos -f"
say "  USB:         colok flashdisk/HDD USB, otomatis muncul di panel Penyimpanan"
