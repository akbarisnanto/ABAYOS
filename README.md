# ABAYOS

[English](README.en.md)

![Dashboard ABAYOS](docs/screenshot.png)

Cluster manager web GUI ringan untuk STB Armbian (ARM64), dibuat untuk pemula.
Menggantikan peran CasaOS: dashboard status tiap node (CPU/RAM/storage),
app store satu klik dari katalog CasaOS (disaring ARM64), multi-user dengan
hak akses, file manager khusus admin, dan tambah node plug-and-play.

Satu file Python (stdlib + PyYAML), RAM puluhan MB. Controller jalan di node
utama; node lain menjalankan agent yang sama.

## Install controller (node utama)

Syarat: Armbian/Debian dengan systemd, akses root, dan Docker
(installer memasang dependensi yang kurang lewat apt).

Install satu baris:

```sh
curl -fsSL https://github.com/akbarisnanto/ABAYOS/archive/refs/heads/main.tar.gz | tar xz && cd ABAYOS-main && sudo ./install.sh
```

Atau manual dari git:

```sh
git clone https://github.com/akbarisnanto/ABAYOS.git abayos
cd abayos
sudo ./install.sh
```

Panduan install lengkap bahasa Inggris: [README.en.md](README.en.md).

GUI jalan di **port 80** (seperti CasaOS). Buka `http://<IP-STB>`,
buat akun admin pertama. Selesai.

Bila port 80 sudah dipakai aplikasi lain (mis. CasaOS), installer
berhenti dan memberi tahu pemakainya. Pasang di port lain dengan:

```sh
sudo ABAYOS_PORT=8899 ./install.sh   # lalu buka http://<IP-STB>:8899
```

Installer aman dijalankan ulang untuk upgrade: data akun/pengaturan di
`/opt/abayos/data` tidak dihapus. Uninstall: `sudo ./uninstall.sh`
(data disimpan; `--purge` menghapus data ABAYOS juga; aplikasi Docker
terinstall tidak pernah dihapus).

Konfigurasi lewat environment variable (lihat `config.example.env`):
`ABAYOS_PORT` (bawaan 80), `ABAYOS_DATA`, `ABAYOS_APPS`.
HTTPS lokal opsional tetap di port terpisah (bawaan 8443, bisa diganti
di Pengaturan) agar tidak bentrok dengan layanan HTTPS lain di 443.

## Tambah node baru (plug and play)

1. Di ABAYOS (login admin) buka menu **Node** → **Buat Kode Pairing**.
2. Di STB baru (Armbian + Docker terpasang), salin folder ABAYOS lalu jalankan:

   ```sh
   python3 abayos.py --agent --controller http://<IP-node-utama> --code KODE
   # tambah :PORT bila controller bukan port 80, mis. http://192.168.1.10:8899
   ```

3. Kembali ke ABAYOS menu **Node**, klik **Setujui** pada node yang menunggu.
   Agent menerima token otomatis dan node langsung muncul di dashboard.
4. Agar agent jalan terus saat boot, pasang `abayos-agent.service`
   (sesuaikan IP controller), lalu `systemctl enable --now abayos-agent`.

## Fitur MVP

- Dashboard: kartu Status sistem (gauge CPU + suhu, gauge RAM + total) dan kartu
  Penyimpanan per disk (model, Digunakan/Jumlah, bar, badge Sehat dari SMART
  `smartctl -d sat` dengan cache 10 menit; disk tanpa SMART tampil "Tidak terbaca").
  Panah/gear membuka detail load, uptime, swap, dan atribut SMART. Node mati
  ditandai offline.
- Aplikasi terpasang terbaca dari Docker + metadata CasaOS. Aplikasi
  multi-container (mis. Maybe, Immich, LAMP) tampil sebagai satu ikon
  dengan status gabungan (jalan/sebagian/berhenti); tombol Detail
  menampilkan komponennya. Start/stop/restart/log di level aplikasi
  berlaku ke semua komponen dengan urutan aman (db/cache dulu saat
  start, utama dulu saat stop; restart tidak menyalakan komponen yang
  sengaja dimatikan), dan per container tetap bisa dari Detail.
