#!/bin/sh
# Uninstall ABAYOS. Bawaan: hanya menghentikan service dan menghapus program;
# data (akun, pengaturan, wallpaper) dan aplikasi terinstall TIDAK dihapus.
#   sudo ./uninstall.sh            # hapus program, simpan data
#   sudo ./uninstall.sh --purge    # hapus juga data ABAYOS (akun/pengaturan)
# Aplikasi Docker yang sudah terinstall tidak pernah dihapus script ini.
set -eu
INSTALL_DIR="${ABAYOS_INSTALL_DIR:-/opt/abayos}"
[ "$(id -u)" = "0" ] || { echo "Jalankan sebagai root: sudo ./uninstall.sh" >&2; exit 1; }

# Lepas automount USB ABAYOS dulu (hanya mount /media/abayos/*).
for m in /media/abayos/*; do
  [ -d "$m" ] || continue
  umount "$m" 2>/dev/null || true
  rmdir "$m" 2>/dev/null || true
done
systemctl disable --now abayos-automount-scan 2>/dev/null || true
rm -f /etc/udev/rules.d/99-abayos-automount.rules \
  /etc/systemd/system/abayos-automount@.service \
  /etc/systemd/system/abayos-automount-scan.service \
  /usr/local/lib/abayos/abayos-automount
udevadm control --reload-rules 2>/dev/null || true

systemctl disable --now abayos 2>/dev/null || true
systemctl disable --now abayos-agent 2>/dev/null || true
rm -f /etc/systemd/system/abayos.service /etc/systemd/system/abayos-agent.service
systemctl daemon-reload 2>/dev/null || true

rm -f "$INSTALL_DIR/abayos.py" "$INSTALL_DIR/abayos.py.bak-"*
rm -rf "$INSTALL_DIR/static" "$INSTALL_DIR/__pycache__"

if [ "${1:-}" = "--purge" ]; then
  rm -rf "$INSTALL_DIR/data"
  echo "ABAYOS dan datanya dihapus. Aplikasi Docker terinstall tidak disentuh."
else
  echo "ABAYOS dihapus. Data tetap di $INSTALL_DIR/data (hapus manual atau pakai --purge)."
  echo "Aplikasi Docker terinstall tidak disentuh."
fi
