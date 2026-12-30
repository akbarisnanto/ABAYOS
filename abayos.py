#!/usr/bin/env python3
"""ABAYOS - cluster manager ringan untuk STB Armbian (controller + agent)."""
import argparse, base64, binascii, copy, fcntl, hashlib, hmac, http.client, io, json, os, platform, pwd, re, secrets, select, shlex, shutil, signal, socket, ssl, struct, subprocess, sys, tarfile, termios, threading, time, urllib.request, urllib.parse, urllib.error, zipfile, zlib
try:
    import pty
except ImportError:  # bukan Linux: terminal web tidak tersedia
    pty = None
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie

try:
    import yaml
except ImportError:
    yaml = None

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.environ.get("ABAYOS_DATA", os.path.join(BASE, "data"))
STATE_FILE = os.path.join(DATA_DIR, "state.json")
CATALOG_FILE = os.path.join(DATA_DIR, "catalog.json")
APPS_DIR = os.environ.get("ABAYOS_APPS", "/DATA/AppData/abayos")
CATALOG_URL = "https://cdn.jsdelivr.net/gh/IceWhaleTech/CasaOS-AppStore@gh-pages/index.json"
VERSION = "0.8.8"
PERMISSIONS = ["view_dashboard", "manage_apps", "install_apps", "view_logs"]
# Zona waktu hanya untuk tampilan ABAYOS (jam header); zona waktu sistem
# server tidak pernah diubah dari UI.
TIMEZONES = ["Asia/Jakarta", "Asia/Makassar", "Asia/Jayapura",
             "Asia/Singapore", "Asia/Kuala_Lumpur", "Asia/Bangkok",
             "Asia/Tokyo", "Asia/Shanghai", "Asia/Kolkata", "Asia/Dubai",
             "Europe/London", "Europe/Berlin", "America/New_York",
             "America/Chicago", "America/Denver", "America/Los_Angeles",
             "Australia/Sydney", "Pacific/Auckland", "UTC"]
METRICS_INTERVALS = [1, 2, 5, 10]
FILE_ROOTS = ["/DATA", "/media"]
# Wallpaper bawaan dibuat murni dengan CSS di frontend (tanpa file gambar).
WALLPAPERS = ["default", "forest", "ocean", "sunset", "violet", "midnight"]
WALLPAPER_MAX_BYTES = 5 * 1024 * 1024
WALLPAPER_TYPES = {".jpg": "image/jpeg", ".png": "image/png",
                   ".gif": "image/gif", ".webp": "image/webp"}
LOCK = threading.RLock()
JOBS = {}
# Payload perintah sensitif (password Wi-Fi node remote) hanya hidup
# di memori controller, tidak pernah ditulis ke state.json. Agent
# menerimanya sekali saat mengambil perintah; bila controller
# restart sebelum diambil, perintah gagal dan harus diulang.
SENSITIVE_PAYLOADS = {}

class ApiError(RuntimeError):
    """Error yang aman ditampilkan ke user dengan status HTTP tertentu."""
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status

class NotFoundError(ApiError):
    def __init__(self, message="tidak ditemukan"):
        super().__init__(message, 404)

class ConflictError(ApiError):
    def __init__(self, message="konflik"):
        super().__init__(message, 409)

# Rate-limit ringan di memori proses: login per IP+username dan kode
# pairing per IP. Lockout selalu berumur pendek, tidak permanen.
LOGIN_FAILURES = {}    # (ip, username_lower) -> {times:[], locked_until:int}
PAIRING_FAILURES = {}  # ip -> {times:[], locked_until:int}
_DUMMY_PW = None       # (salt, hash) untuk timing login user tidak ada

CPU_PREV = {}  # "cpu" -> (idle, total, monotonic) baseline persen CPU
CPU_LOCK = threading.Lock()
SMART_CACHE = {}  # device -> (waktu, hasil); SMART jangan dibaca tiap refresh
BLKID_CACHE = {}  # device -> (waktu, {label, fstype, uuid}); cache 60 dtk
AUTOMOUNT_ROOT = "/media/abayos"  # folder automount USB (udev + helper)
STATS_CACHE = {}  # tuple nama container -> (waktu, stats); docker stats di-cache 5 dtk
# Terminal web (khusus admin): PTY stdlib + WebSocket manual, tanpa
# dependensi tambahan. Batas sesi agar STB kecil tidak kehabisan proses.
TERMINAL_IDLE_TIMEOUT = 600        # detik tanpa input/output -> tutup
TERMINAL_MAX_DURATION = 7200       # batas mutlak satu sesi (2 jam)
TERMINAL_MAX_SESSIONS = 2          # sesi terminal bersamaan (semua admin)
TERMINAL_TICKET_TTL = 60           # tiket sekali pakai untuk membuka WS
TERMINAL_MAX_MESSAGE = 65536       # batas satu pesan input dari browser
TERMINAL_MAX_DISCARD = 16 * 1024 * 1024  # pesan lebih besar dari ini tidak bisa di-resync aman
# HTTPS lokal opsional: port terpisah, HTTP LAN tetap jalan. Sertifikat
# self-signed dibuat admin dari Pengaturan; kunci privat tidak pernah
# ikut backup ABAYOS dan tidak disajikan lewat HTTP.
HTTPS_DEFAULT_PORT = 8443
HTTPS_CERT_FILE = "https-cert.pem"
HTTPS_KEY_FILE = "https-key.pem"
DEFAULT_PORT = 80                 # port GUI bawaan, seperti CasaOS
HTTP_PORT = DEFAULT_PORT          # diisi main() sesuai --port/ABAYOS_PORT
BIND_HOST = "0.0.0.0"              # diisi main() sesuai --host
HTTPS_SERVER = None                # ThreadingHTTPServer TLS yang jalan
HTTPS_LOCK = threading.RLock()     # serialisasi start/stop/apply HTTPS (C5)
HTTPS_ERROR = None                 # error terakhir saat menyalakan HTTPS
# Transfer antar node (pindah aplikasi + salin file, v0.6.0): data mengalir
# sebagai stream tar lewat controller (staging sementara di DATA_DIR),
# tidak pernah dimuat utuh ke RAM dan tidak lewat antrean perintah JSON.
TRANSFER_MAX_BYTES = 8 * 1024 ** 3     # batas satu operasi salin/pindah
TRANSFER_MAX_FILES = 50000              # batas jumlah file satu operasi
TRANSFER_CHUNK = 256 * 1024
CONFLICT_POLICIES = ("fail", "skip", "overwrite", "rename")
TRANSFERS = {}                     # transfer_id -> info staging di controller
AGENT_CONTROLLER = None            # diisi run_agent: URL controller agent ini
AGENT_TOKEN = None                 # diisi run_agent: token agent ini

def now(): return int(time.time())
def ensure_dirs():
    os.makedirs(DATA_DIR, exist_ok=True)
    try: os.makedirs(APPS_DIR, exist_ok=True)
    except OSError: pass

def load_state():
    ensure_dirs()
    # State utama bisa rusak bila listrik mati di tengah penulisan;
    # jatuh ke salinan cadangan terakhir, jangan mulai dari kosong.
    for path in (STATE_FILE, STATE_FILE + ".bak"):
        if os.path.exists(path):
            try:
                with open(path) as f: return json.load(f)
            except Exception: pass
    return {"users": {}, "sessions": {}, "nodes": {}, "invites": {}, "pending_agents": {}, "commands": {}}

def save_state(st):
    ensure_dirs()
    tmp = STATE_FILE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(st, f); f.flush(); os.fsync(f.fileno())
    os.replace(tmp, STATE_FILE)
    try: os.chmod(STATE_FILE, 0o600)
    except OSError: pass
    # fsync folder + salinan cadangan agar state selamat dari mati listrik
    try:
        fd = os.open(DATA_DIR, os.O_DIRECTORY)
        try: os.fsync(fd)
        finally: os.close(fd)
        with open(STATE_FILE, "rb") as src, open(STATE_FILE + ".bak", "wb") as dst:
            dst.write(src.read()); dst.flush(); os.fsync(dst.fileno())
        os.chmod(STATE_FILE + ".bak", 0o600)
    except OSError: pass

STATE = load_state()
_LAST_HB_SAVE = 0

# ---------- pengaturan ----------
def global_settings():
    """Pengaturan global ABAYOS (zona waktu tampilan, nama node utama).
    Dibuat bila state lama belum punya; tidak langsung disimpan."""
    st = STATE.setdefault("settings", {})
    if st.get("timezone") not in TIMEZONES:
        st["timezone"] = "Asia/Jakarta"
    return st

def public_preferences(user):
    """Preferensi pribadi user: bahasa dan interval CPU/RAM."""
    prefs = user.get("preferences") or {}
    lang = prefs.get("language") if prefs.get("language") in ("id", "en") else None
    interval = prefs.get("metrics_interval")
    if type(interval) is not int or interval not in METRICS_INTERVALS:
        interval = 2
    return {"language": lang, "metrics_interval": interval}

def system_timezone():
    """Zona waktu sistem server (hanya info, tidak diubah ABAYOS)."""
    try:
        target = os.readlink("/etc/localtime")
        marker = "zoneinfo/"
        if marker in target:
            return target.split(marker, 1)[1]
    except OSError:
        pass
    return time.tzname[0] if time.tzname else "UTC"

def server_uptime():
    try:
        with open("/proc/uptime") as f:
            return int(float(f.read().split()[0]))
    except Exception:
        return 0

def local_node_name():
    custom = (global_settings().get("local_node_name") or "").strip()
    return custom or (socket.gethostname() + " (node utama)")

def local_node_custom_name():
    return (global_settings().get("local_node_name") or "").strip()

def local_node_default_name():
    return socket.gethostname() + " (node utama)"

def local_node_address():
    """Alamat LAN node utama untuk tombol Buka aplikasi (bukan hostname
    tunnel controller)."""
    ips = [ip for ip in local_ip_addresses()
           if not ip.startswith("127.")]
    for prefix in ("192.168.", "10.", "172."):
        for ip in ips:
            if ip.startswith(prefix):
                return ip
    return ips[0] if ips else socket.gethostname()

def restart_command():
    """Perintah restart ABAYOS. Di produksi hanya bila proses ini benar
    berjalan sebagai service systemd abayos, supaya instance uji tidak
    pernah me-restart service asli. ABAYOS_RESTART_CMD hanya untuk
    pengujian/operator yang menyetelnya sendiri."""
    override = os.environ.get("ABAYOS_RESTART_CMD", "").strip()
    if override:
        return shlex.split(override)
    try:
        with open("/proc/self/cgroup") as f:
            if "abayos.service" in f.read():
                return ["systemctl", "restart", "abayos"]
    except OSError:
        pass
    return None

def schedule_restart(cmd):
    def work():
        time.sleep(0.6)  # beri waktu respons HTTP terkirim dulu
        subprocess.run(cmd, timeout=60)
    threading.Thread(target=work, daemon=True).start()

# ---------- terminal web (khusus admin) ----------
# Shell server penuh (sebagai user proses ABAYOS, di STB umumnya root)
# lewat PTY + WebSocket yang diimplementasikan manual dari stdlib.
# Keamanan: hanya admin login (ditegakkan backend sebelum upgrade),
# tiket sekali pakai berumur pendek, cek Origin, batas sesi bersamaan,
# timeout idle + batas durasi, dan log hanya mencatat buka/tutup sesi
# (tidak pernah isi perintah atau password).
TERMINAL_TICKETS = {}   # tiket -> {username, expires}
TERMINAL_ACTIVE = {}    # id sesi -> {username, started}

def terminal_available():
    return pty is not None and os.name == "posix"

def terminal_ticket_create(username):
    ticket = secrets.token_urlsafe(32)
    with LOCK:
        for old in [k for k, v in TERMINAL_TICKETS.items() if v["expires"] < now()]:
            del TERMINAL_TICKETS[old]
        TERMINAL_TICKETS[ticket] = {"username": username,
                                    "expires": now() + TERMINAL_TICKET_TTL}
    return ticket

def terminal_ticket_use(ticket, username):
    """Tiket sekali pakai, terikat username admin yang membuatnya."""
    if not ticket:
        return False
    with LOCK:
        info = TERMINAL_TICKETS.pop(ticket, None)
    return bool(info and info["expires"] >= now()
                and info["username"] == username)

def ws_accept_key(key):
    digest = hashlib.sha1(
        (key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()
    return base64.b64encode(digest).decode()

def ws_send_frame(sock, opcode, payload, send_lock):
    """Kirim satu frame WebSocket server->browser (tanpa mask)."""
    if isinstance(payload, str):
        payload = payload.encode()
    header = bytes([0x80 | opcode])
    n = len(payload)
    if n < 126:
        header += bytes([n])
    elif n < 65536:
        header += bytes([126]) + struct.pack(">H", n)
    else:
        header += bytes([127]) + struct.pack(">Q", n)
    with send_lock:
        sock.sendall(header + payload)

class WSReader:
    """Pembaca frame WebSocket browser->server dari socket mentah.

    Frame klien wajib ter-mask (RFC 6455); pesan terfragmentasi
    digabung dengan batas ukuran. Mengembalikan (opcode, payload)
    untuk pesan utuh, atau menangani ping/pong/close di dalam.
    """
    def __init__(self, sock, send_lock):
        self.sock = sock
        self.send_lock = send_lock
        self.buf = b""
        self.frag_opcode = None
        self.frag = b""

    def _read_exact(self, n):
        while len(self.buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise ConnectionError("koneksi tertutup")
            self.buf += chunk
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def _discard_exact(self, n):
        """Buang n byte berikutnya tanpa menampungnya di RAM."""
        while n > 0:
            if self.buf:
                take = min(n, len(self.buf))
                self.buf = self.buf[take:]
                n -= take
                continue
            chunk = self.sock.recv(min(65536, n))
            if not chunk:
                raise ConnectionError("koneksi tertutup")
            n -= len(chunk)

    def read_message(self):
        """Baca satu pesan utuh; kembalikan (opcode, payload bytes).

        Opcode 8 = close, -1 = pesan terlalu besar yang sudah dibuang
        utuh dari stream (sesi TIDAK diputus; pemanggil mengirim error
        frame non-fatal, C8). Ping dibalas pong otomatis. Pesan raksasa
        di atas TERMINAL_MAX_DISCARD tidak bisa di-resync dengan aman
        dan tetap ConnectionError (fatal, dengan error frame pemanggil).
        """
        discard_frag = False   # sedang membuang sisa pesan terfragmentasi
        discard_total = 0
        while True:
            b0, b1 = self._read_exact(2)
            fin = bool(b0 & 0x80)
            if b0 & 0x70:
                raise ConnectionError("frame websocket tidak valid")
            opcode = b0 & 0x0F
            masked = bool(b1 & 0x80)
            length = b1 & 0x7F
            if length == 126:
                length = struct.unpack(">H", self._read_exact(2))[0]
            elif length == 127:
                length = struct.unpack(">Q", self._read_exact(8))[0]
            if not masked:
                raise ConnectionError("frame klien tidak ter-mask")
            mask = self._read_exact(4)
            oversize = length > TERMINAL_MAX_MESSAGE
            if oversize and length > TERMINAL_MAX_DISCARD:
                raise ConnectionError("pesan websocket terlalu besar")
            if discard_frag and opcode == 0:
                discard_total += length
                if discard_total > TERMINAL_MAX_DISCARD:
                    raise ConnectionError("pesan websocket terlalu besar")
                self._discard_exact(length)
                if fin:
                    return -1, b""
                continue
            if oversize:
                # Buang payload utuh agar stream sinkron lagi, lalu
                # laporkan sebagai pesan ditolak (bukan putus sesi).
                self._discard_exact(length)
                if opcode == 9:      # ping raksasa: abaikan
                    continue
                if opcode == 10:     # pong raksasa: abaikan
                    continue
                if opcode == 8:      # close raksasa: tetap close
                    return 8, b""
                if opcode == 0:
                    if self.frag_opcode is None:
                        raise ConnectionError("fragmentasi tidak valid")
                    self.frag_opcode, self.frag = None, b""
                    if fin:
                        return -1, b""
                    discard_frag, discard_total = True, length
                    continue
                if opcode in (1, 2):
                    if fin:
                        return -1, b""
                    discard_frag, discard_total = True, length
                    continue
                raise ConnectionError("opcode websocket tidak dikenal")
            payload = self._read_exact(length) if length else b""
            payload = bytes(c ^ mask[i % 4] for i, c in enumerate(payload))
            if opcode == 9:      # ping -> pong
                ws_send_frame(self.sock, 10, payload, self.send_lock)
                continue
            if opcode == 10:     # pong (balasan ping server)
                continue
            if opcode == 8:      # close
                return 8, payload
            if opcode == 0:      # continuation
                if self.frag_opcode is None:
                    raise ConnectionError("fragmentasi tidak valid")
                if len(self.frag) + len(payload) > TERMINAL_MAX_MESSAGE:
                    self.frag_opcode, self.frag = None, b""
                    if fin:
                        return -1, b""
                    discard_frag, discard_total = True, len(payload)
                    continue
                self.frag += payload
                if fin:
                    out = (self.frag_opcode, self.frag)
                    self.frag_opcode, self.frag = None, b""
                    return out
                continue
            if opcode in (1, 2):
                if not fin:
                    self.frag_opcode, self.frag = opcode, payload
                    continue
                return opcode, payload
            raise ConnectionError("opcode websocket tidak dikenal")

def terminal_shell():
    """Shell login user proses ABAYOS (root di STB) + folder awalnya."""
    try:
        entry = pwd.getpwuid(os.geteuid())
        shell = entry.pw_shell if entry.pw_shell and os.path.exists(entry.pw_shell) else "/bin/sh"
        home = entry.pw_dir if os.path.isdir(entry.pw_dir) else "/"
        return shell, home, entry.pw_name
    except Exception:
        return "/bin/sh", "/", "root"

def run_terminal_session(handler, username):
    """Jalankan satu sesi terminal di koneksi WebSocket yang sudah
    ter-upgrade. Blokir sampai sesi selesai; selalu membersihkan
    proses shell dan PTY. Isi terminal tidak pernah dicatat."""
    sock = handler.connection
    send_lock = threading.Lock()
    session_id = secrets.token_hex(6)
    with LOCK:
        if len(TERMINAL_ACTIVE) >= TERMINAL_MAX_SESSIONS:
            try:
                ws_send_frame(sock, 1, json.dumps(
                    {"t": "error", "error": "terlalu banyak sesi terminal aktif"}),
                    send_lock)
                ws_send_frame(sock, 8, b"", send_lock)
            except OSError:
                pass
            return
        TERMINAL_ACTIVE[session_id] = {"username": username, "started": now()}
    client_ip = handler.client_address[0] if handler.client_address else "?"
    started = time.time()
    reason = "ditutup"
    child_pid = None
    child_code = [None]   # kode keluar shell, diisi waitpid
    master_fd = None
    print("terminal: sesi dibuka user=%s ip=%s id=%s" % (username, client_ip, session_id),
          flush=True)
    try:
        shell, home, shell_user = terminal_shell()
        env = {"TERM": "xterm-256color", "HOME": home, "USER": shell_user,
               "LOGNAME": shell_user, "SHELL": shell,
               "PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
               "LANG": os.environ.get("LANG") or "C.UTF-8"}
        # pty.fork memberi shell controlling terminal sungguhan, jadi
        # Ctrl+C, job control, dan aplikasi TUI berperilaku seperti SSH.
        child_pid, master_fd = pty.fork()
        if child_pid == 0:
            try:
                os.chdir(home)
                os.execve(shell, [shell, "-l"], env)
            except Exception:
                os._exit(127)
        # Ukuran awal wajar; browser mengirim resize segera setelah connect.
        fcntl.ioctl(master_fd, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 80, 0, 0))
        os.set_blocking(master_fd, False)

        def child_exited():
            """Kode keluar shell, atau None bila masih jalan."""
            if child_code[0] is not None:
                return child_code[0]
            try:
                done, status = os.waitpid(child_pid, os.WNOHANG)
            except ChildProcessError:
                child_code[0] = 0
                return 0
            if done == 0:
                return None
            child_code[0] = os.waitstatus_to_exitcode(status)
            return child_code[0]
        last_activity = [time.time()]
        stop = threading.Event()
        end_reason = [None]   # alasan dari watchdog/pump, untuk log

        def end_session(why, notice=None):
            """Akhiri sesi dari thread lain: kirim pemberitahuan, lalu
            shutdown socket agar pembaca input yang terblokir bangun."""
            if end_reason[0] is None:
                end_reason[0] = why
            if notice is not None:
                try: ws_send_frame(sock, 1, json.dumps(notice), send_lock)
                except OSError: pass
            try: ws_send_frame(sock, 8, b"", send_lock)
            except OSError: pass
            try: sock.shutdown(socket.SHUT_RDWR)
            except OSError: pass
            stop.set()

        def pump_output():
            while not stop.is_set():
                try:
                    ready, _, _ = select.select([master_fd], [], [], 0.5)
                except (OSError, ValueError):
                    break
                if not ready:
                    if child_exited() is not None:
                        # Kuras sisa output terakhir sebelum selesai.
                        try:
                            data = os.read(master_fd, 65536)
                        except OSError:
                            data = b""
                        if data:
                            try: ws_send_frame(sock, 2, data, send_lock)
                            except OSError: pass
                        break
                    continue
                try:
                    data = os.read(master_fd, 65536)
                except OSError:
                    break
                if not data:
                    break
                last_activity[0] = time.time()
                try:
                    ws_send_frame(sock, 2, data, send_lock)
                except OSError:
                    break
            if child_exited() is not None:
                end_session("shell keluar (kode %s)" % child_code[0],
                            {"t": "exit", "code": child_code[0]})
            stop.set()

        def watchdog():
            last_ping = time.time()
            while not stop.wait(1):
                if time.time() - last_activity[0] > TERMINAL_IDLE_TIMEOUT:
                    end_session("timeout idle",
                                {"t": "timeout", "kind": "idle",
                                 "seconds": TERMINAL_IDLE_TIMEOUT})
                    return
                if time.time() - started > TERMINAL_MAX_DURATION:
                    end_session("batas durasi sesi",
                                {"t": "timeout", "kind": "max",
                                 "seconds": TERMINAL_MAX_DURATION})
                    return
                if time.time() - last_ping > 30:
                    last_ping = time.time()
                    try:
                        ws_send_frame(sock, 9, b"abayos", send_lock)
                    except OSError:
                        end_session("koneksi putus")
                        return

        threading.Thread(target=pump_output, daemon=True).start()
        threading.Thread(target=watchdog, daemon=True).start()
        reader = WSReader(sock, send_lock)
        sock.settimeout(None)
        while not stop.is_set():
            try:
                opcode, payload = reader.read_message()
            except (ConnectionError, OSError) as e:
                if "terlalu besar" in str(e):
                    # Terlalu raksasa untuk di-resync: beri tahu dulu,
                    # baru tutup (bukan putus mendadak tanpa pesan).
                    try:
                        ws_send_frame(sock, 1, json.dumps(
                            {"t": "error", "fatal": True,
                             "code": "message_too_large",
                             "error": "pesan terminal terlalu besar; "
                                      "sesi ditutup"}), send_lock)
                    except OSError:
                        pass
                    if end_reason[0] is None:
                        end_reason[0] = "pesan terlalu besar"
                elif end_reason[0] is None:
                    end_reason[0] = "koneksi putus"
                break
            if opcode == -1:
                # Satu pesan >64 KiB dibuang utuh; shell dan sesi tetap
                # hidup, browser diberi tahu lewat error frame (C8).
                last_activity[0] = time.time()
                try:
                    ws_send_frame(sock, 1, json.dumps(
                        {"t": "error", "fatal": False,
                         "code": "message_too_large",
                         "max_message": TERMINAL_MAX_MESSAGE,
                         "error": "pesan terminal terlalu besar "
                                  "(maksimal 64 KiB per pesan); pesan "
                                  "dibuang, sesi tetap terhubung"}),
                        send_lock)
                except OSError:
                    break
                continue
            if opcode == 8:
                if end_reason[0] is None:
                    end_reason[0] = "ditutup browser"
                break
            last_activity[0] = time.time()
            if opcode == 2:
                # Input mentah (biner) langsung ke PTY.
                try: os.write(master_fd, payload)
                except OSError: break
                continue
            try:
                msg = json.loads(payload.decode("utf-8", "replace"))
            except ValueError:
                continue
            if msg.get("t") == "i" and isinstance(msg.get("d"), str):
                try: os.write(master_fd, msg["d"].encode())
                except OSError: break
            elif msg.get("t") == "r":
                try:
                    cols = max(10, min(500, int(msg.get("c") or 80)))
                    rows = max(5, min(200, int(msg.get("r") or 24)))
                    fcntl.ioctl(master_fd, termios.TIOCSWINSZ,
                                struct.pack("HHHH", rows, cols, 0, 0))
                except (ValueError, OSError):
                    pass
        stop.set()
        reason = end_reason[0] or reason
        try:
            ws_send_frame(sock, 8, b"", send_lock)
        except OSError:
            pass
    except Exception as e:
        reason = "error: %s" % e
    finally:
        # Matikan grup proses shell dengan bersih: HUP, lalu KILL,
        # dan selalu reap agar tidak jadi zombie.
        if child_pid:
            def reap(timeout_s):
                deadline = time.time() + timeout_s
                while time.time() < deadline:
                    try:
                        done, status = os.waitpid(child_pid, os.WNOHANG)
                    except ChildProcessError:
                        return True
                    if done:
                        child_code[0] = os.waitstatus_to_exitcode(status)
                        return True
                    time.sleep(0.1)
                return False
            if child_code[0] is None and not reap(0):
                try: os.killpg(child_pid, signal.SIGHUP)
                except (ProcessLookupError, PermissionError, OSError): pass
                if not reap(3):
                    try: os.killpg(child_pid, signal.SIGKILL)
                    except (ProcessLookupError, PermissionError, OSError): pass
                    reap(3)
        if master_fd is not None:
            try: os.close(master_fd)
            except OSError: pass
        with LOCK:
            TERMINAL_ACTIVE.pop(session_id, None)
        print("terminal: sesi ditutup user=%s ip=%s id=%s durasi=%ds alasan=%s"
              % (username, client_ip, session_id, int(time.time() - started), reason),
              flush=True)

# ---------- HTTPS lokal opsional + info PWA ----------
def https_settings():
    """Pengaturan HTTPS di state global (enabled + port)."""
    st = global_settings()
    https = st.get("https")
    if not isinstance(https, dict):
        https = {}
        st["https"] = https
    port = https.get("port")
    if not isinstance(port, int) or not (1024 <= port <= 65535):
        https["port"] = HTTPS_DEFAULT_PORT
    https["enabled"] = bool(https.get("enabled"))
    return https

def https_cert_paths():
    return (os.path.join(DATA_DIR, HTTPS_CERT_FILE),
            os.path.join(DATA_DIR, HTTPS_KEY_FILE))

def https_cert_info():
    """Info sertifikat yang ada (tanpa kunci privat), atau None."""
    cert_path, key_path = https_cert_paths()
    if not (os.path.isfile(cert_path) and os.path.isfile(key_path)):
        return None
    info = {"cert_file": cert_path, "key_file": key_path}
    try:
        decoded = ssl._ssl._test_decode_cert(cert_path)
        subject = dict(x[0] for x in decoded.get("subject", ()))
        info["common_name"] = subject.get("commonName")
        info["not_after"] = decoded.get("notAfter")
        info["not_before"] = decoded.get("notBefore")
        info["san"] = [v for k, v in decoded.get("subjectAltName", ())]
    except Exception:
        pass
    try:
        info["fingerprint_sha256"] = hashlib.sha256(
            ssl.PEM_cert_to_DER_cert(open(cert_path).read())).hexdigest()
    except Exception:
        pass
    return info

def https_status():
    cfg = https_settings()
    cert = https_cert_info()
    return {"enabled": cfg["enabled"], "port": cfg["port"],
            "running": HTTPS_SERVER is not None,
            "cert": cert, "error": HTTPS_ERROR,
            "http_port": HTTP_PORT}

def local_ip_addresses():
    """Alamat IPv4 lokal untuk SAN sertifikat (best effort)."""
    ips = {"127.0.0.1"}
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ips.add(info[4][0])
    except OSError:
        pass
    try:
        probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        probe.connect(("192.168.1.1", 80))  # tidak mengirim paket
        ips.add(probe.getsockname()[0])
        probe.close()
    except OSError:
        pass
    return sorted(ips)

def generate_https_cert():
    """Buat sertifikat self-signed baru dengan openssl (tersedia di
    Armbian). SAN: hostname, abayos.local, localhost, dan IP lokal
    agar browser tidak mengeluh nama tidak cocok (tetap mengeluh
    tidak tepercaya karena self-signed — itu wajar dan dijelaskan UI).
    Kunci privat 0600 di folder data, tidak ikut backup."""
    openssl = shutil.which("openssl")
    if not openssl:
        raise RuntimeError("openssl tidak ditemukan di server; "
                           "pasang dengan: apt install openssl")
    ensure_dirs()
    cert_path, key_path = https_cert_paths()
    hostname = socket.gethostname()
    san = ["DNS:%s" % hostname, "DNS:abayos.local", "DNS:localhost"]
    san += ["IP:%s" % ip for ip in local_ip_addresses()]
    tmp_cert, tmp_key = cert_path + ".tmp", key_path + ".tmp"
    cmd = [openssl, "req", "-x509", "-newkey", "rsa:2048", "-nodes",
           "-keyout", tmp_key, "-out", tmp_cert, "-days", "825",
           "-subj", "/CN=%s" % hostname,
           "-addext", "subjectAltName=" + ",".join(san)]
    code, out = run(cmd, timeout=60)
    if code != 0 or not (os.path.isfile(tmp_cert) and os.path.isfile(tmp_key)):
        for path in (tmp_cert, tmp_key):
            try: os.remove(path)
            except OSError: pass
        raise RuntimeError("gagal membuat sertifikat: " + out.strip()[-300:])
    os.replace(tmp_key, key_path)
    os.replace(tmp_cert, cert_path)
    try: os.chmod(key_path, 0o600)
    except OSError: pass
    try: os.chmod(cert_path, 0o644)
    except OSError: pass
    return https_cert_info()

def start_https_server(host, retry_bind=False):
    """Nyalakan server HTTPS di port terpisah bila diaktifkan dan
    sertifikat ada. HTTP tidak disentuh. Kembalikan True bila jalan.
    Pemanggil memegang HTTPS_LOCK (apply_https_settings)."""
    global HTTPS_SERVER, HTTPS_ERROR
    if HTTPS_SERVER is not None:
        return True
    cfg = https_settings()
    if not cfg["enabled"]:
        return False
    cert_path, key_path = https_cert_paths()
    if not (os.path.isfile(cert_path) and os.path.isfile(key_path)):
        HTTPS_ERROR = "sertifikat belum dibuat"
        return False
    if cfg["port"] == HTTP_PORT:
        HTTPS_ERROR = "port HTTPS sama dengan port HTTP"
        return False
    # retry_bind hanya sesudah kita sendiri menghentikan server lama:
    # beri kernel sesaat melepas socket, bukan menutupi port aplikasi lain.
    attempts = 10 if retry_bind else 1
    last_error = None
    server = None
    for attempt in range(attempts):
        try:
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            context.minimum_version = ssl.TLSVersion.TLSv1_2
            context.load_cert_chain(cert_path, key_path)
            server = ThreadingHTTPServer((host, cfg["port"]), Handler)
            # Handler yang memicu restart bisa berjalan di server HTTPS
            # ini sendiri; server_close tidak boleh join thread handler.
            server.daemon_threads = True
            server.block_on_close = False
            server.socket = context.wrap_socket(server.socket, server_side=True)
            break
        except OSError as e:
            last_error = e
            if e.errno != 98 or attempt == attempts - 1:  # bukan Address in use
                break
            time.sleep(0.2)
        except Exception as e:
            last_error = e
            break
    if last_error is not None:
        if server is not None:
            try: server.server_close()
            except Exception: pass
        HTTPS_ERROR = str(last_error)
        print("HTTPS gagal dinyalakan di port %d: %s"
              % (cfg["port"], last_error), flush=True)
        return False
    HTTPS_SERVER = server
    HTTPS_ERROR = None
    threading.Thread(target=server.serve_forever, daemon=True,
                     name="abayos-https").start()
    print("ABAYOS HTTPS di https://%s:%d" % (host, cfg["port"]), flush=True)
    return True

def stop_https_server():
    """Hentikan server HTTPS secara SINKRON: kembali hanya setelah
    serve_forever berhenti dan socket listen tertutup, jadi bind ulang
    port yang sama tidak balapan Address already in use (C5).
    Pemanggil memegang HTTPS_LOCK."""
    global HTTPS_SERVER
    server, HTTPS_SERVER = HTTPS_SERVER, None
    if server is not None:
        # shutdown() wajib dari thread selain serve_forever; semua
        # pemanggil (handler HTTP/HTTPS, main, restore) memenuhi itu.
        server.shutdown()
        server.server_close()

def apply_https_settings(host="0.0.0.0", force_restart=False):
    """Samakan keadaan server HTTPS dengan pengaturan tersimpan.
    Dipanggil saat start dan setelah admin mengubah pengaturan.
    Seluruh stop+start diserialisasi HTTPS_LOCK; force_restart dipakai
    sesudah regenerasi sertifikat agar sertifikat baru benar-benar
    dimuat walau port/enabled tidak berubah."""
    with HTTPS_LOCK:
        cfg = https_settings()
        stopped = False
        if HTTPS_SERVER is not None and (
                force_restart or not cfg["enabled"]
                or HTTPS_SERVER.server_port != cfg["port"]):
            stop_https_server()
            stopped = True
        if cfg["enabled"]:
            return start_https_server(host, retry_bind=stopped)
        return False

# ---------- wallpaper per user ----------
def wallpaper_dir(create=False):
    """Folder wallpaper unggahan di data ABAYOS; cadangan ke folder state
    bila /DATA/AppData/abayos tidak bisa ditulis (mis. saat pengujian)."""
    for base in (APPS_DIR, DATA_DIR):
        path = os.path.join(base, "wallpapers")
        if create:
            try: os.makedirs(path, exist_ok=True)
            except OSError: continue
        if os.path.isdir(path) and os.access(path, os.W_OK): return path
    return os.path.join(DATA_DIR, "wallpapers")

def wallpaper_file_path(filename):
    if not filename or os.path.basename(filename) != filename: return None
    for base in (APPS_DIR, DATA_DIR):
        path = os.path.join(base, "wallpapers", filename)
        if os.path.isfile(path): return path
    return None

def public_wallpaper(user):
    """Pilihan wallpaper user untuk frontend; file unggahan hanya miliknya."""
    wp = user.get("wallpaper") or {}
    upload = user.get("wallpaper_upload") or {}
    upload_url = None
    if upload.get("file") and wallpaper_file_path(upload["file"]):
        upload_url = "/api/wallpaper/file?v=" + urllib.parse.quote(
            str(upload.get("version") or upload["file"]))
    if wp.get("type") == "upload" and upload_url:
        return {"type": "upload", "id": None, "upload_url": upload_url}
    wid = wp.get("id") if wp.get("id") in WALLPAPERS else "default"
    return {"type": "builtin", "id": wid, "upload_url": upload_url}

def sniff_image(data):
    """Kenali format gambar dari magic bytes; kembalikan ekstensi atau None."""
    if len(data) < 12: return None
    if data[:3] == b"\xff\xd8\xff": return ".jpg"
    if data[:8] == b"\x89PNG\r\n\x1a\n": return ".png"
    if data[:6] in (b"GIF87a", b"GIF89a"): return ".gif"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP": return ".webp"
    return None

def _png_dimensions(data):
    """Validasi struktur PNG (chunk+CRC+IDAT ter-dekompresi) -> (w,h)|None."""
    if len(data) < 8 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    pos, dims, idat, seen_iend = 8, None, bytearray(), False
    bit_depth = color_type = interlace = None
    first = True
    while pos + 12 <= len(data):
        length = int.from_bytes(data[pos:pos + 4], "big")
        ctype = data[pos + 4:pos + 8]
        end = pos + 12 + length
        if length > 64 * 1024 * 1024 or end > len(data):
            return None
        payload = data[pos + 8:pos + 8 + length]
        crc = int.from_bytes(data[pos + 8 + length:end], "big")
        if binascii.crc32(ctype + payload) & 0xffffffff != crc:
            return None
        if first and ctype != b"IHDR":
            return None
        first = False
        if ctype == b"IHDR":
            if dims is not None or length != 13:
                return None
            w = int.from_bytes(payload[0:4], "big")
            h = int.from_bytes(payload[4:8], "big")
            bit_depth, color_type = payload[8], payload[9]
            if (not w or not h or payload[10] != 0 or payload[11] != 0
                    or payload[12] not in (0, 1)):
                return None
            valid_depths = {0: (1, 2, 4, 8, 16), 2: (8, 16), 3: (1, 2, 4, 8),
                            4: (8, 16), 6: (8, 16)}
            if bit_depth not in valid_depths.get(color_type, ()):
                return None
            interlace = payload[12]
            dims = (w, h)
        elif ctype == b"IDAT":
            if dims is None:
                return None
            idat.extend(payload)
        elif ctype == b"IEND":
            if length != 0 or end != len(data):
                return None
            seen_iend = True
            break
        pos = end
    if not dims or not idat or not seen_iend:
        return None
    # Dekompresi IDAT dan cocokkan ukuran scanline persis; ini menolak
    # PNG header-saja / data piksel rusak, bukan hanya magic bytes.
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[color_type]
    def raw_size(w, h):
        if not w or not h:
            return 0
        row = (w * channels * bit_depth + 7) // 8
        return h * (1 + row)
    if interlace:
        expected = 0
        for x0, y0, dx, dy in ((0,0,8,8),(4,0,8,8),(0,4,4,8),(2,0,4,4),
                               (0,2,2,4),(1,0,2,2),(0,1,1,2)):
            pw = max(0, (dims[0] - x0 + dx - 1) // dx)
            ph = max(0, (dims[1] - y0 + dy - 1) // dy)
            expected += raw_size(pw, ph)
    else:
        expected = raw_size(*dims)
    if expected > 200 * 1024 * 1024:
        return None
    try:
        raw = zlib.decompress(bytes(idat), bufsize=expected + 1)
    except Exception:
        return None
    if len(raw) != expected:
        return None
    # Byte filter tiap baris harus 0..4 (cek untuk non-interlace; untuk
    # interlace posisi baris per-pass lebih rumit, ukuran+CRC+zlib cukup).
    if not interlace:
        stride = 1 + (dims[0] * channels * bit_depth + 7) // 8
        if any(raw[i * stride] > 4 for i in range(dims[1])):
            return None
    return dims

def _jpeg_dimensions(data):
    """Validasi struktur JPEG: segmen, SOF, SOS, entropy, EOI di akhir."""
    if len(data) < 4 or data[:2] != b"\xff\xd8" or data[-2:] != b"\xff\xd9":
        return None
    pos, dims, seen_sos, seen_dqt, seen_dht = 2, None, False, False, False
    while pos < len(data):
        if data[pos] != 0xFF:
            return None
        # Lewati padding FF berulang sebelum marker.
        while pos < len(data) and data[pos] == 0xFF:
            pos += 1
        if pos >= len(data):
            return None
        marker = data[pos]; pos += 1
        if marker == 0xD9:  # EOI
            return dims if (dims and seen_sos and pos == len(data)) else None
        if marker == 0x01 or 0xD0 <= marker <= 0xD8:
            continue
        if pos + 2 > len(data):
            return None
        seglen = int.from_bytes(data[pos:pos + 2], "big")
        if seglen < 2 or pos + seglen > len(data):
            return None
        seg = data[pos + 2:pos + seglen]
        if marker in (0xC0, 0xC1, 0xC2):
            if len(seg) < 6:
                return None
            h = int.from_bytes(seg[1:3], "big")
            w = int.from_bytes(seg[3:5], "big")
            if not w or not h or seg[0] not in (8, 9, 12) or not (1 <= seg[5] <= 4):
                return None
            if len(seg) != 6 + 3 * seg[5]:
                return None
            dims = (w, h)
        elif marker == 0xDB:
            seen_dqt = True
        elif marker == 0xC4:
            seen_dht = True
        elif marker == 0xDA:  # SOS: sesudahnya data entropy sampai EOI
            if not dims or not seen_dqt or not seen_dht or len(seg) < 4:
                return None
            seen_sos = True
            scan = pos + seglen
            # Pindai entropy: FF00 = FF literal, FFD0-D7 restart,
            # FFD9 akhir; marker lain (mis. segmen berikutnya pada
            # progressive JPEG) kembali ke parser segmen.
            i = scan
            while i + 1 < len(data):
                if data[i] != 0xFF:
                    i += 1; continue
                nxt = data[i + 1]
                if nxt == 0x00 or 0xD0 <= nxt <= 0xD7:
                    i += 2; continue
                break
            if i <= scan:
                return None
            pos = i
            continue
        pos += seglen
    return None

def _gif_dimensions(data):
    """Validasi struktur GIF: header, blok gambar/ekstensi, trailer."""
    if len(data) < 14 or data[:6] not in (b"GIF87a", b"GIF89a"):
        return None
    w = int.from_bytes(data[6:8], "little")
    h = int.from_bytes(data[8:10], "little")
    if not w or not h:
        return None
    packed = data[10]
    pos = 13
    if packed & 0x80:
        pos += 3 * (2 ** ((packed & 0x07) + 1))
    def sub_blocks(p):
        total = 0
        while p < len(data):
            size = data[p]; p += 1
            if size == 0:
                return p, total
            if p + size > len(data):
                return None, 0
            total += size; p += size
        return None, 0
    images = 0
    while pos < len(data):
        marker = data[pos]; pos += 1
        if marker == 0x3B:  # trailer
            return (w, h) if images and pos == len(data) else None
        if marker == 0x21:  # extension
            if pos >= len(data):
                return None
            pos += 1  # label ekstensi
            pos, _ = sub_blocks(pos)
            if pos is None:
                return None
        elif marker == 0x2C:  # image descriptor
            if pos + 9 > len(data):
                return None
            iw = int.from_bytes(data[pos + 4:pos + 6], "little")
            ih = int.from_bytes(data[pos + 6:pos + 8], "little")
            ipacked = data[pos + 8]; pos += 9
            if not iw or not ih or iw > w or ih > h:
                return None
            if ipacked & 0x80:
                pos += 3 * (2 ** ((ipacked & 0x07) + 1))
            if pos >= len(data) or not (2 <= data[pos] <= 8):
                return None
            pos += 1  # LZW minimum code size
            pos, total = sub_blocks(pos)
            if pos is None or not total:
                return None
            images += 1
        else:
            return None
    return None

def _webp_dimensions(data):
    """Validasi struktur WebP RIFF/chunk + dimensi VP8/VP8L/VP8X."""
    if len(data) < 21 or data[:4] != b"RIFF" or data[8:12] != b"WEBP":
        return None
    if int.from_bytes(data[4:8], "little") != len(data) - 8:
        return None
    def chunk_dims(kind, payload):
        if kind == b"VP8 ":
            if len(payload) < 10:
                return None
            # Frame tag 3 byte; keyframe bit0=0, magic 9d 01 2a.
            if payload[0] & 1 or payload[3:6] != b"\x9d\x01\x2a":
                return None
            w = int.from_bytes(payload[6:8], "little") & 0x3fff
            h = int.from_bytes(payload[8:10], "little") & 0x3fff
            return (w, h) if w and h else None
        if kind == b"VP8L":
            if len(payload) < 5 or payload[0] != 0x2f:
                return None
            bits = int.from_bytes(payload[1:5], "little")
            if (bits >> 29) != 0:  # version harus 0
                return None
            return ((bits & 0x3fff) + 1, ((bits >> 14) & 0x3fff) + 1)
        return None
    pos, dims, seen_image = 12, None, False
    first = True
    while pos + 8 <= len(data):
        kind = data[pos:pos + 4]
        size = int.from_bytes(data[pos + 4:pos + 8], "little")
        start, end = pos + 8, pos + 8 + size
        if end > len(data):
            return None
        payload = data[start:end]
        if first and kind not in (b"VP8 ", b"VP8L", b"VP8X"):
            return None
        first = False
        if kind == b"VP8X":
            if size != 10:
                return None
            dims = (int.from_bytes(payload[4:7], "little") + 1,
                    int.from_bytes(payload[7:10], "little") + 1)
        elif kind in (b"VP8 ", b"VP8L"):
            found = chunk_dims(kind, payload)
            if not found:
                return None
            if dims and found != dims:
                return None
            dims = found; seen_image = True
        elif kind == b"ANMF":
            if size < 16:
                return None
            # Sub-chunk frame di dalam ANMF sesudah header 16 byte.
            sub = 16
            while sub + 8 <= len(payload):
                skind = payload[sub:sub + 4]
                ssize = int.from_bytes(payload[sub + 4:sub + 8], "little")
                if sub + 8 + ssize > len(payload):
                    return None
                if skind in (b"VP8 ", b"VP8L"):
                    if not chunk_dims(skind, payload[sub + 8:sub + 8 + ssize]):
                        return None
                    seen_image = True
                sub += 8 + ssize + (ssize & 1)
        pos = end + (size & 1)
    if pos != len(data) or not dims or not seen_image:
        return None
    return dims

def image_dimensions(data, ext):
    """Dimensi gambar yang strukturnya valid; None bila rusak/tidak dikenal.

    Lebih dari magic bytes: PNG dicek CRC+IDAT, JPEG segmen+SOS+EOI,
    GIF blok+trailer, WebP RIFF/chunk+header frame (termasuk VP8/VP8L).
    Bila Pillow tersedia, gambar juga benar-benar di-decode sebagai
    pemeriksaan tambahan.
    """
    try:
        dims = {".png": _png_dimensions, ".jpg": _jpeg_dimensions,
                ".gif": _gif_dimensions, ".webp": _webp_dimensions}.get(ext)
        dims = dims(data) if dims else None
    except Exception:
        return None
    if not dims or not dims[0] or not dims[1]:
        return None
    if dims[0] > 8000 or dims[1] > 8000 or dims[0] * dims[1] > 40_000_000:
        return dims  # caller memberi pesan resolusi terlalu besar
    try:
        from PIL import Image
        Image.MAX_IMAGE_PIXELS = 40_000_000
        with Image.open(io.BytesIO(data)) as im:
            if im.size != dims:
                return None
            im.load()
    except ImportError:
        pass
    except Exception:
        return None
    return dims

def validate_image(data):
    """(ext, dims) untuk gambar valid, atau (None, None)."""
    ext = sniff_image(data)
    if not ext:
        return None, None
    dims = image_dimensions(data, ext)
    return (ext, dims) if dims else (None, None)

def remove_wallpaper_file(filename):
    path = wallpaper_file_path(filename)
    if path:
        try: os.remove(path)
        except OSError: pass

def hash_pw(pw, salt=None):
    salt = salt or secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", pw.encode(), bytes.fromhex(salt), 120000)
    return salt, dk.hex()

def check_pw(pw, user):
    _, dk = hash_pw(pw, user["salt"])
    return hmac.compare_digest(dk, user["hash"])

def dummy_check_pw(pw):
    """PBKDF2 dummy agar timing login user-tidak-ada setara user ada."""
    global _DUMMY_PW
    if _DUMMY_PW is None:
        _DUMMY_PW = hash_pw(secrets.token_urlsafe(24))
    salt, expected = _DUMMY_PW
    _, dk = hash_pw(pw, salt)
    return hmac.compare_digest(dk, expected)

USERNAME_RE = re.compile(r'^[A-Za-z0-9_.-]{3,32}$')

def normalize_username(value):
    if not isinstance(value, str):
        raise ApiError("username tidak valid")
    return value.strip()

def find_username_key(value):
    """Kunci user tersimpan untuk username (trim + tidak peka kapital)."""
    name = normalize_username(value)
    if name in STATE["users"]:
        return name
    folded = name.casefold()
    for key in STATE["users"]:
        if key.casefold() == folded:
            return key
    return None

def validate_password(value):
    if not isinstance(value, str):
        raise ApiError("password tidak valid")
    if len(value) < 8:
        raise ApiError("password minimal 8 karakter")
    if len(value) > 128:
        raise ApiError("password maksimal 128 karakter")
    return value

def validate_role_permissions(data, require_one=False):
    """Validasi ketat role/permissions dari payload; kembalikan (role, perms)
    dengan None untuk field yang tidak dikirim."""
    role = perms = None
    if "role" in data:
        if data["role"] not in ("admin", "user"):
            raise ApiError("role tidak valid")
        role = data["role"]
    if "permissions" in data:
        raw = data["permissions"]
        if not isinstance(raw, list) or any(
                not isinstance(p, str) or p not in PERMISSIONS for p in raw):
            raise ApiError("permissions tidak valid")
        if len(set(raw)) != len(raw):
            raise ApiError("permissions tidak boleh duplikat")
        perms = list(raw)
    if require_one and role is None and perms is None:
        raise ApiError("role atau permissions wajib diisi")
    return role, perms

def admin_count():
    return sum(1 for u in STATE["users"].values() if u.get("role") == "admin")

def revoke_sessions(username, keep_token=None):
    """Cabut semua sesi username (kecuali keep_token bila diberikan)."""
    before = len(STATE.get("sessions", {}))
    STATE["sessions"] = {
        tok: sess for tok, sess in STATE.get("sessions", {}).items()
        if sess.get("username") != username or tok == keep_token}
    for ticket in [k for k, v in TERMINAL_TICKETS.items()
                   if v.get("username") == username]:
        TERMINAL_TICKETS.pop(ticket, None)
    return before - len(STATE["sessions"])

def _rate_locked(store, key):
    entry = store.get(key)
    return bool(entry and entry.get("locked_until", 0) > now())

def _rate_fail(store, key, limit, window, lock_seconds):
    entry = store.setdefault(key, {"times": [], "locked_until": 0})
    cutoff = now() - window
    entry["times"] = [t for t in entry["times"] if t > cutoff]
    entry["times"].append(now())
    if len(entry["times"]) >= limit:
        entry["locked_until"] = now() + lock_seconds
        entry["times"] = []
    # Batasi ukuran peta agar tidak tumbuh tanpa batas.
    if len(store) > 4096:
        for old in [k for k, v in store.items()
                    if v.get("locked_until", 0) <= now() and not v.get("times")][:1024]:
            store.pop(old, None)

def _rate_clear(store, key):
    store.pop(key, None)

def run(cmd, timeout=30, cwd=None):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=cwd)
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except Exception as e:
        return 1, str(e)


# ---------- jaringan (LAN/Wi-Fi via NetworkManager) ----------
# Khusus controller lokal; eth0 tidak pernah diubah dari sini, hanya
# dibaca statusnya. Password Wi-Fi diteruskan ke nmcli dan tidak
# disimpan di state/log ABAYOS.
NET_LOCK = threading.Lock()

def _nmcli(args, timeout=30):
    return run(["nmcli"] + args, timeout=timeout)

def _nm_split(line):
    """Pecah output nmcli -t (field dipisah ':', ':' literal di-escape)."""
    out, cur, i = [], "", 0
    while i < len(line):
        c = line[i]
        if c == "\\" and i + 1 < len(line):
            cur += line[i + 1]; i += 2
        elif c == ":":
            out.append(cur); cur = ""; i += 1
        else:
            cur += c; i += 1
    out.append(cur)
    return out

def _net_devices():
    rc, out = _nmcli(["-t", "-f", "DEVICE,TYPE,STATE,CONNECTION", "device"])
    devs = []
    if rc != 0:
        return devs
    for line in out.splitlines():
        f = _nm_split(line)
        if len(f) >= 4 and f[1] in ("ethernet", "wifi"):
            devs.append({"device": f[0], "type": f[1], "state": f[2],
                         "connection": f[3]})
    return devs

def _net_device_info(dev):
    info = {"device": dev["device"], "type": dev["type"],
            "connected": dev["state"].startswith("connected"),
            "connection": dev["connection"] or None,
            "ip": None, "gateway": None}
    rc, out = _nmcli(["-t", "-f", "IP4.ADDRESS,IP4.GATEWAY",
                      "device", "show", dev["device"]])
    if rc == 0:
        for line in out.splitlines():
            if line.startswith("IP4.ADDRESS") and ":" in line and not info["ip"]:
                info["ip"] = line.split(":", 1)[1].strip() or None
            elif line.startswith("IP4.GATEWAY:"):
                info["gateway"] = line.split(":", 1)[1].strip() or None
    return info

def _wifi_link(device):
    """SSID/sinyal/channel dari iw; kosong bila tidak terhubung."""
    link = {"ssid": None, "signal_dbm": None, "channel": None,
            "freq_mhz": None, "bitrate": None}
    rc, out = run(["iw", "dev", device, "link"], timeout=10)
    if rc != 0:
        return link
    for line in out.splitlines():
        line = line.strip()
        if line.startswith("SSID:"):
            link["ssid"] = line[5:].strip() or None
        elif line.startswith("signal:"):
            m = re.search(r"(-\d+)", line)
            if m: link["signal_dbm"] = int(m.group(1))
        elif line.startswith("freq:"):
            m = re.search(r"(\d+)", line)
            if m:
                freq = int(m.group(1)); link["freq_mhz"] = freq
                if 2412 <= freq <= 2472:
                    link["channel"] = (freq - 2407) // 5
                elif freq == 2484:
                    link["channel"] = 14
                elif 5000 <= freq <= 5900:
                    link["channel"] = (freq - 5000) // 5
        elif line.startswith("tx bitrate:"):
            link["bitrate"] = line.split(":", 1)[1].strip() or None
    return link

def network_status(with_extras=True):
    devs = _net_devices()
    lan = next((d for d in devs if d["type"] == "ethernet"
                and not d["state"].startswith("unmanaged")), None)
    wifi = next((d for d in devs if d["type"] == "wifi"), None)
    result = {"lan": None, "wifi": None, "primary": None,
              "wifi_radio": None}
    if lan:
        info = _net_device_info(lan)
        info["speed_mbps"] = None
        try:
            speed = int(open("/sys/class/net/%s/speed" % lan["device"]).read())
            if speed > 0: info["speed_mbps"] = speed
        except Exception:
            pass
        try:
            info["carrier"] = open(
                "/sys/class/net/%s/carrier" % lan["device"]).read().strip() == "1"
        except Exception:
            info["carrier"] = info["connected"]
        result["lan"] = info
    if wifi:
        info = _net_device_info(wifi)
        info.update(_wifi_link(wifi["device"]))
        if not info["ssid"] and info["connected"]:
            info["ssid"] = info["connection"]
        result["wifi"] = info
    rc, out = _nmcli(["radio", "wifi"])
    if rc == 0:
        result["wifi_radio"] = out.strip() == "enabled"
    # Jalur utama = default route metric terkecil.
    rc, out = run(["ip", "route", "show", "default"], timeout=10)
    best = None
    if rc == 0:
        for line in out.splitlines():
            m = re.search(r"\bdev (\S+)", line)
            if not m: continue
            mm = re.search(r"\bmetric (\d+)", line)
            metric = int(mm.group(1)) if mm else 0
            if best is None or metric < best[0]:
                best = (metric, m.group(1))
    if best:
        result["primary"] = best[1]
    if with_extras:
        return _connectivity_extras(result)
    result["ap"] = _ap_status()
    return result


def _ping_ms(host):
    if not host:
        return None
    rc, out = run(["ping", "-c", "1", "-W", "2", host], timeout=5)
    m = re.search(r"time[=<]([0-9.]+) ms", out)
    return float(m.group(1)) if rc == 0 and m else None

def _connectivity_extras(result):
    """Internet dan AP: baca saja, ringan."""
    gateway = None
    for info in (result.get("lan"), result.get("wifi")):
        if info and info.get("gateway"):
            gateway = info["gateway"]; break
    dns_ok = None
    try:
        rc, _ = run(["getent", "hosts", "example.com"], timeout=4)
        dns_ok = rc == 0
    except Exception:
        dns_ok = False
    result["internet"] = {"gateway": gateway,
                          "gateway_ping_ms": _ping_ms(gateway),
                          "dns_ok": dns_ok}
    result["ap"] = _ap_status()
    return result

def _ap_status():
    ap = {"active": False, "ssid": None, "available": False,
          "security": None, "has_password": False}
    if os.path.exists("/etc/abayos-ap/hostapd.conf"):
        ap["available"] = True
        ap["security"] = "open"
        try:
            passphrase = ""
            for line in open("/etc/abayos-ap/hostapd.conf"):
                line = line.rstrip("\n")
                if line.startswith("ssid="):
                    ap["ssid"] = line[5:]
                elif line.startswith("wpa="):
                    # Kunci terakhir yang berlaku, sama seperti hostapd.
                    ap["security"] = ("wpa2" if line[4:].strip() not in ("", "0")
                                      else "open")
                elif line.startswith("wpa_passphrase="):
                    passphrase = line[15:]
            ap["has_password"] = ap["security"] == "wpa2" and bool(passphrase)
        except Exception:
            pass
        rc, out = run(["systemctl", "is-active", "abayos-ap"], timeout=10)
        ap["active"] = out.strip() == "active"
    return ap

def _radio_enabled():
    rc, out = _nmcli(["radio", "wifi"])
    return out.strip() == "enabled" if rc == 0 else None

def _guard_wifi_client(action):
    """Tolak aksi client Wi-Fi yang bertabrakan dengan AP/radio mati
    dengan pesan jelas, bukan error nmcli mentah/menyesatkan."""
    if _ap_status().get("active"):
        raise ApiError(
            "hotspot sedang menyala; matikan hotspot dulu untuk " + action, 409)
    if _radio_enabled() is False:
        raise ApiError(
            "radio Wi-Fi sedang mati; nyalakan Wi-Fi dulu untuk " + action, 409)

def network_summary():
    """Ringkasan koneksi ringan untuk daftar pemilih node."""
    st = network_status(with_extras=False)
    lan, wifi, ap = st.get("lan") or {}, st.get("wifi") or {}, st.get("ap") or {}
    return {"lan_connected": bool(lan.get("connected")),
            "lan_ip": (lan.get("ip") or "").split("/")[0] or None,
            "wifi_connected": bool(wifi.get("connected")),
            "wifi_ssid": wifi.get("ssid"),
            "wifi_ip": (wifi.get("ip") or "").split("/")[0] or None,
            "wifi_radio": st.get("wifi_radio"),
            "ap_active": bool(ap.get("active")),
            "ap_ssid": ap.get("ssid")}

def ap_toggle(enabled):
    """Saklar AP bawaan server. Menyalakan AP mengambil alih wlan0
    (Wi-Fi client cadangan putus); mematikannya mengembalikan wlan0
    ke NetworkManager agar client tersambung lagi otomatis.
    Idempoten dan kegagalan parsial di-rollback."""
    if not isinstance(enabled, bool):
        raise ApiError("nilai AP tidak valid")
    if not os.path.exists("/etc/abayos-ap/hostapd.conf"):
        raise ApiError("konfigurasi AP tidak ditemukan di server ini", 404)
    device = _wifi_device()
    with NET_LOCK:
        active = _ap_status().get("active")
        if enabled == active:
            pass  # sudah pada keadaan tujuan: jangan ganggu apa pun
        elif enabled:
            if _radio_enabled() is False:
                raise ApiError(
                    "radio Wi-Fi sedang mati; nyalakan Wi-Fi dulu "
                    "sebelum menyalakan hotspot", 409)
            run(["nmcli", "device", "set", device, "managed", "no"],
                timeout=30)
            rc, out = run(["systemctl", "start", "abayos-ap",
                           "abayos-ap-dhcp"], timeout=60)
            time.sleep(2)
            if rc != 0 or not _ap_status().get("active"):
                run(["systemctl", "stop", "abayos-ap-dhcp", "abayos-ap"],
                    timeout=60)
                run(["ip", "addr", "del", "192.168.50.1/24", "dev", device],
                    timeout=15)
                run(["nmcli", "device", "set", device, "managed", "yes"],
                    timeout=30)
                raise ApiError(
                    "gagal menyalakan hotspot, Wi-Fi client dipulihkan: "
                    + out.strip()[:200], 502)
        else:
            rc, out = run(["systemctl", "stop", "abayos-ap-dhcp",
                           "abayos-ap"], timeout=60)
            if rc != 0 or _ap_status().get("active"):
                raise ApiError(
                    "gagal mematikan hotspot: " + out.strip()[:200], 502)
            run(["ip", "addr", "del", "192.168.50.1/24", "dev", device],
                timeout=15)
            run(["nmcli", "device", "set", device, "managed", "yes"],
                timeout=30)
            time.sleep(2)
    return {"ok": True, "status": network_status()}

def validate_ap_config(ssid, security, password):
    # SSID dipertahankan persis (spasi tepi sah); hanya kosong total
    # dan karakter kontrol yang ditolak.
    if not isinstance(ssid, str) or not ssid.strip():
        raise ApiError("nama hotspot wajib diisi")
    if len(ssid.encode()) > 32 or any(ord(c) < 32 or ord(c) == 127
                                      for c in ssid):
        raise ApiError("nama hotspot tidak valid (maksimal 32 byte)")
    if security not in ("open", "wpa2"):
        raise ApiError("keamanan hotspot tidak valid")
    if password is None: password = ""
    # Passphrase WPA2 adalah ASCII tercetak 8-63; newline/karakter
    # kontrol ditolak agar tidak bisa menyuntikkan baris hostapd.conf.
    if not isinstance(password, str) or len(password) > 63 or any(
            ord(c) < 32 or ord(c) > 126 for c in password):
        raise ApiError("password hotspot tidak valid")
    if security == "wpa2" and password and len(password) < 8:
        raise ApiError("password hotspot WPA2 minimal 8 karakter")
    return ssid, security, password

def ap_configure(ssid, security, password):
    """Ubah nama/keamanan/password hotspot di konfigurasi hostapd.

    Password hanya ditulis ke hostapd.conf (chmod 600), tidak pernah
    disimpan di state/log ABAYOS dan tidak ditampilkan kembali.
    Password kosong pada WPA2 berarti password lama dipertahankan.
    Bila hotspot sedang menyala, hostapd di-restart agar perubahan
    berlaku (klien terputus sesaat); kegagalan mengembalikan
    konfigurasi sebelumnya.
    """
    ssid, security, password = validate_ap_config(ssid, security, password)
    conf_path = "/etc/abayos-ap/hostapd.conf"
    if not os.path.exists(conf_path):
        raise ApiError("konfigurasi AP tidak ditemukan di server ini", 404)
    with NET_LOCK:
        old_text = open(conf_path).read()
        old_pass = None
        kept = []
        for line in old_text.splitlines():
            key = line.split("=", 1)[0].strip() if "=" in line else ""
            if key == "wpa_passphrase":
                old_pass = line.split("=", 1)[1]
            if key in ("ssid", "wpa", "wpa_passphrase", "wpa_key_mgmt",
                       "rsn_pairwise", "wpa_pairwise"):
                continue
            kept.append(line)
        if security == "wpa2":
            use_pass = password or old_pass
            if not use_pass or len(use_pass) < 8:
                raise ApiError(
                    "password hotspot WPA2 wajib diisi (8-63 karakter)")
        lines = kept + ["ssid=" + ssid]
        if security == "wpa2":
            lines += ["wpa=2", "wpa_passphrase=" + use_pass,
                      "wpa_key_mgmt=WPA-PSK", "rsn_pairwise=CCMP"]
        else:
            lines += ["wpa=0"]
        new_text = "\n".join(lines) + "\n"
        tmp = conf_path + ".tmp"
        with open(tmp, "w") as f:
            f.write(new_text)
        os.chmod(tmp, 0o600)
        os.replace(tmp, conf_path)
        rc, out = run(["systemctl", "is-active", "abayos-ap"], timeout=10)
        was_active = out.strip() == "active"
        if was_active:
            rc, out = run(["systemctl", "restart", "abayos-ap",
                           "abayos-ap-dhcp"], timeout=60)
            time.sleep(2)
            rc2, out2 = run(["systemctl", "is-active", "abayos-ap"],
                            timeout=10)
            if rc != 0 or out2.strip() != "active":
                with open(tmp, "w") as f:
                    f.write(old_text)
                os.chmod(tmp, 0o600)
                os.replace(tmp, conf_path)
                run(["systemctl", "restart", "abayos-ap",
                     "abayos-ap-dhcp"], timeout=60)
                raise ApiError(
                    "gagal menerapkan pengaturan hotspot, konfigurasi "
                    "sebelumnya dipulihkan", 502)
    return {"ok": True, "status": network_status()}

def wifi_scan():
    """Pindai SSID dengan rescan sungguhan, bukan cache lama.

    nmcli device wifi list --rescan yes bisa menjawab daftar cache
    sebelum scan baru selesai, jadi hotspot yang baru dinyalakan
    (mis. hotspot HP) tidak muncul. Di sini rescan dipaksa dulu,
    lalu daftar dibaca beberapa kali sambil menunggu hasil scan
    masuk, dan semua SSID 2,4 GHz yang terbaca ditampilkan
    termasuk yang sinyalnya lemah.
    """
    _guard_wifi_client("memindai jaringan Wi-Fi")
    device = _wifi_device()
    seen = {}
    last_err = ""
    with NET_LOCK:
        # Paksa scan baru; error "scan already in progress" diabaikan
        # karena hasil scan yang sedang jalan tetap dibaca di bawah.
        _nmcli(["device", "wifi", "rescan", "ifname", device], timeout=30)
        for attempt in range(5):
            time.sleep(2)
            rc, out = _nmcli(["-t", "-f",
                              "IN-USE,SSID,SIGNAL,CHAN,SECURITY",
                              "device", "wifi", "list", "--rescan", "no",
                              "ifname", device], timeout=30)
            if rc != 0:
                last_err = out.strip()
                continue
            for line in out.splitlines():
                f = _nm_split(line)
                if len(f) < 5 or not f[1]:
                    continue
                try: signal = int(f[2])
                except ValueError: signal = 0
                entry = {"ssid": f[1], "signal": signal,
                         "channel": f[3] or None, "security": f[4] or None,
                         "in_use": f[0].strip() == "*"}
                # SSID sama beda keamanan adalah jaringan berbeda
                # untuk form hubungkan; jangan digabung.
                key = (f[1], f[4] or "")
                if key not in seen or signal > seen[key]["signal"]:
                    seen[key] = entry
            # Beri waktu hasil scan masuk penuh sebelum menjawab;
            # berhenti lebih awal hanya bila daftar sudah stabil.
            if attempt >= 2 and seen:
                break
    if not seen and last_err:
        raise ApiError("scan Wi-Fi gagal: " + last_err[:200], 502)
    return {"networks": sorted(seen.values(),
                               key=lambda n: -n["signal"])[:100]}

def _wifi_device():
    wifi = next((d for d in _net_devices() if d["type"] == "wifi"), None)
    if not wifi:
        raise ApiError("perangkat Wi-Fi tidak ditemukan", 404)
    return wifi["device"]

def validate_wifi_connect(ssid, password):
    # SSID persis seperti hasil scan (spasi tepi sah).
    if not isinstance(ssid, str) or not ssid.strip():
        raise ApiError("SSID wajib diisi")
    if len(ssid.encode()) > 32 or any(ord(c) < 32 or ord(c) == 127
                                      for c in ssid):
        raise ApiError("SSID tidak valid (maksimal 32 byte)")
    if password is None: password = ""
    if not isinstance(password, str) or len(password) > 64 or any(
            ord(c) < 32 or ord(c) == 127 for c in password):
        raise ApiError("password Wi-Fi tidak valid")
    if password and len(password) < 8:
        raise ApiError("password Wi-Fi minimal 8 karakter")
    return ssid, password

def _wifi_verified(ssid):
    """Status bila Wi-Fi sungguhan terhubung ke ssid dan dapat IP."""
    st = network_status()
    wifi = st.get("wifi") or {}
    if wifi.get("connected") and wifi.get("ssid") == ssid and wifi.get("ip"):
        return st
    return None

def _saved_wifi_psk(ssid):
    """(profil_ada, psk_lama) dari NetworkManager; psk hanya di memori."""
    rc, _ = _nmcli(["-t", "-f", "connection.id", "connection", "show",
                    "id", ssid])
    if rc != 0:
        return False, None
    rc, out = _nmcli(["-s", "-g", "802-11-wireless-security.psk",
                      "connection", "show", "id", ssid])
    psk = out.strip() if rc == 0 else ""
    return True, psk or None

def wifi_connect(ssid, password):
    ssid, password = validate_wifi_connect(ssid, password)
    _guard_wifi_client("menghubungkan Wi-Fi")
    device = _wifi_device()
    # nmcli bisa menjawab sukses sebelum aktivasi sungguhan selesai
    # (mis. connect ulang SSID yang sama dengan password salah lalu
    # koneksi jatuh di latar belakang). Karena itu hasil connect
    # selalu diverifikasi: SSID aktif harus sama dan IP harus didapat.
    # Profil tersimpan lama juga dijaga: password salah tidak boleh
    # menimpa password benar yang sudah tersimpan di NetworkManager.
    # Seluruh operasi terkunci: verifikasi dan pemulihan profil tidak
    # boleh disela aksi jaringan lain.
    with NET_LOCK:
        return _wifi_connect_locked(ssid, password, device)

def _wifi_connect_locked(ssid, password, device):
    before = network_status().get("wifi") or {}
    prev_ssid = before.get("ssid") if before.get("connected") else None
    profile_existed, old_psk = (False, None)
    if password:
        profile_existed, old_psk = _saved_wifi_psk(ssid)
    if True:
        if password:
            rc, out = _nmcli(["device", "wifi", "connect", ssid,
                              "password", password, "ifname", device],
                             timeout=90)
        else:
            # Tanpa password: pakai profil tersimpan bila ada, selain itu
            # coba jaringan terbuka.
            rc, out = _nmcli(["connection", "up", "id", ssid], timeout=90)
            if rc != 0:
                rc, out = _nmcli(["device", "wifi", "connect", ssid,
                                  "ifname", device], timeout=90)
    # Verifikasi sungguhan sebelum menyatakan terhubung.
    deadline = time.time() + (45 if rc == 0 else 6)
    while True:
        st = _wifi_verified(ssid)
        if st:
            return {"ok": True, "verified": True, "status": st}
        if time.time() >= deadline:
            break
        time.sleep(2)
    # Gagal: pulihkan profil lama dan koneksi sebelumnya bila ada.
    if True:
        if password and profile_existed and old_psk:
            _nmcli(["connection", "modify", "id", ssid,
                    "wifi-sec.psk", old_psk], timeout=30)
        elif password and not profile_existed:
            _nmcli(["connection", "delete", "id", ssid], timeout=30)
        if prev_ssid:
            _nmcli(["connection", "up", "id", prev_ssid,
                    "ifname", device], timeout=60)
    clean = out.replace(password, "***") if password else out
    detail = clean.strip().splitlines()[-1][:200] if clean.strip() else ""
    if "No network with SSID" in clean:
        reason = ("jaringan tidak ditemukan; periksa nama SSID, "
                  "hotspot/jaringan mungkin mati atau di luar jangkauan")
        if not password and not profile_existed:
            reason += "; bila jaringan memakai password, isi passwordnya"
    elif not password and not profile_existed:
        reason = ("password wajib diisi untuk jaringan ini atau "
                  "jaringan tidak terjangkau")
    else:
        reason = "password salah atau jaringan tidak terjangkau"
    raise ApiError(
        "gagal terhubung ke Wi-Fi %s: %s, server tidak terhubung ke "
        "jaringan itu%s"
        % (ssid, reason,
           (" (" + detail + ")") if detail and rc != 0 else ""), 502)

def wifi_disconnect():
    _guard_wifi_client("memutuskan Wi-Fi")
    device = _wifi_device()
    with NET_LOCK:
        wifi = network_status().get("wifi") or {}
        if not wifi.get("connected"):
            return {"ok": True, "status": network_status()}
        rc, out = _nmcli(["device", "disconnect", device], timeout=60)
    if rc != 0:
        raise ApiError("gagal memutus Wi-Fi: " + out.strip()[:200], 502)
    return {"ok": True, "status": network_status()}

def wifi_radio(enabled):
    if not isinstance(enabled, bool):
        raise ApiError("nilai radio Wi-Fi tidak valid")
    if not enabled and _ap_status().get("active"):
        raise ApiError(
            "hotspot sedang menyala; matikan hotspot dulu sebelum "
            "mematikan radio Wi-Fi", 409)
    with NET_LOCK:
        if _radio_enabled() is enabled:
            return {"ok": True, "status": network_status()}
        rc, out = _nmcli(["radio", "wifi", "on" if enabled else "off"],
                         timeout=30)
    if rc != 0:
        raise ApiError("gagal mengubah radio Wi-Fi: " +
                       out.strip()[:200], 502)
    return {"ok": True, "status": network_status()}

# ---------- metrics & docker (dipakai controller lokal & agent) ----------
def _cpu_snapshot():
    with open("/proc/stat") as f:
        parts = [int(x) for x in f.readline().split()[1:]]
    return parts[3] + parts[4], sum(parts), time.monotonic()

def _cpu_percent(update_baseline=True):
    """Persen CPU dari selisih snapshot /proc/stat antar-panggilan.

    Hanya polling metrics yang menggeser baseline (update_baseline);
    /api/nodes dan placement membaca persen terhadap baseline yang
    sama tanpa me-reset jendela ukur polling (A18). Panggilan pertama
    (atau baseline basi >30 dtk) mengambil dua snapshot berjarak
    0,15 dtk agar angkanya masuk akal, bukan selalu 0%.
    """
    try:
        idle, total, stamp = _cpu_snapshot()
    except Exception:
        return 0
    with CPU_LOCK:
        prev = CPU_PREV.get("cpu")
    fresh = prev and total > prev[1] and stamp - prev[2] <= 30
    if not fresh:
        time.sleep(0.15)
        try:
            idle2, total2, stamp2 = _cpu_snapshot()
        except Exception:
            return 0
        percent = 0.0
        if total2 > total:
            percent = 100.0 * (1 - (idle2 - idle) / (total2 - total))
        with CPU_LOCK:
            # Baseline baru hanya bila belum ada/basi; panggilan nodes
            # tidak menimpa baseline segar milik polling metrics.
            current = CPU_PREV.get("cpu")
            if update_baseline or not current or stamp2 - current[2] > 30:
                CPU_PREV["cpu"] = (idle2, total2, stamp2)
        return round(max(0.0, min(100.0, percent)), 1)
    percent = 100.0 * (1 - (idle - prev[0]) / (total - prev[1]))
    if update_baseline:
        with CPU_LOCK:
            CPU_PREV["cpu"] = (idle, total, stamp)
    return round(max(0.0, min(100.0, percent)), 1)

def metrics(cpu_update=True):
    m = {"hostname": socket.gethostname(), "arch": platform.machine(), "time": now()}
    try:
        vals = {}
        with open("/proc/meminfo") as f:
            for line in f:
                k, v = line.split(":", 1); vals[k] = int(v.split()[0]) * 1024
        total = vals.get("MemTotal", 0); avail = vals.get("MemAvailable", 0)
        m["ram"] = {"total": total, "used": total - avail, "available": avail,
                    "swap_total": vals.get("SwapTotal", 0), "swap_used": vals.get("SwapTotal", 0) - vals.get("SwapFree", 0)}
    except Exception: m["ram"] = {"total": 0, "used": 0, "available": 0}
    m["cpu_percent"] = _cpu_percent(update_baseline=cpu_update)
    m["cpu_cores"] = os.cpu_count() or 1
    try: m["load"] = [round(x, 2) for x in os.getloadavg()]
    except Exception: m["load"] = []
    try:
        with open("/proc/uptime") as f: m["uptime"] = int(float(f.read().split()[0]))
    except Exception: m["uptime"] = 0
    for p in ["/sys/class/thermal/thermal_zone0/temp"]:
        try:
            with open(p) as f: m["temp_c"] = round(int(f.read()) / 1000, 1)
        except Exception: pass
    m["disks"] = disk_info()
    return m

def _read_sys(path):
    try:
        with open(path) as f: return f.read().strip()
    except Exception: return ""

def smart_health(parent):
    """Kesehatan SMART disk sd*/nvme* dengan cache 10 menit. None bila tidak terbaca."""
    hit = SMART_CACHE.get(parent)
    if hit and now() - hit[0] < 600: return hit[1]
    result = None
    if shutil.which("smartctl"):
        cmd = ["smartctl", "-H", "-A", "/dev/" + parent]
        if parent.startswith("sd"): cmd = ["smartctl", "-d", "sat", "-H", "-A", "/dev/" + parent]
        _, out = run(cmd, timeout=20)
        mm = re.search(r"overall-health.*:\s*(PASSED|FAILED)", out)
        if mm:
            result = {"health": "passed" if mm.group(1) == "PASSED" else "failed"}
            wanted = {"194": "temp_c", "9": "power_on_hours",
                      "5": "reallocated", "197": "pending"}
            for line in out.splitlines():
                parts = line.split()
                if len(parts) >= 10 and parts[0] in wanted and parts[9].isdigit():
                    result[wanted[parts[0]]] = int(parts[9])
    SMART_CACHE[parent] = (now(), result)
    return result

def fs_info(dev):
    """Label/filesystem/UUID dari blkid, cache 60 detik. {} bila tidak terbaca."""
    if not dev:
        return {}
    hit = BLKID_CACHE.get(dev)
    if hit and now() - hit[0] < 60:
        return hit[1]
    result = {}
    if shutil.which("blkid"):
        _, out = run(["blkid", "-o", "export", "/dev/" + dev], timeout=10)
        for line in out.splitlines():
            if "=" in line:
                key, value = line.split("=", 1)
                result[key.strip().lower()] = value.strip()
    info = {"fs_label": result.get("label", ""), "fstype": result.get("type", ""),
            "uuid": result.get("uuid", "")}
    BLKID_CACHE[dev] = (now(), info)
    return info

def disk_info():
    """Disk nyata node: root + mount data eksternal, satu entri per filesystem.

    Kandidat: root, /data dan /DATA (penyimpanan eksternal seperti SD
    card node kedua; bind mount keduanya filesystem yang sama sehingga
    dedup st_dev menyisakan satu entri), lalu mount /media & /mnt.
    /DATA yang hanya folder di filesystem root ikut ter-dedup.
    Automount USB di /media/abayos selalu ditampilkan walau kecil
    (flashdisk), mount lain di bawah 2 GB dilewati (partisi boot dsb.).
    """
    mounts = {}
    try:
        with open("/proc/mounts") as f:
            for line in f:
                parts = line.split()
                if len(parts) >= 2:
                    mounts[parts[1].replace("\\040", " ")] = parts[0]
    except Exception: pass
    candidates = ["/"] + [p for p in ("/data", "/DATA") if p in mounts] \
        + sorted(p for p in mounts
                 if p.startswith("/media/") or p.startswith("/mnt/"))
    disks, seen = [], set()
    for path in candidates:
        try:
            st = os.statvfs(path)
        except Exception: continue
        total = st.f_blocks * st.f_frsize
        automount = path.startswith(AUTOMOUNT_ROOT + "/")
        if path != "/" and total < 2 * 1024**3 and not automount:
            continue  # lewati partisi boot kecil dsb.; flashdisk automount tetap tampil
        try: dev_id = os.stat(path).st_dev
        except Exception: dev_id = path
        if dev_id in seen and path != "/": continue
        seen.add(dev_id)
        source = mounts.get(path, "")
        dev = os.path.basename(source) if source.startswith("/dev/") else ""
        parent = re.sub(r"p?\d+$", "", dev) if dev else ""
        model = _read_sys("/sys/class/block/%s/device/model" % parent) if parent else ""
        if not model and parent.startswith("mmcblk"):
            model = _read_sys("/sys/block/%s/device/name" % parent)
        mmc_type = _read_sys("/sys/block/%s/device/type" % parent) if parent else ""
        kind = ("system" if path == "/"
                else "usb" if parent.startswith("sd")
                else "sdcard" if mmc_type == "SD" else "disk")
        info = fs_info(dev) if kind != "system" else {}
        label = ("Sistem (SD/eMMC)" if kind == "system"
                 else "SD card" if kind == "sdcard"
                 else info.get("fs_label") or model
                 or ("HDD USB" if kind == "usb" else os.path.basename(path)))
        disk = {"path": path, "label": label, "model": model, "kind": kind, "device": dev,
                "fs_label": info.get("fs_label", ""), "fstype": info.get("fstype", ""),
                "uuid": info.get("uuid", ""), "automount": automount,
                "ejectable": kind == "usb",
                # used+free harus sama dengan total: free = tersedia
                # untuk user biasa (bavail), used = sisanya termasuk
                # reserved blocks (A18).
                "total": total, "free": st.f_bavail * st.f_frsize,
                "used": total - st.f_bavail * st.f_frsize, "health": None}
        if parent.startswith("sd") or parent.startswith("nvme"):
            smart = smart_health(parent)
            if smart:
                disk["health"] = smart.get("health")
                disk["smart"] = {k: v for k, v in smart.items() if k != "health"}
        disks.append(disk)
    return disks

def containers_using_path(path):
    """Nama container BERJALAN yang memakai path ini lewat bind mount:
    source sama dengan path, di dalam path, ATAU induk path (mis.
    container bind /media atau /media/abayos ikut memakai disk USB di
    /media/abayos/<label>, D-03)."""
    names = []
    rc, out = run(["docker", "ps", "-q"], timeout=20)
    ids = [x for x in out.split() if x] if rc == 0 else []
    if not ids:
        return names
    rc, out = run(["docker", "inspect", "--format",
                   "{{.Name}}|{{range .Mounts}}{{.Source}};{{end}}"] + ids,
                  timeout=30)
    if rc != 0:
        return names
    for line in out.splitlines():
        if "|" not in line:
            continue
        name, sources = line.split("|", 1)
        disk = os.path.normpath(path)
        for src in sources.split(";"):
            src = os.path.normpath(src.strip()) if src.strip() else ""
            if src and (src == disk
                        or src.startswith(disk.rstrip("/") + "/")
                        or disk.startswith(src.rstrip("/") + "/")
                        or src == "/"):
                names.append(name.lstrip("/"))
                break
    return sorted(set(names))

def eject_disk(path):
    """Lepas aman disk USB: tolak bila container berjalan memakainya.

    Hanya disk USB yang tampil di disk_info; disk sistem tidak pernah bisa.
    Folder automount /media/abayos/<nama> dibersihkan setelah unmount.
    """
    path = os.path.normpath(path or "")
    disk = next((d for d in disk_info() if d["path"] == path), None)
    if not disk:
        raise RuntimeError("disk tidak ditemukan atau sudah terlepas")
    if not disk.get("ejectable"):
        raise RuntimeError("disk ini bukan penyimpanan USB, tidak bisa di-eject dari ABAYOS")
    users = containers_using_path(path)
    if users:
        raise RuntimeError(
            "disk sedang dipakai container berjalan: %s. "
            "Hentikan aplikasi itu dulu, lalu eject lagi." % ", ".join(users))
    run(["sync"], timeout=30)
    rc, out = run(["umount", path], timeout=60)
    if rc != 0:
        raise RuntimeError("gagal melepas disk: " + (out.strip()[-300:] or "umount gagal"))
    if path.startswith(AUTOMOUNT_ROOT + "/"):
        try: os.rmdir(path)
        except Exception: pass
        state = os.path.join("/run/abayos-automount", disk.get("device") or "")
        try: os.remove(state)
        except Exception: pass
    BLKID_CACHE.pop(disk.get("device") or "", None)
    return {"ejected": path, "label": disk.get("label") or path}

def casaos_meta():
    """Peta container_name -> metadata CasaOS dari /var/lib/casaos/apps."""
    out = {}
    root = "/var/lib/casaos/apps"
    if not os.path.isdir(root): return out
    for app in os.listdir(root):
        f = os.path.join(root, app, "docker-compose.yml")
        if not os.path.exists(f): continue
        try:
            text = open(f, errors="ignore").read()
        except Exception: continue
        meta = {"app_id": app, "source": "casaos"}
        mm = re.search(r'icon:\s*(\S+)', text);  meta["icon"] = mm.group(1).strip('"\'') if mm else ""
        mm = (re.search(r'title:\s*\n\s+en_[uU][sS]:\s*(.+)', text)
              or re.search(r'title:\s*\n\s+custom:\s*(.+)', text)
              or re.search(r'title:\s*\n\s+\w+:\s*(.+)', text))
        title = mm.group(1).strip('"\'') if mm else ""
        meta["title"] = title if title else app
        mm = re.search(r'port_map:\s*"?(\d+)"?', text); meta["port"] = int(mm.group(1)) if mm else None
        mm = re.search(r'main:\s*(\S+)', text); main = mm.group(1).strip('"\'') if mm else app
        meta["main"] = main
        for name in set(re.findall(r'container_name:\s*(\S+)', text)) | {main, app}:
            out[name] = meta
    return out

INFRA_RE = re.compile(r'(?i)(postgres|mysql|mariadb|mongo|redis|valkey|memcached|database|(?<![a-z0-9])db(?![a-z0-9])|cache)')
WORKER_RE = re.compile(r'(?i)(worker|machine-learning|(?<![a-z0-9])ml(?![a-z0-9])|queue|scheduler|cron)')

def container_role(c):
    """0=infra (db/cache), 1=pendukung (worker/ml), 2=utama/web. Urutan start naik, stop turun."""
    hay = " ".join([c.get("service", ""), c["name"], c.get("image", "")])
    if c.get("is_main"): return 2
    if INFRA_RE.search(hay): return 0
    if WORKER_RE.search(hay): return 1
    return 2

def container_mounts(names):
    """Peta nama container -> daftar bind-mount source (path host)."""
    out = {}
    if not names: return out
    rc, txt = run(["docker", "inspect", "--format",
                   "{{.Name}}\t{{range .Mounts}}{{.Type}}:{{.Source}};{{end}}"] + names, 30)
    if rc != 0: return out
    for line in txt.strip().split("\n"):
        if "\t" not in line: continue
        name, mounts = line.split("\t", 1)
        out[name.lstrip("/")] = [m.split(":", 1)[1] for m in mounts.split(";")
                                  if m.startswith("bind:") and ":" in m]
    return out

# Folder data yang tidak pernah boleh dihapus otomatis saat uninstall.
PROTECTED_DATA = {"nextcloud", "vaultwarden", "abayos", "gallery", "immich"}

def safe_data_path(app_id, own_sources, other_sources):
    """Folder AppData tunggal milik aplikasi ini saja, atau None bila ragu.

    Aman hanya bila semua bind mount aplikasi berada di bawah satu folder
    /DATA/AppData/<folder>, folder itu tidak dipakai aplikasi lain, dan
    bukan folder terlindungi. Data di HDD (/media) tidak pernah aman.
    """
    tops = set()
    for src in own_sources:
        real = os.path.realpath(src)
        if real.startswith("/media/") or real == "/media": return None
        m = re.match(r"^/DATA/AppData/([^/]+)(/|$)", real)
        if not m: return None
        tops.add(m.group(1))
    if len(tops) != 1: return None
    top = tops.pop()
    if top.lower() in PROTECTED_DATA: return None
    prefix = "/DATA/AppData/" + top
    for src in other_sources:
        real = os.path.realpath(src)
        if real == prefix or real.startswith(prefix + "/"): return None
    return prefix if os.path.isdir(prefix) else None

def _read_app_meta_file(folder):
    try:
        with open(os.path.join(folder, "abayos-app.json")) as f:
            meta = json.load(f)
        return meta if isinstance(meta, dict) else {}
    except Exception:
        return {}

def _clean_app_title(value, fallback=""):
    title = re.sub(r'[\x00-\x1f\x7f]', '', str(value or "")).strip()[:80]
    return title or fallback

def _clean_icon_url(value):
    icon = str(value or "").strip()[:500]
    if icon.startswith(("https://", "http://")) and not any(
            c in icon for c in '\x00\x01\x02\x03\x04\x05\x06\x07\x08\t\n\r "\'<>'):
        return icon
    return ""

def docker_apps():
    """Daftar aplikasi terpasang: container satu aplikasi digabung jadi satu entri.

    Kunci grup, berurutan: label abayos.app, metadata aplikasi CasaOS,
    label com.docker.compose.project, terakhir nama container sendiri.
    """
    rc, out = run(["docker", "ps", "-a", "--format", "{{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}\t{{.Labels}}"], 20)
    if rc != 0: return []
    meta = casaos_meta()
    groups = {}
    for line in out.strip().split("\n"):
        if not line.strip(): continue
        parts = (line.split("\t") + [""] * 5)[:5]
        name, image, status, ports, labels = parts
        lab = dict(kv.split("=", 1) for kv in labels.split(",") if "=" in kv)
        m = meta.get(name, {})
        port_details = []
        for pm in re.finditer(
                r'(?:(\d{1,3}(?:\.\d{1,3}){3}|\[[0-9a-fA-F:]+\]|[^,\s:]+):)?'
                r'(\d+)->(\d+)/(tcp|udp|sctp)', ports):
            detail = {"host_ip": (pm.group(1) or "").strip("[]"),
                      "host": int(pm.group(2)), "container": int(pm.group(3)),
                      "protocol": pm.group(4)}
            if detail not in port_details:
                port_details.append(detail)
        host_ports = sorted({d["host"] for d in port_details})
        if lab.get("abayos.instance"):
            # Salinan katalog: tiap instance ikon/grup sendiri. Aplikasi
            # lama tanpa label instance tetap memakai kunci abayos.app.
            key, managed = "abayos:" + lab["abayos.instance"], "abayos"
        elif lab.get("abayos.app"):
            key, managed = "abayos:" + lab["abayos.app"], "abayos"
        elif m:
            key, managed = "casaos:" + m["app_id"], "casaos"
        elif lab.get("com.docker.compose.project"):
            key, managed = "project:" + lab["com.docker.compose.project"], "docker"
        else:
            key, managed = "container:" + name, "docker"
        container = {
            "name": name, "image": image, "status": status,
            "running": status.startswith("Up"), "ports": host_ports,
            "port_details": port_details,
            "service": lab.get("com.docker.compose.service", ""),
            "is_main": bool(m and m.get("main") == name),
        }
        g = groups.get(key)
        if g is None:
            g = groups[key] = {
                "id": key, "containers": [], "meta": m, "managed_by": managed,
                "app_id": lab.get("abayos.app") or m.get("app_id") or lab.get("com.docker.compose.project") or name,
                "catalog_id": lab.get("abayos.catalog_id") or lab.get("abayos.app") or "",
                "instance_id": lab.get("abayos.instance") or "",
                "project": lab.get("com.docker.compose.project", ""),
                "compose_files": [], "working_dir": "",
            }
        if m and not g["meta"]: g["meta"] = m
        if lab.get("abayos.catalog_id") and not g.get("catalog_id"):
            g["catalog_id"] = lab["abayos.catalog_id"]
        if lab.get("abayos.instance") and not g.get("instance_id"):
            g["instance_id"] = lab["abayos.instance"]
        if lab.get("com.docker.compose.project") and not g["project"]:
            g["project"] = lab["com.docker.compose.project"]
        # Lokasi file compose dari label Docker: dasar update legacy yang aman.
        for cf in (lab.get("com.docker.compose.project.config_files") or "").split(","):
            cf = cf.strip()
            if cf and cf not in g["compose_files"]: g["compose_files"].append(cf)
        if lab.get("com.docker.compose.project.working_dir") and not g["working_dir"]:
            g["working_dir"] = lab["com.docker.compose.project.working_dir"]
        g["containers"].append(container)
    mounts = container_mounts([c["name"] for g in groups.values() for c in g["containers"]])
    apps = []
    for g in groups.values():
        containers = g["containers"]
        m = g["meta"]
        # container utama: main CasaOS, lalu service senama aplikasi/project,
        # lalu yang memegang port_map, lalu non-infra pertama
        main = next((c for c in containers if c["is_main"]), None)
        if main is None:
            main = next((c for c in containers if c["service"] in (g["app_id"], g["project"])), None)
        if main is None and m.get("port"):
            main = next((c for c in containers if m["port"] in c["ports"]), None)
        if main is None:
            main = next((c for c in containers if container_role(c) == 2), containers[0])
        main["is_main"] = True
        containers.sort(key=lambda c: (container_role(c), c["name"]))
        running = [c for c in containers if c["running"]]
        state = "running" if len(running) == len(containers) else ("partial" if running else "stopped")
        all_ports = sorted({p for c in containers for p in c["ports"]})
        title = _clean_app_title(m.get("title"), g["app_id"])
        icon = _clean_icon_url(m.get("icon", ""))
        own = {}
        workdir = None
        if g["managed_by"] == "abayos" and g.get("project"):
            folder_name = g["project"][len("abayos-"):] if g["project"].startswith("abayos-") else g["project"]
            workdir = os.path.join(APPS_DIR, folder_name)
            own = _read_app_meta_file(workdir)
            if own.get("title"):
                title = _clean_app_title(own["title"], title)
            if own.get("icon"):
                icon = _clean_icon_url(own["icon"]) or icon
        # Judul persis seperti pilihan user/katalog; tidak dikapitalisasi paksa.
        # Port Buka: port terpublish container utama; port_map meta hanya
        # fallback bila benar-benar terpublish salah satu komponen.
        if main["ports"]:
            open_port = main["ports"][0]
        elif m.get("port") and m["port"] in all_ports:
            open_port = m["port"]
        else:
            open_port = None
        own_sources = [src for c in containers for src in mounts.get(c["name"], [])]
        other_sources = [src for og in groups.values() if og is not g
                         for c in og["containers"]
                         for src in mounts.get(c["name"], [])]
        storage_path = own.get("storage_path") if isinstance(own.get("storage_path"), str) else None
        if storage_path:
            storage_path = os.path.realpath(storage_path)
        if g["managed_by"] == "abayos" and workdir:
            if not storage_path:
                # Aplikasi lama: storage default bisa folder saudara workdir
                # di APPS_DIR; kenali dari mount yang hanya milik aplikasi ini.
                apps_real = os.path.realpath(APPS_DIR)
                tops = []
                for src in own_sources:
                    real = os.path.realpath(src)
                    if real.startswith(apps_real + "/"):
                        top = os.path.join(apps_real, real[len(apps_real) + 1:].split("/")[0])
                        if top != os.path.realpath(workdir) and top not in tops:
                            tops.append(top)
                if len(tops) == 1 and not any(
                        os.path.realpath(src) == tops[0] or
                        os.path.realpath(src).startswith(tops[0] + "/")
                        for src in other_sources):
                    storage_path = tops[0]
            candidates = []
            for cand in (storage_path, workdir):
                if cand and os.path.isdir(cand):
                    real = os.path.realpath(cand)
                    if real not in candidates:
                        candidates.append(real)
            # Bila satu folder memuat yang lain, cukup folder terluar.
            data_paths = [c for c in candidates if not any(
                c != o and c.startswith(o + "/") for o in candidates)]
            if storage_path and os.path.isdir(storage_path) and \
                    os.path.realpath(storage_path) != os.path.realpath(workdir):
                data_path = os.path.realpath(storage_path)
            elif workdir and os.path.isdir(workdir):
                data_path = os.path.realpath(workdir)
            else:
                data_path = data_paths[0] if data_paths else None
        else:
            data_path = safe_data_path(g["app_id"], own_sources, other_sources)
            data_paths = [data_path] if data_path else []
            storage_path = data_path
        apps.append({
            "id": g["id"], "name": main["name"], "title": title,
            "icon": icon, "image": main["image"],
            "compose_files": [f for f in g.get("compose_files", [])
                              if os.path.isfile(f)],
            "working_dir": g.get("working_dir", ""),
            "status": main["status"], "state": state,
            "running": bool(running), "main_running": main["running"],
            "ports": all_ports, "port": open_port,
            "app_id": g["app_id"],
            "catalog_id": g.get("catalog_id") or own.get("catalog_id") or "",
            "instance_id": g.get("instance_id") or own.get("instance_id") or "",
            "managed_by": g["managed_by"], "project": g["project"],
            "container_count": len(containers), "running_count": len(running),
            "containers": containers,
            "storage_path": storage_path,
            "data_path": data_path, "data_paths": data_paths,
        })
    apps.sort(key=lambda a: a["title"].lower())
    return apps

def used_port_keys():
    """Set (port, protokol) terpakai: socket listen TCP+UDP + container."""
    keys = set()
    for flag, proto in (("-tln", "tcp"), ("-uln", "udp")):
        rc, out = run(["ss", flag], 10)
        if rc == 0:
            for line in out.splitlines():
                for pm in re.finditer(r':(\d+)\s', line):
                    keys.add((int(pm.group(1)), proto))
    for a in docker_apps():
        for c in a["containers"]:
            details = c.get("port_details") or []
            if details:
                for d in details:
                    keys.add((d["host"], d["protocol"]))
            else:
                for p in c.get("ports") or []:
                    keys.add((p, "tcp")); keys.add((p, "udp"))
    return keys

def used_ports(protocol=None):
    keys = used_port_keys()
    if protocol:
        return {p for p, proto in keys if proto == protocol}
    return {p for p, _ in keys}

def free_port(start=9000, protocol="tcp", host_ip=None, reserved=None):
    used = used_port_keys() | set(reserved or [])
    for p in range(start, 65000):
        if (p, protocol) in used:
            continue
        sock_type = socket.SOCK_DGRAM if protocol == "udp" else socket.SOCK_STREAM
        s = socket.socket(socket.AF_INET6 if host_ip and ":" in host_ip else socket.AF_INET,
                          sock_type)
        try:
            s.bind((host_ip or "0.0.0.0", p)); s.close(); return p
        except OSError as e:
            try: s.close()
            except OSError: pass
            # host_ip bukan alamat lokal node ini: tidak bisa di-bind
            # untuk tes, tetapi port-nya bebas menurut daftar terpakai.
            if host_ip and e.errno == 99:  # EADDRNOTAVAIL
                return p
            continue
    raise RuntimeError("tidak ada port bebas")

# ---------- katalog CasaOS ----------
CATALOG_ID_RE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_.-]{0,199}$')

def valid_catalog_id(value):
    return (isinstance(value, str) and bool(CATALOG_ID_RE.match(value))
            and ".." not in value and not value.endswith((".", "-")))

def _sanitize_catalog_app(a, base=""):
    """Saring satu entri katalog dari sumber remote/lokal.

    Id dibatasi format aman (huruf/angka/titik/strip/underscore) agar
    tidak bisa memecah konteks JS/HTML di frontend, judul/ikon dibersihkan.
    """
    if not isinstance(a, dict) or not valid_catalog_id(a.get("id")):
        return None
    arch = a.get("architectures") or []
    if not isinstance(arch, list) or "arm64" not in arch:
        return None
    icon = a.get("icon") if isinstance(a.get("icon"), str) else ""
    if icon.startswith("/") and base:
        icon = base + icon
    compose_url = a.get("compose_url") if isinstance(a.get("compose_url"), str) else ""
    if compose_url.startswith("/") and base:
        compose_url = base + compose_url
    if compose_url and not compose_url.startswith("https://"):
        compose_url = ""
    item = {
        "id": a["id"],
        "title": _clean_app_title(a.get("title"), a["id"].rsplit(".", 1)[-1]),
        "tagline": re.sub(r'[\x00-\x1f\x7f]', '',
                          str(a.get("tagline") or ""))[:300],
        "category": re.sub(r'[^A-Za-z0-9 _-]', '',
                           str(a.get("category") or ""))[:60],
        "icon": _clean_icon_url(icon),
        "version": re.sub(r'[\x00-\x1f\x7f]', '',
                          str(a.get("version") or ""))[:60],
        "architectures": [x for x in arch if isinstance(x, str)],
        "compose_url": compose_url,
    }
    if isinstance(a.get("compose_file"), str) and a["compose_file"]:
        item["compose_file"] = a["compose_file"]
    return item

def fetch_catalog():
    req = urllib.request.Request(CATALOG_URL, headers={"User-Agent": "ABAYOS/0.1"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.loads(r.read().decode())
    if not isinstance(data, dict):
        raise RuntimeError("format katalog tidak dikenal")
    base = data.get("base_url") if isinstance(data.get("base_url"), str) else ""
    base = base.rstrip("/")
    if base and not base.startswith("https://"):
        base = ""
    apps, seen = [], set()
    for a in data.get("apps") or []:
        item = _sanitize_catalog_app(a, base)
        if item and item["id"] not in seen:
            seen.add(item["id"]); apps.append(item)
    cat = {"updated_at": data.get("updated_at"), "fetched_at": now(), "apps": apps}
    ensure_dirs()
    with open(CATALOG_FILE, "w") as f: json.dump(cat, f)
    return cat

def load_catalog():
    if os.path.exists(CATALOG_FILE):
        try:
            with open(CATALOG_FILE) as f: cat = json.load(f)
            if isinstance(cat, dict) and isinstance(cat.get("apps"), list):
                apps, seen = [], set()
                for a in cat["apps"]:
                    item = _sanitize_catalog_app(a)
                    if item and item["id"] not in seen:
                        seen.add(item["id"]); apps.append(item)
                cat = dict(cat); cat["apps"] = apps
                return cat
        except Exception: pass
    # Fallback: katalog lokal CasaOS bila ada
    apps = []
    root = "/var/lib/casaos/appstore/default/Apps"
    if os.path.isdir(root):
        for name in sorted(os.listdir(root)):
            f = os.path.join(root, name, "docker-compose.yml")
            if not os.path.exists(f): continue
            text = open(f, errors="ignore").read()
            if "arm64" not in text: continue
            icon = re.search(r'icon:\s*(\S+)', text)
            cat = re.search(r'category:\s*"?([^"\n]+)"?', text)
            title = re.search(r'title:\s*\n\s+en_us:\s*(.+)', text)
            item = _sanitize_catalog_app({
                "id": name.lower(),
                "title": title.group(1).strip('"\'') if title else name,
                "category": cat.group(1).strip() if cat else "",
                "icon": icon.group(1).strip('"\'') if icon else "",
                "architectures": ["arm64"], "compose_file": f})
            if item:
                apps.append(item)
    return {"updated_at": None, "fetched_at": 0, "apps": apps, "source": "local-casaos"}

def get_compose_text(app):
    if app.get("compose_file"):
        return open(app["compose_file"]).read()
    if not str(app.get("compose_url") or "").startswith("https://"):
        raise RuntimeError("URL definisi katalog tidak valid")
    req = urllib.request.Request(app["compose_url"], headers={"User-Agent": "ABAYOS/0.1"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode()

def _app_key(value):
    """Kunci perbandingan nama aplikasi: huruf/angka kecil saja."""
    return re.sub(r'[^a-z0-9]', '', str(value or "").lower())

def _image_key(ref):
    """Kunci nama image tanpa registry/tag, mis. library/adminer -> adminer."""
    text = str(ref or "").split("@", 1)[0]
    last = text.rsplit("/", 1)[-1]
    return _app_key(last.split(":", 1)[0])

def installed_match(catalog_app, nodes_list):
    """Cari aplikasi katalog yang sudah terpasang di node mana pun.

    Utamakan identitas asal: catalog_id/app_id persis (install ABAYOS).
    Untuk legacy/CasaOS, app_id harus sama dengan segmen terakhir id
    katalog DAN ada penguat lain (judul/container utama/project/image).
    Nama/judul/container saja tidak cukup, dan aplikasi managed ABAYOS
    dengan asal lain (custom/katalog lain) tidak dianggap cocok hanya
    karena namanya sama. Bila image utama dikenal dan jelas berbeda
    dari nama katalog, itu asal berbeda -> tidak cocok.
    """
    cat_id = str(catalog_app.get("id") or "")
    if not valid_catalog_id(cat_id):
        return None
    last_key = _app_key(cat_id.rsplit(".", 1)[-1])
    title_key = _app_key(catalog_app.get("title"))
    matches = []
    for node in nodes_list or []:
        for app in node.get("apps") or []:
            exact = bool(cat_id and (app.get("catalog_id") == cat_id
                                     or app.get("app_id") == cat_id))
            matched = exact
            if not matched:
                if app.get("managed_by") == "abayos":
                    continue  # asal ABAYOS lain; nama sama bukan bukti
                if _app_key(app.get("app_id")) not in {last_key, title_key} - {""}:
                    continue
                corroborators = {
                    _app_key(app.get("title")), _app_key(app.get("name")),
                    _app_key(str(app.get("project") or "").replace("abayos-", "", 1)),
                } - {""}
                if not (corroborators & ({last_key, title_key} - {""})):
                    continue
                image_key = _image_key(app.get("image"))
                if image_key and image_key not in {last_key, title_key}:
                    continue
                matched = True
            if matched:
                matches.append({
                    "node_id": node.get("id"), "node_name": node.get("name"),
                    "node_address": node.get("address"),
                    "app_id": app.get("app_id"), "group_id": app.get("id"),
                    "instance_id": app.get("instance_id") or "",
                    "title": app.get("title"), "port": app.get("port"),
                    "state": app.get("state"),
                    "running": bool(app.get("running")),
                    "main_running": bool(app.get("main_running"))})
    if not matches:
        return None
    first = dict(matches[0])
    first["instance_count"] = len(matches)
    first["instances"] = matches
    return first

def annotate_catalog(cat, include_installed=True):
    """Tempel info terpasang hanya bila pemanggil berhak melihat dashboard."""
    nodes_list = []
    if include_installed:
        try:
            nodes_list = all_nodes()
        except Exception:
            nodes_list = []
    apps = []
    for app in cat.get("apps") or []:
        item = dict(app)
        item["installed"] = (installed_match(app, nodes_list)
                             if include_installed else None)
        apps.append(item)
    out = dict(cat)
    out["apps"] = apps
    return out

SECRET_RE = re.compile(r'(?i)(password|passwd|secret|token|api[_-]?key|app_key|private)')

# Capability yang tidak pernah diberikan lewat custom, dan di katalog
# hanya untuk admin. Daftar ini sengaja luas: cap bawaan Docker yang
# diminta ulang lewat cap_add (CHOWN, DAC_OVERRIDE, NET_RAW, ...) tetap
# ditolak agar tidak ada jalur menaikkan hak diam-diam.
DANGEROUS_CAPS = {
    "ALL", "SYS_ADMIN", "SYS_MODULE", "SYS_RAWIO", "SYS_PTRACE",
    "SYS_TIME", "SYS_BOOT", "SYSLOG", "DAC_OVERRIDE", "DAC_READ_SEARCH",
    "NET_ADMIN", "NET_RAW", "CHOWN", "FOWNER", "FSETID", "SETUID",
    "SETGID", "SETPCAP", "SETFCAP", "MKNOD", "AUDIT_WRITE",
    "AUDIT_CONTROL", "MAC_ADMIN", "MAC_OVERRIDE", "BLOCK_SUSPEND",
    "WAKE_ALARM", "PERFMON", "BPF", "CHECKPOINT_RESTORE",
}
SAFE_CAPS = {"NET_BIND_SERVICE", "SYS_NICE", "IPC_LOCK", "SYS_CHROOT",
             "KILL", "NET_BROADCAST", "LEASE"}

def _is_under(path, root):
    return bool(path and root and (path == root or path.startswith(root + "/")))

def _storage_owner(path):
    """Folder definisi aplikasi ABAYOS yang mencatat storage ini, atau None."""
    real = os.path.realpath(path)
    if os.path.isdir(APPS_DIR):
        for name in os.listdir(APPS_DIR):
            folder = os.path.join(APPS_DIR, name)
            meta = _read_app_meta_file(folder)
            recorded = meta.get("storage_path")
            if recorded and os.path.realpath(str(recorded)) == real:
                return folder
            if os.path.realpath(folder) == real and os.path.isfile(
                    os.path.join(folder, "docker-compose.yml")):
                return folder
    return None

def validate_storage_path(path, actor_admin=False, own_workdir=None,
                          allow_existing_nonempty=False):
    """Validasi folder data pilihan; kembalikan path real atau lempar ApiError.

    Folder lebar (/DATA, /media, /DATA/AppData, folder ABAYOS utuh,
    akar disk /media/<disk>) dan folder aplikasi lain selalu ditolak.
    User non-admin hanya boleh folder baru/kosong di /DATA atau
    /media/<disk>/<folder>, bukan subfolder /DATA/AppData milik sistem
    aplikasi lain.
    """
    if not isinstance(path, str) or not path.strip():
        raise ApiError("folder data wajib diisi bila memilih folder sendiri")
    if not os.path.isabs(path.strip()):
        raise ApiError("folder data harus path absolut di /DATA atau /media")
    real = os.path.realpath(path.strip())
    own = os.path.realpath(own_workdir) if own_workdir else None
    if own and _is_under(real, own):
        return real
    apps_real = os.path.realpath(APPS_DIR)
    broad = {"/", "/DATA", "/media", "/DATA/AppData", apps_real}
    if real in broad or _is_under(apps_real, real):
        raise ApiError("folder data terlalu luas; pilih folder khusus aplikasi ini")
    if _is_under(real, apps_real):
        top = os.path.join(apps_real, real[len(apps_real) + 1:].split("/")[0])
        if not own or top != own:
            raise ApiError("folder itu milik aplikasi ABAYOS lain")
        return real
    if not any(_is_under(real, root) for root in FILE_ROOTS):
        raise ApiError("folder data harus di dalam /DATA atau /media")
    parts = [p for p in real.split("/") if p]
    if real.startswith("/media/") and len(parts) < 3:
        raise ApiError("folder data terlalu luas; pilih folder di dalam disk, bukan akar disk")
    if not actor_admin and _is_under(real, "/DATA/AppData"):
        raise ApiError("user biasa tidak boleh memakai folder /DATA/AppData; "
                       "pilih folder baru di /DATA atau /media")
    if os.path.lexists(real) and not os.path.isdir(real):
        raise ApiError("path folder data adalah file yang sudah ada")
    owner = _storage_owner(real)
    if owner and (not own or os.path.realpath(owner) != own):
        raise ApiError("folder data itu milik aplikasi lain")
    if (not allow_existing_nonempty and os.path.isdir(real)
            and os.listdir(real)):
        raise ApiError("folder data sudah berisi file; pilih folder kosong "
                       "atau yang belum ada agar data aplikasi lain tidak tercampur")
    return real

def _parse_volume(vol):
    """Normalisasi entri volume compose -> dict atau None bila tidak dikenal."""
    if isinstance(vol, dict):
        return {"type": str(vol.get("type") or "bind"),
                "source": str(vol.get("source") or ""),
                "target": str(vol.get("target") or vol.get("destination") or ""),
                "read_only": bool(vol.get("read_only")),
                "bind": vol.get("bind") if isinstance(vol.get("bind"), dict) else {},
                "volume": vol.get("volume") if isinstance(vol.get("volume"), dict) else {},
                "tmpfs": vol.get("tmpfs")}
    text = str(vol)
    bits = text.split(":")
    if len(bits) == 1:
        return {"type": "volume", "source": "", "target": bits[0],
                "read_only": False, "bind": {}, "volume": {}, "tmpfs": None}
    if len(bits) == 2:
        source, target, mode = bits[0], bits[1], ""
    else:
        source, target, mode = bits[0], bits[1], ":".join(bits[2:])
    return {"type": "bind", "source": source, "target": target,
            "read_only": "ro" in mode.split(","),
            "bind": {"propagation": mode}, "volume": {}, "tmpfs": None,
            "mode": mode}

def _bind_problem(source, storage_path, workdir, actor_admin, source_kind):
    """(pesan, berbahaya) untuk bind source; (None, False) bila aman."""
    if "docker.sock" in source:
        return "mount docker.sock", True
    storage = os.path.realpath(storage_path) if storage_path else None
    work = os.path.realpath(workdir) if workdir else None
    if source.startswith(("./", "../")) or source in (".", ".."):
        base = storage or work
        if not base:
            return "path relatif %s tidak dikenal" % source, False
        resolved = os.path.realpath(os.path.join(base, source))
        if _is_under(resolved, storage) or _is_under(resolved, work):
            return None, False
        return "path relatif %s keluar dari folder aplikasi" % source, True
    if not source.startswith("/"):
        return None, False  # named volume, dicek di level atas
    real = os.path.realpath(source)
    if _is_under(real, storage) or _is_under(real, work):
        return None, False
    # Di luar folder aplikasi/storage sendiri.
    if source_kind == "custom" and actor_admin:
        apps_real = os.path.realpath(APPS_DIR)
        if real in ("/DATA", "/media", "/DATA/AppData", apps_real) or \
                _is_under(apps_real, real):
            return "mount folder luas %s" % source, True
        if _is_under(real, apps_real):
            return "mount folder aplikasi ABAYOS lain %s" % source, True
        if any(_is_under(real, root) for root in FILE_ROOTS):
            owner = _storage_owner(real)
            if owner and not _is_under(real, work):
                return "mount data aplikasi lain %s" % source, True
            return None, False
        return "mount folder host %s" % source, True
    return "mount folder host di luar folder aplikasi/storage: %s" % source, True

_COMPOSE_SERVICE_KEYS = {
    "image", "container_name", "command", "entrypoint", "environment",
    "env_file", "ports", "expose", "volumes", "networks", "depends_on",
    "restart", "labels", "healthcheck", "user", "working_dir", "hostname",
    "domainname", "mac_address", "dns", "dns_search", "extra_hosts",
    "cap_add", "cap_drop", "privileged", "devices", "device_cgroup_rules",
    "runtime", "network_mode", "pid", "ipc", "uts", "cgroup",
    "cgroup_parent", "userns_mode", "security_opt", "sysctls", "group_add",
    "volumes_from", "external_links", "links", "configs", "secrets",
    "profiles", "deploy", "build", "extends", "pull_policy", "platform",
    "tty", "stdin_open", "stop_grace_period", "stop_signal", "init",
    "read_only", "tmpfs", "logging", "ulimits", "cpu_shares", "cpu_quota",
    "cpu_period", "cpus", "mem_limit", "memswap_limit", "mem_swappiness",
    "oom_kill_disable", "oom_score_adj", "pids_limit", "blkio_config",
    "cpu_count", "cpu_percent", "cpu_rt_period", "cpu_rt_runtime",
    "credential_spec", "isolation", "scale", "annotations", "develop",
    "gpus", "device_requests", "dns_opt", "volumes_from",
}

def validate_compose_doc(doc, storage_path, workdir=None, actor_admin=False,
                         source_kind="custom", existing_ports=None,
                         existing_names=None, max_services=16):
    """Validasi compose custom/katalog bersama.

    Mengembalikan (errors, warnings, summary, dangerous).
    - custom: fitur berbahaya selalu error, siapa pun actor-nya.
    - katalog: fitur berbahaya dicatat di `dangerous`; hanya admin yang
      boleh melanjutkan, user install biasa ditolak dengan alasan jelas.
    """
    errors, warnings, summary, dangerous = [], [], [], []
    def danger(msg):
        if msg not in dangerous:
            dangerous.append(msg)
    if not isinstance(doc, dict) or not isinstance(doc.get("services"), dict) \
            or not doc["services"]:
        return ["compose harus punya minimal satu service di bawah 'services:'"], [], [], []
    if "include" in doc:
        errors.append("'include' tidak didukung; tempel satu file compose utuh")
    for key in doc:
        if key not in ("services", "volumes", "networks", "configs",
                       "secrets", "name") and not str(key).startswith("x-"):
            danger("kunci compose tingkat atas tidak dikenal: %s" % key)
    services = doc["services"]
    if len(services) > max_services:
        errors.append("maksimal %d service" % max_services)
    # --- volume/network/config/secret tingkat atas ---
    top_volumes = doc.get("volumes") or {}
    if not isinstance(top_volumes, dict):
        errors.append("'volumes:' tingkat atas harus mapping"); top_volumes = {}
    for vol_name, vol_def in top_volumes.items():
        if vol_def is None:
            continue
        if not isinstance(vol_def, dict):
            errors.append("definisi volume %s tidak valid" % vol_name); continue
        if vol_def.get("driver_opts"):
            opts = vol_def["driver_opts"]
            device = str(opts.get("device") or "") if isinstance(opts, dict) else ""
            danger("volume %s memakai driver_opts bind ke host%s"
                   % (vol_name, (" (%s)" % device) if device else ""))
        if vol_def.get("external"):
            danger("volume %s external (data bersama di luar aplikasi)" % vol_name)
        if vol_def.get("name"):
            danger("volume %s memakai nama tetap %s (data bersama)"
                   % (vol_name, vol_def["name"]))
        if vol_def.get("driver") not in (None, "", "local"):
            danger("volume %s memakai driver %s" % (vol_name, vol_def["driver"]))
    top_networks = doc.get("networks") or {}
    if not isinstance(top_networks, dict):
        errors.append("'networks:' tingkat atas harus mapping"); top_networks = {}
    for net_name, net_def in top_networks.items():
        if net_def is None:
            continue
        if not isinstance(net_def, dict):
            errors.append("definisi network %s tidak valid" % net_name); continue
        if net_def.get("external"):
            danger("network %s external (bergabung network aplikasi lain)" % net_name)
        if net_def.get("name"):
            danger("network %s memakai nama tetap %s" % (net_name, net_def["name"]))
        if net_def.get("driver") not in (None, "", "bridge"):
            danger("network %s memakai driver %s" % (net_name, net_def["driver"]))
        if net_def.get("driver_opts"):
            danger("network %s memakai driver_opts" % net_name)
    for section in ("configs", "secrets"):
        top = doc.get(section) or {}
        if not isinstance(top, dict):
            errors.append("'%s:' tingkat atas harus mapping" % section); continue
        for item_name, item_def in top.items():
            if not isinstance(item_def, dict):
                continue
            if item_def.get("external"):
                danger("%s %s external" % (section[:-1], item_name))
            if item_def.get("environment"):
                danger("%s %s mengambil environment host" % (section[:-1], item_name))
            if item_def.get("template_driver"):
                danger("%s %s memakai template_driver" % (section[:-1], item_name))
            file_path = item_def.get("file")
            if file_path:
                problem, is_danger = _bind_problem(
                    str(file_path), storage_path, workdir, actor_admin, source_kind)
                if problem:
                    danger("%s %s membaca file host: %s"
                           % (section[:-1], item_name, file_path))
    existing_port_keys = set()
    for item in existing_ports or []:
        if isinstance(item, tuple):
            existing_port_keys.add(item)
        else:
            existing_port_keys.add((item, "tcp"))
            existing_port_keys.add((item, "udp"))
    existing_names = set(existing_names or [])
    seen_host_ports, seen_container_names = {}, set()
    for svc_name, svc in services.items():
        if not re.match(r'^[A-Za-z0-9_.-]+$', str(svc_name)):
            errors.append("nama service tidak valid: %s" % svc_name); continue
        if not isinstance(svc, dict):
            errors.append("service %s harus berupa mapping" % svc_name); continue
        for key in svc:
            if key not in _COMPOSE_SERVICE_KEYS and not str(key).startswith("x-"):
                danger("service %s memakai kunci tidak dikenal '%s'" % (svc_name, key))
        if svc.get("build"):
            danger("service %s memakai 'build:'" % svc_name)
        if svc.get("extends"):
            errors.append("service %s memakai 'extends:' yang tidak didukung" % svc_name)
        if svc.get("env_file"):
            danger("service %s memakai 'env_file:' (file host)" % svc_name)
        image = svc.get("image")
        if not image or not isinstance(image, str):
            errors.append("service %s belum punya 'image:'" % svc_name)
        elif not parse_image_ref(image):
            errors.append("image service %s tidak valid: %s" % (svc_name, image))
        if svc.get("privileged"):
            danger("service %s privileged" % svc_name)
        for key in ("devices", "device_cgroup_rules", "device_requests", "gpus"):
            if svc.get(key):
                danger("service %s memakai '%s:'" % (svc_name, key))
        deploy = svc.get("deploy") if isinstance(svc.get("deploy"), dict) else {}
        resources = deploy.get("resources") if isinstance(deploy.get("resources"), dict) else {}
        reservations = resources.get("reservations") if isinstance(resources.get("reservations"), dict) else {}
        if reservations.get("devices"):
            danger("service %s meminta device lewat deploy.resources" % svc_name)
        for key in ("network_mode", "pid", "ipc", "uts", "cgroup", "userns_mode"):
            mode = str(svc.get(key) or "")
            if mode and mode not in ("bridge", "none", "private", "shareable", "default"):
                danger("service %s memakai %s: %s" % (svc_name, key, mode))
        if svc.get("runtime") not in (None, "", "runc", "default"):
            danger("service %s memakai runtime %s" % (svc_name, svc["runtime"]))
        if svc.get("volumes_from"):
            danger("service %s memakai volumes_from (volume container lain)" % svc_name)
        if svc.get("external_links") or svc.get("links"):
            danger("service %s memakai links/external_links" % svc_name)
        if svc.get("sysctls"):
            danger("service %s memakai sysctls" % svc_name)
        if svc.get("cgroup_parent"):
            danger("service %s memakai cgroup_parent" % svc_name)
        if svc.get("group_add"):
            danger("service %s memakai group_add" % svc_name)
        sec_opts = svc.get("security_opt") or []
        if not isinstance(sec_opts, list):
            errors.append("security_opt service %s harus daftar" % svc_name)
        else:
            for opt in sec_opts:
                text = str(opt).lower()
                if not (text.startswith("no-new-privileges")
                        or text.startswith("label=type:")
                        or text.startswith("label=user:")
                        or text.startswith("label=role:")
                        or text.startswith("label=level:")):
                    danger("service %s memakai security_opt %s" % (svc_name, opt))
        caps_raw = svc.get("cap_add") or []
        if not isinstance(caps_raw, list) or any(not isinstance(c, str) for c in caps_raw):
            errors.append("cap_add service %s harus daftar teks" % svc_name)
            caps_raw = []
        caps = {c.upper() for c in caps_raw}
        bad_caps = caps - SAFE_CAPS
        if bad_caps:
            danger("service %s meminta capability berbahaya: %s"
                   % (svc_name, ", ".join(sorted(bad_caps))))
        logging_cfg = svc.get("logging") if isinstance(svc.get("logging"), dict) else {}
        if logging_cfg.get("driver") not in (None, "", "json-file", "local", "none"):
            danger("service %s memakai logging driver %s"
                   % (svc_name, logging_cfg["driver"]))
        # environment: nama valid, nilai skalar
        env = svc.get("environment")
        if isinstance(env, dict):
            for k, v in env.items():
                if not re.match(r'^[A-Za-z_][A-Za-z0-9_]*$', str(k)):
                    errors.append("nama environment tidak valid: %s" % k)
                if isinstance(v, (dict, list)):
                    errors.append("nilai environment %s tidak valid" % k)
        elif isinstance(env, list):
            for entry in env:
                name = str(entry).split("=", 1)[0]
                if not re.match(r'^[A-Za-z_][A-Za-z0-9_]*$', name):
                    errors.append("nama environment tidak valid: %s" % name)
        elif env is not None:
            errors.append("environment service %s tidak valid" % svc_name)
        cname = svc.get("container_name")
        if cname:
            if not isinstance(cname, str) or not re.match(r'^[A-Za-z0-9_.-]+$', cname):
                errors.append("container_name tidak valid: %s" % cname)
            elif source_kind == "custom" and cname in existing_names:
                errors.append("container_name %s sudah dipakai container lain" % cname)
            elif cname in seen_container_names:
                errors.append("container_name %s dipakai dua service" % cname)
            seen_container_names.add(str(cname))
        ports_raw = svc.get("ports") or []
        if not isinstance(ports_raw, list):
            errors.append("ports service %s harus daftar" % svc_name); ports_raw = []
        ports = []
        for host, target, proto, host_ip in _custom_port_entries(svc):
            if proto not in ("tcp", "udp", "sctp"):
                errors.append("protokol port service %s tidak valid: %s" % (svc_name, proto))
            if target is None or not (1 <= target <= 65535):
                errors.append("port container service %s tidak valid" % svc_name)
            if host is not None and not (1 <= host <= 65535):
                errors.append("port host service %s tidak valid: %s" % (svc_name, host))
            if host_ip:
                try:
                    import ipaddress
                    ipaddress.ip_address(host_ip)
                except Exception:
                    errors.append("host_ip port service %s tidak valid: %s"
                                  % (svc_name, host_ip))
            conflict = bool(host and ((host, proto) in existing_port_keys
                                      or (host, proto) in seen_host_ports))
            if host and (host, proto) in seen_host_ports:
                errors.append("port host %d/%s dipakai dua service (%s dan %s)"
                              % (host, proto, seen_host_ports[(host, proto)], svc_name))
            if host:
                seen_host_ports[(host, proto)] = svc_name
            ports.append({"host": host, "container": target, "protocol": proto,
                          "host_ip": host_ip, "conflict": conflict})
        volumes_raw = svc.get("volumes") or []
        if not isinstance(volumes_raw, list):
            errors.append("volumes service %s harus daftar" % svc_name); volumes_raw = []
        volumes = []
        for vol in volumes_raw:
            parsed = _parse_volume(vol)
            volumes.append(parsed["source"] or parsed["target"])
            if not parsed["target"].startswith("/"):
                errors.append("tujuan volume service %s harus path absolut: %s"
                              % (svc_name, parsed["target"])); continue
            if parsed["type"] == "tmpfs":
                continue
            if parsed["type"] not in ("bind", "volume"):
                danger("service %s memakai volume tipe %s" % (svc_name, parsed["type"]))
                continue
            propagation = str((parsed.get("bind") or {}).get("propagation") or "")
            if any(x in propagation.split(",") for x in ("shared", "rshared")):
                danger("service %s memakai bind propagation shared" % svc_name)
            source = parsed["source"]
            if not source:
                continue  # volume anonim
            if source.startswith("/") or source.startswith(("./", "../")) \
                    or source in (".", ".."):
                problem, is_danger = _bind_problem(
                    source, storage_path, workdir, actor_admin, source_kind)
                if problem:
                    if is_danger:
                        danger("service %s: %s" % (svc_name, problem))
                    else:
                        errors.append("service %s: %s" % (svc_name, problem))
            elif not re.match(r'^[A-Za-z0-9][A-Za-z0-9_.-]*$', source):
                errors.append("volume service %s tidak dikenal: %s" % (svc_name, source))
        networks = svc.get("networks")
        if isinstance(networks, (list, dict)):
            for net_name in networks:
                if net_name not in top_networks and net_name != "default":
                    danger("service %s bergabung network tidak dikenal %s"
                           % (svc_name, net_name))
        elif networks is not None:
            errors.append("networks service %s tidak valid" % svc_name)
        depends = svc.get("depends_on")
        if isinstance(depends, (list, dict)):
            for dep in depends:
                if dep not in services:
                    errors.append("depends_on service %s menunjuk service tidak ada: %s"
                                  % (svc_name, dep))
        if not svc.get("restart"):
            warnings.append("service %s tanpa restart policy; ABAYOS mengisi unless-stopped" % svc_name)
        summary.append({"service": svc_name, "image": str(image or ""),
                        "container_name": str(cname or ""), "ports": ports,
                        "volumes": volumes})
    if source_kind == "custom":
        errors.extend(dangerous)
    elif dangerous and not actor_admin:
        errors.append(
            "aplikasi katalog ini butuh akses khusus (%s) dan hanya bisa "
            "diinstall admin; user install biasa ditolak demi keamanan"
            % "; ".join(dangerous[:6]))
    return errors, warnings, summary, dangerous

def _catalog_xcasaos(doc):
    xc = doc.get("x-casaos") if isinstance(doc, dict) else None
    if not isinstance(xc, dict):
        return "", ""
    title = xc.get("title")
    if isinstance(title, dict):
        title = title.get("en_us") or title.get("en_US") or title.get("custom") \
            or next((v for v in title.values() if isinstance(v, str)), "")
    return _clean_app_title(title), _clean_icon_url(xc.get("icon"))

def transform_compose(text, app_id, storage_path, instance_name=None,
                      title=None, icon=None, actor_admin=False):
    """Transform compose katalog untuk satu instance tertentu.

    Substitusi variabel CasaOS, data diarahkan ke storage instance ini,
    port bentrok digeser (binding IP + protokol dipertahankan), nama
    container/project/label unik per instance, lalu divalidasi keamanan:
    aplikasi berbahaya hanya untuk admin.
    """
    if yaml is None: raise RuntimeError("PyYAML tidak tersedia di node ini")
    doc = yaml.safe_load(text)
    if not isinstance(doc, dict) or not isinstance(doc.get("services"), dict) \
            or not doc["services"]:
        raise RuntimeError("format compose tidak dikenal")
    base_name = slugify(str(doc.get("name") or app_id.rsplit(".", 1)[-1])) or "app"
    instance = instance_name or base_name
    xc_title, xc_icon = _catalog_xcasaos(doc)
    title = _clean_app_title(title, xc_title or base_name)
    icon = _clean_icon_url(icon) or xc_icon
    doc["name"] = "abayos-" + instance
    existing = {c["name"] for a in docker_apps() for c in a["containers"]}
    assigned, assigned_keys = [], set()
    used_keys = used_port_keys()
    sentinel = "\x00ABAYOS_STORAGE\x00"
    def subst(v):
        if isinstance(v, str):
            v = v.replace("${AppID}", instance).replace("$AppID", instance)
            v = v.replace("${PUID}", "1000").replace("$PUID", "1000")
            v = v.replace("${PGID}", "1000").replace("$PGID", "1000")
            tz = os.environ.get("TZ", "Asia/Jakarta")
            v = v.replace("${TZ}", tz).replace("$TZ", tz)
            for prefix in ("/DATA/AppData/" + base_name,
                           "/DATA/AppData/abayos/" + base_name,
                           "/DATA/AppData/" + instance,
                           "/DATA/AppData/abayos/" + instance):
                v = v.replace(prefix, sentinel)
            if v == "/DATA" or v.startswith("/DATA/"):
                v = sentinel + "/data" + v[5:]
            # Interpolasi environment host lain tidak diteruskan ke
            # container: ${VAR:-default} -> default, ${VAR}/$VAR -> kosong.
            v = re.sub(r'\$\{[A-Za-z_][A-Za-z0-9_]*(?::-([^}]*))?\}',
                       lambda m: m.group(1) or "", v)
            v = re.sub(r'(?<!\$)\$[A-Za-z_][A-Za-z0-9_]*', "", v)
            v = v.replace("$$", "$")
            return v.replace(sentinel, storage_path)
        if isinstance(v, dict): return {k: subst(x) for k, x in v.items()}
        if isinstance(v, list): return [subst(x) for x in v]
        return v
    doc = subst(doc)
    # Volume/network bernama tetap dibuat project-scoped agar salinan
    # kedua tidak berbagi data/network definisi dengan salinan pertama.
    for section in ("volumes", "networks"):
        top = doc.get(section)
        if isinstance(top, dict):
            for item_def in top.values():
                if isinstance(item_def, dict):
                    item_def.pop("name", None)
                    if section == "volumes":
                        item_def.pop("external", None)
    suffix = ""
    m = re.search(r'-(\d+)$', instance)
    if instance != base_name and m:
        suffix = "-" + m.group(1)
    for svc_name, svc in doc["services"].items():
        if not isinstance(svc, dict):
            continue
        svc.pop("x-casaos", None)
        cname = str(svc.get("container_name") or svc_name)
        if suffix and not cname.endswith(suffix):
            cname = cname + suffix
        if cname in existing:
            cand = cname + "-abayos"
            i = 2
            while cand in existing:
                cand = "%s-abayos-%d" % (cname, i); i += 1
            cname = cand
        existing.add(cname)
        svc["container_name"] = cname
        svc["restart"] = svc.get("restart") or "unless-stopped"
        labels = svc.get("labels") or {}
        if isinstance(labels, list):
            labels = dict(x.split("=", 1) for x in labels
                          if isinstance(x, str) and "=" in x)
        if not isinstance(labels, dict):
            labels = {}
        labels = {k: v for k, v in labels.items()
                  if not str(k).startswith(("abayos.", "com.docker.compose."))}
        labels.update({"abayos.managed": "1", "abayos.app": app_id,
                       "abayos.catalog_id": app_id,
                       "abayos.instance": instance})
        svc["labels"] = labels
        new_ports = []
        for host, target, proto, host_ip in _custom_port_entries(svc):
            if target is None:
                new_ports.append({"target": target, "published": str(host or ""),
                                  "protocol": proto})
                continue
            if host is None or (host, proto) in used_keys \
                    or (host, proto) in assigned_keys:
                host = free_port(9000 + len(assigned), proto, host_ip,
                                 reserved=assigned_keys)
            assigned.append(host); assigned_keys.add((host, proto))
            new_ports.append(_format_port(host, target, proto, host_ip))
        if new_ports:
            svc["ports"] = new_ports
        env = svc.get("environment")
        if isinstance(env, dict):
            for k in list(env.keys()):
                if k == "TZ" and not env[k]:
                    env[k] = os.environ.get("TZ", "Asia/Jakarta")
                elif SECRET_RE.search(str(k)) and env[k]:
                    env[k] = secrets.token_urlsafe(24)
        elif isinstance(env, list):
            out = []
            for e in env:
                if "=" in str(e):
                    k, v = str(e).split("=", 1)
                    if k == "TZ" and not v:
                        v = os.environ.get("TZ", "Asia/Jakarta")
                    elif SECRET_RE.search(k) and v:
                        v = secrets.token_urlsafe(24)
                    out.append(k + "=" + v)
                else:
                    out.append(e)
            svc["environment"] = out
    workdir = os.path.join(APPS_DIR, instance)
    errors, _warnings, _summary, dangerous = validate_compose_doc(
        doc, storage_path, workdir=workdir, actor_admin=actor_admin,
        source_kind="catalog", max_services=32)
    if errors:
        raise RuntimeError("; ".join(errors))
    xc = doc.get("x-casaos") if isinstance(doc.get("x-casaos"), dict) else {}
    xc = {k: v for k, v in xc.items() if k in ("title", "icon", "category")}
    if assigned:
        xc["port_map"] = str(assigned[0])
    if xc:
        doc["x-casaos"] = xc
    else:
        doc.pop("x-casaos", None)
    return (yaml.safe_dump(doc, sort_keys=False),
            assigned[0] if assigned else None, instance, title, icon, dangerous)

def _snapshot_definition(workdir, storage_path):
    snap = {"workdir_existed": os.path.isdir(workdir),
            "storage_existed": os.path.isdir(storage_path),
            "files": {}}
    for name in ("docker-compose.yml", "abayos-app.json"):
        path = os.path.join(workdir, name)
        if os.path.isfile(path):
            with open(path, "rb") as f:
                snap["files"][name] = f.read()
    return snap

def _rollback_definition(workdir, storage_path, snap):
    """Bersihkan definisi/storage yang baru dibuat install gagal.

    Folder yang sudah ada sebelum install tidak dihapus; file definisi
    lama dipulihkan persis. Storage baru yang dibuat install ini boleh
    dibuang karena belum ada data user sebelumnya di sana.
    """
    if not snap["workdir_existed"]:
        if os.path.isdir(workdir) and \
                os.path.realpath(workdir).startswith(os.path.realpath(APPS_DIR) + "/"):
            shutil.rmtree(workdir, ignore_errors=True)
    else:
        for name in ("docker-compose.yml", "abayos-app.json"):
            path = os.path.join(workdir, name)
            if name in snap["files"]:
                with open(path, "wb") as f:
                    f.write(snap["files"][name])
            elif os.path.isfile(path):
                try: os.remove(path)
                except OSError: pass
    if storage_path and not snap["storage_existed"] and os.path.isdir(storage_path):
        real = os.path.realpath(storage_path)
        if real not in ("/", "/DATA", "/media", "/DATA/AppData",
                        os.path.realpath(APPS_DIR)):
            shutil.rmtree(storage_path, ignore_errors=True)

def do_install(app_id, compose_text, storage_path, title=None, icon=None,
               force=False, actor_admin=False, storage_mode="auto"):
    """Install katalog; force = salinan kedua yang benar-benar terpisah."""
    if yaml is None:
        raise RuntimeError("PyYAML tidak tersedia di node ini")
    if not valid_catalog_id(app_id):
        raise ApiError("id aplikasi katalog tidak valid")
    if storage_mode not in ("auto", "manual"):
        raise ApiError("mode folder data tidak valid")
    try:
        raw_doc = yaml.safe_load(compose_text)
    except Exception:
        raise RuntimeError("format compose katalog tidak dikenal")
    if not isinstance(raw_doc, dict) or not isinstance(raw_doc.get("services"), dict):
        raise RuntimeError("format compose katalog tidak dikenal")
    xc_title, xc_icon = _catalog_xcasaos(raw_doc)
    title = _clean_app_title(title, xc_title or app_id.rsplit(".", 1)[-1])
    icon = _clean_icon_url(icon) or xc_icon
    base_name = slugify(str(raw_doc.get("name") or title
                            or app_id.rsplit(".", 1)[-1])) or "app"
    if base_name in ("wallpapers", "abayos"):
        base_name += "-app"
    apps = docker_apps()
    already = installed_match({"id": app_id, "title": title},
                              [{"id": "local", "name": "local", "apps": apps}])
    if already and not force:
        raise ConflictError("%s sudah terpasang; pilih Install Salinan Lain "
                            "bila memang ingin salinan kedua" % title)
    # Pilih instance bebas: project, folder definisi, dan grup ikon unik.
    instance = workdir = None
    instance_number = 1
    for n in range(1, 100):
        cand = base_name if n == 1 else "%s-%d" % (base_name, n)
        cand_workdir = os.path.join(APPS_DIR, cand)
        project = "abayos-" + cand
        if any(a.get("project") == project or a.get("id") == "abayos:" + cand
               or a.get("instance_id") == cand for a in apps):
            continue
        if os.path.isdir(cand_workdir) and os.listdir(cand_workdir):
            meta = _read_app_meta_file(cand_workdir)
            same_catalog = meta.get("catalog_id") == app_id
            has_compose = os.path.isfile(os.path.join(cand_workdir, "docker-compose.yml"))
            if not (same_catalog and has_compose and not force):
                # Folder terisi milik lain / definisi yatim salinan lain:
                # jangan ditimpa, pakai nomor berikutnya.
                if same_catalog and force:
                    continue
                if not same_catalog:
                    continue
        instance, workdir, instance_number = cand, cand_workdir, n
        break
    if not instance:
        raise RuntimeError("tidak ada nama instance bebas untuk aplikasi ini")
    if storage_mode == "manual":
        requested = validate_storage_path(
            storage_path, actor_admin=actor_admin, own_workdir=workdir,
            allow_existing_nonempty=True)
        occupied = bool(_storage_owner(requested)
                        and os.path.realpath(_storage_owner(requested)) != os.path.realpath(workdir))
        nonempty = os.path.isdir(requested) and bool(os.listdir(requested))
        if occupied or (nonempty and (force or not actor_admin)):
            # Salinan lain / user biasa: storage harus unik, turunkan
            # folder saudara -2, -3, ... yang belum dipakai.
            storage = None
            for n in range(2, 100):
                cand = "%s-%d" % (requested, n)
                if not os.path.lexists(cand) and not _storage_owner(cand):
                    storage = cand; break
            if not storage:
                raise RuntimeError("tidak ada folder data bebas untuk salinan ini")
        else:
            storage = requested
        storage = validate_storage_path(
            storage, actor_admin=actor_admin, own_workdir=workdir,
            allow_existing_nonempty=bool(actor_admin and not force))
    else:
        storage = workdir
    text, port, instance, _title, _icon, dangerous = transform_compose(
        compose_text, app_id, storage, instance_name=instance,
        title=title, icon=icon, actor_admin=actor_admin)
    display_title = title
    if instance_number > 1 and not display_title.endswith("(%d)" % instance_number):
        display_title = "%s (%d)" % (title, instance_number)
    snap = _snapshot_definition(workdir, storage)
    try:
        os.makedirs(storage, exist_ok=True)
        os.makedirs(workdir, exist_ok=True)
        with open(os.path.join(workdir, "docker-compose.yml"), "w") as f:
            f.write(text)
        with open(os.path.join(workdir, "abayos-app.json"), "w") as f:
            json.dump({"title": display_title, "icon": icon,
                       "catalog_id": app_id, "instance_id": instance,
                       "instance_number": instance_number,
                       "storage_path": storage, "created_at": now()}, f)
        rc, out = run(["docker", "compose", "-p", "abayos-" + instance,
                       "up", "-d"], timeout=900, cwd=workdir)
        if rc != 0:
            raise RuntimeError("docker compose gagal: " + out[-1500:])
    except Exception:
        run(["docker", "compose", "-p", "abayos-" + instance, "down", "-v"],
            timeout=300, cwd=workdir if os.path.isdir(workdir) else None)
        _rollback_definition(workdir, storage, snap)
        raise
    return {"port": port, "name": instance, "instance_id": instance,
            "instance_number": instance_number, "project": "abayos-" + instance,
            "workdir": workdir, "storage_path": storage,
            "title": display_title, "dangerous": dangerous,
            "output": out[-500:]}

def _safe_delete_data_path(path, app, other_sources):
    """Path data yang aman dihapus otomatis, atau None bila ragu/bersama."""
    if not path or not isinstance(path, str):
        return None
    if os.path.islink(path):
        return None
    real = os.path.realpath(path)
    apps_real = os.path.realpath(APPS_DIR)
    if real in ("/", "/DATA", "/media", "/DATA/AppData", apps_real):
        return None
    if _is_under(apps_real, real):
        return None
    if real.startswith("/DATA/AppData/"):
        top = real.split("/")[3] if len(real.split("/")) > 3 else ""
        if top.lower() in PROTECTED_DATA:
            return None
    if not (any(_is_under(real, root) for root in FILE_ROOTS)
            or _is_under(real, apps_real)):
        return None
    # Folder bersama: container aplikasi lain mount di dalam/di atasnya.
    for src in other_sources:
        other = os.path.realpath(src)
        if _is_under(other, real) or _is_under(real, other):
            return None
    # Folder definisi aplikasi lain tidak pernah ikut terhapus.
    if _is_under(real, apps_real) and real != apps_real:
        top = os.path.join(apps_real, real[len(apps_real) + 1:].split("/")[0])
        own_workdir = None
        if app.get("project"):
            folder = app["project"][len("abayos-"):] if app["project"].startswith("abayos-") else app["project"]
            own_workdir = os.path.join(apps_real, folder)
        if top != own_workdir:
            return None
    return real if os.path.isdir(real) else None

def do_uninstall(app_id, group_id=None, delete_data=False):
    """Uninstall satu aplikasi/instance (semua container komponennya).

    delete_data menghapus storage manual/default yang tercatat untuk
    instance ini plus folder definisinya, hanya bila aman dan tidak
    bersama aplikasi lain. Salinan lain tidak disentuh.
    """
    apps = docker_apps()
    app = next((a for a in apps
                if (group_id and a["id"] == group_id)
                or (not group_id and a["app_id"] == app_id)), None)
    if not app:
        raise NotFoundError("aplikasi tidak ditemukan di node ini")
    mounts = container_mounts([c["name"] for a in apps for c in a["containers"]])
    other_sources = [src for a in apps if a is not app
                     for c in a["containers"] for src in mounts.get(c["name"], [])]
    notes = []
    workdir = None
    if app["managed_by"] == "abayos" and app.get("project"):
        folder = app["project"][len("abayos-"):] if app["project"].startswith("abayos-") else app["project"]
        workdir = os.path.join(APPS_DIR, folder)
        cmd = ["docker", "compose", "-p", app["project"], "down"]
        if delete_data:
            cmd.append("-v")  # named volume project ini ikut dibuang
        rc, out = run(cmd, timeout=300,
                      cwd=workdir if os.path.isdir(workdir) else None)
        if rc != 0:
            notes.append("compose down: " + out.strip()[-300:])
    names = [c["name"] for c in app["containers"]]
    rc, out = run(["docker", "ps", "-a", "--format", "{{.Names}}"], 30)
    existing = set(out.split())
    todo = [n for n in names if n in existing]
    removed = [n for n in names if n not in existing]
    if todo:
        rc, out = run(["docker", "rm", "-f"] + todo, timeout=300)
        removed += [n for n in todo if n in out.split()]
    if len(removed) != len(names):
        still = [n for n in names if n not in removed]
        raise RuntimeError("gagal menghapus container: %s" % ", ".join(still))
    if delete_data and app.get("project"):
        # Sisa named volume berlabel project ini (mis. compose down gagal).
        rc, out = run(["docker", "volume", "ls", "--filter",
                       "label=com.docker.compose.project=" + app["project"],
                       "--format", "{{.Name}}"], 30)
        for vol in out.strip().split("\n"):
            if vol.strip():
                run(["docker", "volume", "rm", vol.strip()], 60)
    if app.get("project"):
        rc, out = run(["docker", "network", "ls", "--filter",
                       "label=com.docker.compose.project=" + app["project"],
                       "--format", "{{.Name}}"], 30)
        for net in out.strip().split("\n"):
            if net.strip() and net.strip() not in ("bridge", "host", "none"):
                run(["docker", "network", "rm", net.strip()], 60)
    data_deleted_paths, data_kept_paths = [], []
    candidates = list(app.get("data_paths") or [])
    if app.get("data_path") and app["data_path"] not in candidates:
        candidates.append(app["data_path"])
    if workdir and workdir not in candidates:
        candidates.append(workdir)
    if delete_data:
        for cand in candidates:
            safe = _safe_delete_data_path(cand, app, other_sources)
            if safe and safe not in data_deleted_paths:
                shutil.rmtree(safe, ignore_errors=True)
                if not os.path.isdir(safe):
                    data_deleted_paths.append(safe)
            elif cand and os.path.isdir(cand):
                data_kept_paths.append(cand)
                notes.append("folder %s tidak dihapus otomatis karena "
                             "bersama/tidak teridentifikasi aman" % cand)
    else:
        # Simpan data, buang definisi agar tidak terdeteksi lagi. Bila
        # storage terpisah dan folder definisi hanya berisi definisi,
        # folder definisi dibuang utuh; bila ada data di dalamnya,
        # hanya file definisi yang dibuang.
        if workdir and os.path.isdir(workdir):
            entries = set(os.listdir(workdir))
            storage_separate = bool(app.get("storage_path")
                                    and os.path.realpath(app["storage_path"])
                                    != os.path.realpath(workdir))
            if storage_separate and entries <= {"docker-compose.yml", "abayos-app.json"}:
                shutil.rmtree(workdir, ignore_errors=True)
            else:
                for name in ("docker-compose.yml", "abayos-app.json"):
                    try: os.remove(os.path.join(workdir, name))
                    except OSError: pass
                data_kept_paths.append(workdir)
        for cand in candidates:
            if cand and os.path.isdir(cand) and cand not in data_kept_paths:
                data_kept_paths.append(cand)
    for deleted_path in data_deleted_paths:
        _prune_empty_parents(deleted_path)
    return {"ok": True, "removed_containers": removed,
            "data_deleted": data_deleted_paths[0] if data_deleted_paths else None,
            "data_deleted_paths": data_deleted_paths,
            "data_kept": data_kept_paths[0] if data_kept_paths else None,
            "data_kept_paths": data_kept_paths, "notes": notes}

def _container_exists(name):
    rc, out = run(["docker", "ps", "-a", "--format", "{{.Names}}"], 30)
    return rc == 0 and name in set(out.split())

def container_action(name, action):
    if action not in ("start", "stop", "restart"):
        raise ApiError("aksi tidak dikenal; gunakan start, stop, atau restart")
    if not isinstance(name, str) or not re.match(r'^[A-Za-z0-9_.-]+$', name):
        raise ApiError("nama container tidak valid")
    if not _container_exists(name):
        raise NotFoundError("container %s tidak ditemukan di node ini" % name)
    rc, out = run(["docker", action, name], timeout=120)
    if rc != 0:
        raise RuntimeError("gagal %s container %s: %s"
                           % (action, name, out.strip()[-400:]))
    return {"output": out.strip()}

def container_logs(name, tail=200):
    if not isinstance(name, str) or not re.match(r'^[A-Za-z0-9_.-]+$', name):
        raise ApiError("nama container tidak valid")
    if not _container_exists(name):
        raise NotFoundError("container %s tidak ditemukan di node ini" % name)
    rc, out = run(["docker", "logs", "--tail", str(tail), name], timeout=30)
    if rc != 0:
        raise RuntimeError("gagal membaca log container %s" % name)
    return {"logs": out[-20000:]}

def _ordered_containers(names):
    """Validasi nama dan urutkan komponen aplikasi: infra dulu untuk start."""
    if not isinstance(names, list) or not names or len(names) > 32 \
            or any(not isinstance(n, str) or not re.match(r'^[A-Za-z0-9_.-]+$', n)
                   for n in names):
        raise ApiError("daftar container tidak valid")
    by_name = {}
    for a in docker_apps():
        for c in a["containers"]: by_name[c["name"]] = c
    known = [by_name[n] for n in names if n in by_name]
    if len(known) != len(names):
        missing = [n for n in names if n not in by_name]
        raise NotFoundError("container tidak ditemukan di node ini: %s"
                            % ", ".join(missing))
    return sorted(known, key=lambda c: (container_role(c), c["name"]))

def group_action(names, action):
    """Aksi satu aplikasi ke semua container komponennya.

    Start: db/cache dulu, utama terakhir. Stop: utama dulu, db/cache terakhir.
    Restart: hanya komponen yang sedang jalan (komponen yang sengaja
    dimatikan, mis. machine learning, tidak ikut dinyalakan);
    bila semua berhenti, restart berarti start semua.
    """
    if action not in ("start", "stop", "restart"):
        raise ApiError("aksi tidak dikenal; gunakan start, stop, atau restart")
    containers = _ordered_containers(names)
    results = []
    def do(c, act):
        rc, out = run(["docker", act, c["name"]], timeout=180)
        results.append({"container": c["name"], "action": act, "ok": rc == 0,
                        "output": out.strip()[-300:]})
        if rc != 0: raise RuntimeError("%s %s gagal: %s" % (act, c["name"], out[-500:]))
    if action == "start":
        for c in containers:
            if not c["running"]: do(c, "start")
    elif action == "stop":
        for c in reversed(containers):
            if c["running"]: do(c, "stop")
    else:
        running = [c for c in containers if c["running"]]
        if not running:
            for c in containers: do(c, "start")
        else:
            for c in reversed(running): do(c, "stop")
            for c in running: do(c, "start")
    return {"results": results}

def group_logs(names, tail=100):
    containers = _ordered_containers(names)
    chunks = []
    for c in containers:
        rc, out = run(["docker", "logs", "--tail", str(tail), c["name"]], timeout=30)
        if rc != 0:
            raise RuntimeError("gagal membaca log container %s" % c["name"])
        chunks.append("===== %s =====\n%s" % (c["name"], out.strip() or "(log kosong)"))
    return {"logs": "\n\n".join(chunks)[-40000:]}

# ---------- update aplikasi (cek digest registry + update satu klik) ----------
REGISTRY_CACHE = {}  # ref -> (waktu, digest|None, error|None); 10 menit
IMAGE_REF_RE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9._:/-]*(@sha256:[0-9a-f]{64})?$')

def parse_image_ref(ref):
    """Pecah referensi image jadi (registry, repo, tag, digest_pinned).

    Mengembalikan None bila referensi tidak valid / image ID lokal.
    Tanpa registry eksplisit berarti Docker Hub (repo satu kata -> library/).
    """
    ref = (ref or "").strip()
    if not ref or ref.startswith("sha256:") or not IMAGE_REF_RE.match(ref):
        return None
    pinned = None
    if "@sha256:" in ref:
        ref, pinned = ref.split("@", 1)
    parts = ref.split("/")
    first = parts[0]
    if len(parts) > 1 and ("." in first or ":" in first or first == "localhost"):
        registry, rest = first, "/".join(parts[1:])
    else:
        registry, rest = "docker.io", ref
    tag = "latest"
    if ":" in rest.rsplit("/", 1)[-1]:
        rest, tag = rest.rsplit(":", 1)
    if registry == "docker.io" and "/" not in rest:
        rest = "library/" + rest
    if not re.match(r'^[a-z0-9]+([._/-][a-z0-9]+)*$', rest):
        return None
    if not re.match(r'^[\w][\w.-]{0,127}$', tag):
        return None
    return registry, rest, tag, pinned

def _registry_get(url, headers):
    req = urllib.request.Request(url, headers={"User-Agent": "ABAYOS/" + VERSION, **headers})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, {k.lower(): v for k, v in r.headers.items()}, r.read()
    except urllib.error.HTTPError as e:
        return e.code, {k.lower(): v for k, v in (e.headers or {}).items()}, \
            e.read() if hasattr(e, "read") else b""

def registry_digest(ref):
    """Digest manifest image di registry (anonim), atau (None, kode_error).

    Hanya membaca metadata manifest; tidak mengunduh layer dan tidak
    mengubah image lokal. Registry privat yang butuh login -> "auth".
    """
    parsed = parse_image_ref(ref)
    if not parsed: return None, "invalid_ref"
    registry, repo, tag, pinned = parsed
    if pinned: return pinned, None
    hit = REGISTRY_CACHE.get(ref)
    if hit and now() - hit[0] < 600:
        return hit[1], hit[2]
    host = "registry-1.docker.io" if registry == "docker.io" else registry
    accept = ("application/vnd.docker.distribution.manifest.list.v2+json,"
              "application/vnd.oci.image.index.v1+json,"
              "application/vnd.docker.distribution.manifest.v2+json,"
              "application/vnd.oci.image.manifest.v1+json")
    url = "https://%s/v2/%s/manifests/%s" % (host, repo, urllib.parse.quote(tag, safe=""))
    digest, error = None, None
    try:
        status, headers, body = _registry_get(url, {"Accept": accept})
        if status == 401:
            # Ambil token anonim dari realm yang ditunjuk registry (harus https).
            auth = headers.get("www-authenticate") or ""
            realm = re.search(r'realm="([^"]+)"', auth)
            service = re.search(r'service="([^"]*)"', auth)
            scope = re.search(r'scope="([^"]*)"', auth)
            if not realm or not realm.group(1).startswith("https://"):
                error = "auth"
            else:
                q = {}
                if service: q["service"] = service.group(1)
                q["scope"] = scope.group(1) if scope else "repository:%s:pull" % repo
                tstatus, _, tbody = _registry_get(
                    realm.group(1) + "?" + urllib.parse.urlencode(q), {})
                token = None
                if tstatus == 200:
                    try:
                        tj = json.loads(tbody.decode() or "{}")
                        token = tj.get("token") or tj.get("access_token")
                    except Exception: pass
                if not token:
                    error = "auth"
                else:
                    status, headers, body = _registry_get(
                        url, {"Accept": accept, "Authorization": "Bearer " + token})
        if error is None:
            if status == 200:
                digest = headers.get("docker-content-digest") or \
                    "sha256:" + hashlib.sha256(body).hexdigest()
            elif status in (401, 403):
                error = "auth"
            elif status == 404:
                error = "not_found"
            else:
                error = "registry_http_%d" % status
    except Exception:
        error = "registry_unreachable"
    REGISTRY_CACHE[ref] = (now(), digest, error)
    return digest, error

def local_image_info(ref):
    """(image_id, set repo digest) image lokal, atau (None, set()) bila tidak ada."""
    rc, out = run(["docker", "image", "inspect", "--format",
                   "{{.Id}}\t{{json .RepoDigests}}", ref], 20)
    if rc != 0: return None, set()
    parts = out.strip().split("\t", 1)
    digests = set()
    if len(parts) == 2:
        try:
            for entry in json.loads(parts[1] or "[]"):
                if "@" in entry: digests.add(entry.split("@", 1)[1])
        except Exception: pass
    return parts[0].strip(), digests

def container_image_ids(names):
    """Peta nama container -> image ID yang sedang dipakai container itu."""
    out = {}
    if not names: return out
    rc, txt = run(["docker", "inspect", "--format", "{{.Name}}\t{{.Image}}"] + names, 30)
    if rc != 0: return out
    for line in txt.strip().split("\n"):
        if "\t" in line:
            name, image_id = line.split("\t", 1)
            out[name.lstrip("/")] = image_id.strip()
    return out

def app_compose(app):
    """(daftar file compose, working_dir) aplikasi, atau ([], "") bila tidak ada.

    Aplikasi ABAYOS: folder sendiri. CasaOS: /var/lib/casaos/apps/<app>.
    Legacy lain: label com.docker.compose.project.config_files container.
    """
    if app["managed_by"] == "abayos" and app.get("project"):
        folder = os.path.join(APPS_DIR, app["project"].replace("abayos-", "", 1))
        f = os.path.join(folder, "docker-compose.yml")
        if os.path.isfile(f): return [f], folder
    if app["managed_by"] == "casaos":
        folder = os.path.join("/var/lib/casaos/apps", app["app_id"])
        f = os.path.join(folder, "docker-compose.yml")
        if os.path.isfile(f): return [f], folder
    files = [f for f in app.get("compose_files", []) if os.path.isfile(f)]
    if files:
        workdir = app.get("working_dir") or os.path.dirname(files[0])
        return files, workdir if os.path.isdir(workdir) else os.path.dirname(files[0])
    return [], ""

def compose_services(files):
    """Gabungan service dari file compose (file belakangan menimpa)."""
    if yaml is None: raise RuntimeError("PyYAML tidak tersedia di node ini")
    services = {}
    for f in files:
        with open(f, errors="ignore") as fh:
            doc = yaml.safe_load(fh.read())
        if not isinstance(doc, dict) or not isinstance(doc.get("services"), dict):
            raise RuntimeError("format compose tidak dikenal: " + f)
        for name, svc in doc["services"].items():
            if isinstance(svc, dict):
                merged = dict(services.get(name) or {}); merged.update(svc)
                services[name] = merged
    return services

def check_app_update(app):
    """Status update satu aplikasi: bandingkan digest lokal vs registry.

    Read-only: tidak pull, tidak mengubah container. Komponen yang image-nya
    di-pin digest, hasil build lokal, atau tanpa compose ditandai jelas.
    """
    files, _ = app_compose(app)
    info = {"group_id": app["id"], "app_id": app["app_id"], "title": app["title"],
            "checked_at": now(), "update_available": False,
            "update_supported": bool(files and app.get("project")),
            "reason": None, "services": []}
    if not info["update_supported"]:
        info["reason"] = "no_compose"
    services = {}
    if files:
        try: services = compose_services(files)
        except Exception as e:
            info["update_supported"] = False; info["reason"] = "compose_unreadable"
            info["error"] = str(e)[:300]
    image_ids = container_image_ids([c["name"] for c in app["containers"]])
    by_service = {}
    for c in app["containers"]:
        svc_name = c.get("service") or c["name"]
        svc = services.get(svc_name) or {}
        ref = svc.get("image") or c["image"]
        entry = by_service.get(svc_name)
        if entry is None:
            entry = by_service[svc_name] = {
                "service": svc_name, "image": ref, "containers": [],
                "status": "unknown", "reason": None}
            info["services"].append(entry)
        entry["containers"].append(c["name"])
        parsed = parse_image_ref(ref)
        if svc.get("build"):
            entry["status"] = "unsupported"; entry["reason"] = "build_local"
            continue
        if not parsed:
            entry["status"] = "unsupported"; entry["reason"] = "local_image"
            continue
        if parsed[3]:
            entry["status"] = "pinned"; entry["reason"] = "pinned_digest"
            continue
        local_id, local_digests = local_image_info(ref)
        if not local_id or not local_digests:
            entry["status"] = "unsupported"; entry["reason"] = "local_image"
            continue
        remote, error = registry_digest(ref)
        if error or not remote:
            entry["status"] = "unknown"; entry["reason"] = error or "registry_unreachable"
            continue
        entry["local_digest"] = sorted(local_digests)[0]
        entry["remote_digest"] = remote
        if remote not in local_digests:
            entry["status"] = "update_available"; entry["reason"] = "new_image"
        elif image_ids.get(c["name"]) and image_ids[c["name"]] != local_id:
            # Image baru sudah ter-pull tapi container masih memakai yang lama.
            entry["status"] = "update_available"; entry["reason"] = "recreate_needed"
        else:
            entry["status"] = "up_to_date"
    if any(s["status"] == "update_available" for s in info["services"]):
        info["update_available"] = True
    if info["update_supported"] and info["services"] and all(
            s["status"] in ("pinned", "unsupported") for s in info["services"]):
        info["update_supported"] = False
        info["reason"] = info["services"][0]["reason"]
    return info

def do_check_updates(group_id=None):
    apps = docker_apps()
    if group_id:
        apps = [a for a in apps if a["id"] == group_id]
        if not apps: raise NotFoundError("aplikasi tidak ditemukan di node ini")
    def one(app):
        try:
            return app["id"], check_app_update(app)
        except Exception as e:
            return app["id"], {"group_id": app["id"], "app_id": app["app_id"],
                               "title": app["title"], "checked_at": now(),
                               "update_available": False, "update_supported": False,
                               "reason": "check_failed", "error": str(e)[:300],
                               "services": []}
    if len(apps) > 1:
        # Maksimal 4 cek registry bersamaan: cukup cepat, tetap ringan.
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = dict(pool.map(one, apps))
    else:
        results = dict(one(app) for app in apps)
    return {"checked_at": now(), "apps": results}

def _compose_cmd(app, files):
    cmd = ["docker", "compose", "-p", app["project"]]
    for f in files: cmd += ["-f", f]
    return cmd

def _prune_update_backups(app_key, keep=3):
    """Simpan cadangan update terakhir saja; hapus folder + tag rollback lama."""
    root = os.path.join(DATA_DIR, "update-backups")
    if not os.path.isdir(root): return
    mine = sorted(d for d in os.listdir(root) if d.startswith(app_key + "-"))
    for old in mine[:-keep] if len(mine) > keep else []:
        folder = os.path.join(root, old)
        try:
            with open(os.path.join(folder, "meta.json")) as f:
                for tag in json.load(f).get("rollback_tags", []):
                    run(["docker", "image", "rm", tag], 60)
        except Exception: pass
        shutil.rmtree(folder, ignore_errors=True)

def do_update_app(group_id):
    """Update satu aplikasi: pull dulu, backup+tag hanya bila ada image
    berubah, recreate yang berubah saja (komponen berhenti tetap
    berhenti), verifikasi, rollback ke image lama bila gagal start.
    already_latest tidak membuat folder backup/tag rollback."""
    app = next((a for a in docker_apps() if a["id"] == group_id), None)
    if not app: raise NotFoundError("aplikasi tidak ditemukan di node ini")
    files, workdir = app_compose(app)
    if not files or not app.get("project"):
        raise RuntimeError("update satu klik tidak tersedia: file compose aplikasi ini tidak ditemukan")
    services = compose_services(files)
    # Validasi semua komponen dikenal compose sebelum menyentuh apa pun.
    plan = []  # (container, service, ref)
    for c in app["containers"]:
        svc_name = c.get("service") or c["name"]
        svc = services.get(svc_name)
        if svc is None:
            raise RuntimeError("service %s tidak ada di file compose; update dibatalkan" % svc_name)
        if svc.get("build"):
            raise RuntimeError("service %s hasil build lokal; update otomatis tidak aman" % svc_name)
        ref = svc.get("image") or c["image"]
        if not parse_image_ref(ref):
            raise RuntimeError("image %s tidak dikenal registry; update dibatalkan" % ref)
        plan.append((c, svc_name, ref))
    image_ids = container_image_ids([c["name"] for c in app["containers"]])
    stamp = time.strftime("%Y%m%d-%H%M%S") + "-" + secrets.token_hex(3)
    app_key = re.sub(r'[^a-z0-9_-]', '-',
                     (app.get("instance_id") or app["app_id"]).lower()).strip("-") or "app"
    # Pull dulu (skip pin digest). Gagal pull = container utuh dan tidak
    # ada backup/tag yang dibuat.
    pulled = []
    for ref in sorted({ref for _, _, ref in plan}):
        if parse_image_ref(ref)[3]: continue
        rc, out = run(["docker", "pull", ref], timeout=900)
        if rc != 0:
            raise RuntimeError("gagal mengunduh image %s: %s" % (ref, out[-500:]))
        pulled.append(ref)
    changed, unchanged = [], []
    seen_services = set()
    ordered = sorted(plan, key=lambda x: (container_role(x[0]), x[1]))
    for c, svc_name, ref in ordered:
        if svc_name in seen_services: continue
        seen_services.add(svc_name)
        local_id, _ = local_image_info(ref)
        if local_id and local_id != image_ids.get(c["name"]):
            changed.append((c, svc_name, ref))
        else:
            unchanged.append(svc_name)
    if not changed:
        return {"updated": False, "already_latest": True, "backup": None,
                "pulled": pulled, "unchanged": unchanged, "rolled_back": False}
    # Ada perubahan: baru buat backup definisi + tag image lama.
    backup_dir = os.path.join(DATA_DIR, "update-backups", "%s-%s" % (app_key, stamp))
    os.makedirs(backup_dir, exist_ok=False)
    rollback_tags = []
    meta = {"app_id": app["app_id"], "group_id": app["id"], "project": app["project"],
            "created_at": now(), "compose_files": files, "working_dir": workdir,
            "containers": [{"name": c["name"], "service": s, "image": ref,
                            "image_id": image_ids.get(c["name"]),
                            "running": c["running"]} for c, s, ref in plan],
            "rollback_tags": rollback_tags}
    for i, f in enumerate(files):
        shutil.copy2(f, os.path.join(backup_dir, "compose-%d.yml" % i))
    tagged = {}
    for c, svc_name, ref in plan:
        old_id = image_ids.get(c["name"])
        if not old_id or svc_name in tagged: continue
        tag = "abayos-rollback/%s-%s:%s" % (
            app_key, re.sub(r'[^a-z0-9_.-]', '-', svc_name.lower()), stamp)
        rc, out = run(["docker", "tag", old_id, tag], 60)
        if rc != 0:
            raise RuntimeError("gagal menandai image lama untuk rollback: " + out[-300:])
        tagged[svc_name] = tag; rollback_tags.append(tag)
    with open(os.path.join(backup_dir, "meta.json"), "w") as f:
        json.dump(meta, f, indent=1)
    recreated = []
    try:
        for c, svc_name, ref in changed:
            cmd = _compose_cmd(app, files) + ["up", "-d", "--no-deps"]
            if not c["running"]: cmd.append("--no-start")
            cmd.append(svc_name)
            rc, out = run(cmd, timeout=600, cwd=workdir)
            if rc != 0:
                raise RuntimeError("gagal membuat ulang %s: %s" % (svc_name, out[-800:]))
            recreated.append((c, svc_name, ref))
        # Verifikasi: yang tadinya jalan harus jalan lagi (dan sehat bila
        # ada healthcheck); yang tadinya berhenti cukup terbuat ulang.
        deadline = time.time() + 60
        while True:
            problems = []
            for c, svc_name, ref in recreated:
                rc, out = run(["docker", "inspect", "--format",
                               "{{.State.Status}}\t{{if .State.Health}}{{.State.Health.Status}}{{end}}",
                               c["name"]], 20)
                if rc != 0:
                    problems.append(svc_name + ": container hilang"); continue
                status, _, health = out.strip().partition("\t")
                if c["running"]:
                    if status in ("exited", "dead"):
                        problems.append(svc_name + ": berhenti setelah update")
                    elif status == "restarting":
                        problems.append(svc_name + ": restart berulang")
                    elif health == "unhealthy":
                        problems.append(svc_name + ": healthcheck gagal")
                    elif status != "running" or health == "starting":
                        problems.append(svc_name + ": belum siap")
            if not problems: break
            hard = [p for p in problems if "belum siap" not in p]
            if hard or time.time() > deadline:
                raise RuntimeError("verifikasi update gagal: " + "; ".join(problems))
            time.sleep(3)
    except Exception as update_error:
        # Rollback tanpa file compose sementara: tag image lama
        # dikembalikan ke referensi aslinya, lalu recreate memakai file
        # compose asli. Label compose_files container hasil rollback
        # tetap menunjuk file yang benar-benar ada.
        try:
            for c, svc_name, ref in changed:
                if svc_name in tagged and not parse_image_ref(ref)[3]:
                    rc, out = run(["docker", "tag", tagged[svc_name], ref], 60)
                    if rc != 0:
                        raise RuntimeError("gagal mengembalikan tag image lama %s: %s"
                                           % (ref, out[-300:]))
            for c, svc_name, ref in recreated or changed:
                cmd = _compose_cmd(app, files) + ["up", "-d", "--no-deps",
                                                  "--force-recreate"]
                if not c["running"]: cmd.append("--no-start")
                cmd.append(svc_name)
                rc, out = run(cmd, timeout=600, cwd=workdir)
                if rc != 0:
                    raise RuntimeError("rollback %s gagal: %s" % (svc_name, out[-500:]))
            for c, svc_name, ref in recreated or changed:
                if not c["running"]: continue
                for _ in range(10):
                    rc, out = run(["docker", "inspect", "--format",
                                   "{{.State.Status}}", c["name"]], 20)
                    if rc == 0 and out.strip() == "running": break
                    time.sleep(2)
                else:
                    raise RuntimeError("rollback %s tidak jalan lagi" % svc_name)
        except Exception as rollback_error:
            raise RuntimeError("%s | ROLLBACK GAGAL: %s | cadangan definisi di %s"
                               % (update_error, rollback_error, backup_dir))
        _prune_update_backups(app_key)
        return {"updated": False, "rolled_back": True, "backup": backup_dir,
                "error": str(update_error), "pulled": pulled,
                "recreated": [s for _, s, _ in recreated]}
    _prune_update_backups(app_key)
    return {"updated": True, "rolled_back": False, "backup": backup_dir,
            "pulled": pulled, "recreated": [s for _, s, _ in recreated],
            "unchanged": unchanged}


# ---------- detail aplikasi: stats, alamat, edit port/folder data ----------
def _parse_size(text):
    """'12.3MiB' / '1.9GiB' / '512kB' -> bytes (0 bila tidak terbaca)."""
    m = re.match(r'^\s*([\d.]+)\s*([a-zA-Z]+)?\s*$', str(text or ""))
    if not m:
        return 0
    units = {"b": 1, "kb": 1000, "mb": 1000**2, "gb": 1000**3, "tb": 1000**4,
             "kib": 1024, "mib": 1024**2, "gib": 1024**3, "tib": 1024**4}
    try:
        return int(float(m.group(1)) * units.get((m.group(2) or "b").lower(), 1))
    except ValueError:
        return 0

def container_stats(names):
    """CPU/RAM per container jalan dari docker stats, di-cache 5 detik.

    Satu panggilan untuk semua komponen aplikasi; cache pendek supaya
    membuka Detail berulang tidak membebani STB.
    """
    names = sorted({n for n in names if re.match(r'^[A-Za-z0-9_.-]+$', n or "")})
    if not names:
        return {}
    key = tuple(names)
    hit = STATS_CACHE.get(key)
    if hit and now() - hit[0] < 5:
        return hit[1]
    rc, out = run(["docker", "stats", "--no-stream", "--format",
                   "{{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.MemPerc}}"] + names,
                  timeout=25)
    result = {}
    if rc == 0:
        for line in out.strip().split("\n"):
            parts = line.split("\t")
            if len(parts) != 4:
                continue
            used, _, limit = parts[2].partition("/")
            try:
                cpu = float(parts[1].strip().rstrip("%"))
            except ValueError:
                cpu = 0.0
            try:
                mem_pct = float(parts[3].strip().rstrip("%"))
            except ValueError:
                mem_pct = 0.0
            result[parts[0].strip()] = {"cpu_percent": round(cpu, 1),
                                        "mem_bytes": _parse_size(used),
                                        "mem_limit": _parse_size(limit),
                                        "mem_percent": round(mem_pct, 1)}
    STATS_CACHE[key] = (now(), result)
    return result

def container_mount_details(names):
    """Daftar mount per container: tipe, source host, tujuan, baca/tulis."""
    out = []
    names = [n for n in names if re.match(r'^[A-Za-z0-9_.-]+$', n or "")]
    if not names:
        return out
    rc, txt = run(["docker", "inspect", "--format",
                   "{{.Name}}\t{{range .Mounts}}{{.Type}}|{{.Source}}|"
                   "{{.Destination}}|{{.RW}};{{end}}"] + names, 30)
    if rc != 0:
        return out
    for line in txt.strip().split("\n"):
        if "\t" not in line:
            continue
        name, mounts = line.split("\t", 1)
        for item in mounts.split(";"):
            bits = item.split("|")
            if len(bits) == 4 and bits[1]:
                out.append({"container": name.lstrip("/"), "type": bits[0],
                            "source": bits[1], "destination": bits[2],
                            "rw": bits[3] == "true"})
    return out

def _volume_source(vol, workdir):
    """Source host absolut dari entri volume compose, atau None (named/anonim)."""
    if isinstance(vol, dict):
        if vol.get("type") not in (None, "bind"):
            return None
        src = str(vol.get("source") or "")
    else:
        bits = str(vol).split(":")
        if len(bits) < 2:
            return None
        src = bits[0]
    if not src:
        return None
    if src.startswith(("./", "../")) or src in (".", ".."):
        return os.path.realpath(os.path.join(workdir, src))
    if src.startswith("/"):
        return os.path.realpath(src)
    return None  # named volume: dikelola Docker, bukan folder yang bisa dipindah

def _app_meta(app):
    """Metadata abayos-app.json aplikasi managed (judul, storage_path, ...)."""
    if app.get("managed_by") != "abayos" or not app.get("project"):
        return {}, None
    folder = os.path.join(APPS_DIR, app["project"].replace("abayos-", "", 1))
    path = os.path.join(folder, "abayos-app.json")
    try:
        with open(path) as f:
            return json.load(f), path
    except Exception:
        return {}, path

def _editable_data(app, doc, workdir):
    """Analisis folder data yang aman dipindah untuk aplikasi managed.

    Mengembalikan (data_root, daftar source yang dipindah, alasan|None).
    Source yang memuat file compose sendiri dan mount lebar (/DATA, /media)
    tidak pernah dipindah; mount lain (mis. library di HDD) dibiarkan.
    """
    sources = []
    for svc in (doc.get("services") or {}).values():
        if not isinstance(svc, dict):
            continue
        for vol in svc.get("volumes") or []:
            src = _volume_source(vol, workdir)
            if src and src not in sources:
                sources.append(src)
    usable = []
    for src in sources:
        if src in FILE_ROOTS or src == "/":
            continue
        if not any(src == r or src.startswith(r + "/") for r in FILE_ROOTS):
            continue
        # Folder yang memuat definisi compose tidak boleh ikut pindah.
        if workdir == src or workdir.startswith(src + "/"):
            continue
        usable.append(src)
    if not usable:
        return None, [], "no_bind_data"
    # Utamakan source di bawah folder aplikasi/storage tercatat; mount
    # lain (library media dsb.) tidak ikut dipindah.
    meta, _ = _app_meta(app)
    prefixes = []
    for cand in (workdir, meta.get("storage_path"), app.get("data_path")):
        if cand:
            real = os.path.realpath(cand)
            if real not in prefixes:
                prefixes.append(real)
    subset = [s for s in usable
              if any(s == p or s.startswith(p + "/") for p in prefixes)]
    movable = subset or usable
    # Buang source yang bersarang di bawah source lain (ikut yang atasnya).
    movable = [s for s in movable
               if not any(s != o and s.startswith(o + "/") for o in movable)]
    root = os.path.commonpath(movable)
    if root in FILE_ROOTS or root == "/" or len(root.split("/")) < 3:
        return None, [], "scattered_data"
    return root, movable, None

def _compose_port_entries(doc):
    entries = []
    for svc_name, svc in (doc.get("services") or {}).items():
        if not isinstance(svc, dict):
            continue
        for host, target, proto, host_ip in _custom_port_entries(svc):
            if target:
                entries.append({"service": svc_name, "host": host,
                                "container": target, "protocol": proto,
                                "host_ip": host_ip})
    return entries

def app_detail_info(group_id):
    """Detail lengkap satu aplikasi: stats gabungan, mount, kemampuan edit."""
    app = next((a for a in docker_apps() if a["id"] == group_id), None)
    if not app:
        raise NotFoundError("aplikasi tidak ditemukan di node ini")
    running = [c["name"] for c in app["containers"] if c["running"]]
    stats = container_stats(running)
    containers = []
    for c in app["containers"]:
        entry = dict(c)
        entry["stats"] = stats.get(c["name"]) if c["running"] else None
        containers.append(entry)
    app = dict(app); app["containers"] = containers
    files, workdir = app_compose(app)
    info = {"app": app, "compose_files": files, "working_dir": workdir,
            "mounts": container_mount_details([c["name"] for c in containers]),
            "stats": {"cpu_percent": round(sum(s["cpu_percent"] for s in stats.values()), 1),
                      "mem_bytes": sum(s["mem_bytes"] for s in stats.values()),
                      "running_containers": len(running),
                      "available": bool(stats) or not running},
            "editable": False, "edit_reason": None, "ports_edit": [],
            "data_root": None, "data_sources": [], "data_editable": False,
            "data_reason": None}
    if app["managed_by"] == "casaos":
        info["edit_reason"] = "casaos"
        return info
    if app["managed_by"] != "abayos":
        info["edit_reason"] = "legacy"
        return info
    if not files:
        info["edit_reason"] = "no_compose"
        return info
    try:
        with open(files[0], errors="ignore") as f:
            doc = yaml.safe_load(f.read())
        if not isinstance(doc, dict) or not isinstance(doc.get("services"), dict):
            raise RuntimeError("format compose tidak dikenal")
    except Exception as e:
        info["edit_reason"] = "compose_unreadable"
        info["edit_error"] = str(e)[:300]
        return info
    info["editable"] = True
    info["ports_edit"] = _compose_port_entries(doc)
    root, movable, reason = _editable_data(app, doc, workdir)
    info["data_root"] = root
    info["data_sources"] = movable
    info["data_editable"] = bool(root)
    info["data_reason"] = reason
    return info

def _prune_edit_backups(app_key, keep=3):
    root = os.path.join(DATA_DIR, "edit-backups")
    if not os.path.isdir(root):
        return
    mine = sorted(d for d in os.listdir(root) if d.startswith(app_key + "-"))
    for old in mine[:-keep] if len(mine) > keep else []:
        shutil.rmtree(os.path.join(root, old), ignore_errors=True)

def _verify_containers(plan, timeout_s=45):
    """plan: [(container_dict, service)]; yang tadinya jalan harus jalan lagi."""
    deadline = time.time() + timeout_s
    while True:
        problems = []
        for c, svc_name in plan:
            if not c["running"]:
                continue
            rc, out = run(["docker", "inspect", "--format",
                           "{{.State.Status}}\t{{if .State.Health}}"
                           "{{.State.Health.Status}}{{end}}", c["name"]], 20)
            if rc != 0:
                problems.append(svc_name + ": container hilang")
                continue
            status, _, health = out.strip().partition("\t")
            if status in ("exited", "dead"):
                problems.append(svc_name + ": berhenti setelah perubahan")
            elif status == "restarting":
                problems.append(svc_name + ": restart berulang")
            elif health == "unhealthy":
                problems.append(svc_name + ": healthcheck gagal")
            elif status != "running" or health == "starting":
                problems.append(svc_name + ": belum siap")
        if not problems:
            return
        hard = [p for p in problems if "belum siap" not in p]
        if hard or time.time() > deadline:
            raise RuntimeError("verifikasi gagal: " + "; ".join(problems))
        time.sleep(3)

def _prune_empty_parents(path):
    """Hapus folder kosong berantai ke atas, berhenti di folder luas."""
    current = os.path.realpath(path) if path else None
    # Path-nya sendiri mungkin sudah dipindah/dihapus: mulai dari induknya.
    if current and not os.path.isdir(current):
        current = os.path.dirname(current)
    stop = {"/", "/DATA", "/media", "/DATA/AppData", "/DATA/Gallery",
            "/DATA/Media", "/DATA/Documents", "/DATA/Downloads",
            os.path.realpath(APPS_DIR)}
    while current and current not in stop and os.path.isdir(current) \
            and not os.path.islink(current):
        try:
            os.rmdir(current)  # hanya berhasil bila kosong
        except OSError:
            break
        current = os.path.dirname(current)

def do_edit_app(group_id, payload):
    """Edit port host dan/atau folder data aplikasi managed/custom ABAYOS.

    Tanpa uninstall: container dihentikan terkendali, data dipindah (bukan
    disalin lalu ditinggal), compose ditulis ulang, container dibuat ulang
    dengan status jalan/berhenti seperti semula. Gagal di tengah jalan =
    rollback: data dipindah balik, compose lama dipulihkan, aplikasi
    dinyalakan lagi seperti semula. Aplikasi CasaOS/legacy ditolak di sini
    juga (backend), bukan hanya disembunyikan di UI.
    """
    if yaml is None:
        raise RuntimeError("PyYAML tidak tersedia di node ini")
    if not isinstance(payload, dict):
        raise ApiError("payload edit tidak valid")
    app = next((a for a in docker_apps() if a["id"] == group_id), None)
    if not app:
        raise NotFoundError("aplikasi tidak ditemukan di node ini")
    if app["managed_by"] == "casaos":
        raise RuntimeError("aplikasi CasaOS tidak diedit dari ABAYOS agar "
                           "definisinya tidak bentrok dengan CasaOS")
    if app["managed_by"] != "abayos":
        raise RuntimeError("aplikasi legacy tidak diedit dari ABAYOS; "
                           "definisinya tidak dikelola ABAYOS")
    files, workdir = app_compose(app)
    if not files:
        raise RuntimeError("file compose aplikasi tidak ditemukan")
    compose_file = files[0]
    with open(compose_file, "rb") as f:
        original_bytes = f.read()
    doc = yaml.safe_load(original_bytes.decode(errors="ignore"))
    if not isinstance(doc, dict) or not isinstance(doc.get("services"), dict):
        raise RuntimeError("format compose tidak dikenal")
    # Semua komponen harus dikenal compose sebelum menyentuh apa pun.
    plan = []
    for c in app["containers"]:
        svc_name = c.get("service") or c["name"]
        if svc_name not in doc["services"]:
            raise RuntimeError("service %s tidak ada di file compose; edit dibatalkan"
                               % svc_name)
        plan.append((c, svc_name))
    # --- validasi port baru ---
    current_entries = _compose_port_entries(doc)
    ports_payload = payload.get("ports") or []
    if not isinstance(ports_payload, list):
        raise ApiError("daftar port tidak valid")
    wanted = {}
    for item in ports_payload:
        if not isinstance(item, dict):
            raise ApiError("daftar port tidak valid")
        service = item.get("service")
        container = item.get("container")
        protocol = item.get("protocol") or "tcp"
        host = item.get("host")
        host_ip = item.get("host_ip")
        if not isinstance(service, str) or not service:
            raise ApiError("service port tidak valid")
        if type(container) is not int or not (1 <= container <= 65535):
            raise ApiError("port container harus angka 1-65535")
        if protocol not in ("tcp", "udp", "sctp"):
            raise ApiError("protokol port tidak valid")
        if type(host) is not int or not (1 <= host <= 65535):
            raise ApiError("port host harus angka 1-65535")
        if host_ip is not None and not isinstance(host_ip, str):
            raise ApiError("host_ip port tidak valid")
        matches = [e for e in current_entries
                   if e["service"] == service and e["container"] == container
                   and e["protocol"] == protocol
                   and (host_ip is None or e.get("host_ip") == host_ip)]
        if not matches:
            raise ApiError("port %s:%s tidak ada di definisi aplikasi"
                           % (service, container))
        if len(matches) > 1:
            raise ApiError("port %s:%s ambigu; sertakan host_ip"
                           % (service, container))
        key = (service, container, protocol, matches[0].get("host_ip"))
        wanted[key] = host
    def final_host(entry):
        return wanted.get((entry["service"], entry["container"],
                           entry["protocol"], entry.get("host_ip")),
                          entry["host"])
    final_keys = [(final_host(e), e["protocol"], e.get("host_ip"))
                  for e in current_entries if final_host(e)]
    known_hosts = [h for h, _proto, _ip in final_keys]
    if len(final_keys) != len(set(final_keys)):
        raise ApiError("port host yang sama dipakai dua layanan aplikasi ini")
    own_keys = {(e["host"], e["protocol"]) for e in current_entries if e["host"]}
    for c in app["containers"]:
        for d in c.get("port_details") or []:
            own_keys.add((d["host"], d["protocol"]))
    conflicts = sorted({h for h, proto, _ip in final_keys
                        if (h, proto) in used_port_keys()
                        and (h, proto) not in own_keys})
    if conflicts:
        raise ApiError("port bentrok dengan aplikasi/layanan lain: %s"
                       % ", ".join(str(p) for p in conflicts))
    ports_changed = any(final_host(e) != e["host"] for e in current_entries)
    # --- validasi folder data baru ---
    root, movable, data_reason = _editable_data(app, doc, workdir)
    if payload.get("data_path") is not None and not isinstance(payload.get("data_path"), str):
        raise ApiError("folder data tidak valid")
    new_root = (payload.get("data_path") or "").strip()
    data_changed = bool(new_root and root and
                        os.path.realpath(new_root) != os.path.realpath(root))
    if new_root and not root:
        raise RuntimeError("folder data aplikasi ini tidak bisa dipindah dari "
                           "ABAYOS (%s)" % (data_reason or "tidak teridentifikasi"))
    if data_changed:
        new_root = os.path.realpath(new_root)
        if not any(new_root == r or new_root.startswith(r + "/") for r in FILE_ROOTS) \
                or new_root in FILE_ROOTS:
            raise RuntimeError("folder data harus di dalam /DATA atau /media")
        if new_root.startswith(os.path.realpath(root) + "/") or \
                os.path.realpath(root).startswith(new_root + "/"):
            raise RuntimeError("folder data baru tidak boleh di dalam folder lama "
                               "atau sebaliknya")
        if new_root == os.path.realpath(workdir):
            raise RuntimeError("folder data tidak boleh sama dengan folder definisi "
                               "aplikasi (tempat docker-compose.yml)")
        apps_real = os.path.realpath(APPS_DIR)
        if new_root.startswith(apps_real + "/"):
            top = new_root[len(apps_real) + 1:].split("/")[0]
            if os.path.join(apps_real, top) != os.path.realpath(workdir):
                raise RuntimeError("folder itu milik aplikasi ABAYOS lain")
        if os.path.isfile(new_root):
            raise RuntimeError("path folder data baru adalah file yang sudah ada")
        if os.path.isdir(new_root) and os.listdir(new_root):
            raise RuntimeError("folder data baru sudah berisi file; pilih folder "
                               "kosong atau yang belum ada agar data tidak tercampur")
    if not ports_changed and not data_changed:
        return {"changed": False, "rolled_back": False,
                "ports": current_entries, "data_root": root}
    # --- cadangan definisi sebelum menyentuh apa pun ---
    stamp = time.strftime("%Y%m%d-%H%M%S") + "-" + secrets.token_hex(3)
    app_key = re.sub(r'[^a-z0-9_-]', '-',
                     (app.get("instance_id") or app["app_id"]).lower()).strip("-") or "app"
    backup_dir = os.path.join(DATA_DIR, "edit-backups", "%s-%s" % (app_key, stamp))
    os.makedirs(backup_dir, exist_ok=False)
    with open(os.path.join(backup_dir, "docker-compose.yml"), "wb") as f:
        f.write(original_bytes)
    meta, meta_path = _app_meta(app)
    meta_bytes = None
    if meta_path and os.path.isfile(meta_path):
        with open(meta_path, "rb") as f:
            meta_bytes = f.read()
    with open(os.path.join(backup_dir, "meta.json"), "w") as f:
        json.dump({"app_id": app["app_id"], "group_id": app["id"],
                   "created_at": now(), "compose_file": compose_file,
                   "old_data_root": root, "new_data_root": new_root if data_changed else root,
                   "ports_before": current_entries}, f, indent=1)
    ordered = sorted(plan, key=lambda x: (container_role(x[0]), x[1]))
    moved = []  # (source lama, tujuan baru)
    stopped = []
    def compose_up():
        seen = set()
        for c, svc_name in ordered:
            if svc_name in seen:
                continue
            seen.add(svc_name)
            cmd = ["docker", "compose", "-p", app["project"], "-f", compose_file,
                   "up", "-d", "--no-deps"]
            if not c["running"]:
                cmd.append("--no-start")
            cmd.append(svc_name)
            rc, out = run(cmd, timeout=300, cwd=workdir)
            if rc != 0:
                raise RuntimeError("gagal membuat ulang %s: %s" % (svc_name, out[-800:]))
    try:
        # Stop terkendali: utama dulu, infra terakhir.
        for c, svc_name in reversed(ordered):
            if c["running"]:
                rc, out = run(["docker", "stop", c["name"]], timeout=180)
                if rc != 0:
                    raise RuntimeError("gagal menghentikan %s: %s" % (c["name"], out[-400:]))
                stopped.append(c["name"])
        # Pindah data (move, bukan copy-tinggal).
        if data_changed:
            os.makedirs(new_root, exist_ok=True)
            for src in movable:
                rel = os.path.relpath(src, root)
                dest = new_root if rel == "." else os.path.join(new_root, rel)
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                if os.path.lexists(src):
                    if os.path.isdir(dest) and not os.listdir(dest):
                        os.rmdir(dest)
                    shutil.move(src, dest)
                    moved.append((src, dest))
                else:
                    os.makedirs(dest, exist_ok=True)
                    moved.append((src, dest))
            # Tulis ulang source volume yang ikut pindah.
            def remap(src_abs):
                for old, dest in moved:
                    if src_abs == old:
                        return dest
                    if src_abs.startswith(old + "/"):
                        return dest + src_abs[len(old):]
                return None
            for svc in doc["services"].values():
                if not isinstance(svc, dict):
                    continue
                new_volumes = []
                for vol in svc.get("volumes") or []:
                    src_abs = _volume_source(vol, workdir)
                    dest = remap(src_abs) if src_abs else None
                    if dest is None:
                        new_volumes.append(vol)
                    elif isinstance(vol, dict):
                        vol = dict(vol); vol["source"] = dest
                        new_volumes.append(vol)
                    else:
                        bits = str(vol).split(":")
                        bits[0] = dest
                        new_volumes.append(":".join(bits))
                if new_volumes:
                    svc["volumes"] = new_volumes
        # Tulis ulang port host.
        for svc_name, svc in doc["services"].items():
            if not isinstance(svc, dict) or not svc.get("ports"):
                continue
            new_ports = []
            for host, target, proto, host_ip in _custom_port_entries(svc):
                final = wanted.get((svc_name, target, proto, host_ip), host)
                if final is None:
                    new_ports.append(str(target) + ("/" + proto if proto != "tcp" else ""))
                else:
                    new_ports.append(_format_port(final, target, proto, host_ip))
            svc["ports"] = new_ports
        xc = doc.get("x-casaos")
        if isinstance(xc, dict) and known_hosts:
            xc["port_map"] = str(known_hosts[0])
        tmp_file = compose_file + ".abayos-tmp"
        with open(tmp_file, "w") as f:
            f.write(yaml.safe_dump(doc, sort_keys=False))
        os.replace(tmp_file, compose_file)
        if data_changed and meta_path:
            meta = dict(meta); meta["storage_path"] = new_root
            os.makedirs(os.path.dirname(meta_path), exist_ok=True)
            with open(meta_path, "w") as f:
                json.dump(meta, f)
        compose_up()
        _verify_containers(plan)
        # Port baru harus benar-benar terpetakan di container hasil recreate.
        if ports_changed:
            fresh = next((a for a in docker_apps() if a["id"] == group_id), None)
            fresh_ports = set((fresh or {}).get("ports") or [])
            missing = [h for h in known_hosts
                       if h not in fresh_ports and h not in own_ports]
            # Layanan yang sengaja berhenti boleh belum terpetakan di ps.
            running_hosts = {wanted.get((e["service"], e["container"], e["protocol"],
                                         e.get("host_ip")), e["host"])
                             for e in current_entries
                             if any(c["running"] and s == e["service"] for c, s in plan)}
            missing = [h for h in missing if h in running_hosts]
            if missing:
                raise RuntimeError("port baru tidak terpetakan: %s"
                                   % ", ".join(str(p) for p in missing))
    except Exception as edit_error:
        # Rollback penuh: stop, data balik, compose lama, nyalakan seperti semula.
        try:
            for c, svc_name in reversed(ordered):
                run(["docker", "stop", c["name"]], timeout=180)
            for src, dest in reversed(moved):
                if os.path.lexists(dest) and not os.path.lexists(src):
                    os.makedirs(os.path.dirname(src), exist_ok=True)
                    shutil.move(dest, src)
            with open(compose_file, "wb") as f:
                f.write(original_bytes)
            if meta_path:
                if meta_bytes is not None:
                    with open(meta_path, "wb") as f:
                        f.write(meta_bytes)
                elif os.path.isfile(meta_path):
                    os.remove(meta_path)
            compose_up()
            _verify_containers(plan)
        except Exception as rollback_error:
            raise RuntimeError("%s | ROLLBACK GAGAL: %s | cadangan definisi di %s"
                               % (edit_error, rollback_error, backup_dir))
        if data_changed:
            _prune_empty_parents(new_root)
        _prune_edit_backups(app_key)
        return {"changed": False, "rolled_back": True, "backup": backup_dir,
                "error": str(edit_error), "ports": current_entries,
                "data_root": root}
    if data_changed:
        _prune_empty_parents(root)
    _prune_edit_backups(app_key)
    return {"changed": True, "rolled_back": False, "backup": backup_dir,
            "ports": [{"service": e["service"],
                       "host": wanted.get((e["service"], e["container"],
                                           e["protocol"], e.get("host_ip")),
                                          e["host"]),
                       "container": e["container"], "protocol": e["protocol"],
                       "host_ip": e.get("host_ip")}
                      for e in current_entries],
            "data_root": new_root if data_changed else root,
            "moved_sources": [dest for _, dest in moved]}

# ---------- install aplikasi custom (compose sendiri / form sederhana) ----------
CUSTOM_MAX_SERVICES = 16
CUSTOM_MAX_BYTES = 256 * 1024

def slugify(text):
    return re.sub(r'[^a-z0-9_-]', '-', (text or "").lower()).strip("-_")[:48]

def _custom_port_entries(svc):
    """Daftar (host_port|None, container_port, protokol, host_ip|None).

    Binding IP dipertahankan: 127.0.0.1:8080:80 tidak menjadi 8080:80
    yang terbuka ke semua interface.
    """
    out = []
    for p in svc.get("ports") or []:
        if isinstance(p, dict):
            target = p.get("target"); published = p.get("published")
            out.append((int(published) if str(published).isdigit() else None,
                        int(target) if str(target).isdigit() else None,
                        str(p.get("protocol") or "tcp").lower(),
                        str(p["host_ip"]) if p.get("host_ip") else None))
        elif isinstance(p, int) and not isinstance(p, bool):
            out.append((None, p, "tcp", None))
        else:
            text = str(p).strip()
            proto = "tcp"
            if "/" in text:
                text, proto = text.rsplit("/", 1)
                proto = proto.lower()
            # Bentuk: [ip:]host:container, host:container, container,
            # juga IPv6 [::1]:host:container.
            host_ip = None
            if text.startswith("["):
                close = text.find("]")
                if close > 0:
                    host_ip = text[1:close]
                    text = text[close + 1:].lstrip(":")
                    parts = text.split(":")
                else:
                    parts = []
            else:
                parts = text.split(":")
                if len(parts) == 3:
                    host_ip, parts = parts[0], parts[1:]
                elif len(parts) > 3:
                    host_ip, parts = ":".join(parts[:-2]), parts[-2:]
            try:
                if len(parts) == 1:
                    out.append((None, int(parts[0]), proto, host_ip))
                elif len(parts) == 2:
                    out.append((int(parts[0]), int(parts[1]), proto, host_ip))
                else:
                    out.append((None, None, proto, host_ip))
            except ValueError:
                out.append((None, None, proto, host_ip))
    return out

def _format_port(host, target, proto="tcp", host_ip=None):
    prefix = ""
    if host_ip:
        prefix = ("[%s]:" % host_ip) if ":" in host_ip else (host_ip + ":")
    return "%s%d:%d%s" % (prefix, host, target,
                          "/" + proto if proto != "tcp" else "")

def _validate_custom_volume(vol, storage_path, actor_admin=False, workdir=None):
    """Pesan error volume custom atau None (pembungkus validator bersama)."""
    parsed = _parse_volume(vol)
    if parsed["type"] not in ("bind", "volume", "tmpfs"):
        return "tipe volume %s tidak didukung" % parsed["type"]
    source = parsed["source"]
    if not source or parsed["type"] == "tmpfs":
        return None
    if source.startswith("/") or source.startswith(("./", "../")) \
            or source in (".", ".."):
        problem, _danger = _bind_problem(source, storage_path, workdir,
                                         actor_admin, "custom")
        return problem
    if re.match(r'^[A-Za-z0-9][A-Za-z0-9_.-]*$', source):
        return None
    return "volume %s tidak dikenal" % source

def validate_custom_doc(doc, app_id, storage_path, existing_ports=None,
                        existing_names=None, actor_admin=False):
    """Validasi compose custom; fitur berbahaya selalu ditolak."""
    workdir = os.path.join(APPS_DIR, app_id)
    errors, warnings, summary, _dangerous = validate_compose_doc(
        doc, storage_path, workdir=workdir, actor_admin=actor_admin,
        source_kind="custom", existing_ports=existing_ports,
        existing_names=existing_names, max_services=CUSTOM_MAX_SERVICES)
    return errors, warnings, summary

def _payload_str(payload, key, default="", max_len=10000):
    value = payload.get(key, default)
    if value is None:
        value = default
    if not isinstance(value, str):
        raise ApiError("field %s harus teks" % key)
    if len(value) > max_len:
        raise ApiError("field %s terlalu panjang" % key)
    return value

def _payload_port(payload, key):
    value = payload.get(key)
    if value in (None, ""):
        return None
    if isinstance(value, bool) or not str(value).isdigit() \
            or not (1 <= int(value) <= 65535):
        raise ApiError("port harus angka 1-65535")
    return int(value)

def custom_doc_from_payload(payload, actor_admin=False):
    """Bangun dokumen compose + identitas dari payload form/compose.

    Mengembalikan (doc, app_id, title, storage_path). Semua field
    divalidasi tipenya; storage manual kosong, env tidak valid, dan
    host_port tanpa container_port ditolak jelas (bukan diam-diam
    diubah maksudnya).
    """
    if yaml is None: raise RuntimeError("PyYAML tidak tersedia di node ini")
    if not isinstance(payload, dict):
        raise ApiError("payload install tidak valid")
    mode = _payload_str(payload, "mode", "compose", 20) or "compose"
    if mode not in ("form", "compose"):
        raise ApiError("mode install custom tidak valid")
    title = _clean_app_title(_payload_str(payload, "title", "", 200)
                             or _payload_str(payload, "name", "", 200))
    if mode == "form":
        image = _payload_str(payload, "image", "", 300).strip()
        if not image:
            raise ApiError("image wajib diisi")
        if not title:
            title = slugify(image.split("/")[-1].split(":")[0]) or "Aplikasi Custom"
        svc = {"image": image}
        container_port = _payload_port(payload, "container_port")
        host_port = _payload_port(payload, "host_port")
        if host_port is not None and container_port is None:
            raise ApiError("port host diisi tetapi port container kosong; "
                           "isi port container atau kosongkan port host")
        if container_port is not None:
            svc["ports"] = ["%d:%d" % (host_port, container_port)
                            if host_port is not None else str(container_port)]
        data_in_container = _payload_str(
            payload, "container_data_path", "", 300).strip()
        if data_in_container:
            if not data_in_container.startswith("/") or ":" in data_in_container \
                    or ".." in data_in_container.split("/"):
                raise ApiError("folder data di container harus path absolut, mis. /data")
            svc["volumes"] = ["./data:" + data_in_container]
        env = {}
        for line in _payload_str(payload, "env", "", 20000).splitlines():
            line = line.strip()
            if not line:
                continue
            if "=" not in line:
                raise ApiError("environment harus format NAMA=nilai per baris")
            k, v = line.split("=", 1)
            k = k.strip()
            if not re.match(r'^[A-Za-z_][A-Za-z0-9_]*$', k):
                raise ApiError("nama environment tidak valid: %s" % k)
            if k in env:
                raise ApiError("environment %s ditulis dua kali" % k)
            env[k] = v
        if env:
            svc["environment"] = env
        command = _payload_str(payload, "command", "", 2000).strip()
        if command:
            svc["command"] = command
        doc = {"services": {slugify(title) or "app": svc}}
    else:
        text = _payload_str(payload, "compose", "", CUSTOM_MAX_BYTES + 1)
        if len(text.encode()) > CUSTOM_MAX_BYTES:
            raise ApiError("compose terlalu besar (maksimal 256 KB)")
        if not text.strip():
            raise ApiError("compose kosong")
        try:
            doc = yaml.safe_load(text)
        except Exception as e:
            raise ApiError("YAML tidak valid: " + str(e)[:300])
        if not title and isinstance(doc, dict):
            title = _clean_app_title(doc.get("name"))
        if not title:
            title = "Aplikasi Custom"
    app_id_raw = _payload_str(payload, "app_id", "", 100)
    app_id = slugify(app_id_raw or title)
    if not app_id or len(app_id) < 2:
        raise ApiError("nama aplikasi tidak valid; gunakan huruf/angka")
    if app_id in ("wallpapers", "abayos"):
        raise ApiError("nama aplikasi %s dicadangkan ABAYOS" % app_id)
    storage_mode = _payload_str(payload, "storage_mode", "auto", 20) or "auto"
    if storage_mode not in ("auto", "manual"):
        raise ApiError("mode folder data tidak valid")
    workdir = os.path.join(APPS_DIR, app_id)
    if storage_mode == "manual":
        storage_raw = _payload_str(payload, "storage_path", "", 500)
        if not storage_raw.strip():
            raise ApiError("folder data wajib diisi bila memilih folder sendiri")
        storage_path = validate_storage_path(
            storage_raw, actor_admin=actor_admin, own_workdir=workdir,
            allow_existing_nonempty=actor_admin)
    else:
        storage_path = workdir
    return doc, app_id, title, storage_path

def preview_custom(payload, existing_ports=None, existing_names=None,
                   check_local_collision=True, actor_admin=False):
    """Pratinjau custom install tanpa mengubah apa pun di node."""
    doc, app_id, title, storage_path = custom_doc_from_payload(
        payload, actor_admin=actor_admin)
    if existing_ports is None:
        existing_ports = used_port_keys()
    if existing_names is None:
        existing_names = {c["name"] for a in docker_apps() for c in a["containers"]}
    errors, warnings, summary = validate_custom_doc(
        doc, app_id, storage_path, existing_ports, existing_names,
        actor_admin=actor_admin)
    project = "abayos-" + app_id
    if check_local_collision and any(
            a["project"] == project or a["app_id"] == app_id for a in docker_apps()):
        errors.append("aplikasi dengan nama '%s' sudah ada; pilih nama lain" % app_id)
    if check_local_collision and os.path.isfile(
            os.path.join(APPS_DIR, app_id, "docker-compose.yml")):
        errors.append("folder aplikasi %s sudah punya definisi; pilih nama lain" % app_id)
    conflicts = sorted({p["host"] for s in summary for p in s["ports"]
                        if p["conflict"]})
    port_mode = payload.get("port_mode") or "auto"
    if port_mode not in ("auto", "strict"):
        errors.append("mode port tidak valid")
    elif port_mode == "strict" and conflicts:
        errors.append("port host bentrok: %s. Pilih port lain atau aktifkan "
                      "geser otomatis" % ", ".join(str(p) for p in conflicts))
    return {"ok": not errors, "errors": errors, "warnings": warnings,
            "app_id": app_id, "title": title, "storage_path": storage_path,
            "services": summary, "port_conflicts": conflicts}

def do_custom_install(payload):
    """Install aplikasi custom di node ini (validasi ulang di node tujuan).

    Port bentrok digeser bila port_mode=auto, ditolak bila strict.
    Install gagal: container setengah jadi dibersihkan dan folder
    definisi yang baru dibuat di-rollback, jadi nama aplikasi tidak
    terkunci definisi yatim; data yang sudah ada sebelumnya utuh.
    """
    actor_admin = bool(payload.get("_actor_admin"))
    doc, app_id, title, storage_path = custom_doc_from_payload(
        payload, actor_admin=actor_admin)
    preview = preview_custom(payload, actor_admin=actor_admin)
    if preview["errors"]:
        raise ApiError("; ".join(preview["errors"]))
    port_mode = payload.get("port_mode") or "auto"
    doc = copy.deepcopy(doc)
    doc["name"] = "abayos-" + app_id
    doc.pop("x-casaos", None)
    for section in ("volumes", "networks"):
        top = doc.get(section)
        if isinstance(top, dict):
            for item_def in top.values():
                if isinstance(item_def, dict):
                    item_def.pop("name", None)
                    item_def.pop("external", None)
    assigned, assigned_keys, final_ports = [], set(), []
    used_keys = used_port_keys()
    for svc_name, svc in doc["services"].items():
        svc.pop("x-casaos", None)
        if not svc.get("container_name"):
            svc["container_name"] = app_id if len(doc["services"]) == 1 \
                else "%s-%s" % (app_id, slugify(svc_name))
        svc["restart"] = svc.get("restart") or "unless-stopped"
        labels = svc.get("labels") or {}
        if isinstance(labels, list):
            labels = dict(x.split("=", 1) for x in labels
                          if isinstance(x, str) and "=" in x)
        if not isinstance(labels, dict):
            labels = {}
        labels = {k: v for k, v in labels.items()
                  if not str(k).startswith(("abayos.", "com.docker.compose."))}
        labels.update({"abayos.managed": "1", "abayos.app": app_id,
                       "abayos.custom": "1", "abayos.instance": app_id})
        svc["labels"] = labels
        new_ports = []
        for host, target, proto, host_ip in _custom_port_entries(svc):
            if host is None or (host, proto) in used_keys \
                    or (host, proto) in assigned_keys:
                host = free_port(9000 + len(assigned), proto, host_ip,
                                 reserved=assigned_keys)
            assigned.append(host); assigned_keys.add((host, proto))
            final_ports.append({"service": svc_name, "host": host,
                                "container": target, "protocol": proto,
                                "host_ip": host_ip})
            new_ports.append(_format_port(host, target, proto, host_ip))
        if new_ports:
            svc["ports"] = new_ports
        new_volumes = []
        for vol in svc.get("volumes") or []:
            if isinstance(vol, dict):
                vol = dict(vol)
                src = str(vol.get("source") or "")
                if src.startswith(("./", "../")) or src in (".", ".."):
                    vol["source"] = os.path.realpath(os.path.join(storage_path, src))
                new_volumes.append(vol)
            else:
                text = str(vol); bits = text.split(":")
                if len(bits) >= 2 and (bits[0].startswith(("./", "../"))
                                       or bits[0] in (".", "..")):
                    bits[0] = os.path.realpath(os.path.join(storage_path, bits[0]))
                    text = ":".join(bits)
                new_volumes.append(text)
        if new_volumes:
            svc["volumes"] = new_volumes
    workdir = os.path.join(APPS_DIR, app_id)
    snap = _snapshot_definition(workdir, storage_path)
    try:
        os.makedirs(workdir, exist_ok=True)
        os.makedirs(storage_path, exist_ok=True)
        with open(os.path.join(workdir, "docker-compose.yml"), "w") as f:
            f.write(yaml.safe_dump(doc, sort_keys=False))
        with open(os.path.join(workdir, "abayos-app.json"), "w") as f:
            json.dump({"title": title, "custom": True, "created_at": now(),
                       "instance_id": app_id,
                       "storage_path": storage_path}, f)
        rc, out = run(["docker", "compose", "-p", "abayos-" + app_id, "up", "-d"],
                      timeout=900, cwd=workdir)
        if rc != 0:
            raise RuntimeError("docker compose gagal: " + out[-1200:])
    except Exception:
        run(["docker", "compose", "-p", "abayos-" + app_id, "down", "-v"],
            timeout=300, cwd=workdir if os.path.isdir(workdir) else None)
        _rollback_definition(workdir, storage_path, snap)
        raise
    return {"app_id": app_id, "title": title,
            "port": final_ports[0]["host"] if final_ports else None,
            "ports": final_ports, "storage_path": storage_path,
            "shifted_ports": preview["port_conflicts"] if port_mode == "auto" else [],
            "output": out[-500:]}


# ---------- backup & restore ABAYOS (khusus admin) ----------
BACKUP_FORMAT = "abayos-backup"
BACKUP_MAX_ZIP = 64 * 1024 * 1024
BACKUP_MAX_UNCOMPRESSED = 128 * 1024 * 1024

def build_backup_zip():
    """Bangun file cadangan ABAYOS sebagai bytes zip.

    Isi: pengaturan, user (salt+hash password saja, bukan plaintext),
    urutan ikon & wallpaper per user (metadata + file unggahan), definisi
    aplikasi ABAYOS/custom dan salinan definisi legacy CasaOS. Sesi login,
    token node/agent, dan data aplikasi TIDAK ikut.
    """
    with LOCK:
        state = copy.deepcopy(STATE)
    users = {}
    for username, u in (state.get("users") or {}).items():
        users[username] = {k: u.get(k) for k in
                           ("salt", "hash", "role", "permissions", "app_order",
                            "wallpaper", "wallpaper_upload")
                           if u.get(k) is not None}
        prefs = u.get("preferences") or {}
        users[username]["preferences"] = {
            k: prefs[k] for k in ("language", "metrics_interval")
            if k in prefs}
    payload_state = {"users": users, "settings": state.get("settings") or {}}
    manifest = {"format": BACKUP_FORMAT, "format_version": 1,
                "abayos_version": VERSION, "created_at": now(),
                "hostname": socket.gethostname(),
                "users": sorted(users), "apps": [], "legacy_apps": [],
                "wallpapers": []}
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        # Definisi aplikasi ABAYOS/custom.
        if os.path.isdir(APPS_DIR):
            for name in sorted(os.listdir(APPS_DIR)):
                folder = os.path.join(APPS_DIR, name)
                compose = os.path.join(folder, "docker-compose.yml")
                if name == "wallpapers" or not os.path.isfile(compose):
                    continue
                if not re.match(r'^[A-Za-z0-9_.-]+$', name):
                    continue
                z.write(compose, "apps/%s/docker-compose.yml" % name)
                manifest["apps"].append(name)
                meta = os.path.join(folder, "abayos-app.json")
                if os.path.isfile(meta):
                    z.write(meta, "apps/%s/abayos-app.json" % name)
        # Definisi legacy CasaOS: hanya salinan referensi, tidak pernah
        # ditimpa saat restore (CasaOS tidak disentuh ABAYOS).
        casa_root = "/var/lib/casaos/apps"
        if os.path.isdir(casa_root):
            for name in sorted(os.listdir(casa_root)):
                compose = os.path.join(casa_root, name, "docker-compose.yml")
                if os.path.isfile(compose) and re.match(r'^[A-Za-z0-9_.-]+$', name):
                    z.write(compose, "legacy-apps/%s/docker-compose.yml" % name)
                    manifest["legacy_apps"].append(name)
        # File wallpaper unggahan yang dirujuk user.
        seen_wp = set()
        for u in users.values():
            filename = (u.get("wallpaper_upload") or {}).get("file")
            if not filename or filename in seen_wp:
                continue
            path = wallpaper_file_path(filename)
            if path and os.path.getsize(path) <= WALLPAPER_MAX_BYTES:
                z.write(path, "wallpapers/" + os.path.basename(filename))
                manifest["wallpapers"].append(os.path.basename(filename))
                seen_wp.add(filename)
        z.writestr("state.json", json.dumps(payload_state, indent=1))
        z.writestr("manifest.json", json.dumps(manifest, indent=1))
    return buf.getvalue(), manifest

APP_ORDER_KEY_RE = re.compile(
    r'^(__store__|[A-Za-z0-9_.-]{1,64}\|(abayos|casaos|project|container):'
    r'[A-Za-z0-9_.\-:]{1,180})$')

def valid_app_order_key(key):
    return isinstance(key, str) and bool(APP_ORDER_KEY_RE.match(key))

def _read_backup_zip(data):
    """Validasi ketat zip cadangan; kembalikan (manifest, state, entri).

    Menolak entri duplikat, path traversal, entri di luar daftar putih,
    zip bomb, user/permissions/preferences bertipe salah, wallpaper
    rusak, dan definisi aplikasi yang bukan compose/meta valid.
    """
    if len(data) > BACKUP_MAX_ZIP:
        raise ApiError("file cadangan terlalu besar (maksimal 64 MB)", 413)
    try:
        z = zipfile.ZipFile(io.BytesIO(data))
    except Exception:
        raise ApiError("file bukan zip cadangan ABAYOS yang valid")
    infos = z.infolist()
    if len(infos) > 500:
        raise ApiError("file cadangan punya terlalu banyak entri")
    if sum(i.file_size for i in infos) > BACKUP_MAX_UNCOMPRESSED:
        raise ApiError("isi cadangan terlalu besar setelah dibuka")
    seen_names = set()
    for info in infos:
        if info.filename in seen_names:
            raise ApiError("entri cadangan duplikat: " + info.filename)
        seen_names.add(info.filename)
        if info.flag_bits & 0x1:
            raise ApiError("entri cadangan terenkripsi tidak didukung")
        # Entri symlink Unix tidak pernah ditulis sebagai symlink.
        if (info.external_attr >> 16) & 0o170000 == 0o120000:
            raise ApiError("entri cadangan berupa symlink: " + info.filename)
    entries = {}
    for info in infos:
        name = info.filename
        if name.endswith("/"):
            continue
        if name.startswith("/") or ".." in name.split("/") or "\\" in name:
            raise ApiError("entri cadangan tidak aman: " + name)
        if name in ("manifest.json", "state.json"):
            entries[name] = z.read(info)
        elif re.match(r'^apps/[A-Za-z0-9_.-]+/(docker-compose\.yml|abayos-app\.json)$', name):
            if info.file_size > 1024 * 1024:
                raise ApiError("definisi aplikasi terlalu besar: " + name)
            entries[name] = z.read(info)
        elif re.match(r'^legacy-apps/[A-Za-z0-9_.-]+/docker-compose\.yml$', name):
            if info.file_size > 1024 * 1024:
                raise ApiError("definisi aplikasi terlalu besar: " + name)
            entries[name] = z.read(info)
        elif re.match(r'^wallpapers/[A-Za-z0-9_.-]+\.(jpg|png|gif|webp)$', name):
            if info.file_size > WALLPAPER_MAX_BYTES:
                raise ApiError("wallpaper terlalu besar: " + name)
            entries[name] = z.read(info)
        else:
            raise ApiError("entri tidak dikenal dalam cadangan: " + name)
    if "manifest.json" not in entries or "state.json" not in entries:
        raise ApiError("cadangan tidak lengkap (manifest/state hilang)")
    try:
        manifest = json.loads(entries["manifest.json"].decode())
        state = json.loads(entries["state.json"].decode())
    except Exception:
        raise ApiError("isi cadangan rusak (JSON tidak valid)")
    if not isinstance(manifest, dict) or not isinstance(state, dict):
        raise ApiError("isi cadangan rusak (format tidak dikenal)")
    if manifest.get("format") != BACKUP_FORMAT:
        raise ApiError("file ini bukan cadangan ABAYOS")
    # Definisi aplikasi harus benar-benar compose/meta yang terbaca.
    for name, blob in entries.items():
        if name.endswith("abayos-app.json"):
            try:
                meta = json.loads(blob.decode())
            except Exception:
                raise ApiError("metadata aplikasi dalam cadangan rusak: " + name)
            if not isinstance(meta, dict):
                raise ApiError("metadata aplikasi dalam cadangan rusak: " + name)
        elif name.endswith("docker-compose.yml") and yaml is not None:
            try:
                doc = yaml.safe_load(blob.decode(errors="ignore"))
            except Exception:
                raise ApiError("definisi compose dalam cadangan rusak: " + name)
            if not isinstance(doc, dict) or not isinstance(doc.get("services"), dict):
                raise ApiError("definisi compose dalam cadangan rusak: " + name)
        elif name.startswith("wallpapers/"):
            ext, dims = validate_image(blob)
            if not ext or not name.lower().endswith(ext) or not dims \
                    or dims[0] > 8000 or dims[1] > 8000 \
                    or dims[0] * dims[1] > 40_000_000:
                raise ApiError("wallpaper dalam cadangan rusak: " + name)
    users = state.get("users")
    if not isinstance(users, dict) or not users:
        raise ApiError("cadangan tidak punya user")
    admins = 0
    seen_folded = set()
    clean_users = {}
    for username, u in users.items():
        if not isinstance(username, str) or not USERNAME_RE.match(username) \
                or username != username.strip() or not isinstance(u, dict):
            raise ApiError("user tidak valid dalam cadangan: " + str(username))
        if username.casefold() in seen_folded:
            raise ApiError("username duplikat beda kapital dalam cadangan: " + username)
        seen_folded.add(username.casefold())
        salt, pw_hash = u.get("salt"), u.get("hash")
        if not isinstance(salt, str) or not re.match(r'^[0-9a-f]{16,64}$', salt) \
                or not isinstance(pw_hash, str) \
                or not re.match(r'^[0-9a-f]{64}$', pw_hash):
            raise ApiError("user %s tidak punya hash password valid" % username)
        if u.get("role") not in ("admin", "user"):
            raise ApiError("peran user %s tidak valid" % username)
        if u["role"] == "admin":
            admins += 1
        perms = u.get("permissions", [])
        if not isinstance(perms, list) or any(
                not isinstance(p, str) or p not in PERMISSIONS for p in perms) \
                or len(set(perms)) != len(perms):
            raise ApiError("permissions user %s tidak valid" % username)
        order = u.get("app_order", [])
        if not isinstance(order, list) or len(order) > 200 or any(
                not valid_app_order_key(k) for k in order) \
                or len(set(order)) != len(order):
            raise ApiError("urutan aplikasi user %s tidak valid" % username)
        prefs = u.get("preferences") or {}
        if not isinstance(prefs, dict):
            raise ApiError("preferensi user %s tidak valid" % username)
        clean_prefs = {}
        if "language" in prefs:
            if prefs["language"] not in ("id", "en"):
                raise ApiError("bahasa user %s tidak valid" % username)
            clean_prefs["language"] = prefs["language"]
        if "metrics_interval" in prefs:
            if type(prefs["metrics_interval"]) is not int \
                    or prefs["metrics_interval"] not in METRICS_INTERVALS:
                raise ApiError("interval user %s tidak valid" % username)
            clean_prefs["metrics_interval"] = prefs["metrics_interval"]
        wallpaper = u.get("wallpaper") or {}
        if not isinstance(wallpaper, dict) or wallpaper.get("type") not in (
                None, "builtin", "upload"):
            raise ApiError("wallpaper user %s tidak valid" % username)
        if wallpaper.get("type") == "builtin" \
                and wallpaper.get("id") not in WALLPAPERS:
            raise ApiError("wallpaper user %s tidak valid" % username)
        upload = u.get("wallpaper_upload") or {}
        if not isinstance(upload, dict):
            raise ApiError("wallpaper user %s tidak valid" % username)
        if upload.get("file") is not None and (
                not isinstance(upload["file"], str)
                or os.path.basename(upload["file"]) != upload["file"]
                or not re.match(r'^[A-Za-z0-9_.-]+\.(jpg|png|gif|webp)$',
                                upload["file"])):
            raise ApiError("file wallpaper user %s tidak valid" % username)
        clean = {"salt": salt, "hash": pw_hash, "role": u["role"],
                 "permissions": list(perms), "app_order": list(order),
                 "preferences": clean_prefs}
        if wallpaper:
            clean["wallpaper"] = {k: wallpaper[k] for k in ("type", "id")
                                  if k in wallpaper}
        if upload:
            clean["wallpaper_upload"] = {
                k: upload[k] for k in ("file", "version")
                if isinstance(upload.get(k), str)}
        clean_users[username] = clean
    if not admins:
        raise ApiError("cadangan tidak punya admin; restore ditolak agar tidak terkunci")
    settings = state.get("settings") or {}
    if not isinstance(settings, dict):
        raise ApiError("pengaturan dalam cadangan tidak valid")
    clean_settings = {}
    if "timezone" in settings:
        if settings["timezone"] not in TIMEZONES:
            raise ApiError("zona waktu dalam cadangan tidak valid")
        clean_settings["timezone"] = settings["timezone"]
    if "local_node_name" in settings:
        name = settings["local_node_name"]
        if not isinstance(name, str) or len(name) > 64 \
                or any(ord(c) < 32 for c in name):
            raise ApiError("nama node dalam cadangan tidak valid")
        clean_settings["local_node_name"] = name
    if "https" in settings:
        https = settings["https"]
        if not isinstance(https, dict) \
                or ("enabled" in https and not isinstance(https["enabled"], bool)) \
                or ("port" in https and (type(https["port"]) is not int
                                         or not (1024 <= https["port"] <= 65535))):
            raise ApiError("pengaturan HTTPS dalam cadangan tidak valid")
        clean_settings["https"] = {k: https[k] for k in ("enabled", "port")
                                   if k in https}
    state = {"users": clean_users, "settings": clean_settings}
    return manifest, state, entries

def backup_summary(manifest, state, entries, current_username):
    apps = sorted({n.split("/")[1] for n in entries if n.startswith("apps/")})
    legacy = sorted({n.split("/")[1] for n in entries if n.startswith("legacy-apps/")})
    wallpapers = sorted(n.split("/", 1)[1] for n in entries if n.startswith("wallpapers/"))
    conflicts = [a for a in apps
                 if os.path.isfile(os.path.join(APPS_DIR, a, "docker-compose.yml"))]
    # Restore definisi aplikasi bersifat MERGE, bukan cermin persis:
    # definisi yang ada sekarang tetapi tidak ada di cadangan TETAP
    # dipertahankan. Nyatakan eksplisit + daftarnya (D-04).
    existing = []
    try:
        existing = sorted(
            name for name in os.listdir(APPS_DIR)
            if name != "wallpapers" and os.path.isfile(
                os.path.join(APPS_DIR, name, "docker-compose.yml")))
    except OSError:
        pass
    kept = [a for a in existing if a not in apps]
    return {"abayos_version": manifest.get("abayos_version"),
            "created_at": manifest.get("created_at"),
            "hostname": manifest.get("hostname"),
            "users": sorted(state["users"]),
            "admins": sorted(u for u, r in state["users"].items() if r["role"] == "admin"),
            "apps": apps, "app_conflicts": conflicts,
            "legacy_apps": legacy, "wallpapers": wallpapers,
            "restore_mode": "merge",
            "merge_note": ("user dan pengaturan diganti isi cadangan; "
                           "definisi aplikasi digabung (merge): definisi "
                           "di cadangan menimpa yang senama, definisi "
                           "yang tidak ada di cadangan tetap dipertahankan, "
                           "container dan data aplikasi tidak disentuh"),
            "kept_existing_apps": kept,
            "current_user_in_backup": current_username in state["users"]}

def apply_restore(data, current_username, keep_session_token=None):
    """Terapkan cadangan. User/pengaturan diganti; definisi aplikasi
    di-MERGE (yang tidak ada di cadangan tetap ada, lihat
    backup_summary.restore_mode); node ter-pairing, container, dan
    data aplikasi tidak disentuh. Definisi legacy CasaOS tidak
    ditulis ulang."""
    manifest, restored, entries = _read_backup_zip(data)
    # Cadangan pengaman state sekarang sebelum menimpa apa pun.
    safety_dir = os.path.join(DATA_DIR, "pre-restore")
    os.makedirs(safety_dir, exist_ok=True)
    safety_bytes, _ = build_backup_zip()
    # Nama unik (waktu + acak) dan dibuat eksklusif: dua restore dalam
    # detik yang sama tidak saling menimpa safety backup.
    for _attempt in range(20):
        safety_file = os.path.join(
            safety_dir, "abayos-pre-restore-%s-%s.zip"
            % (time.strftime("%Y%m%d-%H%M%S"), secrets.token_hex(4)))
        try:
            fd = os.open(safety_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            break
        except FileExistsError:
            continue
    else:
        raise RuntimeError("tidak bisa membuat safety backup unik")
    with os.fdopen(fd, "wb") as f:
        f.write(safety_bytes)
    try: os.chmod(safety_file, 0o600)
    except OSError: pass
    # Tulis definisi aplikasi ABAYOS/custom (tanpa start/stop container).
    written_apps = []
    for name in sorted(entries):
        m = re.match(r'^apps/([A-Za-z0-9_.-]+)/(docker-compose\.yml|abayos-app\.json)$', name)
        if not m or m.group(1) in ("wallpapers", ".", ".."):
            continue
        folder = os.path.join(APPS_DIR, m.group(1))
        if os.path.realpath(folder) != os.path.join(os.path.realpath(APPS_DIR), m.group(1)):
            continue
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, m.group(2)), "wb") as f:
            f.write(entries[name])
        if m.group(1) not in written_apps:
            written_apps.append(m.group(1))
    # Tulis wallpaper yang dirujuk user hasil restore (sudah divalidasi
    # strukturnya di _read_backup_zip).
    referenced = {(u.get("wallpaper_upload") or {}).get("file")
                  for u in restored["users"].values()}
    written_wp = []
    for name in sorted(entries):
        if not name.startswith("wallpapers/"):
            continue
        filename = name.split("/", 1)[1]
        if filename not in referenced:
            continue
        ext, _dims = validate_image(entries[name])
        if not ext or not filename.lower().endswith(ext):
            continue
        folder = wallpaper_dir(create=True)
        with open(os.path.join(folder, filename), "wb") as f:
            f.write(entries[name])
        written_wp.append(filename)
    with LOCK:
        STATE["users"] = restored["users"]
        settings = restored.get("settings") or {}
        STATE["settings"] = settings if isinstance(settings, dict) else {}
        global_settings()  # normalisasi zona waktu
        # Restore mengganti hash/role: semua sesi lama dicabut kecuali
        # sesi admin yang melakukan restore bila ia tetap admin di
        # cadangan. Sesi user lain tidak hidup lagi dengan hak baru.
        keep = {}
        current = STATE["users"].get(current_username) or {}
        if keep_session_token and current.get("role") == "admin":
            sess = STATE.get("sessions", {}).get(keep_session_token)
            if sess and sess.get("username") == current_username:
                keep[keep_session_token] = sess
        STATE["sessions"] = keep
        save_state(STATE)
    summary = backup_summary(manifest, restored, entries, current_username)
    summary.update({"restored_apps": written_apps, "restored_wallpapers": written_wp,
                    "safety_backup": safety_file,
                    "relogin_required": current_username not in restored["users"]})
    return summary


# ---------- transfer antar node: salin file & pindah aplikasi (v0.6.0) ----------
# Alur: sumber -> stream tar -> staging sementara di controller -> node
# tujuan mengekstrak ke folder sementara -> digabung ke tujuan akhir.
# Controller yang mengorkestrasi; agent hanya menerima satu perintah
# push/pull lalu mengalirkan data lewat HTTP dengan token agent-nya.
# Integritas dicek SHA-256 di tiap tahap. Hanya admin (ditegakkan di
# route HTTP); path dibatasi /DATA dan /media seperti file manager.
def safe_file_path(path, allow_root=False):
    """Path absolut di dalam /DATA atau /media, atau None bila di luar.

    Symlink di-resolve (realpath) agar tidak bisa keluar dari root.
    allow_root=False menolak root itu sendiri (mis. menyalin /DATA utuh).
    """
    if not path or not isinstance(path, str):
        return None
    real = os.path.realpath(path)
    for root in FILE_ROOTS:
        if real == root:
            return real if allow_root else None
        if real.startswith(root + "/"):
            return real
    return None

def selected_file_path(path):
    """Path item yang DIPILIH user, tanpa me-resolve symlink terakhir.

    Induk path di-resolve dan wajib di dalam /DATA atau /media, tetapi
    nama item dipertahankan persis seperti dipilih: memilih symlink
    menyalin symlink itu dengan namanya sendiri, tidak diam-diam
    berubah jadi nama/isi target (C7). Target symlink boleh menunjuk
    keluar root di tahap ini; aturan salin yang memutuskan symlink
    itu dilewati+dilaporkan, bukan dereference diam-diam.
    """
    if not path or not isinstance(path, str):
        return None
    norm = os.path.normpath(path)
    parent, name = os.path.split(norm)
    if not name or name in (".", ".."):
        return None
    parent_real = os.path.realpath(parent or "/")
    if not any(parent_real == root or parent_real.startswith(root + "/")
               for root in FILE_ROOTS):
        return None
    candidate = os.path.join(parent_real, name)
    if not os.path.lexists(candidate):
        return None
    if not os.path.islink(candidate):
        # Bukan symlink: path hasil resolve tetap wajib di dalam root.
        return safe_file_path(candidate)
    return candidate

def _symlink_skip_reason(link_path, allowed_root):
    """None bila symlink boleh disalin sebagai symlink, selain itu alasan.

    Aturan sama lokal & antar-node (C6/C7): hanya symlink RELATIF yang
    target hasil resolve-nya tetap di dalam allowed_root (folder yang
    disalin; untuk symlink yang dipilih sendiri, folder induknya).
    Symlink absolut dilewati karena di tujuan ia menunjuk balik ke
    sumber/node lain, bukan ke salinannya.
    """
    text = os.readlink(link_path)
    if os.path.isabs(text):
        return "symlink absolut"
    resolved = os.path.realpath(os.path.join(os.path.dirname(link_path), text))
    roots = [allowed_root] if isinstance(allowed_root, str) else list(allowed_root)
    for root in roots:
        root = os.path.realpath(root)
        if resolved == root or resolved.startswith(root + "/"):
            return None
    return "symlink keluar folder"

def list_files_data(path):
    """Isi satu folder di node ini (dipakai file manager antar node)."""
    real = safe_file_path(path, allow_root=True)
    if not real or not os.path.isdir(real):
        raise RuntimeError("folder tidak ditemukan atau tidak diizinkan")
    items = []
    for name in sorted(os.listdir(real)):
        full = os.path.join(real, name)
        try:
            st = os.lstat(full)
            items.append({"name": name, "path": full,
                          "dir": os.path.isdir(full) and not os.path.islink(full),
                          "link": os.path.islink(full),
                          "size": st.st_size, "mtime": int(st.st_mtime)})
        except OSError:
            pass
    parent = os.path.dirname(real)
    if not safe_file_path(parent, allow_root=True):
        parent = None
    return {"path": real, "parent": parent, "items": items, "roots": FILE_ROOTS}

def file_mkdir_data(path):
    if not isinstance(path, str) or not path.strip():
        raise ApiError("path folder baru wajib diisi")
    real = safe_file_path(path)
    if not real:
        raise ApiError("path folder baru harus di dalam /DATA atau /media")
    if os.path.lexists(real):
        raise ConflictError("sudah ada file/folder dengan nama itu")
    try:
        os.makedirs(real)
    except FileExistsError:
        raise ConflictError("sudah ada file/folder dengan nama itu")
    except (NotADirectoryError, PermissionError, OSError):
        raise ApiError("folder tidak bisa dibuat di path itu; "
                       "periksa folder induk dan izinnya")
    return {"ok": True, "path": real}

def _walk_entries(root):
    """(path_penuh, path_relatif, lstat) untuk root dan isinya, terurut.

    Symlink tidak diikuti; folder symlink diperlakukan sebagai satu entri.
    """
    entries = []
    def add(full, rel):
        entries.append((full, rel, os.lstat(full)))
        if os.path.isdir(full) and not os.path.islink(full):
            for name in sorted(os.listdir(full)):
                add(os.path.join(full, name),
                    os.path.join(rel, name) if rel else name)
    add(root, "")
    return entries

def _is_special(st):
    import stat as _stat
    return not (_stat.S_ISREG(st.st_mode) or _stat.S_ISDIR(st.st_mode)
                or _stat.S_ISLNK(st.st_mode))

def path_manifest(path):
    """Ukuran/jumlah file satu file/folder, dengan batas transfer.
    Symlink terpilih dihitung sebagai symlink (nama sendiri, ukuran 0),
    bukan targetnya (C7)."""
    real = selected_file_path(path)
    if not real:
        raise RuntimeError("sumber tidak ditemukan atau tidak diizinkan: %s" % path)
    is_dir = os.path.isdir(real) and not os.path.islink(real)
    total, files, specials = 0, 0, 0
    entries = _walk_entries(real) if is_dir else [(real, "", os.lstat(real))]
    for full, rel, st in entries:
        if _is_special(st):
            specials += 1
            continue
        if os.path.isdir(full) and not os.path.islink(full):
            continue
        files += 1
        total += st.st_size if not os.path.islink(full) else 0
        if files > TRANSFER_MAX_FILES:
            raise RuntimeError("terlalu banyak file (maksimal %d per operasi)"
                               % TRANSFER_MAX_FILES)
        if total > TRANSFER_MAX_BYTES:
            raise RuntimeError("ukuran melebihi batas transfer %d GB per operasi"
                               % (TRANSFER_MAX_BYTES // 1024 ** 3))
    return {"path": real, "name": os.path.basename(real), "dir": is_dir,
            "link": os.path.islink(real),
            "size": total, "files": files, "specials": specials}

class _CountingWriter:
    """Pembungkus fileobj tulis: hitung byte + SHA-256 + progres."""
    def __init__(self, raw, progress=None):
        self.raw, self.progress = raw, progress
        self.bytes = 0
        self.sha = hashlib.sha256()
    def write(self, data):
        self.raw.write(data)
        self.bytes += len(data)
        self.sha.update(data)
        if self.progress:
            self.progress(self.bytes)
        return len(data)
    def flush(self):
        self.raw.flush()
    def writable(self):
        return True
    def seekable(self):
        return False

class _CountingReader:
    """Pembungkus fileobj baca: hitung byte + SHA-256 + progres."""
    def __init__(self, raw, progress=None):
        self.raw, self.progress = raw, progress
        self.bytes = 0
        self.sha = hashlib.sha256()
    def read(self, size=-1):
        data = self.raw.read(size)
        if data:
            self.bytes += len(data)
            self.sha.update(data)
            if self.progress:
                self.progress(self.bytes)
        return data
    def readable(self):
        return True
    def seekable(self):
        return False

def write_tar_stream(roots, out, progress=None):
    """Tulis tar (tanpa kompresi) dari roots=[(path, arcname)] ke out.

    File khusus (socket/fifo/device), symlink absolut, dan symlink
    yang menunjuk keluar folder sumber dilewati dan dilaporkan, tidak
    pernah diikuti. Symlink relatif ke dalam folder disalin sebagai
    symlink dengan nama sendiri (C6/C7, sama dengan salin lokal).
    """
    counter = _CountingWriter(out, progress)
    skipped, files = [], 0
    with tarfile.open(fileobj=counter, mode="w|",
                      format=tarfile.GNU_FORMAT) as tar:
        for root, arcname in roots:
            entries = (_walk_entries(root)
                       if os.path.isdir(root) and not os.path.islink(root)
                       else [(root, "", os.lstat(root))])
            # Root folder: symlink di dalamnya wajib tetap di folder
            # yang disalin (pindah aplikasi: definisi/data). Root
            # symlink tunggal: wajib relatif ke folder induknya.
            allowed_root = [(os.path.dirname(os.path.realpath(r))
                             if os.path.islink(r) else os.path.realpath(r))
                            for r, _arc in roots]
            for full, rel, st in entries:
                arc = arcname if not rel else arcname + "/" + rel.replace(os.sep, "/")
                if _is_special(st):
                    if len(skipped) < 50:
                        skipped.append(full)
                    continue
                if os.path.islink(full):
                    reason = _symlink_skip_reason(full, allowed_root)
                    if reason:
                        if len(skipped) < 50:
                            skipped.append(full + " (" + reason + ")")
                        continue
                info = tar.gettarinfo(full, arc)
                # Setuid/setgid tidak dibawa pindah demi keamanan.
                info.mode = info.mode & 0o777
                if info.isfile():
                    files += 1
                    with open(full, "rb") as fh:
                        tar.addfile(info, fh)
                else:
                    tar.addfile(info)
    return {"bytes": counter.bytes, "sha256": counter.sha.hexdigest(),
            "files": files, "skipped": skipped}

def _apply_meta(path, mode, uid, gid, mtime, is_link=False):
    try:
        os.chown(path, uid, gid, follow_symlinks=False)
    except (OSError, NotImplementedError):
        pass
    if not is_link:
        try:
            os.chmod(path, mode & 0o777)
        except OSError:
            pass
        try:
            os.utime(path, (mtime, mtime))
        except OSError:
            pass

def extract_tar_stream(raw, dest_dir, progress=None):
    """Ekstrak stream tar ke dest_dir dengan validasi path ketat.

    Anggota absolut/.. /device/hardlink dan symlink yang keluar dest_dir
    dilewati+dlaporkan. Kepemilikan (uid/gid), mode, dan mtime dipertahankan
    sebisa mungkin (penting untuk data aplikasi container).
    """
    os.makedirs(dest_dir, exist_ok=True)
    dest_real = os.path.realpath(dest_dir)
    counter = _CountingReader(raw, progress)
    skipped, files, extracted = [], 0, 0
    dir_metas = []
    with tarfile.open(fileobj=counter, mode="r|") as tar:
        for member in tar:
            name = member.name.replace("\\", "/").strip("/")
            parts = [p for p in name.split("/") if p not in ("", ".")]
            if not parts or ".." in parts or os.path.isabs(member.name):
                if len(skipped) < 50:
                    skipped.append(member.name)
                continue
            target = os.path.join(dest_real, *parts)
            parent = os.path.dirname(target)
            # Parent yang sudah jadi symlink tidak boleh mengarahkan keluar.
            if os.path.lexists(parent) and not (
                    os.path.realpath(parent) == dest_real or
                    os.path.realpath(parent).startswith(dest_real + "/")):
                if len(skipped) < 50:
                    skipped.append(member.name)
                continue
            if member.isdir():
                os.makedirs(target, exist_ok=True)
                dir_metas.append((target, member.mode, member.uid,
                                  member.gid, member.mtime))
            elif member.issym():
                link_target = member.linkname
                resolved = os.path.realpath(
                    link_target if os.path.isabs(link_target)
                    else os.path.join(parent, link_target))
                if not (resolved == dest_real or
                        resolved.startswith(dest_real + "/")):
                    if len(skipped) < 50:
                        skipped.append(member.name + " (symlink keluar tujuan)")
                    continue
                os.makedirs(parent, exist_ok=True)
                if os.path.lexists(target):
                    os.remove(target)
                os.symlink(link_target, target)
                _apply_meta(target, member.mode, member.uid, member.gid,
                            member.mtime, is_link=True)
            elif member.isfile():
                extracted += member.size
                if extracted > TRANSFER_MAX_BYTES:
                    raise RuntimeError("isi transfer melebihi batas %d GB"
                                       % (TRANSFER_MAX_BYTES // 1024 ** 3))
                files += 1
                if files > TRANSFER_MAX_FILES:
                    raise RuntimeError("isi transfer melebihi batas %d file"
                                       % TRANSFER_MAX_FILES)
                os.makedirs(parent, exist_ok=True)
                src = tar.extractfile(member)
                with open(target, "wb") as fh:
                    while True:
                        chunk = src.read(TRANSFER_CHUNK)
                        if not chunk:
                            break
                        fh.write(chunk)
                _apply_meta(target, member.mode, member.uid, member.gid,
                            member.mtime)
            else:
                if len(skipped) < 50:
                    skipped.append(member.name)
    for path, mode, uid, gid, mtime in reversed(dir_metas):
        _apply_meta(path, mode, uid, gid, mtime)
    return {"bytes": counter.bytes, "sha256": counter.sha.hexdigest(),
            "files": files, "extracted_bytes": extracted, "skipped": skipped}

class TransferConflictError(RuntimeError):
    def __init__(self, conflicts):
        super().__init__("konflik nama di tujuan: %s"
                         % ", ".join(conflicts[:20]))
        self.conflicts = conflicts

def _unique_name(folder, name):
    stem, ext = os.path.splitext(name)
    if os.path.isdir(os.path.join(folder, name)) and not os.path.islink(
            os.path.join(folder, name)):
        stem, ext = name, ""
    for i in range(1, 10000):
        cand = "%s (%d)%s" % (stem, i, ext)
        if not os.path.lexists(os.path.join(folder, cand)):
            return cand
    raise RuntimeError("tidak bisa membuat nama baru untuk %s" % name)

def _collect_conflicts(temp_item, dest, rel=""):
    if not os.path.lexists(dest):
        return []
    both_dirs = (os.path.isdir(temp_item) and not os.path.islink(temp_item)
                 and os.path.isdir(dest) and not os.path.islink(dest))
    if not both_dirs:
        return [rel or os.path.basename(dest)]
    out = []
    for name in sorted(os.listdir(temp_item)):
        out += _collect_conflicts(os.path.join(temp_item, name),
                                   os.path.join(dest, name),
                                   os.path.join(rel, name) if rel else name)
        if len(out) > 100:
            break
    return out

def _remove_any(path):
    if os.path.isdir(path) and not os.path.islink(path):
        def onexc(func, p, exc):
            try:
                os.chmod(p, 0o700)
                func(p)
            except OSError:
                pass
        try:
            shutil.rmtree(path, onexc=onexc)
        except TypeError:  # Python lama: onerror
            shutil.rmtree(path, onerror=lambda f, p, e: onexc(f, p, e))
    elif os.path.lexists(path):
        os.remove(path)

def merge_item(temp_item, dst_dir, policy, report=None):
    """Gabung satu item hasil ekstrak (di folder sementara) ke dst_dir.

    Kebijakan konflik: fail (batalkan semua bila ada konflik, tanpa
    mengubah tujuan), skip (lewati yang sudah ada), overwrite (timpa),
    rename (simpan utuh dengan nama baru di level teratas).
    """
    if policy not in CONFLICT_POLICIES:
        raise RuntimeError("kebijakan konflik tidak dikenal: %s" % policy)
    if report is None:
        report = {"copied": 0, "skipped": [], "overwritten": [],
                  "renamed_to": None, "conflicts": []}
    os.makedirs(dst_dir, exist_ok=True)
    name = os.path.basename(temp_item)
    dest = os.path.join(dst_dir, name)
    if policy == "rename" and os.path.lexists(dest):
        dest = os.path.join(dst_dir, _unique_name(dst_dir, name))
        shutil.move(temp_item, dest)
        report["renamed_to"] = dest
        report["copied"] += 1
        return report
    if policy == "fail":
        conflicts = _collect_conflicts(temp_item, dest)
        if conflicts:
            report["conflicts"] = conflicts[:100]
            raise TransferConflictError(conflicts)
    _merge_into(temp_item, dest, policy, report, name)
    return report

def _merge_into(temp_item, dest, policy, report, rel):
    if not os.path.lexists(dest):
        shutil.move(temp_item, dest)
        report["copied"] += 1
        return
    both_dirs = (os.path.isdir(temp_item) and not os.path.islink(temp_item)
                 and os.path.isdir(dest) and not os.path.islink(dest))
    if both_dirs:
        for name in sorted(os.listdir(temp_item)):
            _merge_into(os.path.join(temp_item, name),
                        os.path.join(dest, name), policy, report,
                        os.path.join(rel, name))
        try:
            os.rmdir(temp_item)
        except OSError:
            pass
        return
    if policy == "skip":
        if len(report["skipped"]) < 100:
            report["skipped"].append(rel)
        _remove_any(temp_item)
        return
    # overwrite (dan fail yang lolos cek konflik tidak sampai sini)
    _remove_any(dest)
    shutil.move(temp_item, dest)
    report["copied"] += 1
    if len(report["overwritten"]) < 100:
        report["overwritten"].append(rel)

def _temp_dir_in(parent, prefix):
    os.makedirs(parent, exist_ok=True)
    path = os.path.join(parent, prefix + secrets.token_hex(6))
    os.makedirs(path)
    return path

def _agent_transfer_url(transfer_id, action):
    if not AGENT_CONTROLLER or not AGENT_TOKEN:
        raise RuntimeError("transfer hanya bisa dijalankan agent node; "
                           "node ini bukan agent atau belum terdaftar")
    if not re.match(r'^[0-9a-f]{32}$', transfer_id or ""):
        raise RuntimeError("transfer_id tidak valid")
    return "%s/api/transfer/%s/%s" % (AGENT_CONTROLLER, transfer_id, action)

def agent_transfer_push(payload):
    """Agent: alirkan tar dari folder sumber ke staging controller."""
    transfer_id = payload["transfer_id"]
    url = _agent_transfer_url(transfer_id, "upload")
    roots = []
    for item in payload.get("roots") or []:
        real = selected_file_path(item.get("path"))
        if not real:
            raise RuntimeError("sumber transfer tidak ditemukan/diizinkan: %s"
                               % item.get("path"))
        arc = str(item.get("arcname") or os.path.basename(real))
        if "/" in arc or arc in ("", ".", ".."):
            raise RuntimeError("arcname transfer tidak valid")
        roots.append((real, arc))
    if not roots:
        raise RuntimeError("tidak ada sumber transfer")
    read_fd, write_fd = os.pipe()
    result = {}
    def produce():
        try:
            with os.fdopen(write_fd, "wb") as out:
                result.update(write_tar_stream(roots, out))
        except Exception as e:  # diteruskan ke thread utama di bawah
            result["error"] = str(e)
    thread = threading.Thread(target=produce, daemon=True)
    thread.start()
    def chunks():
        with os.fdopen(read_fd, "rb") as pipe:
            while True:
                data = pipe.read(TRANSFER_CHUNK)
                if not data:
                    break
                yield data
    parsed = urllib.parse.urlparse(url)
    conn_cls = (http.client.HTTPSConnection if parsed.scheme == "https"
                else http.client.HTTPConnection)
    conn = conn_cls(parsed.hostname, parsed.port, timeout=120)
    try:
        conn.request("POST", parsed.path, body=chunks(), encode_chunked=True,
                     headers={"X-Agent-Token": AGENT_TOKEN,
                              "Content-Type": "application/octet-stream"})
        resp = conn.getresponse()
        body = resp.read().decode(errors="ignore")
        if resp.status != 200:
            raise RuntimeError("controller menolak upload transfer (HTTP %d): %s"
                               % (resp.status, body[:300]))
        server = json.loads(body or "{}")
    finally:
        conn.close()
        thread.join(30)
    if result.get("error"):
        raise RuntimeError("gagal membaca sumber transfer: " + result["error"])
    if server.get("sha256") != result.get("sha256"):
        raise RuntimeError("SHA-256 transfer tidak cocok dengan controller")
    result["server_bytes"] = server.get("bytes")
    return result

def agent_transfer_download(transfer_id, temp_dir, progress=None):
    """Agent: unduh staging dari controller dan ekstrak ke temp_dir."""
    url = _agent_transfer_url(transfer_id, "download")
    req = urllib.request.Request(url, headers={"X-Agent-Token": AGENT_TOKEN})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return extract_tar_stream(resp, temp_dir, progress)

def file_receive(payload):
    """Node tujuan: terima salinan file/folder dan gabung ke dst_dir."""
    dst_dir = safe_file_path(payload.get("dst_dir"), allow_root=True)
    if not dst_dir:
        raise RuntimeError("folder tujuan harus di dalam /DATA atau /media")
    item_name = str(payload.get("item_name") or "")
    if not item_name or "/" in item_name or item_name in (".", ".."):
        raise RuntimeError("nama item tujuan tidak valid")
    policy = payload.get("policy") or "fail"
    temp = _temp_dir_in(dst_dir, ".abayos-transfer-")
    try:
        got = agent_transfer_download(payload["transfer_id"], temp)
        item = os.path.join(temp, item_name)
        if not os.path.lexists(item):
            if got["skipped"]:
                # Item terpilih sendiri dilewati (symlink absolut/keluar
                # atau file khusus): laporkan, jangan gagalkan job.
                return {"copied": 0, "skipped": [], "overwritten": [],
                        "renamed_to": None, "conflicts": [],
                        "sha256": got["sha256"], "bytes": got["bytes"],
                        "files": got["files"],
                        "skipped_special": got["skipped"]}
            raise RuntimeError("item %s tidak ada di dalam transfer" % item_name)
        try:
            report = merge_item(item, dst_dir, policy)
        except TransferConflictError as e:
            # Daftar konflik harus sampai ke UI, bukan hanya pesan error:
            # kembalikan sebagai hasil terstruktur untuk controller.
            return {"conflict_error": True, "conflicts": e.conflicts,
                    "error": str(e), "sha256": got["sha256"],
                    "bytes": got["bytes"], "files": got["files"],
                    "skipped_special": got["skipped"]}
        report.update({"sha256": got["sha256"], "bytes": got["bytes"],
                       "files": got["files"], "skipped_special": got["skipped"]})
        return report
    finally:
        _remove_any(temp)

# ---------- pindah aplikasi antar node ----------
def move_plan(group_id):
    """Rencana + kelayakan pindah satu aplikasi dari node ini.

    Hanya aplikasi managed/custom ABAYOS yang definisi dan folder datanya
    teridentifikasi aman. CasaOS/legacy, named volume, mount eksternal
    (mis. library di HDD), dan fitur compose berbahaya ditolak dengan
    alasan yang bisa ditampilkan ke admin.
    """
    app = next((a for a in docker_apps() if a["id"] == group_id), None)
    if not app:
        raise NotFoundError("aplikasi tidak ditemukan di node ini")
    plan = {"group_id": app["id"], "app_id": app["app_id"],
            "title": app["title"], "managed_by": app["managed_by"],
            "project": app.get("project") or "",
            "containers": [{"name": c["name"], "service": c.get("service") or c["name"],
                            "running": c["running"], "image": c["image"]}
                           for c in app["containers"]],
            "ports": app.get("ports") or [], "eligible": False,
            "reason": None, "reason_detail": "", "warnings": []}
    if app["managed_by"] == "casaos":
        plan["reason"] = "casaos"
        plan["reason_detail"] = ("aplikasi CasaOS tidak dipindah dari ABAYOS "
                                 "agar definisinya tidak bentrok dengan CasaOS")
        return plan
    if app["managed_by"] != "abayos":
        plan["reason"] = "legacy"
        plan["reason_detail"] = ("aplikasi legacy/manual tidak dipindah dari "
                                 "ABAYOS karena definisi dan folder datanya "
                                 "tidak dikelola ABAYOS")
        return plan
    files, workdir = app_compose(app)
    if not files or not workdir:
        plan["reason"] = "no_compose"
        plan["reason_detail"] = "file compose aplikasi tidak ditemukan"
        return plan
    workdir = os.path.realpath(workdir)
    apps_real = os.path.realpath(APPS_DIR)
    if os.path.dirname(workdir) != apps_real:
        plan["reason"] = "definition_outside"
        plan["reason_detail"] = ("folder definisi %s tidak berada di folder "
                                 "aplikasi ABAYOS node ini" % workdir)
        return plan
    folder = os.path.basename(workdir)
    if folder.lower() in PROTECTED_DATA or folder == "wallpapers":
        plan["reason"] = "protected"
        plan["reason_detail"] = "folder aplikasi ini terlindungi"
        return plan
    try:
        with open(files[0], errors="ignore") as fh:
            doc = yaml.safe_load(fh.read())
        if not isinstance(doc, dict) or not isinstance(doc.get("services"), dict):
            raise RuntimeError("format compose tidak dikenal")
    except Exception as e:
        plan["reason"] = "compose_unreadable"
        plan["reason_detail"] = str(e)[:300]
        return plan
    services = doc["services"]
    for c in plan["containers"]:
        if c["service"] not in services:
            plan["reason"] = "service_missing"
            plan["reason_detail"] = ("service %s tidak ada di file compose"
                                     % c["service"])
            return plan
    problems = []
    if "include" in doc:
        problems.append("include")
    top_volumes = doc.get("volumes") or {}
    if isinstance(top_volumes, dict) and top_volumes:
        problems.append("named volume di level atas compose")
    sources, named = [], []
    for svc_name, svc in services.items():
        if not isinstance(svc, dict):
            problems.append("service %s bukan mapping" % svc_name)
            continue
        for key in ("build", "extends", "env_file", "devices"):
            if svc.get(key):
                problems.append("%s: %s" % (svc_name, key))
        if svc.get("privileged"):
            problems.append("%s: privileged" % svc_name)
        for key in ("network_mode", "pid", "ipc"):
            mode = str(svc.get(key) or "")
            if mode == "host" or mode.startswith("container:"):
                problems.append("%s: %s=%s" % (svc_name, key, mode))
        caps = {str(c).upper() for c in (svc.get("cap_add") or [])}
        if caps & DANGEROUS_CAPS:
            problems.append("%s: capability %s"
                            % (svc_name, ", ".join(sorted(caps & DANGEROUS_CAPS))))
        for vol in svc.get("volumes") or []:
            src = _volume_source(vol, workdir)
            if src:
                if src not in sources:
                    sources.append(src)
            else:
                # Named/anonim volume: datanya di dalam Docker, bukan folder.
                named.append(str(vol.get("source") or vol.get("target") or vol)
                             if isinstance(vol, dict) else str(vol))
    if problems:
        plan["reason"] = "unsupported_feature"
        plan["reason_detail"] = "; ".join(problems[:10])
        return plan
    if named:
        plan["reason"] = "named_volume"
        plan["reason_detail"] = ("memakai named/anonim volume Docker (%s); "
                                 "datanya bukan folder yang bisa dipindah aman"
                                 % ", ".join(named[:5]))
        return plan
    meta, _ = _app_meta(app)
    storage = meta.get("storage_path")
    storage = os.path.realpath(storage) if storage else None
    root, movable, _reason = _editable_data(app, doc, workdir)
    data_separate, external = None, []
    for src in sources:
        if src == workdir or src.startswith(workdir + "/"):
            continue
        if storage and (src == storage or src.startswith(storage + "/")):
            if storage == workdir or storage.startswith(workdir + "/"):
                continue
            data_separate = storage
            continue
        if root and (src == root or src.startswith(root + "/")):
            if root == workdir or root.startswith(workdir + "/"):
                continue
            data_separate = root
            continue
        external.append(src)
    if external:
        plan["reason"] = "external_mount"
        plan["reason_detail"] = ("memakai folder di luar folder aplikasi/data "
                                 "teridentifikasi (%s); folder itu mungkin tidak "
                                 "ada di node tujuan" % ", ".join(external[:5]))
        return plan
    if data_separate:
        if not (data_separate.startswith("/DATA/")
                and data_separate not in FILE_ROOTS):
            plan["reason"] = "data_outside_data"
            plan["reason_detail"] = ("folder data %s tidak berada di /DATA "
                                     "(mis. di HDD /media), jadi tidak dipindah "
                                     "otomatis" % data_separate)
            return plan
        if data_separate.startswith(apps_real + "/"):
            plan["reason"] = "data_in_other_app"
            plan["reason_detail"] = ("folder data %s berada di folder aplikasi "
                                     "ABAYOS lain" % data_separate)
            return plan
        m = re.match(r"^/DATA/AppData/([^/]+)(/|$)", data_separate)
        if m and m.group(1).lower() in PROTECTED_DATA:
            plan["reason"] = "protected"
            plan["reason_detail"] = "folder data ini terlindungi"
            return plan
        if workdir.startswith(data_separate + "/"):
            plan["reason"] = "scattered_data"
            plan["reason_detail"] = "folder data memuat folder definisi aplikasi"
            return plan
    if not sources:
        plan["warnings"].append(
            "aplikasi ini tidak memakai folder data; data yang tersimpan di "
            "dalam container (writable layer) tidak ikut pindah")
    roots = [workdir] + ([data_separate] if data_separate else [])
    unsafe_links, total, file_count = [], 0, 0
    for root_path in roots:
        for full, rel, st in _walk_entries(root_path):
            if os.path.islink(full) and _symlink_skip_reason(full, roots):
                if len(unsafe_links) < 10:
                    unsafe_links.append(full)
            elif not _is_special(st) and not (
                    os.path.isdir(full) and not os.path.islink(full)):
                file_count += 1
                total += st.st_size
    if unsafe_links:
        plan["reason"] = "unsafe_symlink"
        plan["reason_detail"] = ("ada symlink menunjuk keluar folder aplikasi/"
                                 "data (%s)" % ", ".join(unsafe_links[:5]))
        return plan
    if total > TRANSFER_MAX_BYTES or file_count > TRANSFER_MAX_FILES:
        plan["reason"] = "too_large"
        plan["reason_detail"] = ("ukuran/jumlah file melebihi batas transfer "
                                 "(%d GB / %d file)"
                                 % (TRANSFER_MAX_BYTES // 1024 ** 3,
                                    TRANSFER_MAX_FILES))
        return plan
    plan.update({"eligible": True, "folder": folder, "workdir": workdir,
                 "data_separate": data_separate, "storage_path": storage,
                 "total_size": total, "file_count": file_count,
                 "compose_ports": _compose_port_entries(doc)})
    return plan

def move_dest_check(payload):
    """Cek node tujuan sebelum pindah: konflik nama/port, disk, RAM."""
    folder = str(payload.get("folder") or "")
    if not re.match(r'^[A-Za-z0-9_.-]+$', folder):
        raise RuntimeError("nama folder aplikasi tidak valid")
    conflicts = []
    dest_workdir = os.path.join(APPS_DIR, folder)
    if os.path.isdir(dest_workdir) and os.listdir(dest_workdir):
        conflicts.append("folder aplikasi %s sudah ada dan berisi di node tujuan"
                         % dest_workdir)
    elif os.path.lexists(dest_workdir) and not os.path.isdir(dest_workdir):
        conflicts.append("%s sudah ada sebagai file di node tujuan" % dest_workdir)
    project = payload.get("project") or ""
    names = set(payload.get("container_names") or [])
    for app in docker_apps():
        if project and app.get("project") == project:
            conflicts.append("aplikasi dengan project %s sudah ada di node tujuan"
                             % project)
        for c in app["containers"]:
            if c["name"] in names:
                conflicts.append("container %s sudah ada di node tujuan" % c["name"])
    data_separate = payload.get("data_separate")
    if data_separate:
        real = safe_file_path(data_separate)
        if not real or not real.startswith("/DATA/"):
            conflicts.append("folder data tujuan %s tidak diizinkan" % data_separate)
        elif os.path.isdir(real) and os.listdir(real):
            conflicts.append("folder data %s sudah ada dan berisi di node tujuan"
                             % real)
        elif os.path.lexists(real) and not os.path.isdir(real):
            conflicts.append("%s sudah ada sebagai file di node tujuan" % real)
    def free_of(path):
        probe = path
        while probe and not os.path.isdir(probe):
            probe = os.path.dirname(probe)
        try:
            return shutil.disk_usage(probe or "/").free
        except OSError:
            return 0
    total = int(payload.get("total_size") or 0)
    disk_free = free_of(APPS_DIR)
    if data_separate:
        disk_free = min(disk_free, free_of(os.path.dirname(data_separate)))
    if total and disk_free < int(total * 1.1) + 10 * 1024 * 1024:
        conflicts.append("ruang disk node tujuan tidak cukup untuk data aplikasi")
    m = metrics(cpu_update=False)  # hanya RAM; jangan reset baseline CPU
    return {"ok": not conflicts, "conflicts": conflicts,
            "disk_free": disk_free, "ram": m.get("ram")}

def _rewrite_moved_compose(doc, plan, dest_workdir):
    """Sesuaikan path definisi dan geser port bentrok di node tujuan."""
    src_workdir = plan["workdir"]
    def remap_text(value):
        if isinstance(value, str):
            if value == src_workdir:
                return dest_workdir
            if value.startswith(src_workdir + "/"):
                return dest_workdir + value[len(src_workdir):]
            return value
        if isinstance(value, dict):
            return {k: remap_text(v) for k, v in value.items()}
        if isinstance(value, list):
            return [remap_text(v) for v in value]
        return value
    doc = remap_text(doc)
    used, assigned, assigned_keys, final_ports, shifted = used_port_keys(), [], set(), [], []
    for svc_name, svc in (doc.get("services") or {}).items():
        if not isinstance(svc, dict):
            continue
        labels = svc.get("labels") or {}
        if isinstance(labels, list):
            labels = dict(x.split("=", 1) for x in labels if "=" in x)
        labels.update({"abayos.managed": "1", "abayos.app": plan["app_id"]})
        svc["labels"] = labels
        svc["restart"] = svc.get("restart") or "unless-stopped"
        new_ports = []
        for host, target, proto, host_ip in _custom_port_entries(svc):
            if target is None:
                continue
            final = host
            if final is None or (final, proto) in used \
                    or (final, proto) in assigned_keys:
                final = free_port(9000 + len(assigned), proto, host_ip,
                                  reserved=assigned_keys)
                if host is not None:
                    shifted.append({"service": svc_name, "from": host, "to": final})
            assigned.append(final); assigned_keys.add((final, proto))
            final_ports.append({"service": svc_name, "host": final,
                                "container": target, "protocol": proto,
                                "host_ip": host_ip})
            new_ports.append(_format_port(final, target, proto, host_ip))
        if new_ports:
            svc["ports"] = new_ports
    xc = doc.get("x-casaos")
    if isinstance(xc, dict) and final_ports:
        xc["port_map"] = str(final_ports[0]["host"])
    return doc, final_ports, shifted

def install_moved_app(temp_root, plan):
    """Pasang aplikasi hasil pindahan dari temp_root di node ini.

    temp_root berisi __definition__/ dan opsional __data__/. Bila gagal
    jalan, semua yang baru dibuat di node ini dibersihkan (rollback
    tujuan) dan error dilempar agar controller menyalakan asal lagi.
    """
    if yaml is None:
        raise RuntimeError("PyYAML tidak tersedia di node ini")
    folder = plan["folder"]
    if not re.match(r'^[A-Za-z0-9_.-]+$', folder or ""):
        raise RuntimeError("nama folder aplikasi tidak valid")
    definition_src = os.path.join(temp_root, "__definition__")
    if not os.path.isfile(os.path.join(definition_src, "docker-compose.yml")):
        raise RuntimeError("definisi aplikasi tidak ada di dalam transfer")
    dest_workdir = os.path.join(APPS_DIR, folder)
    data_separate = plan.get("data_separate")
    check = move_dest_check({"folder": folder, "project": plan.get("project"),
                             "container_names": [c["name"] for c in plan["containers"]],
                             "data_separate": data_separate,
                             "total_size": plan.get("total_size")})
    if not check["ok"]:
        raise RuntimeError("; ".join(check["conflicts"]))
    placed_data = False
    try:
        if os.path.isdir(dest_workdir) and not os.listdir(dest_workdir):
            os.rmdir(dest_workdir)
        os.makedirs(APPS_DIR, exist_ok=True)
        shutil.move(definition_src, dest_workdir)
        if data_separate:
            data_src = os.path.join(temp_root, "__data__")
            if not os.path.isdir(data_src):
                raise RuntimeError("folder data tidak ada di dalam transfer")
            if os.path.isdir(data_separate) and not os.listdir(data_separate):
                os.rmdir(data_separate)
            os.makedirs(os.path.dirname(data_separate), exist_ok=True)
            shutil.move(data_src, data_separate)
            placed_data = True
        compose_file = os.path.join(dest_workdir, "docker-compose.yml")
        with open(compose_file, errors="ignore") as fh:
            doc = yaml.safe_load(fh.read())
        if not isinstance(doc, dict) or not isinstance(doc.get("services"), dict):
            raise RuntimeError("format compose hasil pindahan tidak dikenal")
        doc, final_ports, shifted = _rewrite_moved_compose(doc, plan, dest_workdir)
        tmp_file = compose_file + ".abayos-tmp"
        with open(tmp_file, "w") as fh:
            fh.write(yaml.safe_dump(doc, sort_keys=False))
        os.replace(tmp_file, compose_file)
        meta_file = os.path.join(dest_workdir, "abayos-app.json")
        try:
            with open(meta_file) as fh:
                meta = json.load(fh)
        except Exception:
            meta = {}
        storage = meta.get("storage_path") or plan.get("storage_path")
        if storage and (storage == plan["workdir"]
                        or storage.startswith(plan["workdir"] + "/")):
            meta["storage_path"] = dest_workdir + storage[len(plan["workdir"]):]
        elif storage:
            meta["storage_path"] = storage
        meta["moved_at"] = now()
        with open(meta_file, "w") as fh:
            json.dump(meta, fh)
        # Buat container per service; yang sengaja berhenti tetap berhenti.
        ordered = sorted(plan["containers"],
                         key=lambda c: (container_role(
                             {"name": c["name"], "service": c["service"],
                              "image": c.get("image", ""),
                              "is_main": False}), c["service"]))
        seen = set()
        for c in ordered:
            if c["service"] in seen:
                continue
            seen.add(c["service"])
            cmd = ["docker", "compose", "-p", plan["project"],
                   "-f", compose_file, "up", "-d", "--no-deps"]
            if not c["running"]:
                cmd.append("--no-start")
            cmd.append(c["service"])
            rc, out = run(cmd, timeout=900, cwd=dest_workdir)
            if rc != 0:
                raise RuntimeError("gagal menjalankan %s di node tujuan: %s"
                                   % (c["service"], out[-1000:]))
        _verify_containers([(c, c["service"]) for c in plan["containers"]],
                           timeout_s=90)
    except Exception:
        # Rollback tujuan: hapus container + folder yang baru dibuat saja.
        try:
            run(["docker", "compose", "-p", plan["project"], "down"],
                timeout=300,
                cwd=dest_workdir if os.path.isdir(dest_workdir) else None)
        except Exception:
            pass
        names = [c["name"] for c in plan["containers"]]
        rc, out = run(["docker", "ps", "-a", "--format", "{{.Names}}"], 30)
        todo = [n for n in names if n in set(out.split())]
        if todo:
            run(["docker", "rm", "-f"] + todo, timeout=300)
        if os.path.isdir(dest_workdir):
            _remove_any(dest_workdir)
        if placed_data and data_separate and os.path.isdir(data_separate):
            _remove_any(data_separate)
        raise
    return {"dest_workdir": dest_workdir, "dest_data": data_separate,
            "ports": final_ports, "shifted_ports": shifted,
            "port": final_ports[0]["host"] if final_ports else None}

def move_receive(payload):
    """Node tujuan (agent): unduh transfer lalu pasang aplikasinya."""
    plan = payload["plan"]
    temp = _temp_dir_in(APPS_DIR, ".abayos-move-")
    try:
        got = agent_transfer_download(payload["transfer_id"], temp)
        result = install_moved_app(temp, plan)
        result.update({"sha256": got["sha256"], "bytes": got["bytes"],
                       "skipped_special": got["skipped"]})
        return result
    finally:
        _remove_any(temp)

def move_delete_source(group_id):
    """Hapus aplikasi dari node asal setelah tujuan terverifikasi jalan."""
    plan = move_plan(group_id)
    if not plan["eligible"]:
        raise RuntimeError("aplikasi tidak lagi memenuhi syarat hapus asal: %s"
                           % (plan["reason_detail"] or plan["reason"]))
    workdir = plan["workdir"]
    rc, out = run(["docker", "compose", "-p", plan["project"], "down"],
                  timeout=300, cwd=workdir if os.path.isdir(workdir) else None)
    names = [c["name"] for c in plan["containers"]]
    rc2, out2 = run(["docker", "ps", "-a", "--format", "{{.Names}}"], 30)
    todo = [n for n in names if n in set(out2.split())]
    if todo:
        run(["docker", "rm", "-f"] + todo, timeout=300)
    rc3, out3 = run(["docker", "ps", "-a", "--format", "{{.Names}}"], 30)
    still = [n for n in names if n in set(out3.split())]
    if still:
        raise RuntimeError("gagal menghapus container asal: %s" % ", ".join(still))
    if plan.get("project"):
        rc4, nets = run(["docker", "network", "ls", "--filter",
                         "label=com.docker.compose.project=" + plan["project"],
                         "--format", "{{.Name}}"], 30)
        for net in nets.strip().split("\n"):
            if net.strip() and net.strip() not in ("bridge", "host", "none"):
                run(["docker", "network", "rm", net.strip()], 60)
    deleted = []
    for path in [workdir, plan.get("data_separate")]:
        if path and os.path.isdir(path):
            _remove_any(path)
            deleted.append(path)
    return {"deleted_paths": deleted, "removed_containers": names}

def execute_command(cmd):
    t, p = cmd.get("type"), cmd.get("payload") or {}
    if not isinstance(p, dict):
        raise ApiError("payload perintah tidak valid")
    # Perintah kedaluwarsa tidak dieksekusi, walau baru diambil agent
    # setelah reconnect.
    expires = cmd.get("expires_at")
    if expires and now() > expires:
        raise ApiError("perintah sudah kedaluwarsa dan dibatalkan", 410)
    if t == "install":
        return do_install(p.get("app_id"), p.get("compose") or "",
                          p.get("storage_path") or "", title=p.get("title"),
                          icon=p.get("icon"), force=bool(p.get("force")),
                          actor_admin=bool(p.get("_actor_admin")),
                          storage_mode=p.get("storage_mode") or "auto")
    if t == "uninstall": return do_uninstall(p.get("app_id"), p.get("group_id"), bool(p.get("delete_data")))
    if t == "action": return container_action(p.get("container"), p.get("action"))
    if t == "logs": return container_logs(p.get("container"))
    if t == "group_action": return group_action(p.get("containers"), p.get("action"))
    if t == "group_logs": return group_logs(p.get("containers"))
    if t == "check_updates": return do_check_updates(p.get("group_id"))
    if t == "update_app": return do_update_app(p.get("group_id"))
    if t == "app_detail": return app_detail_info(p.get("group_id"))
    if t == "edit_app": return do_edit_app(p.get("group_id"), p)
    if t == "custom_install": return do_custom_install(p)
    if t == "disk_eject": return eject_disk(p.get("path") or "")
    if t == "network_status": return network_status()
    if t == "network_summary": return network_summary()
    if t == "network_scan": return wifi_scan()
    if t == "network_connect":
        return wifi_connect(p.get("ssid"), p.get("password"))
    if t == "network_disconnect": return wifi_disconnect()
    if t == "network_radio": return wifi_radio(p.get("enabled"))
    if t == "network_ap": return ap_toggle(p.get("enabled"))
    if t == "network_ap_config":
        return ap_configure(p.get("ssid"), p.get("security"),
                            p.get("password"))
    if t == "file_list": return list_files_data(p.get("path") or "/DATA")
    if t == "file_mkdir": return file_mkdir_data(p.get("path") or "")
    if t == "file_manifest": return path_manifest(p.get("path") or "")
    if t == "transfer_push": return agent_transfer_push(p)
    if t == "file_receive": return file_receive(p)
    if t == "move_plan": return move_plan(p.get("group_id"))
    if t == "move_dest_check": return move_dest_check(p)
    if t == "move_receive": return move_receive(p)
    if t == "move_delete": return move_delete_source(p.get("group_id"))
    raise RuntimeError("perintah tidak dikenal: " + str(t))

# ---------- controller helpers ----------
def local_node():
    return {"id": "local", "name": local_node_name(), "hostname": socket.gethostname(),
            "address": local_node_address(),
            "online": True, "metrics": metrics(cpu_update=False), "apps": docker_apps(),
            "last_seen": now(), "role": "controller"}

def normalize_apps(apps):
    """Agent lama mengirim satu entri per container; bungkus jadi grup satu container."""
    out = []
    for a in apps or []:
        if not isinstance(a, dict):
            continue
        if a.get("containers"):
            out.append(a); continue
        a = dict(a)
        a["containers"] = [{"name": a.get("name", ""), "image": a.get("image", ""), "status": a.get("status", ""),
                            "running": a.get("running", False), "ports": a.get("ports", []),
                            "service": "", "is_main": True}]
        a["id"] = a.get("id") or ("container:" + str(a.get("name", "")))
        a["container_count"] = 1
        a["running_count"] = 1 if a.get("running") else 0
        a["state"] = "running" if a.get("running") else "stopped"
        a["main_running"] = a.get("running", False)
        out.append(a)
    return out

def all_nodes():
    nodes = [local_node()]
    with LOCK:
        for nid, n in STATE["nodes"].items():
            nodes.append({"id": nid, "name": n["name"], "online": now() - n.get("last_seen", 0) < 30,
                          "metrics": n.get("metrics"), "apps": normalize_apps(n.get("apps", [])),
                          "address": n.get("address"),
                          "last_seen": n.get("last_seen"), "role": "agent", "hostname": n.get("hostname")})
        updates = dict(STATE.get("updates") or {})
    for node in nodes:
        for app in node.get("apps") or []:
            info = updates.get(node["id"] + "|" + app["id"])
            if info: app["update"] = info
    return nodes

def store_update_results(node_id, result):
    """Simpan hasil cek update per aplikasi agar badge bertahan refresh."""
    if not isinstance(result, dict) or not isinstance(result.get("apps"), dict):
        return
    with LOCK:
        store = STATE.setdefault("updates", {})
        for group_id, info in result["apps"].items():
            store[node_id + "|" + group_id] = info
        save_state(STATE)

def nodes_metrics(cpu_update=True):
    """Metrics saja (tanpa docker_apps yang ~1 dtk) untuk polling live 2 detik.
    cpu_update=False untuk pembaca sesekali (placement) agar baseline
    persen CPU milik polling tidak ter-reset (A18)."""
    out = [{"id": "local", "name": local_node_name(), "hostname": socket.gethostname(),
            "address": local_node_address(),
            "online": True, "metrics": metrics(cpu_update=cpu_update),
            "last_seen": now(), "role": "controller"}]
    with LOCK:
        for nid, n in STATE["nodes"].items():
            out.append({"id": nid, "name": n["name"],
                        "online": now() - n.get("last_seen", 0) < 30,
                        "metrics": n.get("metrics"), "last_seen": n.get("last_seen"),
                        "address": n.get("address"),
                        "role": "agent", "hostname": n.get("hostname")})
    return out

def placement_info(nodes, exclude=None):
    """Saran penempatan berdasarkan RAM bebas tiap node online."""
    entries = []
    for n in nodes or []:
        ram = ((n.get("metrics") or {}).get("ram") or {})
        total = int(ram.get("total") or 0)
        available = int(ram.get("available") or 0)
        entries.append({
            "id": n["id"], "name": n.get("name") or n["id"],
            "online": bool(n.get("online")),
            "ram_total": total, "ram_available": available,
            "ram_free_percent": round(100.0 * available / total, 1) if total else 0,
            "recommended": False})
    candidates = [e for e in entries
                  if e["online"] and e["id"] != exclude and e["ram_total"]]
    recommended = None
    if candidates:
        recommended = max(candidates,
                          key=lambda e: (e["ram_available"],
                                         e["ram_free_percent"]))
        recommended["recommended"] = True
    return {"recommended_node_id": recommended["id"] if recommended else None,
            "reason": "most_free_ram" if recommended else "no_online_node",
            "nodes": entries}

def pick_node(nodes):
    info = placement_info(nodes)
    if not info["recommended_node_id"]:
        return None
    return next((n for n in nodes if n["id"] == info["recommended_node_id"]),
                None)

# Umur perintah agent per tipe: perintah yang belum diambil/dijalankan
# sampai batas ini dibatalkan, bukan dieksekusi saat node reconnect.
COMMAND_TTL = {
    "install": 4 * 3600, "custom_install": 4 * 3600, "update_app": 4 * 3600,
    "uninstall": 3600, "edit_app": 3600, "check_updates": 1800,
    "action": 600, "group_action": 600, "logs": 600, "group_logs": 600,
    "app_detail": 600, "disk_eject": 600,
    "network_status": 180, "network_summary": 120, "network_scan": 240,
    "network_connect": 360, "network_disconnect": 180,
    "network_radio": 180, "network_ap": 240, "network_ap_config": 240,
}

def _prune_jobs_and_commands():
    """Bersihkan job/perintah lama; perintah kedaluwarsa dibatalkan."""
    cutoff = now() - 3600
    for job_id in [k for k, v in list(JOBS.items())
                   if v.get("status") in ("done", "error")
                   and v.get("created", 0) < cutoff]:
        JOBS.pop(job_id, None)
    with LOCK:
        changed = False
        for key, cmd in list(STATE.get("commands", {}).items()):
            if cmd.get("status") in ("queued", "running") and \
                    cmd.get("expires_at") and now() > cmd["expires_at"]:
                cmd.update(status="error",
                           error="perintah sudah kedaluwarsa dan dibatalkan",
                           error_status=410)
                changed = True
            if cmd.get("status") in ("done", "error", "cancelled") \
                    and cmd.get("created", 0) < cutoff:
                STATE["commands"].pop(key, None)
                changed = True
        if changed:
            save_state(STATE)

def _error_status(exc):
    if isinstance(exc, ApiError):
        return exc.status
    return 500

def dispatch(node_id, cmd_type, payload, wait=False, on_done=None,
             owner=None, permission=None, ttl=None, sensitive=False):
    """Jalankan perintah di node; job terikat pemilik + izin pembuatnya."""
    _prune_jobs_and_commands()
    job_id = secrets.token_hex(8)
    expires_at = now() + (ttl or COMMAND_TTL.get(cmd_type, 3600))
    JOBS[job_id] = {"id": job_id, "status": "running", "node": node_id,
                    "type": cmd_type, "created": now(),
                    "owner": owner, "permission": permission}
    if node_id == "local":
        def work():
            try:
                result = execute_command({"type": cmd_type, "payload": payload,
                                          "expires_at": expires_at})
                JOBS[job_id].update(status="done", result=result)
                if on_done:
                    try: on_done(result)
                    except Exception: pass
            except Exception as e:
                JOBS[job_id].update(status="error", error=str(e),
                                    error_status=_error_status(e))
        th = threading.Thread(target=work, daemon=True); th.start()
        if wait: th.join(1200)
    else:
        with LOCK:
            if sensitive:
                SENSITIVE_PAYLOADS[job_id] = payload
            STATE["commands"][job_id] = {
                "id": job_id, "node": node_id, "type": cmd_type,
                "payload": {} if sensitive else payload,
                "status": "queued", "created": now(),
                "expires_at": expires_at, "owner": owner,
                "permission": permission}
            save_state(STATE)
        def watch():
            for _ in range(7200):
                time.sleep(2)
                with LOCK:
                    c = dict(STATE["commands"].get(job_id, {}))
                    if c.get("status") in ("done", "error", "cancelled"):
                        STATE["commands"].pop(job_id, None)
                        save_state(STATE)
                if c.get("status") in ("done", "error", "cancelled"):
                    SENSITIVE_PAYLOADS.pop(job_id, None)
                    JOBS[job_id].update(
                        status="error" if c["status"] == "cancelled" else c["status"],
                        result=c.get("result"), error=c.get("error"),
                        error_status=c.get("error_status"))
                    if on_done and c["status"] == "done":
                        try: on_done(c.get("result"))
                        except Exception: pass
                    break
                if now() > expires_at:
                    SENSITIVE_PAYLOADS.pop(job_id, None)
                    cancel_command(job_id, "perintah sudah kedaluwarsa dan dibatalkan")
                    JOBS[job_id].update(
                        status="error",
                        error="perintah sudah kedaluwarsa dan dibatalkan",
                        error_status=410)
                    break
        th = threading.Thread(target=watch, daemon=True); th.start()
        if wait: th.join(1200)
    return JOBS[job_id]

def cancel_command(job_id, reason="perintah dibatalkan"):
    """Batalkan perintah agent yang belum selesai; tidak akan dieksekusi."""
    SENSITIVE_PAYLOADS.pop(job_id, None)
    with LOCK:
        cmd = STATE.get("commands", {}).get(job_id)
        if cmd and cmd.get("status") in ("queued", "running"):
            cmd.update(status="cancelled", error=reason, error_status=410)
            save_state(STATE)
            return True
    return False

def public_job(job):
    """Job untuk API tanpa field internal pemilik/izin/payload."""
    if not job:
        return None
    return {k: job.get(k) for k in
            ("id", "status", "node", "type", "created", "result", "error",
             "error_status", "progress") if k in job}

def job_accessible(user, job):
    """Admin boleh; selain itu hanya pemilik yang masih punya izin job."""
    if not user or not job:
        return False
    if user.get("role") == "admin":
        return True
    if not job.get("owner") or job["owner"] != user.get("username"):
        return False
    perm = job.get("permission")
    if perm in (None, "", "admin"):
        return perm != "admin"
    return perm in (user.get("permissions") or [])

# ---------- orkestrasi transfer di controller ----------
def node_online(node_id):
    if node_id == "local":
        return True
    with LOCK:
        node = STATE["nodes"].get(node_id)
        return bool(node and now() - node.get("last_seen", 0) < 30)

def node_name(node_id):
    if node_id == "local":
        return local_node_name()
    with LOCK:
        node = STATE["nodes"].get(node_id) or {}
        return node.get("name") or node_id

def node_call(node_id, cmd_type, payload, timeout=180, sensitive=False):
    """Jalankan perintah di node mana pun dan tunggu hasilnya.

    Timeout membatalkan perintah di antrean agent, jadi perintah basi
    tidak dieksekusi belakangan saat node reconnect.
    """
    if node_id == "local":
        return execute_command({"type": cmd_type, "payload": payload})
    if not node_online(node_id):
        raise RuntimeError("node %s tidak online" % node_name(node_id))
    job = dispatch(node_id, cmd_type, payload, ttl=timeout + 30,
                   sensitive=sensitive)
    deadline = time.time() + timeout
    while time.time() < deadline:
        if job.get("status") == "done":
            return job.get("result") or {}
        if job.get("status") == "error":
            error = job.get("error") or "perintah gagal di node tujuan"
            if "perintah tidak dikenal" in error:
                raise RuntimeError(
                    "node %s menjalankan ABAYOS versi lama yang belum "
                    "mendukung fitur ini; perbarui agent di node itu ke "
                    "versi yang sama dengan controller" % node_name(node_id))
            status = job.get("error_status")
            if status == 404:
                raise NotFoundError(error)
            if status == 409:
                raise ConflictError(error)
            if status and 400 <= status < 500:
                raise ApiError(error, status)
            raise RuntimeError(error)
        time.sleep(0.5)
    cancel_command(job["id"],
                   "node tidak menjawab dalam %d detik; perintah dibatalkan"
                   % timeout)
    job.update(status="error", error_status=410,
               error="node %s tidak menjawab perintah %s dalam %d detik"
                     % (node_name(node_id), cmd_type, timeout))
    raise RuntimeError(job["error"])

# ---------- konektivitas per node (menu Konektivitas) ----------
def network_node_meta(node_id):
    """Meta node untuk menu Konektivitas; 404 bila tidak dikenal."""
    if node_id == "local":
        return {"id": "local", "name": local_node_name(),
                "hostname": socket.gethostname(),
                "address": local_node_address(), "role": "controller",
                "online": True}
    with LOCK:
        n = STATE["nodes"].get(node_id)
        if not n:
            raise ApiError("node tidak ditemukan", 404)
        return {"id": node_id, "name": n.get("name") or node_id,
                "hostname": n.get("hostname"), "address": n.get("address"),
                "role": "agent",
                "online": now() - n.get("last_seen", 0) < 30,
                "last_seen": n.get("last_seen")}

def connectivity_nodes():
    """Daftar node untuk pemilih di menu Konektivitas.

    Node online disertai ringkasan koneksi; node mati hanya ditandai
    mati (keputusan lama: admin yang memutuskan, tanpa failover).
    """
    with LOCK:
        ids = ["local"] + list(STATE["nodes"].keys())
    nodes = [network_node_meta(i) for i in ids]
    def fill(node):
        if not node["online"]:
            node["summary"] = None
            return
        try:
            if node["id"] == "local":
                node["summary"] = network_summary()
            else:
                node["summary"] = node_call(node["id"], "network_summary",
                                            {}, timeout=6)
        except Exception as e:
            node["summary"] = None
            node["summary_error"] = str(e)[:200]
    threads = [threading.Thread(target=fill, args=(n,), daemon=True)
               for n in nodes]
    for th in threads: th.start()
    for th in threads: th.join(8)
    return nodes

def network_node_call(node_id, cmd_type, payload, timeout=90,
                      sensitive=False):
    """Status/aksi jaringan di node terpilih, dengan cek mati/404."""
    meta = network_node_meta(node_id)
    if not meta["online"]:
        raise ApiError("node %s sedang mati" % meta["name"], 409)
    try:
        return node_call(node_id, cmd_type, payload, timeout=timeout,
                         sensitive=sensitive)
    except ApiError:
        raise
    except RuntimeError as e:
        raise ApiError(str(e), 502)

def set_job_progress(job_id, phase, percent=None, bytes_done=None,
                     bytes_total=None):
    job = JOBS.get(job_id)
    if not job:
        return
    progress = job.setdefault("progress", {})
    progress["phase"] = phase
    if percent is not None:
        progress["percent"] = max(0, min(100, int(percent)))
    if bytes_done is not None:
        progress["bytes_done"] = int(bytes_done)
    if bytes_total is not None:
        progress["bytes_total"] = int(bytes_total)
    progress["updated_at"] = now()

def start_orchestrated_job(job_type, fn, owner=None, permission=None):
    """Job latar belakang controller dengan progres (salin/pindah)."""
    _prune_jobs_and_commands()
    job_id = secrets.token_hex(8)
    JOBS[job_id] = {"id": job_id, "status": "running", "type": job_type,
                    "created": now(), "owner": owner,
                    "permission": permission,
                    "progress": {"phase": "prepare", "percent": 0}}
    def work():
        try:
            result = fn(job_id)
            set_job_progress(job_id, "done", 100)
            JOBS[job_id].update(status="done", result=result)
        except TransferConflictError as e:
            JOBS[job_id].update(status="error", error=str(e),
                                result={"conflicts": e.conflicts})
        except Exception as e:
            JOBS[job_id].update(status="error", error=str(e),
                                error_status=_error_status(e))
    threading.Thread(target=work, daemon=True).start()
    return JOBS[job_id]

def transfers_dir():
    path = os.path.join(DATA_DIR, "transfers")
    os.makedirs(path, exist_ok=True)
    return path

def cleanup_old_transfers():
    """Hapus staging transfer yatim (mis. controller restart di tengah)."""
    try:
        folder = transfers_dir()
        for name in os.listdir(folder):
            path = os.path.join(folder, name)
            try:
                if now() - int(os.path.getmtime(path)) > 86400:
                    _remove_any(path)
            except OSError:
                pass
    except OSError:
        pass

def create_transfer(job_id, src_node, dst_node, total_estimate):
    cleanup_old_transfers()
    try:
        free = shutil.disk_usage(DATA_DIR).free
    except OSError:
        free = 0
    needed = int(total_estimate * 1.05) + 10 * 1024 * 1024
    if free < needed:
        raise RuntimeError(
            "ruang staging sementara di controller tidak cukup "
            "(butuh sekitar %d MB, bebas %d MB); kosongkan disk node utama "
            "atau salin file yang lebih kecil"
            % (needed // 1048576, free // 1048576))
    transfer_id = secrets.token_hex(16)
    staging = os.path.join(transfers_dir(), transfer_id + ".tar")
    TRANSFERS[transfer_id] = {
        "id": transfer_id, "job_id": job_id, "src_node": src_node,
        "dst_node": dst_node, "path": staging, "created": now(),
        "total_estimate": int(total_estimate), "bytes_received": 0,
        "bytes_sent": 0, "sha256": None, "status": "receiving"}
    return TRANSFERS[transfer_id]

def finish_transfer(transfer):
    TRANSFERS.pop(transfer["id"], None)
    try:
        os.remove(transfer["path"])
    except OSError:
        pass

def stage_from_source(job_id, transfer, src_node, roots, phase="transfer",
                      base_percent=10, span_percent=40):
    """Isi staging dari node sumber; kembalikan laporan sumber."""
    total = max(1, transfer["total_estimate"])
    def progress(done):
        set_job_progress(job_id, phase,
                         base_percent + span_percent * min(1.0, done / total),
                         done, transfer["total_estimate"])
    if src_node == "local":
        with open(transfer["path"], "wb") as out:
            result = write_tar_stream(roots, out, progress)
        transfer.update(bytes_received=result["bytes"],
                        sha256=result["sha256"], status="staged")
        return result
    result = node_call(src_node, "transfer_push", {
        "transfer_id": transfer["id"],
        "roots": [{"path": path, "arcname": arc} for path, arc in roots]},
        timeout=4 * 3600)
    if transfer.get("status") != "staged" or not transfer.get("sha256"):
        raise RuntimeError("upload transfer dari node sumber tidak lengkap")
    if result.get("sha256") != transfer["sha256"]:
        raise RuntimeError("SHA-256 transfer tidak cocok; salinan dibatalkan")
    return result

def deliver_file_to_dest(job_id, transfer, dst_node, dst_dir, item_name,
                         policy):
    """Kirim staging ke node tujuan dan gabung ke dst_dir."""
    total = max(1, os.path.getsize(transfer["path"]))
    def progress(done):
        set_job_progress(job_id, "deliver",
                         50 + 45 * min(1.0, done / total), done, total)
    if dst_node == "local":
        real_dst = safe_file_path(dst_dir, allow_root=True)
        if not real_dst:
            raise RuntimeError("folder tujuan harus di dalam /DATA atau /media")
        temp = _temp_dir_in(real_dst, ".abayos-transfer-")
        try:
            with open(transfer["path"], "rb") as fh:
                got = extract_tar_stream(fh, temp, progress)
            if got["sha256"] != transfer["sha256"]:
                raise RuntimeError("SHA-256 transfer tidak cocok; "
                                   "salinan dibatalkan")
            item = os.path.join(temp, item_name)
            if not os.path.lexists(item):
                if got["skipped"]:
                    return {"copied": 0, "skipped": [], "overwritten": [],
                            "renamed_to": None, "conflicts": [],
                            "sha256": got["sha256"], "bytes": got["bytes"],
                            "files": got["files"],
                            "skipped_special": got["skipped"]}
                raise RuntimeError("item %s tidak ada di dalam transfer"
                                   % item_name)
            report = merge_item(item, real_dst, policy)
            report.update({"sha256": got["sha256"], "bytes": got["bytes"],
                           "files": got["files"],
                           "skipped_special": got["skipped"]})
            return report
        finally:
            _remove_any(temp)
    result = node_call(dst_node, "file_receive", {
        "transfer_id": transfer["id"], "dst_dir": dst_dir,
        "item_name": item_name, "policy": policy}, timeout=4 * 3600)
    if result.get("conflict_error"):
        raise TransferConflictError(result.get("conflicts") or [])
    if result.get("sha256") != transfer["sha256"]:
        raise RuntimeError("SHA-256 transfer tidak cocok di node tujuan")
    return result

def copy_local_item(src, target, progress=None):
    """Salin satu item lokal ke target (belum ada) dengan aturan yang
    sama persis antar-node: FIFO/socket/device, symlink absolut, dan
    symlink keluar folder dilewati+dilaporkan; file lain tersalin;
    symlink relatif ke dalam folder dipertahankan sebagai symlink
    bernama sendiri (C6/C7). Kembalikan {files, skipped}; target
    tidak dibuat bila item terpilih sendiri dilewati.
    """
    skipped, files = [], 0
    copied_bytes = [0]
    def copy_file(full, dest):
        nonlocal files
        shutil.copy2(full, dest)
        files += 1
        copied_bytes[0] += os.path.getsize(dest)
        if progress:
            progress(copied_bytes[0])
    st = os.lstat(src)
    if _is_special(st):
        return {"files": 0, "skipped": [src]}
    if os.path.islink(src):
        reason = _symlink_skip_reason(src, os.path.dirname(src))
        if reason:
            return {"files": 0, "skipped": [src + " (" + reason + ")"]}
        os.symlink(os.readlink(src), target)
        _apply_meta(target, st.st_mode, st.st_uid, st.st_gid,
                    st.st_mtime, is_link=True)
        return {"files": 0, "skipped": []}
    if not os.path.isdir(src):
        copy_file(src, target)
        return {"files": files, "skipped": []}
    root = os.path.realpath(src)
    dir_metas = []
    for full, rel, entry_st in _walk_entries(src):
        dest = target if not rel else os.path.join(target, rel)
        if _is_special(entry_st):
            if len(skipped) < 50:
                skipped.append(full)
            continue
        if os.path.islink(full):
            reason = _symlink_skip_reason(full, root)
            if reason:
                if len(skipped) < 50:
                    skipped.append(full + " (" + reason + ")")
                continue
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            os.symlink(os.readlink(full), dest)
            _apply_meta(dest, entry_st.st_mode, entry_st.st_uid,
                        entry_st.st_gid, entry_st.st_mtime, is_link=True)
            continue
        if os.path.isdir(full):
            os.makedirs(dest, exist_ok=True)
            dir_metas.append((dest, entry_st))
            continue
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        copy_file(full, dest)
    for dest, entry_st in reversed(dir_metas):
        _apply_meta(dest, entry_st.st_mode, entry_st.st_uid,
                    entry_st.st_gid, entry_st.st_mtime)
    return {"files": files, "skipped": skipped}

def do_file_copy(job_id, payload):
    """Salin file/folder antar node (atau dalam satu node), khusus admin."""
    src_node = payload.get("src_node") or "local"
    dst_node = payload.get("dst_node") or "local"
    src_path = payload.get("src_path") or ""
    dst_dir = payload.get("dst_dir") or ""
    policy = payload.get("policy") or "fail"
    if policy not in CONFLICT_POLICIES:
        raise RuntimeError("kebijakan konflik tidak dikenal")
    for node_id in (src_node, dst_node):
        if node_id != "local" and not node_online(node_id):
            raise RuntimeError("node %s tidak online" % node_name(node_id))
    if not selected_file_path(src_path):
        raise RuntimeError("sumber harus file/folder di dalam /DATA atau /media")
    if not safe_file_path(dst_dir, allow_root=True):
        raise RuntimeError("folder tujuan harus di dalam /DATA atau /media")
    set_job_progress(job_id, "prepare", 5)
    manifest = node_call(src_node, "file_manifest", {"path": src_path},
                         timeout=600)
    src_real, item_name = manifest["path"], manifest["name"]
    dst_real = os.path.realpath(dst_dir)
    if src_node == dst_node:
        if manifest["dir"] and (dst_real == src_real
                                or dst_real.startswith(src_real + "/")):
            raise RuntimeError("folder tujuan berada di dalam folder sumber; "
                               "salinan akan berputar tanpa akhir")
        if os.path.join(dst_real, item_name) == src_real and policy != "rename":
            raise RuntimeError("sumber dan tujuan adalah item yang sama; "
                               "pilih kebijakan simpan dengan nama baru "
                               "untuk membuat salinan di folder yang sama")
    result = {"src_node": src_node, "dst_node": dst_node,
              "src_path": src_real, "dst_dir": dst_real, "policy": policy,
              "size": manifest["size"], "files": manifest["files"]}
    if src_node == "local" and dst_node == "local":
        # Satu node yang sama: salin langsung ke folder sementara tujuan
        # dengan aturan symlink/special yang sama antar-node (C6).
        set_job_progress(job_id, "transfer", 20, 0, manifest["size"])
        temp = _temp_dir_in(dst_real, ".abayos-transfer-")
        def progress(done):
            set_job_progress(job_id, "transfer",
                             20 + 70 * min(1.0, done / max(1, manifest["size"])),
                             done, manifest["size"])
        try:
            target = os.path.join(temp, item_name)
            staged = copy_local_item(src_real, target, progress)
            set_job_progress(job_id, "deliver", 95)
            if not os.path.lexists(target):
                # Item terpilih sendiri dilewati (symlink absolut/keluar
                # atau FIFO/special): hasil eksplisit, bukan error.
                result.update({"copied": 0, "skipped": [],
                               "overwritten": [], "renamed_to": None,
                               "conflicts": [],
                               "skipped_special": staged["skipped"]})
                return result
            report = merge_item(target, dst_real, policy)
            result.update(report)
            result["skipped_special"] = staged["skipped"]
            return result
        finally:
            _remove_any(temp)
    transfer = create_transfer(job_id, src_node, dst_node, manifest["size"])
    try:
        staged = stage_from_source(job_id, transfer, src_node,
                                   [(src_real, item_name)])
        set_job_progress(job_id, "deliver", 50)
        report = deliver_file_to_dest(job_id, transfer, dst_node, dst_real,
                                      item_name, policy)
        result.update(report)
        result["skipped_special"] = (staged.get("skipped") or []) + \
            (report.get("skipped_special") or [])
        return result
    finally:
        finish_transfer(transfer)

def _restart_source_containers(src_node, plan):
    """Nyalakan lagi komponen asal yang tadinya jalan (rollback pindah)."""
    errors = []
    for c in plan["containers"]:
        if not c["running"]:
            continue
        try:
            node_call(src_node, "action",
                      {"container": c["name"], "action": "start"}, timeout=300)
        except Exception as e:
            errors.append("%s: %s" % (c["name"], e))
    return errors

def do_app_move(job_id, payload):
    """Pindah aplikasi managed antar node satu klik, khusus admin.

    Urutan aman: cek tujuan -> hentikan asal -> kirim definisi+data ->
    install & verifikasi di tujuan -> baru hapus asal (bila dipilih).
    Gagal di tujuan = tujuan dibersihkan dan asal dinyalakan lagi.
    """
    src_node = payload.get("src_node") or "local"
    dst_node = payload.get("dst_node") or ""
    group_id = payload.get("group_id") or ""
    delete_source = payload.get("delete_source", True) is not False
    if not dst_node or dst_node == src_node:
        raise RuntimeError("pilih node tujuan yang berbeda dari node asal")
    for node_id in (src_node, dst_node):
        if node_id != "local" and not node_online(node_id):
            raise RuntimeError("node %s tidak online" % node_name(node_id))
    set_job_progress(job_id, "prepare", 3)
    plan = node_call(src_node, "move_plan", {"group_id": group_id},
                     timeout=600)
    if not plan.get("eligible"):
        raise RuntimeError(plan.get("reason_detail")
                           or "aplikasi ini tidak bisa dipindah dari ABAYOS")
    check = node_call(dst_node, "move_dest_check", {
        "folder": plan["folder"], "project": plan["project"],
        "container_names": [c["name"] for c in plan["containers"]],
        "data_separate": plan.get("data_separate"),
        "total_size": plan["total_size"]}, timeout=120)
    if not check.get("ok"):
        raise RuntimeError("; ".join(check.get("conflicts") or
                                     ["node tujuan tidak siap"]))
    transfer = create_transfer(job_id, src_node, dst_node, plan["total_size"])
    stopped = False
    try:
        set_job_progress(job_id, "stop_source", 8)
        node_call(src_node, "group_action", {
            "containers": [c["name"] for c in plan["containers"]],
            "action": "stop"}, timeout=600)
        stopped = True
        roots = [(plan["workdir"], "__definition__")]
        if plan.get("data_separate"):
            roots.append((plan["data_separate"], "__data__"))
        staged = stage_from_source(job_id, transfer, src_node, roots,
                                   phase="transfer", base_percent=10,
                                   span_percent=40)
        set_job_progress(job_id, "install_dest", 55)
        try:
            if dst_node == "local":
                temp = _temp_dir_in(APPS_DIR, ".abayos-move-")
                try:
                    total = max(1, os.path.getsize(transfer["path"]))
                    def progress(done):
                        set_job_progress(
                            job_id, "install_dest",
                            55 + 35 * min(1.0, done / total), done, total)
                    with open(transfer["path"], "rb") as fh:
                        got = extract_tar_stream(fh, temp, progress)
                    if got["sha256"] != transfer["sha256"]:
                        raise RuntimeError("SHA-256 transfer tidak cocok")
                    installed = install_moved_app(temp, plan)
                    installed.update({"sha256": got["sha256"],
                                      "bytes": got["bytes"],
                                      "skipped_special": got["skipped"]})
                finally:
                    _remove_any(temp)
            else:
                installed = node_call(dst_node, "move_receive", {
                    "transfer_id": transfer["id"], "plan": plan},
                    timeout=4 * 3600)
                if installed.get("sha256") != transfer["sha256"]:
                    raise RuntimeError("SHA-256 transfer tidak cocok di "
                                       "node tujuan")
        except Exception as install_error:
            restart_errors = _restart_source_containers(src_node, plan)
            stopped = False
            message = ("pindah gagal di node tujuan dan sudah di-rollback; "
                       "aplikasi asal dinyalakan lagi seperti semula. "
                       "Penyebab: %s" % install_error)
            if restart_errors:
                message += (" | PERHATIAN: sebagian komponen asal gagal "
                            "dinyalakan lagi: %s" % "; ".join(restart_errors))
            raise RuntimeError(message)
        set_job_progress(job_id, "verify", 92)
        result = {"title": plan["title"], "app_id": plan["app_id"],
                  "src_node": src_node, "dst_node": dst_node,
                  "src_node_name": node_name(src_node),
                  "dst_node_name": node_name(dst_node),
                  "size": plan["total_size"], "files": plan["file_count"],
                  "port": installed.get("port"),
                  "ports": installed.get("ports"),
                  "shifted_ports": installed.get("shifted_ports") or [],
                  "sha256": installed.get("sha256"),
                  "warnings": plan.get("warnings") or [],
                  "skipped_special": (staged.get("skipped") or []) +
                  (installed.get("skipped_special") or []),
                  "deleted_source": False, "source_kept": True,
                  "source_delete_error": None}
        if delete_source:
            set_job_progress(job_id, "delete_source", 96)
            try:
                deleted = node_call(src_node, "move_delete",
                                    {"group_id": group_id}, timeout=600)
                result["deleted_source"] = True
                result["source_kept"] = False
                result["deleted_paths"] = deleted.get("deleted_paths")
            except Exception as e:
                # Tujuan sudah terverifikasi jalan; jangan rollback tujuan.
                result["source_delete_error"] = str(e)
        return result
    except Exception:
        if stopped:
            _restart_source_containers(src_node, plan)
        raise
    finally:
        finish_transfer(transfer)

# ---------- HTTP ----------
def _prune_pending_agents():
    """Rapikan pending pairing: kedaluwarsa, token tak terambil, sisa lama.

    Dipanggil dengan LOCK dipegang. Pending hanya hidup 15 menit;
    token approve yang tidak diambil 10 menit membatalkan node-nya;
    catatan selesai dibuang setelah 1 jam.
    """
    changed = False
    for jid, p in list(STATE.get("pending_agents", {}).items()):
        status = p.get("status") or ("approved" if p.get("approved") else
                                     "rejected" if p.get("rejected") else "pending")
        p["status"] = status
        if status == "pending" and p.get("expires_at") and now() > p["expires_at"]:
            p["status"] = status = "expired"; changed = True
        if status == "approved" and not p.get("token_claimed") \
                and p.get("token_expires_at") and now() > p["token_expires_at"]:
            STATE["nodes"].pop(p.get("node_id"), None)
            p.update(status="expired", token=None)
            status = "expired"; changed = True
        if status in ("rejected", "expired", "revoked") \
                and now() - p.get("created", 0) > 3600:
            STATE["pending_agents"].pop(jid, None); changed = True
        elif status == "approved" and p.get("token_claimed") \
                and now() - p.get("claimed_at", p.get("created", 0)) > 3600:
            STATE["pending_agents"].pop(jid, None); changed = True
    # Invite kedaluwarsa dibuang sekalian.
    for code in [c for c, inv in STATE.get("invites", {}).items()
                 if inv.get("expires", 0) < now()]:
        STATE["invites"].pop(code, None); changed = True
    if changed:
        save_state(STATE)

def _req_str(data, key, default=None, max_len=10000, required=False):
    value = data.get(key, default)
    if value is None:
        if required:
            raise ApiError("field %s wajib diisi" % key)
        return default
    if not isinstance(value, str):
        raise ApiError("field %s harus teks" % key)
    if len(value) > max_len:
        raise ApiError("field %s terlalu panjang" % key)
    if required and not value.strip():
        raise ApiError("field %s wajib diisi" % key)
    return value

def _req_bool(data, key, default=False):
    value = data.get(key, default)
    if not isinstance(value, bool):
        raise ApiError("field %s harus true/false" % key)
    return value

def _req_int(data, key, default=None, minimum=None, maximum=None):
    value = data.get(key, default)
    if value is None:
        return None
    if type(value) is not int:
        raise ApiError("field %s harus angka bulat" % key)
    if minimum is not None and value < minimum:
        raise ApiError("field %s terlalu kecil" % key)
    if maximum is not None and value > maximum:
        raise ApiError("field %s terlalu besar" % key)
    return value

def content_disposition(filename):
    """Header unduh aman: fallback ASCII ter-escape + filename* UTF-8."""
    name = str(filename or "download")
    fallback = re.sub(r'[^A-Za-z0-9._-]', '_', name) or "download"
    quoted = urllib.parse.quote(name, safe="")
    return "attachment; filename=\"%s\"; filename*=UTF-8''%s" % (fallback, quoted)

class Handler(BaseHTTPRequestHandler):
    # Jangan bocorkan versi Python/BaseHTTP di header Server (A19).
    server_version = "ABAYOS"
    sys_version = ""
    # CSP yang tidak merusak UI saat ini: inline handler/style yang
    # digenerate app.js tetap jalan ('unsafe-inline'), ikon katalog
    # eksternal tetap tampil, WebSocket terminal same-host tetap bisa.
    # Yang ditutup: framing, object/embed, base hijack, form ke luar.
    CSP = ("default-src 'self'; script-src 'self' 'unsafe-inline'; "
           "style-src 'self' 'unsafe-inline'; "
           "img-src 'self' data: blob: http: https:; "
           "connect-src 'self' ws: wss:; font-src 'self' data:; "
           "manifest-src 'self'; worker-src 'self'; "
           "object-src 'none'; base-uri 'self'; form-action 'self'; "
           "frame-ancestors 'none'")
    def log_message(self, *a): pass
    def version_string(self):
        return "ABAYOS"
    def send_response(self, code, message=None):
        # Semua respons (HTML, JSON, file, error, 101) membawa header
        # keamanan yang sama (A19).
        super().send_response(code, message)
        self.send_header("Content-Security-Policy", self.CSP)
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Permissions-Policy",
                         "camera=(), microphone=(), geolocation=()")
    def send_error(self, code, message=None, explain=None):
        # Error bawaan BaseHTTPRequestHandler (metode asing, request
        # rusak) sebagai JSON bersih, bukan halaman HTML Python.
        body = json.dumps({"error": message or "permintaan tidak valid"}).encode()
        try:
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Connection", "close")
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError, OSError):
            pass
        self.close_connection = True
    def send_json(self, obj, code=200, headers=None):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        for k, v in (headers or {}).items(): self.send_header(k, v)
        self.end_headers(); self.wfile.write(body)
    def body_json(self):
        """Body JSON harus object; rusak/tipe salah -> 400 pesan bersih."""
        raw_len = self.headers.get("Content-Length")
        try:
            n = int(raw_len) if raw_len is not None else 0
        except ValueError:
            raise ApiError("Content-Length tidak valid")
        if n < 0:
            raise ApiError("Content-Length tidak valid")
        if n > 5_000_000:
            raise ApiError("body terlalu besar", 413)
        raw = self.rfile.read(n) if n else b"{}"
        if not raw.strip():
            return {}
        try:
            data = json.loads(raw.decode("utf-8"))
        except Exception:
            raise ApiError("body JSON tidak valid")
        if not isinstance(data, dict):
            raise ApiError("body JSON harus berupa object")
        return data
    def client_ip(self):
        return self.client_address[0] if self.client_address else ""
    def send_job(self, job, result_only=False):
        """Respons job dengan status konsisten 400/404/409/410/500."""
        if job.get("status") == "done":
            return self.send_json(job.get("result") or {} if result_only
                                  else public_job(job), 200)
        if job.get("status") == "running":
            return self.send_json(public_job(job), 202)
        status = job.get("error_status")
        if not status:
            error = str(job.get("error") or "")
            if "tidak ditemukan" in error:
                status = 404
            elif "sudah terpasang" in error or "sudah ada" in error:
                status = 409
            elif "kedaluwarsa" in error:
                status = 410
            elif "tidak valid" in error or "tidak dikenal" in error \
                    or "wajib" in error or "hanya bisa diinstall admin" in error:
                status = 400
            else:
                status = 500
        if result_only:
            return self.send_json({"error": job.get("error") or "gagal"}, status)
        return self.send_json(public_job(job), status)
    def session_token(self):
        cookie = SimpleCookie(self.headers.get("Cookie", ""))
        return cookie["abayos_session"].value if "abayos_session" in cookie else None
    def current_user(self):
        token = self.session_token()
        if not token: return None
        with LOCK:
            sess = STATE["sessions"].get(token)
            if not sess or sess["expires"] < now(): return None
            user = STATE["users"].get(sess["username"])
            if not user: return None
            perms = user.get("permissions") if isinstance(user.get("permissions"), list) else []
            return {"username": sess["username"], "role": user["role"],
                    "permissions": [p for p in perms if p in PERMISSIONS],
                    "app_order": list(user.get("app_order", [])),
                    "preferences": public_preferences(user),
                    "wallpaper": public_wallpaper(user)}
    def require(self, perm=None, admin=False):
        user = self.current_user()
        if not user:
            self.send_json({"error": "belum login"}, 401); return None
        if admin and user["role"] != "admin":
            self.send_json({"error": "hanya admin"}, 403); return None
        if perm and user["role"] != "admin" and perm not in user["permissions"]:
            self.send_json({"error": "tidak punya izin: " + perm}, 403); return None
        return user
    def agent_node(self):
        token = self.headers.get("X-Agent-Token", "")
        with LOCK:
            for nid, n in STATE["nodes"].items():
                if token and hmac.compare_digest(token, n.get("token", "")): return nid
        return None

    def _handle(self, fn):
        try:
            fn()
        except ApiError as e:
            self.send_json({"error": str(e)}, e.status)
        except (ValueError, TypeError, KeyError, AttributeError):
            self.send_json({"error": "data tidak valid"}, 400)
        except RuntimeError as e:
            # Pesan RuntimeError di ABAYOS ditulis untuk user (Indonesia,
            # tanpa detail Python); tampilkan sebagai 400, bukan 500 bocor.
            self.send_json({"error": str(e)[:1000] or "permintaan gagal"}, 400)
        except (BrokenPipeError, ConnectionResetError):
            self.close_connection = True
        except Exception:
            self.send_json({"error": "kesalahan internal server"}, 500)
    def do_GET(self):
        u = urllib.parse.urlparse(self.path); path, q = u.path, urllib.parse.parse_qs(u.query)
        self._handle(lambda: self.route_get(path, q))
    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        self._handle(lambda: self.route_post(u.path))
    def do_DELETE(self):
        u = urllib.parse.urlparse(self.path)
        self._handle(lambda: self.route_delete(u.path))
    def _method_not_allowed(self):
        # PUT/PATCH/OPTIONS/TRACE: 405 JSON bersih + Allow (A19).
        # Body tidak dibaca; koneksi ditutup agar sisa body tidak
        # mengotori request berikutnya di koneksi yang sama.
        self.close_connection = True
        return self.send_json(
            {"error": "metode tidak didukung; gunakan GET, POST, atau DELETE"},
            405, headers={"Allow": "GET, POST, DELETE",
                          "Connection": "close"})
    def do_PUT(self): self._method_not_allowed()
    def do_PATCH(self): self._method_not_allowed()
    def do_OPTIONS(self): self._method_not_allowed()
    def do_TRACE(self): self._method_not_allowed()
    def do_HEAD(self):
        # HEAD: 405 tanpa body (wajib HTTP), header tetap bersih.
        self.close_connection = True
        self.send_response(405)
        self.send_header("Content-Type", "application/json")
        self.send_header("Allow", "GET, POST, DELETE")
        self.send_header("Content-Length", "0")
        self.send_header("Connection", "close")
        self.end_headers()

    def route_get(self, path, q):
        if path == "/" or path == "/index.html":
            return self.serve_file(os.path.join(BASE, "static", "index.html"), "text/html; charset=utf-8")
        if path == "/manifest.webmanifest":
            return self.serve_file(os.path.join(BASE, "static", "manifest.webmanifest"),
                                   "application/manifest+json")
        if path == "/sw.js":
            # Service worker harus di root agar scope-nya seluruh ABAYOS.
            return self.serve_file(os.path.join(BASE, "static", "sw.js"),
                                   "application/javascript",
                                   headers={"Service-Worker-Allowed": "/"})
        if path == "/favicon.ico":
            return self.serve_file(os.path.join(BASE, "static", "icon-192.png"),
                                   "image/png", cache="public, max-age=86400")
        if path.startswith("/static/"):
            name = os.path.basename(path)
            ctype = {".css": "text/css", ".js": "application/javascript",
                     ".png": "image/png", ".svg": "image/svg+xml",
                     ".webmanifest": "application/manifest+json",
                     ".woff2": "font/woff2", ".txt": "text/plain; charset=utf-8",
                     ".json": "application/json"}.get(
                         os.path.splitext(name)[1].lower(),
                         "application/octet-stream")
            cache = ("public, max-age=2592000" if name.endswith(".woff2")
                     else "public, max-age=86400" if name.endswith(".png")
                     else "no-cache")
            return self.serve_file(os.path.join(BASE, "static", name), ctype,
                                   cache=cache)
        if path == "/api/terminal/ws":
            return self.terminal_ws(q)
        if path == "/api/status":
            with LOCK:
                setup = len(STATE["users"]) == 0
                tz = global_settings()["timezone"]
            return self.send_json({"setup_needed": setup, "user": self.current_user(),
                                   "version": VERSION, "timezone": tz})
        if path == "/api/settings":
            user = self.require()
            if not user: return
            with LOCK:
                record = STATE["users"].get(user["username"]) or {}
                # User biasa hanya menerima yang perlu untuk tampilannya
                # sendiri; hostname/uptime/port/zona sistem khusus admin
                # (A19).
                result = {"version": VERSION,
                          "timezone": global_settings()["timezone"],
                          "preferences": public_preferences(record),
                          "wallpaper": public_wallpaper(record)}
                if user["role"] == "admin":
                    result.update({
                        "timezones": TIMEZONES,
                        "system_timezone": system_timezone(),
                        "server_uptime": server_uptime(),
                        "hostname": socket.gethostname(),
                        "port": self.server.server_port,
                        "restart_available": restart_command() is not None})
                    result["https"] = https_status()
                    result["terminal"] = {
                        "available": terminal_available(),
                        "idle_timeout": TERMINAL_IDLE_TIMEOUT,
                        "max_duration": TERMINAL_MAX_DURATION,
                        "max_sessions": TERMINAL_MAX_SESSIONS,
                        "active_sessions": len(TERMINAL_ACTIVE)}
                    result["nodes"] = [{"id": "local", "name": local_node_name(),
                                        "custom_name": local_node_custom_name(),
                                        "default_name": local_node_default_name(),
                                        "address": local_node_address(),
                                        "hostname": socket.gethostname(), "role": "controller",
                                        "online": True}]
                    for nid, n in STATE["nodes"].items():
                        hostname = n.get("hostname")
                        name = n.get("name") or hostname or nid
                        result["nodes"].append(
                            {"id": nid, "name": name,
                             "custom_name": name if name != hostname else "",
                             "default_name": hostname or nid,
                             "address": n.get("address"),
                             "hostname": hostname, "role": "agent",
                             "online": now() - n.get("last_seen", 0) < 30})
            return self.send_json(result)
        if path == "/api/network/nodes":
            if not self.require(admin=True): return
            return self.send_json({"nodes": connectivity_nodes()})
        if path == "/api/network":
            if not self.require(admin=True): return
            node_id = q.get("node", ["local"])[0] or "local"
            if not isinstance(node_id, str) or len(node_id) > 100:
                return self.send_json({"error": "node tidak valid"}, 400)
            try:
                meta = network_node_meta(node_id)
                status = network_node_call(node_id, "network_status", {},
                                           timeout=60)
            except ApiError as e:
                return self.send_json({"error": str(e)}, e.status)
            if isinstance(status, dict):
                status["node"] = meta
            return self.send_json(status)
        if path == "/api/nodes":
            if not self.require("view_dashboard"): return
            nodes = all_nodes()
            return self.send_json({"nodes": nodes,
                                   "placement": placement_info(nodes)})
        if path == "/api/placement":
            if not self.require("view_dashboard"): return
            exclude = q.get("exclude", [None])[0]
            return self.send_json(placement_info(
                nodes_metrics(cpu_update=False), exclude=exclude))
        if path == "/api/metrics":
            if not self.require("view_dashboard"): return
            return self.send_json({"nodes": nodes_metrics()})
        if path == "/api/catalog":
            user = self.require()
            if not user: return
            can_view = user["role"] == "admin" or "view_dashboard" in user["permissions"]
            can_install = user["role"] == "admin" or "install_apps" in user["permissions"]
            if not (can_view or can_install):
                return self.send_json(
                    {"error": "tidak punya izin melihat katalog"}, 403)
            # Info terpasang hanya untuk yang boleh melihat dashboard.
            return self.send_json(annotate_catalog(
                load_catalog(), include_installed=can_view))
        if path == "/api/wallpaper/file":
            user = self.require()
            if not user: return
            with LOCK:
                record = STATE["users"].get(user["username"]) or {}
                upload = record.get("wallpaper_upload") or {}
            fpath = wallpaper_file_path(upload.get("file"))
            if not fpath: return self.send_json({"error": "wallpaper tidak ditemukan"}, 404)
            ext = os.path.splitext(fpath)[1].lower()
            etag = '"%s"' % (upload.get("version") or os.path.basename(fpath))
            if self.headers.get("If-None-Match") == etag:
                self.send_response(304)
                self.send_header("ETag", etag)
                self.send_header("Cache-Control", "private, max-age=604800, immutable")
                self.end_headers(); return
            body = open(fpath, "rb").read()
            self.send_response(200)
            self.send_header("Content-Type", WALLPAPER_TYPES.get(ext, "application/octet-stream"))
            self.send_header("Content-Length", str(len(body)))
            self.send_header("ETag", etag)
            self.send_header("Cache-Control", "private, max-age=604800, immutable")
            self.end_headers(); self.wfile.write(body); return
        if path.startswith("/api/jobs/"):
            user = self.require()
            if not user: return
            job_id = path.split("/")[-1]
            if not re.match(r'^[0-9a-f]{16}$', job_id):
                return self.send_json({"error": "job tidak ditemukan"}, 404)
            job = JOBS.get(job_id)
            if not job:
                with LOCK:
                    c = STATE["commands"].get(job_id)
                if c:
                    job = {"id": c["id"], "status": c["status"],
                           "result": c.get("result"), "error": c.get("error"),
                           "error_status": c.get("error_status"),
                           "owner": c.get("owner"),
                           "permission": c.get("permission"),
                           "node": c.get("node"), "type": c.get("type"),
                           "created": c.get("created")}
            if not job:
                return self.send_json({"error": "job tidak ditemukan"}, 404)
            if not job_accessible(user, job):
                return self.send_json(
                    {"error": "job ini milik user lain"}, 403)
            return self.send_json(public_job(job))
        if path == "/api/users":
            if not self.require(admin=True): return
            with LOCK:
                users = [{"username": k, "role": v["role"], "permissions": v.get("permissions", [])}
                         for k, v in STATE["users"].items()]
            return self.send_json({
                "users": users, "all_permissions": PERMISSIONS,
                "permission_labels": {
                    "view_dashboard": "Lihat dashboard",
                    "manage_apps": "Start/stop/restart aplikasi",
                    "install_apps": "Install aplikasi",
                    "view_logs": "Lihat log aplikasi"}})
        if path == "/api/nodes/pending":
            if not self.require(admin=True): return
            with LOCK:
                _prune_pending_agents()
                pend = [{"id": k, "name": v["name"], "hostname": v.get("hostname"),
                         "created": v["created"], "expires_at": v.get("expires_at")}
                        for k, v in STATE["pending_agents"].items()
                        if v.get("status", "pending") == "pending"]
            return self.send_json({"pending": pend})
        if path == "/api/files":
            # File manager antar node khusus admin, ditegakkan backend.
            if not self.require(admin=True): return
            node_id = q.get("node", ["local"])[0] or "local"
            try:
                result = node_call(node_id, "file_list",
                                   {"path": q.get("path", ["/DATA"])[0]},
                                   timeout=60)
            except ApiError as e:
                return self.send_json({"error": str(e)}, e.status)
            except RuntimeError as e:
                return self.send_json({"error": str(e)}, 400)
            result["node"] = node_id
            return self.send_json(result)
        if path == "/api/files/download":
            if not self.require(admin=True): return
            if (q.get("node", ["local"])[0] or "local") != "local":
                return self.send_json(
                    {"error": "unduh langsung hanya dari node utama; untuk "
                              "node lain gunakan Salin Antar Node"}, 400)
            return self.download_file(q.get("path", [""])[0])
        m = re.match(r'^/api/transfer/([0-9a-f]{32})/download$', path)
        if m:
            return self.transfer_download(m.group(1))
        if path == "/api/backup/download":
            if not self.require(admin=True): return
            data, _ = build_backup_zip()
            filename = "abayos-backup-%s.zip" % time.strftime("%Y%m%d-%H%M%S")
            self.send_response(200)
            self.send_header("Content-Type", "application/zip")
            self.send_header("Content-Disposition",
                             'attachment; filename="%s"' % filename)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers(); self.wfile.write(data); return
        m = re.match(r'^/api/apps/([^/]+)/([^/]+)/logs$', path)
        if m:
            user = self.require("view_logs")
            if not user: return
            node_id, container = urllib.parse.unquote(m.group(1)), urllib.parse.unquote(m.group(2))
            if container == "group":
                return self.send_json({"error": "container tidak ditemukan"}, 404)
            job = dispatch(node_id, "logs", {"container": container}, wait=True,
                           owner=user["username"], permission="view_logs")
            return self.send_job(job, result_only=True)
        if path == "/api/agent/commands":
            nid = self.agent_node()
            if not nid: return self.send_json({"error": "token agent salah"}, 401)
            with LOCK:
                cmds = []
                changed = False
                for c in STATE["commands"].values():
                    if c["node"] != nid or c["status"] != "queued":
                        continue
                    if c.get("expires_at") and now() > c["expires_at"]:
                        c.update(status="error",
                                 error="perintah sudah kedaluwarsa dan dibatalkan",
                                 error_status=410)
                        changed = True
                        continue
                    c["status"] = "running"; c["started_at"] = now()
                    item = {k: c.get(k) for k in
                            ("id", "node", "type", "payload", "status",
                             "created", "expires_at")}
                    secret = SENSITIVE_PAYLOADS.pop(c["id"], None)
                    if secret is not None:
                        item["payload"] = secret
                    cmds.append(item)
                    changed = True
                if changed: save_state(STATE)
            return self.send_json({"commands": cmds})
        if path.startswith("/api/agent/join/"):
            jid = path.split("/")[-1]
            with LOCK:
                _prune_pending_agents()
                p = STATE["pending_agents"].get(jid)
                secret = q.get("secret", [""])[0]
                if p and secret and hmac.compare_digest(secret, p.get("secret", "")):
                    status = p.get("status") or (
                        "approved" if p.get("approved") else
                        "rejected" if p.get("rejected") else "pending")
                    if status == "approved":
                        node_id = p.get("node_id")
                        if node_id not in STATE["nodes"]:
                            p.update(status="revoked", token=None)
                            save_state(STATE)
                            return self.send_json({"status": "revoked"})
                        if p.get("token_claimed") or not p.get("token"):
                            return self.send_json({
                                "status": "approved", "node_id": node_id,
                                "token_claimed": True})
                        if p.get("token_expires_at") and now() > p["token_expires_at"]:
                            STATE["nodes"].pop(node_id, None)
                            p.update(status="expired", token=None)
                            save_state(STATE)
                            return self.send_json({"status": "expired"})
                        token = p["token"]
                        # Token hanya diberikan sekali.
                        p.update(token=None, token_claimed=True,
                                 claimed_at=now())
                        save_state(STATE)
                        return self.send_json({"status": "approved",
                                               "node_id": node_id,
                                               "token": token})
                    return self.send_json({"status": status})
            return self.send_json({"error": "tidak ditemukan"}, 404)
        self.send_json({"error": "tidak ditemukan"}, 404)

    def route_post(self, path):
        m = re.match(r'^/api/transfer/([0-9a-f]{32})/upload$', path)
        if m:
            return self.transfer_upload(m.group(1))
        if path == "/api/wallpaper/upload":
            return self.upload_wallpaper()
        if path == "/api/backup/restore/preview":
            return self.restore_preview()
        data = self.body_json()
        if path == "/api/setup":
            username = normalize_username(data.get("username"))
            pw = validate_password(data.get("password"))
            if not USERNAME_RE.match(username):
                return self.send_json({"error": "username tidak valid"}, 400)
            with LOCK:
                if STATE["users"]: return self.send_json({"error": "sudah ada admin"}, 400)
                salt, h = hash_pw(pw)
                STATE["users"][username] = {"salt": salt, "hash": h, "role": "admin", "permissions": list(PERMISSIONS)}
                save_state(STATE)
            return self.login_response(username)
        if path == "/api/login":
            username_input = normalize_username(data.get("username"))
            pw = data.get("password")
            if not isinstance(pw, str) or len(pw) > 128:
                raise ApiError("password tidak valid")
            rate_key = (self.client_ip(), username_input.casefold())
            with LOCK:
                locked = _rate_locked(LOGIN_FAILURES, rate_key)
                canonical = find_username_key(username_input)
                user = dict(STATE["users"][canonical]) if canonical else None
            if locked:
                return self.send_json(
                    {"error": "terlalu banyak percobaan login; coba lagi sebentar lagi"}, 429)
            # Timing setara: user tidak ada tetap menjalankan PBKDF2 dummy.
            ok = check_pw(pw, user) if user else dummy_check_pw(pw)
            if not user or not ok:
                with LOCK:
                    _rate_fail(LOGIN_FAILURES, rate_key, limit=8,
                               window=900, lock_seconds=60)
                return self.send_json({"error": "username atau password salah"}, 401)
            with LOCK:
                _rate_clear(LOGIN_FAILURES, rate_key)
            return self.login_response(canonical)
        if path == "/api/logout":
            cookie = SimpleCookie(self.headers.get("Cookie", ""))
            if "abayos_session" in cookie:
                with LOCK:
                    STATE["sessions"].pop(cookie["abayos_session"].value, None); save_state(STATE)
            return self.send_json({"ok": True}, headers={"Set-Cookie": "abayos_session=; Path=/; Max-Age=0; HttpOnly; SameSite=Lax" + self.cookie_secure_attr()})
        if path == "/api/app-order":
            # Urutan ikon per user: tiap user hanya bisa mengubah urutannya sendiri.
            user = self.require()
            if not user: return
            raw = data.get("order")
            if not isinstance(raw, list) or len(raw) > 200:
                return self.send_json({"error": "urutan tidak valid"}, 400)
            order, seen = [], set()
            for key in raw:
                if not valid_app_order_key(key):
                    return self.send_json({"error": "urutan tidak valid"}, 400)
                if key not in seen:
                    seen.add(key); order.append(key)
            with LOCK:
                if user["username"] not in STATE["users"]:
                    return self.send_json({"error": "user tidak ada"}, 404)
                STATE["users"][user["username"]]["app_order"] = order
                save_state(STATE)
            return self.send_json({"ok": True, "order": order})
        if path == "/api/wallpaper":
            # Wallpaper per user: tiap user hanya mengubah wallpaper-nya sendiri.
            user = self.require()
            if not user: return
            with LOCK:
                record = STATE["users"].get(user["username"])
                if not record: return self.send_json({"error": "user tidak ada"}, 404)
                if "type" in data and data["type"] not in ("upload", "builtin"):
                    return self.send_json({"error": "wallpaper tidak valid"}, 400)
                if data.get("type") == "upload":
                    if not wallpaper_file_path((record.get("wallpaper_upload") or {}).get("file")):
                        return self.send_json({"error": "belum ada wallpaper unggahan"}, 400)
                    record["wallpaper"] = {"type": "upload"}
                elif data.get("id") in WALLPAPERS:
                    record["wallpaper"] = {"type": "builtin", "id": data["id"]}
                else:
                    return self.send_json({"error": "wallpaper tidak valid"}, 400)
                save_state(STATE)
                result = public_wallpaper(record)
            return self.send_json({"ok": True, "wallpaper": result})
        if path == "/api/settings/preferences":
            # Preferensi pribadi: tiap user hanya mengubah miliknya sendiri.
            user = self.require()
            if not user: return
            with LOCK:
                record = STATE["users"].get(user["username"])
                if not record: return self.send_json({"error": "user tidak ada"}, 404)
                prefs = record.setdefault("preferences", {})
                if "language" in data:
                    if data["language"] not in ("id", "en"):
                        return self.send_json({"error": "bahasa tidak valid"}, 400)
                    prefs["language"] = data["language"]
                if "metrics_interval" in data:
                    if type(data["metrics_interval"]) is not int \
                            or data["metrics_interval"] not in METRICS_INTERVALS:
                        return self.send_json({"error": "interval tidak valid"}, 400)
                    prefs["metrics_interval"] = data["metrics_interval"]
                save_state(STATE)
                result = public_preferences(record)
            return self.send_json({"ok": True, "preferences": result})
        if path == "/api/settings/password":
            # Ganti password sendiri: verifikasi password lama, sesi lain
            # dikeluarkan, sesi yang sedang dipakai tetap login.
            user = self.require()
            if not user: return
            current_pw = data.get("current_password")
            if not isinstance(current_pw, str) or len(current_pw) > 128:
                raise ApiError("password lama tidak valid")
            new_pw = validate_password(data.get("new_password"))
            with LOCK:
                record = STATE["users"].get(user["username"])
                if not record: return self.send_json({"error": "user tidak ada"}, 404)
                if not check_pw(current_pw, record):
                    return self.send_json({"error": "password lama salah"}, 401)
                if new_pw == current_pw:
                    return self.send_json({"error": "password baru sama dengan password lama"}, 400)
                salt, h = hash_pw(new_pw)
                record["salt"], record["hash"] = salt, h
                keep = self.session_token()
                STATE["sessions"] = {tok: s for tok, s in STATE["sessions"].items()
                                     if tok == keep or s.get("username") != user["username"]}
                save_state(STATE)
            return self.send_json({"ok": True})
        if path == "/api/settings/node-name":
            if not self.require(admin=True): return
            node_id = _req_str(data, "node_id", "", 100)
            name = _req_str(data, "name", "", 200).strip()
            if len(name) > 64 or any(ord(c) < 32 for c in name):
                return self.send_json({"error": "nama node maksimal 64 karakter"}, 400)
            with LOCK:
                if node_id == "local":
                    # Kosong = kembali ke nama bawaan (hostname + node utama).
                    if name: global_settings()["local_node_name"] = name
                    else: global_settings().pop("local_node_name", None)
                    result_name = local_node_name()
                elif node_id in STATE["nodes"]:
                    node = STATE["nodes"][node_id]
                    node["name"] = name or node.get("hostname") or node_id
                    result_name = node["name"]
                else:
                    return self.send_json({"error": "node tidak ditemukan"}, 404)
                save_state(STATE)
            return self.send_json({"ok": True, "node_id": node_id, "name": result_name})
        if path == "/api/settings/timezone":
            # Zona waktu global khusus tampilan ABAYOS; sistem server utuh.
            if not self.require(admin=True): return
            tz = _req_str(data, "timezone", "", 100)
            if tz not in TIMEZONES:
                return self.send_json({"error": "zona waktu tidak valid"}, 400)
            with LOCK:
                global_settings()["timezone"] = tz
                save_state(STATE)
            return self.send_json({"ok": True, "timezone": tz})
        if path == "/api/settings/restart":
            if not self.require(admin=True): return
            cmd = restart_command()
            if not cmd:
                return self.send_json(
                    {"error": "restart hanya tersedia saat ABAYOS jalan sebagai service"}, 501)
            schedule_restart(cmd)
            return self.send_json({"ok": True, "restarting": True})
        if path == "/api/terminal/ticket":
            # Tiket sekali pakai untuk membuka WebSocket terminal;
            # khusus admin, ditegakkan backend (user biasa 403).
            user = self.require(admin=True)
            if not user: return
            if not terminal_available():
                return self.send_json(
                    {"error": "terminal tidak tersedia di platform ini"}, 501)
            return self.send_json(
                {"ticket": terminal_ticket_create(user["username"]),
                 "expires_in": TERMINAL_TICKET_TTL,
                 "idle_timeout": TERMINAL_IDLE_TIMEOUT,
                 "max_duration": TERMINAL_MAX_DURATION})
        if path == "/api/settings/https":
            # HTTPS lokal opsional, khusus admin. HTTP LAN tidak diubah
            # dan tidak pernah di-redirect paksa ke HTTPS.
            if not self.require(admin=True): return
            port = _req_int(data, "port", None, 1024, 65535)
            generate_cert = _req_bool(data, "generate_cert", False)
            enabled = _req_bool(data, "enabled", None) if "enabled" in data else None
            if port is not None:
                if False:
                    return self.send_json(
                        {"error": "port HTTPS harus 1024-65535"}, 400)
                if port == HTTP_PORT:
                    return self.send_json(
                        {"error": "port HTTPS tidak boleh sama dengan port HTTP (%d)"
                                  % HTTP_PORT}, 400)
            # Generate + simpan + apply satu rangkaian terserialisasi:
            # dua regenerasi bersamaan tidak berebut file sertifikat
            # maupun port (C5). Sertifikat baru dimuat lewat
            # force_restart sinkron, tanpa sleep tebak-tebakan.
            with HTTPS_LOCK:
                if generate_cert:
                    try:
                        generate_https_cert()
                    except RuntimeError as e:
                        return self.send_json({"error": str(e)}, 500)
                with LOCK:
                    cfg = https_settings()
                    if port is not None:
                        cfg["port"] = port
                    if enabled is not None:
                        cfg["enabled"] = enabled
                    save_state(STATE)
                apply_https_settings(BIND_HOST,
                                     force_restart=generate_cert)
            return self.send_json({"ok": True, "https": https_status()})
        if path == "/api/catalog/refresh":
            if not self.require(admin=True): return
            return self.send_json(fetch_catalog())
        if path == "/api/install":
            user = self.require("install_apps")
            if not user: return
            app_id = _req_str(data, "app_id", "", 200, required=True)
            if not valid_catalog_id(app_id):
                return self.send_json({"error": "id aplikasi katalog tidak valid"}, 400)
            force = _req_bool(data, "force", False)
            node_mode = _req_str(data, "node_mode", "auto", 20) or "auto"
            storage_mode = _req_str(data, "storage_mode", "auto", 20) or "auto"
            if node_mode not in ("auto", "manual"):
                return self.send_json({"error": "mode node tidak valid"}, 400)
            if storage_mode not in ("auto", "manual"):
                return self.send_json({"error": "mode folder data tidak valid"}, 400)
            storage_raw = _req_str(data, "storage_path", "", 500)
            if storage_mode == "manual" and not storage_raw.strip():
                return self.send_json(
                    {"error": "folder data wajib diisi bila memilih folder sendiri"}, 400)
            cat = load_catalog()
            app = next((a for a in cat["apps"] if a["id"] == app_id), None)
            if not app: return self.send_json({"error": "aplikasi tidak ada di katalog"}, 404)
            nodes = all_nodes()
            if node_mode == "manual":
                node_id = _req_str(data, "node_id", "", 100, required=True)
                node = next((n for n in nodes if n["id"] == node_id), None)
                if not node or not node["online"]:
                    return self.send_json({"error": "node tidak online"}, 400)
            else:
                node = pick_node(nodes)
                if not node: return self.send_json({"error": "tidak ada node online"}, 400)
            can_view = user["role"] == "admin" or "view_dashboard" in user["permissions"]
            if not force:
                already = installed_match(app, [node])
                if already:
                    body = {
                        "error": "%s sudah terpasang%s. Buka aplikasinya dari "
                                 "Aplikasi Terpasang, atau pilih Install Salinan Lain "
                                 "di detail App Store bila memang ingin salinan kedua."
                                 % (app["title"],
                                    (" di %s (port %s)" % (node["name"], already["port"]))
                                    if can_view and already.get("port") else
                                    (" di %s" % node["name"]) if can_view else ""),
                        "code": "already_installed"}
                    if can_view:
                        body["installed"] = already
                    return self.send_json(body, 409)
            if storage_mode == "manual":
                # Validasi awal di controller; node tujuan memvalidasi
                # ulang dan membuat storage salinan unik bila perlu.
                try:
                    storage = validate_storage_path(
                        storage_raw, actor_admin=user["role"] == "admin",
                        allow_existing_nonempty=True)
                except ApiError as e:
                    return self.send_json({"error": str(e)}, e.status)
            else:
                short = slugify(app["title"]) or "app"
                storage = os.path.join(APPS_DIR, short)
            try:
                compose = get_compose_text(app)
            except Exception:
                return self.send_json({
                    "error": "gagal mengunduh definisi %s dari katalog. "
                             "Periksa koneksi internet server lalu coba lagi."
                             % app["title"],
                    "code": "compose_fetch_failed"}, 502)
            # Aplikasi berbahaya ditolak sebelum job dibuat untuk
            # non-admin (node tujuan memeriksa ulang juga).
            if user["role"] != "admin":
                try:
                    probe_doc = yaml.safe_load(compose) if yaml else None
                except Exception:
                    probe_doc = None
                if isinstance(probe_doc, dict):
                    # Transform lokal hanya untuk klasifikasi; storage
                    # sementara adalah folder aplikasi itu sendiri.
                    try:
                        transform_compose(
                            compose, app["id"],
                            os.path.join(APPS_DIR, slugify(app["title"]) or "app"),
                            title=app["title"], icon=app.get("icon"),
                            actor_admin=False)
                    except RuntimeError as e:
                        status = 403 if "hanya bisa diinstall admin" in str(e) else 400
                        return self.send_json({"error": str(e)}, status)
            job = dispatch(node["id"], "install", {
                "app_id": app["id"], "compose": compose,
                "storage_path": storage, "storage_mode": storage_mode,
                "title": app["title"], "icon": app.get("icon"),
                "force": force, "_actor_admin": user["role"] == "admin"},
                owner=user["username"], permission="install_apps")
            return self.send_json({"job": public_job(job), "node": node["name"],
                                   "node_id": node["id"], "app": app["title"],
                                   "placement": placement_info(nodes)})
        if path == "/api/uninstall":
            user = self.require(admin=True)
            if not user: return
            node_id = _req_str(data, "node_id", "local", 100) or "local"
            app_id = _req_str(data, "app_id", None, 200)
            group_id = _req_str(data, "group_id", None, 300)
            if not app_id and not group_id:
                return self.send_json({"error": "app_id atau group_id wajib diisi"}, 400)
            job = dispatch(node_id, "uninstall",
                           {"app_id": app_id, "group_id": group_id,
                            "delete_data": _req_bool(data, "delete_data", False)},
                           wait=True, owner=user["username"], permission="admin")
            return self.send_job(job)
        if path == "/api/apps/check-updates":
            user = self.require("manage_apps")
            if not user: return
            node_id = _req_str(data, "node_id", "local", 100) or "local"
            group_id = _req_str(data, "group_id", None, 300)
            job = dispatch(node_id, "check_updates",
                           {"group_id": group_id},
                           on_done=lambda result: store_update_results(node_id, result),
                           owner=user["username"], permission="manage_apps")
            return self.send_json({"job": public_job(job)})
        if path == "/api/apps/update":
            user = self.require(admin=True)
            if not user: return
            node_id = _req_str(data, "node_id", "local", 100) or "local"
            group_id = _req_str(data, "group_id", "", 300, required=True)
            def after_update(result):
                with LOCK:
                    store = STATE.setdefault("updates", {})
                    key = node_id + "|" + group_id
                    info = dict(store.get(key) or {})
                    info.update(checked_at=now(),
                                update_available=bool(result.get("rolled_back")),
                                last_update=result)
                    store[key] = info
                    save_state(STATE)
            job = dispatch(node_id, "update_app", {"group_id": group_id},
                           on_done=after_update, owner=user["username"],
                           permission="admin")
            return self.send_json({"job": public_job(job)})
        if path == "/api/apps/detail":
            user = self.require("view_dashboard")
            if not user: return
            node_id = _req_str(data, "node_id", "local", 100) or "local"
            group_id = _req_str(data, "group_id", "", 300, required=True)
            job = dispatch(node_id, "app_detail", {"group_id": group_id},
                           wait=True, owner=user["username"],
                           permission="view_dashboard")
            return self.send_job(job, result_only=True)
        if path == "/api/apps/edit":
            user = self.require(admin=True)
            if not user: return
            node_id = _req_str(data, "node_id", "local", 100) or "local"
            group_id = _req_str(data, "group_id", "", 300, required=True)
            ports = data.get("ports") or []
            if not isinstance(ports, list):
                return self.send_json({"error": "daftar port tidak valid"}, 400)
            payload = {"group_id": group_id, "ports": ports,
                       "data_path": _req_str(data, "data_path", "", 500)}
            job = dispatch(node_id, "edit_app", payload,
                           owner=user["username"], permission="admin")
            return self.send_json({"job": public_job(job)})
        if path == "/api/custom/preview":
            user = self.require("install_apps")
            if not user: return
            existing_ports, existing_names = None, None
            node_id = _req_str(data, "node_id", None, 100)
            node_mode = _req_str(data, "node_mode", "auto", 20) or "auto"
            if node_mode not in ("auto", "manual"):
                return self.send_json({"ok": False,
                                       "errors": ["mode node tidak valid"],
                                       "warnings": [], "services": []})
            if node_id and node_id != "local":
                node = next((n for n in all_nodes() if n["id"] == node_id), None)
                if node:
                    existing_ports = set()
                    for a in node.get("apps") or []:
                        for c in a.get("containers") or []:
                            for d in c.get("port_details") or []:
                                existing_ports.add((d["host"], d["protocol"]))
                            if not c.get("port_details"):
                                for p in c.get("ports") or []:
                                    existing_ports.add((p, "tcp"))
                                    existing_ports.add((p, "udp"))
                    existing_names = {c["name"] for a in node.get("apps") or []
                                      for c in a.get("containers") or []}
            try:
                return self.send_json(preview_custom(
                    data, existing_ports, existing_names,
                    check_local_collision=not (node_id and node_id != "local"),
                    actor_admin=user["role"] == "admin"))
            except (ApiError, RuntimeError) as e:
                return self.send_json({"ok": False, "errors": [str(e)],
                                       "warnings": [], "services": []}, 200)
        if path == "/api/custom/install":
            user = self.require("install_apps")
            if not user: return
            node_mode = _req_str(data, "node_mode", "auto", 20) or "auto"
            if node_mode not in ("auto", "manual"):
                return self.send_json({"error": "mode node tidak valid"}, 400)
            nodes = all_nodes()
            if node_mode == "manual":
                node_id = _req_str(data, "node_id", "", 100, required=True)
                node = next((n for n in nodes if n["id"] == node_id), None)
                if not node or not node["online"]:
                    return self.send_json({"error": "node tidak online"}, 400)
            else:
                node = pick_node(nodes)
                if not node:
                    return self.send_json({"error": "tidak ada node online"}, 400)
            payload = {k: data.get(k) for k in
                       ("mode", "title", "name", "app_id", "image", "host_port",
                        "container_port", "container_data_path", "env", "command",
                        "compose", "storage_mode", "storage_path", "port_mode")}
            payload["_actor_admin"] = user["role"] == "admin"
            # Validasi awal agar error tipe/storage langsung 400, bukan
            # hanya muncul sebagai job error belakangan.
            try:
                preview = preview_custom(
                    payload, actor_admin=user["role"] == "admin",
                    existing_ports=None if node["id"] == "local" else set(),
                    existing_names=None if node["id"] == "local" else set(),
                    check_local_collision=(node["id"] == "local"))
            except (ApiError, RuntimeError) as e:
                return self.send_json({"error": str(e)}, 400)
            if preview["errors"]:
                return self.send_json({"error": "; ".join(preview["errors"])}, 400)
            job = dispatch(node["id"], "custom_install", payload,
                           owner=user["username"], permission="install_apps")
            return self.send_json({"job": public_job(job), "node": node["name"],
                                   "node_id": node["id"],
                                   "placement": placement_info(nodes)})
        if path == "/api/backup/restore/confirm":
            user = self.require(admin=True)
            if not user: return
            if data.get("confirm") is not True:
                return self.send_json({"error": "konfirmasi restore wajib dicentang"}, 400)
            token = _req_str(data, "token", "", 100)
            if not re.match(r'^[0-9a-f]{32}$', token):
                return self.send_json({"error": "token restore tidak valid"}, 400)
            password = data.get("password")
            if not isinstance(password, str) or len(password) > 128:
                raise ApiError("password tidak valid")
            with LOCK:
                record = dict(STATE["users"].get(user["username"]) or {})
            if not record or not check_pw(password, record):
                return self.send_json({"error": "password admin salah"}, 401)
            folder = os.path.join(DATA_DIR, "restore-pending")
            pending = os.path.join(folder, token + ".zip")
            meta_file = os.path.join(folder, token + ".json")
            if not os.path.isfile(pending) or not os.path.isfile(meta_file):
                return self.send_json({"error": "file restore kedaluwarsa; unggah ulang"}, 404)
            try:
                with open(meta_file) as f:
                    pending_meta = json.load(f)
            except Exception:
                pending_meta = {}
            # Preview terikat admin yang membuatnya + isi file yang sama.
            if pending_meta.get("username") != user["username"]:
                return self.send_json(
                    {"error": "file restore ini dibuat admin lain; unggah ulang"}, 403)
            if now() - int(pending_meta.get("created", 0)) > 600:
                for f in (pending, meta_file):
                    try: os.remove(f)
                    except OSError: pass
                return self.send_json({"error": "file restore kedaluwarsa; unggah ulang"}, 404)
            with open(pending, "rb") as f:
                zip_data = f.read()
            if hashlib.sha256(zip_data).hexdigest() != pending_meta.get("sha256"):
                return self.send_json(
                    {"error": "file restore berubah sejak preview; unggah ulang"}, 400)
            try:
                summary = apply_restore(zip_data, user["username"],
                                        self.session_token())
            except ApiError as e:
                return self.send_json({"error": str(e)}, e.status)
            except RuntimeError as e:
                return self.send_json({"error": str(e)}, 400)
            finally:
                for f in (pending, meta_file):
                    try: os.remove(f)
                    except OSError: pass
            try: apply_https_settings(BIND_HOST)
            except Exception: pass
            return self.send_json({"ok": True, "summary": summary})
        # Route grup HARUS sebelum route container tunggal, kalau tidak
        # segmen "group" tertangkap sebagai nama container (bug B1).
        m = re.match(r'^/api/apps/([^/]+)/group/action$', path)
        if m:
            user = self.require("manage_apps")
            if not user: return
            action = _req_str(data, "action", "", 20)
            if action not in ("start", "stop", "restart"):
                return self.send_json(
                    {"error": "aksi tidak dikenal; gunakan start, stop, atau restart"}, 400)
            containers = data.get("containers")
            if not isinstance(containers, list) or not containers:
                return self.send_json({"error": "daftar container tidak valid"}, 400)
            job = dispatch(urllib.parse.unquote(m.group(1)), "group_action",
                           {"containers": containers, "action": action},
                           wait=True, owner=user["username"],
                           permission="manage_apps")
            return self.send_job(job)
        m = re.match(r'^/api/apps/([^/]+)/group/logs$', path)
        if m:
            user = self.require("view_logs")
            if not user: return
            containers = data.get("containers")
            if not isinstance(containers, list) or not containers:
                return self.send_json({"error": "daftar container tidak valid"}, 400)
            job = dispatch(urllib.parse.unquote(m.group(1)), "group_logs",
                           {"containers": containers}, wait=True,
                           owner=user["username"], permission="view_logs")
            return self.send_job(job, result_only=True)
        m = re.match(r'^/api/apps/([^/]+)/([^/]+)/action$', path)
        if m:
            user = self.require("manage_apps")
            if not user: return
            action = _req_str(data, "action", "", 20)
            if action not in ("start", "stop", "restart"):
                return self.send_json(
                    {"error": "aksi tidak dikenal; gunakan start, stop, atau restart"}, 400)
            job = dispatch(urllib.parse.unquote(m.group(1)), "action",
                           {"container": urllib.parse.unquote(m.group(2)),
                            "action": action}, wait=True,
                           owner=user["username"], permission="manage_apps")
            return self.send_job(job)
        if path == "/api/users":
            if not self.require(admin=True): return
            username = normalize_username(data.get("username"))
            pw = validate_password(data.get("password"))
            if not USERNAME_RE.match(username):
                return self.send_json({"error": "username tidak valid"}, 400)
            role, perms = validate_role_permissions(data)
            role = role or "user"
            perms = perms if perms is not None else []
            salt, h = hash_pw(pw)
            with LOCK:
                if find_username_key(username):
                    return self.send_json(
                        {"error": "username sudah ada (termasuk beda kapital)"}, 400)
                STATE["users"][username] = {"salt": salt, "hash": h,
                                            "role": role, "permissions": perms}
                save_state(STATE)
            return self.send_json({"ok": True, "username": username})
        m = re.match(r'^/api/users/([^/]+)/permissions$', path)
        if m:
            actor = self.require(admin=True)
            if not actor: return
            username_input = normalize_username(urllib.parse.unquote(m.group(1)))
            role, perms = validate_role_permissions(data, require_one=True)
            with LOCK:
                canonical = find_username_key(username_input)
                if not canonical:
                    return self.send_json({"error": "user tidak ada"}, 404)
                record = STATE["users"][canonical]
                new_role = role if role is not None else record["role"]
                new_perms = perms if perms is not None else list(record.get("permissions") or [])
                if record["role"] == "admin" and new_role != "admin" \
                        and admin_count() <= 1:
                    return self.send_json(
                        {"error": "admin terakhir tidak bisa diturunkan"}, 400)
                changed = (new_role != record["role"]
                           or set(new_perms) != set(record.get("permissions") or []))
                record["role"] = new_role
                record["permissions"] = new_perms
                if changed:
                    # Hak berubah: sesi lama user itu dicabut. Sesi actor
                    # sendiri dipertahankan hanya bila ia tetap admin.
                    keep = self.session_token() if (
                        canonical == actor["username"] and new_role == "admin") else None
                    revoke_sessions(canonical, keep_token=keep)
                save_state(STATE)
            return self.send_json({"ok": True, "username": canonical,
                                   "role": new_role, "permissions": new_perms})
        m = re.match(r'^/api/users/([^/]+)/reset-password$', path)
        if m:
            actor = self.require(admin=True)
            if not actor: return
            username_input = normalize_username(urllib.parse.unquote(m.group(1)))
            new_pw = validate_password(data.get("password"))
            salt, h = hash_pw(new_pw)
            with LOCK:
                canonical = find_username_key(username_input)
                if not canonical:
                    return self.send_json({"error": "user tidak ada"}, 404)
                record = STATE["users"][canonical]
                record["salt"], record["hash"] = salt, h
                # Semua sesi user itu dicabut; sesi admin sendiri
                # dipertahankan hanya bila ia mereset passwordnya sendiri.
                keep = self.session_token() if canonical == actor["username"] else None
                revoke_sessions(canonical, keep_token=keep)
                save_state(STATE)
            return self.send_json({"ok": True, "username": canonical})
        if path == "/api/nodes/invite":
            if not self.require(admin=True): return
            code = "%06d" % secrets.randbelow(1000000)
            with LOCK:
                # Invite baru membatalkan semua invite lama.
                STATE["invites"] = {code: {"created": now(),
                                           "expires": now() + 900}}
                save_state(STATE)
            return self.send_json({"code": code, "expires_in": 900})
        m = re.match(r'^/api/nodes/pending/([^/]+)/(approve|reject)$', path)
        if m:
            if not self.require(admin=True): return
            jid, act = m.group(1), m.group(2)
            with LOCK:
                _prune_pending_agents()
                p = STATE["pending_agents"].get(jid)
                if not p: return self.send_json({"error": "tidak ditemukan"}, 404)
                status = p.get("status", "pending")
                if act == "approve":
                    if status == "approved" and p.get("node_id") in STATE["nodes"]:
                        return self.send_json({"ok": True, "already_approved": True,
                                               "node_id": p["node_id"]})
                    if status != "pending":
                        return self.send_json(
                            {"error": "pending ini sudah %s dan tidak bisa diubah"
                                      % status}, 409)
                    nid = secrets.token_hex(6); token = secrets.token_urlsafe(32)
                    STATE["nodes"][nid] = {"name": p["name"], "hostname": p.get("hostname"),
                                           "token": token, "last_seen": 0,
                                           "metrics": None, "apps": []}
                    p.update(status="approved", approved=True, node_id=nid,
                             token=token, token_claimed=False,
                             token_expires_at=now() + 600, approved_at=now())
                    save_state(STATE)
                    return self.send_json({"ok": True, "node_id": nid})
                else:
                    if status == "rejected":
                        return self.send_json({"ok": True, "already_rejected": True})
                    if status != "pending":
                        return self.send_json(
                            {"error": "pending ini sudah %s dan tidak bisa diubah; "
                                      "hapus node untuk mencabut akses" % status}, 409)
                    p.update(status="rejected", rejected=True, token=None)
                    save_state(STATE)
                    return self.send_json({"ok": True})
        if path.startswith("/api/network/"):
            if not self.require(admin=True): return
            node_id = data.get("node") or "local"
            if not isinstance(node_id, str) or len(node_id) > 100:
                return self.send_json({"error": "node tidak valid"}, 400)
            try:
                if path == "/api/network/wifi/scan":
                    return self.send_json(network_node_call(
                        node_id, "network_scan", {}, timeout=120))
                if path == "/api/network/wifi/connect":
                    ssid, password = validate_wifi_connect(
                        data.get("ssid"), data.get("password"))
                    return self.send_json(network_node_call(
                        node_id, "network_connect",
                        {"ssid": ssid, "password": password},
                        timeout=300, sensitive=True))
                if path == "/api/network/wifi/disconnect":
                    return self.send_json(network_node_call(
                        node_id, "network_disconnect", {}, timeout=90))
                if path == "/api/network/ap":
                    if not isinstance(data.get("enabled"), bool):
                        raise ApiError("nilai AP tidak valid")
                    return self.send_json(network_node_call(
                        node_id, "network_ap",
                        {"enabled": data["enabled"]}, timeout=90))
                if path == "/api/network/ap/config":
                    ssid, security, password = validate_ap_config(
                        data.get("ssid"), data.get("security"),
                        data.get("password"))
                    return self.send_json(network_node_call(
                        node_id, "network_ap_config",
                        {"ssid": ssid, "security": security,
                         "password": password},
                        timeout=120, sensitive=True))
                if path == "/api/network/wifi/radio":
                    if not isinstance(data.get("enabled"), bool):
                        raise ApiError("nilai radio Wi-Fi tidak valid")
                    return self.send_json(network_node_call(
                        node_id, "network_radio",
                        {"enabled": data["enabled"]}, timeout=60))
            except ApiError as e:
                return self.send_json({"error": str(e)}, e.status)
            return self.send_json({"error": "tidak ditemukan"}, 404)
        if path == "/api/disks/eject":
            user = self.require(admin=True)
            if not user: return
            try:
                result = node_call(_req_str(data, "node", "local", 100) or "local",
                                   "disk_eject",
                                   {"path": _req_str(data, "path", "", 500)},
                                   timeout=90)
            except ApiError as e:
                return self.send_json({"error": str(e)}, e.status)
            except RuntimeError as e:
                return self.send_json({"error": str(e)}, 400)
            return self.send_json(result)
        if path == "/api/files/mkdir":
            user = self.require(admin=True)
            if not user: return
            try:
                result = node_call(_req_str(data, "node", "local", 100) or "local",
                                   "file_mkdir",
                                   {"path": _req_str(data, "path", "", 1000)},
                                   timeout=60)
            except ApiError as e:
                return self.send_json({"error": str(e)}, e.status)
            except RuntimeError as e:
                return self.send_json({"error": str(e)}, 400)
            return self.send_json(result)
        if path == "/api/files/copy":
            user = self.require(admin=True)
            if not user: return
            payload = {
                "src_node": _req_str(data, "src_node", "local", 100) or "local",
                "src_path": _req_str(data, "src_path", "", 1000, required=True),
                "dst_node": _req_str(data, "dst_node", "local", 100) or "local",
                "dst_dir": _req_str(data, "dst_dir", "", 1000, required=True),
                "policy": _req_str(data, "policy", "fail", 20) or "fail"}
            if payload["policy"] not in CONFLICT_POLICIES:
                return self.send_json({"error": "kebijakan konflik tidak valid"}, 400)
            job = start_orchestrated_job(
                "file_copy", lambda job_id: do_file_copy(job_id, payload),
                owner=user["username"], permission="admin")
            return self.send_json({"job": public_job(job)})
        if path == "/api/apps/move/preview":
            user = self.require(admin=True)
            if not user: return
            src_node = _req_str(data, "src_node", "local", 100) or "local"
            group_id = _req_str(data, "group_id", "", 300, required=True)
            try:
                plan = node_call(src_node, "move_plan",
                                 {"group_id": group_id}, timeout=600)
            except ApiError as e:
                return self.send_json({"error": str(e)}, e.status)
            except RuntimeError as e:
                return self.send_json({"error": str(e)}, 400)
            return self.send_json({
                "plan": plan, "src_node": src_node,
                "placement": placement_info(nodes_metrics(cpu_update=False), exclude=src_node)})
        if path == "/api/apps/move":
            user = self.require(admin=True)
            if not user: return
            payload = {
                "src_node": _req_str(data, "src_node", "local", 100) or "local",
                "dst_node": _req_str(data, "dst_node", "", 100, required=True),
                "group_id": _req_str(data, "group_id", "", 300, required=True),
                "delete_source": _req_bool(data, "delete_source", True)}
            if payload["dst_node"] == payload["src_node"]:
                return self.send_json(
                    {"error": "node tujuan harus berbeda dari node asal"}, 400)
            job = start_orchestrated_job(
                "app_move", lambda job_id: do_app_move(job_id, payload),
                owner=user["username"], permission="admin")
            return self.send_json({"job": public_job(job)})
        if path == "/api/agent/join":
            code = data.get("code")
            if not isinstance(code, str) or not re.match(r'^\d{6}$', code.strip()):
                raise ApiError("kode pairing tidak valid")
            code = code.strip()
            name = _req_str(data, "name", "", 100).strip()
            hostname = _req_str(data, "hostname", "", 100).strip()
            if any(ord(c) < 32 for c in name + hostname):
                raise ApiError("nama node tidak valid")
            rate_key = self.client_ip()
            with LOCK:
                if _rate_locked(PAIRING_FAILURES, rate_key):
                    return self.send_json(
                        {"error": "terlalu banyak percobaan pairing; coba lagi nanti"}, 429)
                _prune_pending_agents()
                inv = STATE["invites"].get(code)
                if not inv or inv["expires"] < now():
                    _rate_fail(PAIRING_FAILURES, rate_key, limit=10,
                               window=600, lock_seconds=300)
                    return self.send_json(
                        {"error": "kode pairing salah atau kedaluwarsa"}, 401)
                del STATE["invites"][code]
                _rate_clear(PAIRING_FAILURES, rate_key)
                jid = secrets.token_hex(8); secret = secrets.token_urlsafe(24)
                STATE["pending_agents"][jid] = {
                    "name": name or hostname or "STB baru",
                    "hostname": hostname or None, "secret": secret,
                    "created": now(), "expires_at": now() + 900,
                    "status": "pending"}
                save_state(STATE)
            return self.send_json({"join_id": jid, "secret": secret, "status": "pending"})
        if path == "/api/agent/heartbeat":
            nid = self.agent_node()
            if not nid: return self.send_json({"error": "token agent salah"}, 401)
            metrics_data = data.get("metrics")
            apps_data = data.get("apps")
            if metrics_data is not None and not isinstance(metrics_data, dict):
                raise ApiError("metrics agent tidak valid")
            if apps_data is not None and not isinstance(apps_data, list):
                raise ApiError("apps agent tidak valid")
            with LOCK:
                node = STATE["nodes"][nid]
                node.update(last_seen=now(), metrics=metrics_data,
                            address=self.client_ip())
                if apps_data is not None: node["apps"] = apps_data
                # Heartbeat tiap 2 dtk tidak perlu menulis state tiap kali;
                # cukup sekali semenit agar flash tidak aus dan jendela
                # rusak saat mati listrik kecil.
                global _LAST_HB_SAVE
                if now() - _LAST_HB_SAVE >= 60:
                    _LAST_HB_SAVE = now(); save_state(STATE)
            return self.send_json({"ok": True})
        m = re.match(r'^/api/agent/commands/([^/]+)/result$', path)
        if m:
            nid = self.agent_node()
            if not nid: return self.send_json({"error": "token agent salah"}, 401)
            status = data.get("status", "done")
            if status not in ("done", "error"):
                raise ApiError("status hasil perintah tidak valid")
            if data.get("error") is not None and not isinstance(data.get("error"), str):
                raise ApiError("error hasil perintah tidak valid")
            with LOCK:
                c = STATE["commands"].get(m.group(1))
                if not c or c["node"] != nid:
                    return self.send_json({"error": "perintah tidak ditemukan"}, 404)
                if c.get("status") in ("cancelled", "done", "error"):
                    return self.send_json(
                        {"error": "perintah sudah selesai/dibatalkan"}, 409)
                if c.get("expires_at") and now() > c["expires_at"]:
                    c.update(status="error",
                             error="perintah sudah kedaluwarsa dan dibatalkan",
                             error_status=410)
                    save_state(STATE)
                    return self.send_json({"error": "perintah kedaluwarsa"}, 410)
                error_status = data.get("error_status")
                if type(error_status) is not int or not (400 <= error_status < 600):
                    error_status = None
                    if status == "error" and data.get("error"):
                        text = data["error"]
                        if "tidak ditemukan" in text:
                            error_status = 404
                        elif "sudah ada" in text or "sudah terpasang" in text:
                            error_status = 409
                        elif "tidak valid" in text or "tidak dikenal" in text:
                            error_status = 400
                c.update(status=status, result=data.get("result"),
                         error=data.get("error"), error_status=error_status)
                save_state(STATE)
            return self.send_json({"ok": True})
        self.send_json({"error": "tidak ditemukan"}, 404)

    def route_delete(self, path):
        # Body DELETE bila ada harus JSON object valid juga.
        if self.headers.get("Content-Length"):
            self.body_json()
        m = re.match(r'^/api/users/([^/]+)$', path)
        if m:
            user = self.require(admin=True)
            if not user: return
            username_input = normalize_username(urllib.parse.unquote(m.group(1)))
            with LOCK:
                canonical = find_username_key(username_input)
                if not canonical:
                    return self.send_json({"error": "user tidak ada"}, 404)
                if canonical == user["username"]:
                    return self.send_json(
                        {"error": "tidak bisa menghapus diri sendiri"}, 400)
                record = STATE["users"][canonical]
                if record.get("role") == "admin" and admin_count() <= 1:
                    return self.send_json(
                        {"error": "admin terakhir tidak bisa dihapus"}, 400)
                removed = STATE["users"].pop(canonical)
                # Sesi user terhapus dicabut permanen; username yang
                # dibuat ulang tidak menghidupkan cookie lama.
                revoke_sessions(canonical)
                save_state(STATE)
            remove_wallpaper_file((removed.get("wallpaper_upload") or {}).get("file"))
            return self.send_json({"ok": True, "username": canonical})
        m = re.match(r'^/api/nodes/([^/]+)$', path)
        if m:
            if not self.require(admin=True): return
            node_id = urllib.parse.unquote(m.group(1))
            with LOCK:
                if node_id not in STATE["nodes"]:
                    return self.send_json({"error": "node tidak ditemukan"}, 404)
                STATE["nodes"].pop(node_id)
                # Token pairing node ini tidak diberikan lagi dan
                # perintah antreannya dibatalkan.
                for pending in STATE.get("pending_agents", {}).values():
                    if pending.get("node_id") == node_id:
                        pending.update(status="revoked", token=None)
                for cmd in STATE.get("commands", {}).values():
                    if cmd.get("node") == node_id and cmd.get("status") in ("queued", "running"):
                        cmd.update(status="cancelled",
                                   error="node dihapus; perintah dibatalkan",
                                   error_status=410)
                save_state(STATE)
            return self.send_json({"ok": True})
        self.send_json({"error": "tidak ditemukan"}, 404)

    def restore_preview(self):
        """Tahap 1 restore: terima zip mentah, validasi, simpan sementara
        (10 menit) dan kembalikan ringkasan untuk konfirmasi admin."""
        user = self.require(admin=True)
        if not user: return
        try: n = int(self.headers.get("Content-Length") or 0)
        except ValueError: n = 0
        if n <= 0:
            return self.send_json({"error": "file cadangan kosong"}, 400)
        if n > BACKUP_MAX_ZIP:
            remaining = min(n, BACKUP_MAX_ZIP + 1024 * 1024)
            while remaining > 0:
                chunk = self.rfile.read(min(65536, remaining))
                if not chunk: break
                remaining -= len(chunk)
            self.close_connection = True
            return self.send_json({"error": "file cadangan maksimal 64 MB"}, 413)
        data = self.rfile.read(n)
        try:
            manifest, restored, entries = _read_backup_zip(data)
        except ApiError as e:
            return self.send_json({"error": str(e)}, e.status)
        except RuntimeError as e:
            return self.send_json({"error": str(e)}, 400)
        folder = os.path.join(DATA_DIR, "restore-pending")
        os.makedirs(folder, exist_ok=True)
        # Bersihkan unggahan restore lama yang kedaluwarsa.
        for name in os.listdir(folder):
            path = os.path.join(folder, name)
            try:
                if now() - int(os.path.getmtime(path)) > 600:
                    os.remove(path)
            except OSError: pass
        token = secrets.token_hex(16)
        pending = os.path.join(folder, token + ".zip")
        with open(pending, "wb") as f:
            f.write(data)
        # Metadata pengikat: hanya admin pembuat preview yang bisa
        # confirm, dan hanya untuk isi file yang sama persis.
        with open(os.path.join(folder, token + ".json"), "w") as f:
            json.dump({"username": user["username"], "created": now(),
                       "sha256": hashlib.sha256(data).hexdigest()}, f)
        for suffix in (".zip", ".json"):
            try: os.chmod(os.path.join(folder, token + suffix), 0o600)
            except OSError: pass
        summary = backup_summary(manifest, restored, entries, user["username"])
        return self.send_json({"ok": True, "token": token, "summary": summary})

    def upload_wallpaper(self):
        user = self.require()
        if not user: return
        try: n = int(self.headers.get("Content-Length") or 0)
        except ValueError: n = 0
        if n <= 0: return self.send_json({"error": "file kosong"}, 400)
        if n > WALLPAPER_MAX_BYTES:
            # Kuras body secukupnya agar klien menerima 413 dengan bersih,
            # bukan koneksi putus di tengah unggahan.
            remaining = min(n, 20 * 1024 * 1024)
            while remaining > 0:
                chunk = self.rfile.read(min(65536, remaining))
                if not chunk: break
                remaining -= len(chunk)
            if n > 20 * 1024 * 1024: self.close_connection = True
            return self.send_json({"error": "gambar maksimal 5 MB"}, 413)
        data = self.rfile.read(n)
        ext, dims = validate_image(data)
        if not ext:
            return self.send_json(
                {"error": "file bukan gambar JPG, PNG, GIF, atau WebP yang valid"}, 400)
        if dims[0] > 8000 or dims[1] > 8000 or dims[0] * dims[1] > 40_000_000:
            return self.send_json({"error": "resolusi gambar terlalu besar"}, 400)
        version = hashlib.sha256(data).hexdigest()[:16]
        filename = "%s-%s%s" % (re.sub(r'[^A-Za-z0-9_.-]', '-', user["username"]),
                                secrets.token_hex(6), ext)
        folder = wallpaper_dir(create=True)
        tmp = os.path.join(folder, filename + ".tmp")
        try:
            with open(tmp, "wb") as f: f.write(data)
            os.replace(tmp, os.path.join(folder, filename))
            os.chmod(os.path.join(folder, filename), 0o644)
        except OSError as e:
            try: os.remove(tmp)
            except OSError: pass
            return self.send_json({"error": "gagal menyimpan wallpaper"}, 500)
        old_file = None
        with LOCK:
            record = STATE["users"].get(user["username"])
            if not record:
                remove_wallpaper_file(filename)
                return self.send_json({"error": "user tidak ada"}, 404)
            old_file = (record.get("wallpaper_upload") or {}).get("file")
            record["wallpaper_upload"] = {"file": filename, "version": version}
            record["wallpaper"] = {"type": "upload"}
            save_state(STATE)
            result = public_wallpaper(record)
        if old_file and old_file != filename: remove_wallpaper_file(old_file)
        return self.send_json({"ok": True, "wallpaper": result})
    def terminal_ws(self, q):
        """Upgrade ke WebSocket terminal. Semua pemeriksaan (admin,
        Origin, tiket sekali pakai) dilakukan sebelum upgrade, jadi
        user biasa menerima 403 dan anonim 401 sebagai JSON biasa."""
        user = self.require(admin=True)
        if not user: return
        if not terminal_available():
            return self.send_json(
                {"error": "terminal tidak tersedia di platform ini"}, 501)
        if (self.headers.get("Upgrade", "").lower() != "websocket"
                or not self.headers.get("Sec-WebSocket-Key")):
            return self.send_json({"error": "butuh upgrade websocket"}, 400)
        origin = self.headers.get("Origin")
        if origin:
            origin_host = urllib.parse.urlparse(origin).netloc
            if origin_host != self.headers.get("Host", ""):
                return self.send_json({"error": "origin tidak cocok"}, 403)
        if not terminal_ticket_use(q.get("ticket", [""])[0], user["username"]):
            return self.send_json(
                {"error": "tiket terminal tidak valid atau kedaluwarsa"}, 403)
        self.send_response(101)
        self.send_header("Upgrade", "websocket")
        self.send_header("Connection", "Upgrade")
        self.send_header("Sec-WebSocket-Accept",
                         ws_accept_key(self.headers["Sec-WebSocket-Key"]))
        self.end_headers()
        self.wfile.flush()
        self.close_connection = True
        run_terminal_session(self, user["username"])
    def cookie_secure_attr(self):
        # Cookie sesi dari koneksi HTTPS ditandai Secure (hanya dikirim
        # lewat HTTPS); login HTTP LAN dan HTTPS jadi sesi terpisah.
        return "; Secure" if isinstance(self.connection, ssl.SSLSocket) else ""
    def login_response(self, username):
        token = secrets.token_urlsafe(32)
        with LOCK:
            STATE["sessions"][token] = {"username": username, "expires": now() + 7 * 86400}
            save_state(STATE)
        return self.send_json({"ok": True, "username": username},
                              headers={"Set-Cookie": "abayos_session=%s; Path=/; Max-Age=%d; HttpOnly; SameSite=Lax%s" % (token, 7 * 86400, self.cookie_secure_attr())})
    def serve_file(self, path, ctype, cache="no-cache", headers=None):
        if not os.path.exists(path): return self.send_json({"error": "tidak ditemukan"}, 404)
        body = open(path, "rb").read()
        self.send_response(200); self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", cache)
        for k, v in (headers or {}).items(): self.send_header(k, v)
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def safe_path(self, path):
        return safe_file_path(path, allow_root=True)
    def download_file(self, path):
        # Unduh file node utama secara streaming (tidak dimuat utuh ke RAM).
        # Symlink ke target di dalam root boleh diunduh, dengan nama
        # symlink yang dipilih, bukan nama target diam-diam (C7).
        real = safe_file_path(path)
        if not real or not os.path.isfile(real):
            return self.send_json({"error": "file tidak ditemukan"}, 404)
        chosen = selected_file_path(path)
        size = os.path.getsize(real)
        self.send_response(200)
        self.send_header("Content-Type", "application/octet-stream")
        self.send_header("Content-Disposition",
                         content_disposition(os.path.basename(chosen or real)))
        self.send_header("Content-Length", str(size))
        self.end_headers()
        with open(real, "rb") as fh:
            while True:
                chunk = fh.read(TRANSFER_CHUNK)
                if not chunk:
                    break
                self.wfile.write(chunk)
    def _body_chunks(self):
        """Generator isi body request: chunked, Content-Length, atau EOF."""
        if "chunked" in (self.headers.get("Transfer-Encoding") or "").lower():
            while True:
                line = self.rfile.readline(8192).strip()
                if not line:
                    break
                try:
                    size = int(line.split(b";")[0], 16)
                except ValueError:
                    raise RuntimeError("encoding chunked tidak valid")
                if size == 0:
                    while True:
                        trailer = self.rfile.readline(8192)
                        if trailer in (b"\r\n", b"\n", b""):
                            break
                    break
                remaining = size
                while remaining > 0:
                    chunk = self.rfile.read(min(TRANSFER_CHUNK, remaining))
                    if not chunk:
                        raise RuntimeError("upload terputus di tengah jalan")
                    remaining -= len(chunk)
                    yield chunk
                self.rfile.read(2)  # CRLF penutup chunk
            return
        length = self.headers.get("Content-Length")
        if length is not None:
            remaining = int(length)
            while remaining > 0:
                chunk = self.rfile.read(min(TRANSFER_CHUNK, remaining))
                if not chunk:
                    raise RuntimeError("upload terputus di tengah jalan")
                remaining -= len(chunk)
                yield chunk
            return
        while True:
            chunk = self.rfile.read(TRANSFER_CHUNK)
            if not chunk:
                break
            yield chunk
    def transfer_upload(self, transfer_id):
        """Agent sumber mengalirkan tar ke staging controller.

        Hanya agent pemilik transfer (token + node cocok) yang boleh;
        admin/user browser tidak bisa memakai endpoint ini.
        """
        nid = self.agent_node()
        if not nid:
            return self.send_json({"error": "token agent salah"}, 401)
        transfer = TRANSFERS.get(transfer_id)
        if not transfer or transfer["src_node"] != nid:
            return self.send_json({"error": "transfer tidak ditemukan"}, 404)
        if now() - transfer["created"] > 4 * 3600:
            return self.send_json({"error": "transfer kedaluwarsa"}, 410)
        cap = TRANSFER_MAX_BYTES + 64 * 1024 * 1024
        sha, total = hashlib.sha256(), 0
        try:
            with open(transfer["path"], "wb") as out:
                for chunk in self._body_chunks():
                    total += len(chunk)
                    if total > cap:
                        raise RuntimeError("transfer melebihi batas ukuran")
                    sha.update(chunk)
                    out.write(chunk)
                    transfer["bytes_received"] = total
                    estimate = max(1, transfer["total_estimate"])
                    set_job_progress(
                        transfer["job_id"], "transfer",
                        10 + 40 * min(1.0, total / estimate),
                        total, transfer["total_estimate"])
        except Exception as e:
            transfer["status"] = "error"
            self.close_connection = True
            return self.send_json({"error": str(e)}, 400)
        transfer.update(bytes_received=total, sha256=sha.hexdigest(),
                        status="staged")
        return self.send_json({"ok": True, "bytes": total,
                               "sha256": sha.hexdigest()})
    def transfer_download(self, transfer_id):
        """Agent tujuan mengunduh staging dari controller (streaming)."""
        nid = self.agent_node()
        if not nid:
            return self.send_json({"error": "token agent salah"}, 401)
        transfer = TRANSFERS.get(transfer_id)
        if not transfer or transfer["dst_node"] != nid:
            return self.send_json({"error": "transfer tidak ditemukan"}, 404)
        if transfer.get("status") != "staged" \
                or not os.path.isfile(transfer["path"]):
            return self.send_json({"error": "staging transfer belum siap"}, 409)
        if now() - transfer["created"] > 4 * 3600:
            return self.send_json({"error": "transfer kedaluwarsa"}, 410)
        size = os.path.getsize(transfer["path"])
        self.send_response(200)
        self.send_header("Content-Type", "application/octet-stream")
        self.send_header("Content-Length", str(size))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        sent = 0
        try:
            with open(transfer["path"], "rb") as fh:
                while True:
                    chunk = fh.read(TRANSFER_CHUNK)
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    sent += len(chunk)
                    transfer["bytes_sent"] = sent
                    phase = (JOBS.get(transfer["job_id"], {})
                             .get("progress", {}).get("phase") or "deliver")
                    base = 55 if phase == "install_dest" else 50
                    set_job_progress(transfer["job_id"], phase,
                                     base + 35 * min(1.0, sent / max(1, size)),
                                     sent, size)
        except (BrokenPipeError, ConnectionResetError):
            self.close_connection = True

# ---------- agent ----------
def http_json(url, data=None, headers=None, method=None):
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data is not None else None,
                                 headers={"Content-Type": "application/json", **(headers or {})},
                                 method=method or ("POST" if data is not None else "GET"))
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode() or "{}")

def run_agent(controller, code=None, name=None):
    ensure_dirs()
    cfg_file = os.path.join(DATA_DIR, "agent.json")
    cfg = json.load(open(cfg_file)) if os.path.exists(cfg_file) else {}
    if code and cfg.get("token"):
        # Kode pairing eksplisit = pairing ulang; token lama diabaikan
        # (mis. state controller hilang dan token lama ditolak 401).
        print("Kode pairing diberikan: pairing ulang, token lama diabaikan.")
        cfg = {}
    if not cfg.get("token"):
        if not code:
            print("Agent belum terdaftar. Minta kode pairing dari admin ABAYOS, lalu jalankan dengan --code KODE"); return 1
        res = http_json(controller + "/api/agent/join",
                        {"code": code, "name": name or socket.gethostname(), "hostname": socket.gethostname()})
        print("Menunggu persetujuan admin di ABAYOS (menu Node)...")
        for _ in range(300):
            time.sleep(3)
            st = http_json("%s/api/agent/join/%s?secret=%s" % (controller, res["join_id"], urllib.parse.quote(res["secret"])))
            if st.get("status") == "approved" and st.get("token"):
                cfg = {"token": st["token"], "node_id": st["node_id"], "controller": controller}
                with open(cfg_file, "w") as f:
                    json.dump(cfg, f); f.flush(); os.fsync(f.fileno())
                os.chmod(cfg_file, 0o600)
                print("Disetujui. Node terdaftar sebagai", st["node_id"]); break
            if st.get("status") in ("rejected", "expired", "revoked"):
                print("Pairing ditolak/kedaluwarsa."); return 1
        else:
            print("Timeout menunggu persetujuan."); return 1
    headers = {"X-Agent-Token": cfg["token"]}
    global AGENT_CONTROLLER, AGENT_TOKEN
    AGENT_CONTROLLER, AGENT_TOKEN = controller, cfg["token"]
    print("ABAYOS agent jalan, controller:", controller)
    tick = 0
    while True:
        try:
            # Metrics ringan tiap 2 dtk agar terasa live; daftar aplikasi
            # (docker_apps ~1 dtk) tiap ~10 dtk. Perintah dicek tiap 2 dtk
            # agar file manager/pindah antar node tidak menunggu lama;
            # satu request kecil tambahan per agent, tetap ringan.
            payload = {"metrics": metrics()}
            if tick % 5 == 0: payload["apps"] = docker_apps()
            http_json(controller + "/api/agent/heartbeat", payload, headers)
            cmds = http_json(controller + "/api/agent/commands",
                             headers=headers).get("commands", [])
            for cmd in cmds:
                def work(cmd=cmd):
                    try:
                        if cmd.get("expires_at") and now() > cmd["expires_at"]:
                            raise ApiError(
                                "perintah sudah kedaluwarsa dan dibatalkan", 410)
                        result = execute_command(cmd)
                        http_json("%s/api/agent/commands/%s/result" % (controller, cmd["id"]),
                                  {"status": "done", "result": result}, headers)
                    except Exception as e:
                        try:
                            http_json("%s/api/agent/commands/%s/result" % (controller, cmd["id"]),
                                      {"status": "error", "error": str(e),
                                       "error_status": _error_status(e)}, headers)
                        except Exception:
                            pass
                threading.Thread(target=work, daemon=True).start()
        except Exception as e:
            print("agent error:", e)
        tick += 1
        time.sleep(2)

def main():
    ap = argparse.ArgumentParser(description="ABAYOS cluster manager")
    ap.add_argument("--port", type=int, default=None,
                    help="port GUI controller (bawaan: $ABAYOS_PORT atau 80)")
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--agent", action="store_true", help="jalan sebagai agent node")
    ap.add_argument("--controller", help="URL controller, mis. http://192.168.1.10 (tambah :PORT bila controller bukan port 80)")
    ap.add_argument("--code", help="kode pairing dari admin")
    ap.add_argument("--name", help="nama node ini")
    args = ap.parse_args()
    if args.port is None:
        try:
            args.port = int(os.environ.get("ABAYOS_PORT", str(DEFAULT_PORT)))
        except ValueError:
            ap.error("ABAYOS_PORT harus angka port yang valid")
    if not 1 <= args.port <= 65535:
        ap.error("--port harus antara 1 dan 65535")
    ensure_dirs()
    if args.agent:
        if not args.controller: print("--controller wajib untuk agent"); return 1
        return run_agent(args.controller.rstrip("/"), args.code, args.name)
    cleanup_old_transfers()
    # muat katalog di latar belakang bila belum ada
    if not os.path.exists(CATALOG_FILE):
        threading.Thread(target=lambda: _try_fetch(), daemon=True).start()
    global HTTP_PORT, BIND_HOST
    HTTP_PORT, BIND_HOST = args.port, args.host
    # HTTPS lokal opsional di port terpisah; HTTP tetap jalan apa pun
    # hasil HTTPS (sertifikat hilang/port bentrok hanya dicatat).
    try:
        apply_https_settings(args.host)
    except Exception as e:
        print("HTTPS tidak dinyalakan:", e, flush=True)
    print("ABAYOS controller di http://%s:%d" % (args.host, args.port), flush=True)
    try:
        server = ThreadingHTTPServer((args.host, args.port), Handler)
    except OSError as e:
        print("Gagal membuka port %d: %s" % (args.port, e), file=sys.stderr)
        print("Port mungkin dipakai aplikasi lain (mis. CasaOS di port 80) "
              "atau butuh root untuk port <1024. Coba port lain: "
              "ABAYOS_PORT=8899 python3 abayos.py", file=sys.stderr)
        return 1
    server.serve_forever()

def _try_fetch():
    try: fetch_catalog()
    except Exception as e: print("katalog gagal dimuat:", e)

if __name__ == "__main__":
    sys.exit(main())