- App Store dari katalog CasaOS (index v2, filter ARM64, cache lokal).
  Install satu klik: penempatan node otomatis (paling lega) atau manual,
  folder data otomatis atau manual, port bentrok digeser otomatis,
  secret bawaan katalog digenerate ulang.
- Multi-user: admin (semua) dan user biasa dengan izin per fitur
  (lihat dashboard, kelola aplikasi, install, lihat log).
  File manager hanya admin dan terbatas di /DATA dan /media.
- UI Indonesia/Inggris.
- **Automount USB**: colok flashdisk/HDD/SSD USB, langsung ter-mount ke
  `/media/abayos/<label>` dan muncul di panel Penyimpanan + File Manager,
  tanpa perintah terminal. Mendukung NTFS, exFAT, FAT32, ext2/3/4, XFS,
  Btrfs, F2FS. Disk yang sudah ter-mount (mis. lewat fstab) dilewati,
  tidak pernah mount ganda. Sebelum mencabut, admin klik disk →
  **Lepas Aman (Eject)**; eject ditolak bila container berjalan memakainya.

## Keamanan

Password di-hash PBKDF2, sesi cookie HttpOnly (Secure bila login lewat
HTTPS), hak akses ditegakkan di backend, agent memakai token pairing +
persetujuan admin. HTTPS lokal opsional tersedia (lihat di bawah), tetapi
jangan ekspos ABAYOS langsung ke internet; untuk akses luar pakai
Cloudflare Tunnel + Cloudflare Access.

## Data

State di `data/state.json` (di samping abayos.py, atau `$ABAYOS_DATA`),
katalog cache di `data/catalog.json`, aplikasi terinstall di
`/DATA/AppData/abayos/<app>` (atau `$ABAYOS_APPS`).

## Uninstall aplikasi

Menu titik tiga (⋮) di kartu aplikasi → **Uninstall** (hanya admin). Konfirmasi
menyebut nama aplikasi dan jumlah container yang dihapus. Pilihan hapus data
hanya muncul bila folder data teridentifikasi aman: folder ABAYOS sendiri, atau
satu folder `/DATA/AppData/<app>` yang tidak dipakai aplikasi lain. Data di HDD
(`/media`), folder bersama, dan folder terlindungi (Nextcloud, Vaultwarden,
Immich, dll.) tidak pernah dihapus otomatis — uninstall container saja dan
datanya disimpan.

## Mengatur urutan ikon aplikasi

Di grid Aplikasi Terpasang, tahan ikon sebentar lalu geser (HP) atau seret
dengan mouse (desktop) untuk mengubah urutan, termasuk ikon App Store.
Urutan tersimpan permanen per user di server (`app_order` di state), jadi
tiap user punya urutannya sendiri dan bertahan setelah refresh/restart.
Aplikasi baru muncul di akhir urutan.

## Melipat bagian beranda

Judul "Node" dan "Aplikasi Terpasang" di beranda punya tombol panah untuk
melipat/membuka isinya dengan animasi. Pilihan tiap bagian tersimpan di
localStorage browser (seperti sidebar) dan bertahan setelah refresh. Saat
bagian Node dilipat, polling metrics 2 detik berhenti; saat dibuka lagi
angka langsung diperbarui.

## Pengaturan

Menu **Pengaturan** di side navbar berkelompok:

- **Tampilan** (semua user, per akun): wallpaper, bahasa Indonesia/English,
  dan interval update CPU/RAM (1, 2, 5, atau 10 detik).
- **Node & Waktu** (khusus admin): nama tampilan node utama dan node remote
  (hostname asli tetap ditampilkan sebagai info; kosongkan nama node utama
  untuk kembali ke bawaan), serta zona waktu global ABAYOS (WIB/WITA/WIT dan
  zona dunia umum). Zona waktu ini hanya memengaruhi jam dan tampilan waktu
  di ABAYOS; zona waktu sistem server tidak diubah.
- **Akun Saya** (semua user): ganti password sendiri dengan verifikasi
  password lama (minimal 8 karakter); sesi login lain dikeluarkan.
- **Info Sistem**: versi ABAYOS, uptime server, alamat akses, zona waktu,
  dan tombol restart ABAYOS khusus admin (hanya service `abayos`, dengan
  konfirmasi; halaman menunggu lalu memuat ulang).

Pengaturan pribadi tersimpan per user di server; pengaturan sistem khusus
admin dan ditegakkan backend.

## Wallpaper

Di menu Pengaturan → Tampilan ada pemilih wallpaper: enam wallpaper bawaan
(gradasi CSS ringan, tanpa file gambar) atau unggah gambar sendiri
(JPG/PNG/GIF/WebP, maks 5 MB). Pilihan tersimpan per user di server dan
bertahan setelah refresh/restart; tiap user hanya bisa mengubah
wallpaper-nya sendiri. File unggahan disimpan di
`/DATA/AppData/abayos/wallpapers/` (atau `$ABAYOS_APPS/wallpapers/`),
disajikan hanya untuk pemiliknya dengan cache privat, dan diberi overlay
gelap agar teks tetap terbaca. Tombol "Kembali ke Bawaan" mengembalikan
wallpaper awal tanpa menghapus unggahan.

## Update aplikasi (v0.3.0)

Menu titik tiga di kartu aplikasi → **Cek Update** membandingkan digest image
lokal dengan digest manifest di registry (Docker Hub, GHCR, lscr.io, dan
registry publik lain; anonim, hanya metadata, tidak mengunduh layer).
Tombol **Cek Semua Update** di judul Aplikasi Terpasang mengecek semua
aplikasi di node online. Aplikasi yang punya image baru diberi badge
**Update tersedia**; hasil cek tersimpan di server dan bertahan setelah
refresh.

Bila update tersedia, admin bisa **Update Sekarang** dari menu titik tiga:
definisi compose dan image lama dicadangkan dulu (folder
`data/update-backups/`, tiga terakhir per aplikasi; image lama ditandai
`abayos-rollback/...`), image baru diunduh, hanya container yang image-nya
berubah yang dibuat ulang, lalu diverifikasi jalan (termasuk healthcheck
bila ada). Bila gagal start, ABAYOS rollback otomatis ke image lama.
Komponen yang sedang berhenti (mis. machine learning Immich) tetap
berhenti setelah update. Update hanya untuk aplikasi yang file compose-nya
ditemukan (ABAYOS/custom, CasaOS, atau legacy dengan label compose Docker)
dan image-nya ada di registry publik; image hasil build lokal, image yang
di-pin digest (mis. postgres Immich), dan container tanpa compose
ditandai tidak didukung/tidak bisa dicek. Registry privat yang butuh login
belum didukung. Node agent harus menjalankan ABAYOS versi yang sama agar
cek/update/custom install bisa jalan di node itu.

## Install aplikasi custom (v0.3.0)

Di App Store → **Install Custom** (admin atau user berizin install):
form sederhana (nama, image, port host/container, folder data, environment,
command) atau tempel `docker-compose.yml` sendiri. Klik **Pratinjau** dulu
untuk melihat layanan, image, port, volume, error, dan port bentrok.
Port bentrok digeser otomatis ke port bebas bila opsi geser dicentang
(bawaan), atau install ditolak bila tidak dicentang. Penempatan node dan
folder data bisa otomatis/manual seperti katalog.

Demi keamanan, compose custom ditolak bila memakai `build:`, `privileged`,
`network_mode/pid/ipc: host`, `devices`, capability berbahaya
(SYS_ADMIN dll.), mount `docker.sock`, `env_file`, atau folder host di luar
folder aplikasi/`/DATA`/`/media`. Aplikasi custom tampil sebagai ikon
sendiri (judul dari form/nama), bisa di-start/stop/log/uninstall, dicek
update-nya, dan definisinya ikut backup ABAYOS.

## Backup & restore ABAYOS (v0.3.0)

Pengaturan → **Backup & Restore** (khusus admin): **Unduh Cadangan**
mengunduh zip berisi pengaturan, user (salt+hash password saja, bukan
plaintext), urutan ikon dan wallpaper per user (metadata + file unggahan),
definisi aplikasi ABAYOS/custom, dan salinan definisi legacy CasaOS.
Sesi login, token node/agent, katalog cache, dan data aplikasi tidak ikut.
File cadangan berisi hash password dan kemungkinan secret di definisi
aplikasi, jadi simpan di tempat aman.

**Restore dari File** menampilkan ringkasan isi cadangan dulu (user,
definisi aplikasi, yang akan ditimpa, wallpaper), lalu butuh centang
konfirmasi + password admin. Restore mengganti user dan pengaturan,
menulis definisi aplikasi ABAYOS/custom dan wallpaper, tetapi tidak
menyentuh container, data aplikasi, node yang sudah ter-pairing, atau file
CasaOS (definisi legacy hanya referensi). Sebelum restore, ABAYOS membuat
cadangan pengaman otomatis di `data/pre-restore/`. Bila akun admin yang
sedang login tidak ada di cadangan, setelah restore ia logout dan harus
login dengan akun dari cadangan. Definisi aplikasi hasil restore berlaku
saat container dibuat ulang berikutnya (mis. lewat update), bukan langsung
mengubah container yang sedang jalan.

## Pencarian & kategori (v0.4.0)

Beranda → **Aplikasi Terpasang** punya kotak pencarian yang memfilter ikon
berdasarkan nama aplikasi/node (seret-urutan nonaktif selama pencarian aktif
agar urutan tersimpan tidak terpotong). App Store punya pencarian yang sama
plus chip kategori yang bisa diketuk (Semua/Media/Productivity/dst. dengan
jumlahnya); badge kategori di kartu aplikasi juga bisa diketuk. Pencarian dan
kategori bisa digabung. Katalog tetap lazy-load: tidak dimuat sebelum App
Store dibuka.

## Detail aplikasi & edit port/folder data (v0.4.0)

Menu titik tiga → **Detail** kini untuk semua aplikasi: status, total
CPU/RAM gabungan komponennya (dari `docker stats`, di-cache 5 detik agar
ringan di STB) plus CPU/RAM per komponen, alamat akses yang bisa disalin
(tombol Salin Alamat, dengan fallback untuk HTTP LAN), mount folder, dan
pengelola aplikasi (ABAYOS/CasaOS/legacy).

Khusus admin, aplikasi managed/custom ABAYOS bisa **edit port host dan
folder data tanpa uninstall** dari Detail: aplikasi dihentikan terkendali,
data dipindah (move) ke folder baru yang harus kosong/belum ada di `/DATA`
atau `/media`, definisi compose dicadangkan (`data/edit-backups/`, tiga
terakhir), container dibuat ulang dengan status jalan/berhenti seperti
semula, lalu diverifikasi. Bila gagal jalan, rollback otomatis memulihkan
port, folder, dan definisi semula. Peringatan di UI menyebut downtime
singkat dan rute Cloudflare Tunnel port lama yang perlu disesuaikan sendiri.
Aplikasi CasaOS/legacy hanya menampilkan info + salin alamat; edit ditolak
backend dan alasannya dijelaskan di UI agar definisi CasaOS tidak bentrok.
Folder data yang berupa named volume Docker atau mount tersebar tidak bisa
dipindah dari ABAYOS dan alasannya ditampilkan.

## Terminal web (v0.5.0)

Menu **Terminal** di sidebar, **khusus admin** (ditegakkan backend: user
biasa menerima 403, belum login 401). Ini shell server sungguhan sebagai
user proses ABAYOS — di STB umumnya **root penuh**: perintah apa pun
berjalan langsung di server dan bisa mengubah/menghapus apa saja,
termasuk CasaOS dan data aplikasi. Peringatan itu tampil di UI sebelum
sesi dibuka; sesi tidak terbuka otomatis, harus klik **Buka Terminal**.

Implementasi ringan tanpa dependensi tambahan: PTY Python stdlib
(`pty.fork`, jadi Ctrl+C dan job control berperilaku seperti SSH) +
WebSocket yang diimplementasikan manual, emulator terminal bawaan di
browser (warna ANSI 16/256/truecolor, scrollback 500 baris, layar
alternatif untuk TUI umum seperti vim/htop; TUI sangat kompleks mungkin
tidak sempurna). Keamanan sesi:

- hanya admin yang sudah login, plus tiket sekali pakai berumur 60 detik
  untuk membuka WebSocket dan pemeriksaan Origin;
- maksimal 2 sesi terminal bersamaan;
- tertutup otomatis setelah idle 10 menit atau 2 jam (mana yang dulu);
- log server hanya mencatat sesi dibuka/ditutup (user, IP, durasi,
  alasan) — isi perintah dan password tidak pernah dicatat;
- menutup sesi/tab mematikan proses shell-nya dengan bersih.

Lewat HTTP LAN biasa isi terminal tidak terenkripsi di jaringan lokal.
Untuk akses dari luar rumah gunakan HTTPS lokal di bawah atau Cloudflare
Tunnel + Access — jangan pernah mengekspos terminal root ke internet
tanpa Access.

## HTTPS lokal, Cloudflare Tunnel & PWA (v0.5.0)

Pengaturan → **HTTPS & Akses Jarak Jauh** (khusus admin): aktifkan HTTPS
lokal di port terpisah (bawaan 8443) dengan sertifikat self-signed yang
dibuat di server (butuh `openssl`, tersedia di Armbian; SAN berisi
hostname, `abayos.local`, localhost, dan IP lokal; berlaku 825 hari).
Kunci privat disimpan `0600` di folder data ABAYOS
(`https-key.pem`/`https-cert.pem`) dan **tidak pernah ikut backup**.
HTTP LAN tetap jalan apa adanya dan tidak pernah dialihkan
paksa (redirect) ke HTTPS; mematikan HTTPS tidak mengganggu HTTP.
Pengaturan HTTPS bertahan setelah restart service. Login lewat HTTPS
memakai cookie `Secure`, jadi sesi HTTP dan HTTPS terpisah (mungkin
diminta login lagi saat berpindah alamat — itu normal).

Jujur soal sertifikat self-signed: browser tidak mempercayainya secara
bawaan, jadi saat pertama membuka `https://<IP-STB>:8443` muncul
peringatan "tidak aman / sertifikat tidak valid". Itu wajar untuk
sertifikat buatan sendiri; klik **Lanjutan (Advanced) → Lanjutkan
(Proceed)** hanya bila alamatnya benar servermu dan sidik jari SHA-256
yang ditampilkan browser cocok dengan yang tampil di Pengaturan
ABAYOS. Setelah itu enkripsi bekerja normal. Membuat ulang sertifikat
dari UI mengganti sidik jari dan memicu peringatan itu lagi.

### Akses dari luar: Cloudflare Tunnel (disarankan)

ABAYOS tidak mengubah tunnel Cloudflare yang sudah jalan; langkah ini
dilakukan sendiri di dashboard Cloudflare (panduan yang sama tampil di
Pengaturan):

1. Dashboard Cloudflare → **Zero Trust → Networks → Tunnels**, pilih
   tunnel yang sudah jalan di server ini.
2. Tab **Public Hostname → Add a public hostname**: isi subdomain
   (mis. `abayos`) dan pilih domainmu.
3. Service: **Type = HTTP**, **URL = `<IP-LAN-server>`** (tambah `:PORT` bila ABAYOS bukan
   port 80, mis. `192.168.1.10:8899`). Simpan.
4. Lindungi dengan **Cloudflare Access**: Zero Trust → **Access →
   Applications → Add an application → Self-hosted**, isi hostname yang
   sama, buat policy **Allow** hanya untuk email kamu. Jangan lewati
   langkah ini: tanpa Access, siapa pun yang tahu alamatnya bisa
   mencoba login ABAYOS, dan terminal admin adalah root penuh.
5. Buka alamat barunya dari mana pun, login Access dulu, lalu login
   ABAYOS seperti biasa.

Hasilnya alamat HTTPS bersertifikat valid (tanpa peringatan browser),
dan terminal berjalan lewat WSS terenkripsi.

### Pasang sebagai aplikasi (PWA)

ABAYOS membawa manifest + ikon + service worker ringan yang hanya
meng-cache shell statis (HTML/JS/CSS/ikon); API dan data sensitif tidak
pernah di-cache. Syarat browser untuk memasang PWA adalah alamat
**HTTPS**: lewat Cloudflare Tunnel paling mulus (Chrome Android: menu
⋮ → **Pasang aplikasi**; Safari iPhone: **Bagikan → Tambahkan ke Layar
Utama**; tombol **Pasang ABAYOS** juga muncul di Pengaturan bila browser
menawarkannya). Lewat HTTP LAN biasa opsi pasang tidak akan muncul, dan
HTTPS lokal self-signed kadang hanya menjadi pintasan layar utama
karena sertifikatnya tidak tepercaya — itu batasan browser, bukan
ABAYOS.

## Pindah aplikasi antar node & saran penempatan (v0.6.0+)

Menu titik tiga di kartu aplikasi → **Pindah ke Node Lain** (khusus admin).
ABAYOS memeriksa dulu kelayakannya dan menampilkan ukuran definisi+data,
node asal, dan pilihan node tujuan. Node tujuan yang **disarankan**
ditandai berdasarkan RAM bebas (available) terbesar, lengkap dengan
alasan singkatnya (mis. "RAM bebas paling besar: 1,2 GB dari 1,9 GB,
63% bebas"); saran yang sama tampil saat install dari App Store dan
install custom, dan penempatan otomatis memakai node yang sama.

Urutan pindah yang aman:

1. Node tujuan dicek dulu (folder/container bentrok, ruang disk).
2. Aplikasi dihentikan di node asal agar datanya konsisten.
3. Definisi compose + folder data dikirim sebagai stream tar lewat
   controller (staging sementara di folder data ABAYOS controller,
   dibersihkan setelah selesai) dan dicek SHA-256 di tiap tahap.
4. Di tujuan aplikasi dipasang, port yang bentrok digeser otomatis ke
   port bebas (dilaporkan; alamat berubah, rute Cloudflare Tunnel
   disesuaikan sendiri), lalu diverifikasi jalan termasuk healthcheck
   bila ada. Komponen yang sengaja berhenti tetap berhenti.
5. Baru setelah terverifikasi, aplikasi dihapus dari node asal — bila
   opsi itu dicentang (bawaan). Bila tidak dicentang, asal disimpan
   berhenti sebagai salinan; jangan jalankan keduanya bersamaan.
6. Bila pemasangan di tujuan gagal, folder/container baru di tujuan
   dibersihkan dan aplikasi asal dinyalakan lagi seperti semula
   (rollback). Bila tujuan sudah jalan tetapi penghapusan asal gagal,
   aplikasi tetap jalan di tujuan dan ABAYOS melaporkan agar asal
   dihapus manual lewat Uninstall.

Hanya aplikasi **managed/custom ABAYOS** yang definisi dan folder
datanya teridentifikasi aman yang bisa dipindah. Aplikasi CasaOS dan
legacy/manual ditolak dengan penjelasan (definisinya tidak dikelola
ABAYOS), begitu juga aplikasi dengan named/anonim volume Docker,
mount folder eksternal di luar folder aplikasi/data (mis. library di
HDD), folder data di luar `/DATA`, symlink menunjuk keluar folder,
atau fitur compose berbahaya (`privileged`, `devices`, network host,
`build:`, dll.). Batas satu operasi pindah: 8 GB / 50.000 file, dan
controller butuh ruang staging sementara sebesar data yang dipindah.

**Batasan jujur:** STB kedua belum ada saat fitur ini dibuat. Jalur
pindah diuji dengan agent loopback di mesin yang sama (folder aplikasi
tujuan dibedakan), **belum teruji fisik antar dua STB**. Agent di node
tujuan harus menjalankan ABAYOS versi yang sama (versi yang sama) — agent versi
lama ditolak dengan pesan jelas. Image aplikasi diunduh ulang di node
tujuan oleh Docker Compose, jadi node tujuan butuh akses registry.

## File manager antar node (v0.6.0+)

Menu **File** (khusus admin) kini dua panel dalam satu layar: panel
**Sumber** dan panel **Tujuan**, masing-masing memilih node dan
menjelajah folder (`/DATA` dan `/media` saja, seperti sebelumnya).
Ketuk nama file/folder di panel sumber untuk memilihnya, buka folder
tujuan di panel kanan, pilih kebijakan konflik, lalu **Salin ke
Tujuan**. Progres (fase, persen, byte terkirim) tampil selama salinan
berjalan, dan hasil akhir diringkas: berapa item disalin, dilewati,
ditimpa, atau disimpan dengan nama baru.

Kebijakan bila nama sudah ada di tujuan, dipilih sebelum menyalin:

- **Batalkan** — bila ada satu saja file yang bentrok, tidak ada yang
  diubah di tujuan dan daftar konfliknya ditampilkan.
- **Lewati** — file yang sudah ada dibiarkan, sisanya disalin.
- **Timpa** — file yang sudah ada diganti isi dari sumber.
- **Nama baru** — seluruh item disimpan sebagai salinan terpisah
  (mis. `folder (1)`), tanpa menyentuh yang sudah ada.

Batalkan/lewati/timpa berlaku per file di dalam folder. Sumber tidak
pernah dihapus. Salinan mengalir sebagai stream tar lewat controller
(staging sementara, dicek SHA-256), jadi RAM tetap ringan; batasnya
8 GB / 50.000 file per salinan dan controller butuh ruang staging
sebesar data yang disalin (salinan dalam node utama yang sama tidak
memakai staging). Symlink yang menunjuk keluar folder sumber dilewati
dan dilaporkan; file khusus (socket/fifo/device) juga dilewati.
Unduh langsung ke browser hanya dari node utama; dari node lain
gunakan salin antar node. Folder baru bisa dibuat di panel tujuan.
Sama seperti pindah aplikasi, fitur ini diuji loopback dan belum
teruji fisik antar dua STB; agent node lain harus versi 0.6.0.

Sejak v0.6.0+ agent mengecek perintah tiap 2 detik (sebelumnya tiap
~10 detik) agar file manager dan pindah antar node tidak menunggu
lama; heartbeat metrics tetap 2 detik dan daftar aplikasi ~10 detik.

## Lisensi

MIT — lihat [LICENSE](LICENSE). Katalog aplikasi berasal dari proyek
CasaOS AppStore (IceWhaleTech) dan diunduh saat runtime; ABAYOS bukan
produk IceWhale/CasaOS.
