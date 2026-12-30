const I18N={
id:{setup:"Buat akun admin pertama",login:"Masuk ke ABAYOS",create_admin:"Buat Admin",signin:"Masuk",logout:"Keluar",
home:"Beranda",store:"App Store",files:"File",users:"Pengguna",nodes:"Node",installed:"Aplikasi Terpasang",
hide_sidebar:"Sembunyikan navigasi",show_sidebar:"Tampilkan navigasi",hide_section:"Sembunyikan",show_section:"Tampilkan",
online:"Online",offline:"Mati / Offline",running:"Jalan",stopped:"Berhenti",partial:"Sebagian",open:"Buka",start:"Start",stop:"Stop",
detail:"Detail",components:"Komponen",containers:n=>n+" container",main_container:"utama",more:"Menu aplikasi",
restart:"Restart",logs:"Log",install:"Install",uninstall:"Uninstall",search:"Cari aplikasi…",refresh_catalog:"Perbarui Katalog",
add_user:"Tambah Pengguna",add_node:"Tambah Node Baru",pending:"Menunggu Persetujuan",approve:"Setujui",reject:"Tolak",
add_node_hint:"Di STB baru, jalankan agent ABAYOS dengan kode pairing di bawah, lalu setujui di sini. Kode berlaku 15 menit. Memberi kode pada node yang sudah terdaftar berarti pairing ulang.",
make_code:"Buat Kode Pairing",new_folder:"Folder Baru",up:"Naik",cpu:"CPU",ram:"RAM",storage:"Penyimpanan",
install_title:"Install",node_auto:"Otomatis (node paling lega)",node_manual:"Pilih node sendiri",
storage_auto:"Otomatis (folder ABAYOS)",storage_manual:"Folder sendiri",storage_path:"Path folder data (di /DATA atau /media)",
do_install:"Install Sekarang",cancel:"Batal",installing:"Menginstall… mengunduh image bisa beberapa menit",
installed_ok:"Terinstall! Port",choose_node:"Node tujuan",placement:"Penempatan node",data_folder:"Folder data",
installed_badge:"Terpasang",install_another:"Install Salinan Lain",install_failed:"Install gagal",
already_installed:(name,node,port)=>name+" sudah terpasang di "+node+(port?" (port "+port+")":"")+". Tidak perlu install lagi; buka dari Aplikasi Terpasang.",
already_installed_stopped:name=>name+" sudah terpasang tapi sedang berhenti. Nyalakan dari Aplikasi Terpasang di beranda.",
install_another_warn:"Aplikasi ini sudah terpasang. Install salinan lain akan membuat container kedua dengan port berbeda.",
confirm_uninstall:"Uninstall aplikasi ini?",uninstall_warn:(name,n)=>"Ini menghapus "+n+" container aplikasi \""+name+"\" dari node ini. Tindakan ini tidak bisa dibatalkan.",uninstall_delete_data:path=>"Hapus juga data di "+path,uninstall_keep_data:"Data aplikasi disimpan (folder data tidak teridentifikasi aman untuk dihapus otomatis).",uninstall_done:"Uninstall selesai",uninstalling:"Meng-uninstall…",main_node:"node utama",hours:"jam",system_disk:"Sistem (SD/eMMC)",sd_card:"SD card",data_disk:"Data",hdd_usb:"HDD USB",username:"Nama pengguna",password:"Kata sandi",user_role:"Pengguna",admin_role:"Admin",invite_hint:"Di STB baru jalankan:",
perm_view_dashboard:"Lihat dashboard",perm_manage_apps:"Start/stop/restart aplikasi",perm_install_apps:"Install/hapus aplikasi",
perm_view_logs:"Lihat log",role:"Peran",delete:"Hapus",save:"Simpan",no_apps:"Belum ada aplikasi",
catalog_info:n=>n+" aplikasi ARM64 dari katalog CasaOS",loading_catalog:"Memuat katalog aplikasi…",catalog_failed:"Katalog gagal dimuat. Ketuk untuk coba lagi.",temp:"Suhu",uptime:"Uptime",days:"hari",
system_status:"Status sistem",used_label:"Digunakan",total_label:"Jumlah",free_label:"Bebas",healthy:"Sehat",unhealthy:"Bermasalah",
health_unknown:"Tidak terbaca",load:"Load",swap:"Swap",cores:"core",available:"Tersedia",model:"Model",device:"Perangkat",
mount:"Mount",download:"Unduh",drag_hint:"Tahan lalu geser ikon untuk mengatur urutan",order_saved:"Urutan disimpan",order_failed:"Urutan gagal disimpan",free_of:"bebas",of_label:"dari",power_on:"Jam nyala",reallocated:"Sektor realokasi",pending_sectors:"Sektor pending",system_detail:"Detail sistem",disk_detail:"Detail disk",eject:"Lepas Aman (Eject)",eject_confirm:name=>"Lepas aman \""+name+"\"? Pastikan tidak ada file yang sedang disalin. Setelah dilepas, disk bisa dicabut.",ejecting:"Melepas disk…",eject_done:"Disk sudah dilepas aman, sekarang boleh dicabut",filesystem:"Filesystem",disk_label:"Label disk",automount_yes:"Automount USB",
settings:"Pengaturan",set_display:"Tampilan",set_language:"Bahasa",set_interval:"Interval update CPU/RAM",set_seconds:"detik",set_saved:"Pengaturan disimpan",set_node_time:"Node & Waktu",set_node_name:"Nama node",set_node_name_hint:"Kosongkan untuk kembali ke nama bawaan. Hostname asli tetap ditampilkan sebagai info.",set_timezone:"Zona waktu",set_timezone_hint:"Hanya memengaruhi jam dan tampilan waktu di ABAYOS untuk semua pengguna. Zona waktu sistem server tidak diubah.",set_account:"Akun Saya",set_current_password:"Password lama",set_new_password:"Password baru",set_new_password_hint:"Minimal 8 karakter. Sesi login lain akan dikeluarkan.",set_change_password:"Ganti Password",set_password_changed:"Password berhasil diganti",set_system:"Info Sistem",set_version:"Versi ABAYOS",set_server_uptime:"Uptime server",set_access:"Alamat akses",set_system_timezone:"Zona waktu sistem server",set_restart:"Restart ABAYOS",set_restart_hint:"Hanya service ABAYOS yang di-restart; aplikasi dan CasaOS tidak disentuh.",set_restart_confirm:"Restart ABAYOS sekarang? Halaman akan menunggu lalu memuat ulang setelah ABAYOS hidup lagi.",set_restarting:"ABAYOS sedang restart… menunggu hidup lagi",set_restart_unavailable:"Restart hanya tersedia saat ABAYOS jalan sebagai service.",set_admin_only:"Khusus admin",set_loading:"Memuat pengaturan…",
wallpaper:"Wallpaper",wallpaper_hint:"Pilih wallpaper bawaan atau unggah gambar sendiri. Pilihan ini hanya untuk akunmu.",wp_default:"Bawaan",wp_forest:"Hutan",wp_ocean:"Samudra",wp_sunset:"Senja",wp_violet:"Ungu Malam",wp_midnight:"Tengah Malam",wp_upload:"Unggah Gambar",wp_upload_hint:"JPG, PNG, GIF, atau WebP · maks 5 MB",wp_mine:"Unggahan Saya",wp_reset:"Kembali ke Bawaan",wp_saved:"Wallpaper disimpan",wp_uploading:"Mengunggah wallpaper…",wp_too_big:"Gambar maksimal 5 MB",update_available:"Update tersedia",check_updates:"Cek Update",check_all_updates:"Cek Semua Update",checking_updates:"Mengecek update…",update_now:"Update Sekarang",updating:"Meng-update… mengunduh image bisa beberapa menit",update_done:"Update selesai",update_rolled_back:"Update gagal dan sudah di-rollback ke versi sebelumnya",update_latest:"Sudah versi terbaru",update_confirm:"Update aplikasi ini?",update_warn:name=>"Image terbaru \""+name+"\" akan diunduh dan container yang berubah dibuat ulang. Aplikasi berhenti sebentar. Definisi dan image lama dicadangkan dulu; bila gagal start, ABAYOS rollback otomatis. Komponen yang sedang berhenti tetap berhenti.",update_services:"Komponen yang di-update",update_unsupported:"Update satu klik tidak tersedia untuk aplikasi ini",update_no_new:"Tidak ada update baru",reason_new_image:"image baru di registry",reason_recreate_needed:"image baru sudah terunduh, container perlu dibuat ulang",reason_pinned_digest:"image di-pin digest tertentu",reason_local_image:"image lokal, tidak ada di registry",reason_build_local:"hasil build lokal",reason_no_compose:"file compose tidak ditemukan",reason_auth:"registry butuh login",reason_not_found:"image/tag tidak ditemukan di registry",reason_registry_unreachable:"registry tidak terjangkau",reason_compose_unreadable:"file compose tidak terbaca",reason_check_failed:"cek update gagal",reason_invalid_ref:"referensi image tidak valid",
custom_install:"Install Custom",custom_title:"Install Aplikasi Custom",custom_form:"Form Sederhana",custom_compose_tab:"Docker Compose",custom_name:"Nama aplikasi",custom_image:"Image (mis. nginx:latest)",custom_host_port:"Port host (kosong = otomatis)",custom_container_port:"Port container",custom_data_path:"Folder data di container (mis. /data, opsional)",custom_env:"Environment (NAMA=nilai per baris, opsional)",custom_command:"Command (opsional)",custom_compose_hint:"Tempel docker-compose.yml sendiri. Service harus memakai image jadi (tanpa build). Folder host hanya folder aplikasi, /DATA, atau /media.",custom_preview:"Pratinjau",custom_previewing:"Memeriksa…",custom_shift_ports:"Geser port bentrok otomatis ke port bebas",custom_port_conflict:"Port bentrok",custom_services:"Layanan",custom_done:"Aplikasi custom terinstall! Port",custom_preview_first:"Klik Pratinjau dulu untuk memeriksa layanan dan port",custom_fix_errors:"Perbaiki error di atas sebelum install",
backup_title:"Backup & Restore",backup_hint:"Cadangan berisi pengaturan, user (hash password saja), urutan ikon, wallpaper, dan definisi aplikasi. Data aplikasi, sesi login, dan token node tidak ikut. File cadangan berisi hash password dan kemungkinan secret di definisi aplikasi: simpan di tempat aman.",backup_download:"Unduh Cadangan",backup_restore:"Restore dari File",backup_restore_hint:"Pilih file cadangan ABAYOS (.zip). Kamu akan melihat ringkasannya dulu sebelum restore diterapkan. Container dan data aplikasi tidak disentuh; definisi legacy CasaOS tidak ditimpa.",backup_preview_title:"Restore cadangan ini?",backup_users:"User",backup_apps:"Definisi aplikasi ABAYOS",backup_legacy:"Definisi legacy (hanya referensi, tidak ditimpa)",backup_wallpapers:"Wallpaper",backup_conflicts:"Definisi yang akan ditimpa",backup_kept_apps:"Definisi yang tetap dipertahankan (merge)",backup_merge_note:"Restore definisi aplikasi bersifat merge: definisi di cadangan menimpa yang senama, definisi yang tidak ada di cadangan tetap dipertahankan. User dan pengaturan diganti isi cadangan.",backup_current_missing:"Akun kamu tidak ada di cadangan ini. Setelah restore kamu akan logout dan harus login dengan akun dari cadangan.",backup_confirm_label:"Saya paham user dan pengaturan sekarang akan diganti isi cadangan",backup_password:"Password admin kamu",backup_apply:"Restore Sekarang",backup_done:"Restore selesai",backup_relogin:"Silakan login lagi dengan akun dari cadangan",backup_from:"Cadangan dari",backup_none:"tidak ada",all_categories:"Semua",no_results:q=>"Tidak ada aplikasi yang cocok dengan \""+q+"\"",showing:(a,b)=>"Menampilkan "+a+" dari "+b+" aplikasi",copy_address:"Salin Alamat",copied:"Alamat disalin",copy_failed:"Gagal menyalin; salin manual dari teks alamat",address:"Alamat akses",managed_by:"Dikelola oleh",managed_abayos:"ABAYOS (managed/custom)",managed_casaos:"CasaOS",managed_legacy:"Legacy / Docker manual",edit_app:"Edit Port & Folder Data",edit_warn:"Aplikasi akan dihentikan sebentar, lalu dibuat ulang dengan port/folder baru tanpa uninstall. Data dipindah (bukan disalin-tinggal) ke folder baru yang harus kosong/belum ada. Bila gagal jalan, ABAYOS rollback otomatis ke port, folder, dan definisi semula. Alamat lama aplikasi akan berubah bila port diganti; rute Cloudflare Tunnel yang menunjuk port lama perlu disesuaikan sendiri.",edit_apply:"Terapkan Perubahan",editing:"Menerapkan… aplikasi berhenti sebentar",edit_done:"Perubahan diterapkan",edit_rolled_back:"Perubahan gagal dan sudah di-rollback ke semula",edit_admin_only:"Edit port/folder data khusus admin.",edit_casaos_reason:"Aplikasi CasaOS tidak diedit dari ABAYOS agar definisinya tidak bentrok dengan CasaOS. Ubah port/folder dari CasaOS, atau uninstall lalu install ulang lewat ABAYOS bila ingin dikelola ABAYOS.",edit_legacy_reason:"Aplikasi legacy/manual tidak diedit dari ABAYOS karena definisinya tidak dikelola ABAYOS, jadi mengubahnya dari sini tidak aman. Info dan alamatnya tetap bisa dilihat/disalin di atas.",edit_no_compose_reason:"File compose aplikasi ini tidak ditemukan, jadi port/folder tidak bisa diedit dengan aman.",edit_compose_unreadable_reason:"File compose aplikasi ini tidak terbaca, jadi port/folder tidak bisa diedit dengan aman.",data_no_bind:"Folder data tidak bisa dipindah dari ABAYOS: aplikasi ini tidak memakai folder bind-mount (mis. named volume Docker) atau datanya menyatu dengan folder definisi.",data_scattered:"Folder data tidak bisa dipindah sebagai satu folder: mount datanya tersebar di beberapa lokasi yang tidak berhubungan.",data_current:"Folder data saat ini",data_new:"Folder data baru",data_new_hint:"Kosongkan/sama = tidak dipindah. Folder tujuan harus di /DATA atau /media dan kosong/belum ada.",port_host:"Port host",port_container:"port container",refresh_stats:"Perbarui Statistik",stats_unavailable:"Statistik tidak tersedia",stopped_no_stats:"berhenti (tidak memakai RAM/CPU)",cpu_ram_total:"Total CPU / RAM",mounts:"Mount folder",terminal:"Terminal",term_warn_title:"Akses root penuh ke server",
term_warn:"Terminal ini adalah shell server sungguhan sebagai root (pengguna proses ABAYOS). Perintah apa pun yang kamu ketik berjalan langsung di server dan bisa mengubah atau menghapus apa saja, termasuk CasaOS dan data aplikasi. Khusus admin; user biasa tidak bisa membukanya. Jangan tinggalkan sesi terbuka, dan jangan ekspos ABAYOS ke internet tanpa Cloudflare Access.",
term_warn_http:"Kamu membuka ABAYOS lewat HTTP biasa: isi terminal tidak terenkripsi di jaringan lokal. Untuk akses dari luar rumah gunakan HTTPS lokal atau Cloudflare Tunnel + Access.",
term_open:"Buka Terminal",term_close:"Tutup Sesi",term_clear:"Bersihkan",
term_connecting:"Menghubungkan…",term_connected:"Terhubung",term_disconnected:"Terputus",
term_exit:code=>"Shell keluar (kode "+code+"). Klik Buka Terminal untuk sesi baru.",
term_timeout_idle:min=>"Sesi ditutup otomatis karena idle "+min+" menit.",
term_timeout_max:jam=>"Sesi ditutup karena mencapai batas durasi "+jam+" jam.",
term_hint:"Klik area terminal lalu ketik seperti SSH. Sesi tertutup otomatis bila idle 10 menit atau setelah 2 jam; isi perintah tidak dicatat di log server.",
term_failed:"Gagal membuka terminal",term_message_too_large:"Pesan terminal terlalu besar (maksimal 64 KiB per pesan); pesan dibuang, sesi tetap terhubung",
access_title:"HTTPS & Akses Jarak Jauh",
https_hint:"HTTPS lokal opsional di port terpisah dengan sertifikat self-signed yang dibuat di server ini. HTTP LAN tetap jalan dan tidak pernah dialihkan paksa ke HTTPS.",
https_on:"HTTPS jalan",https_off:"HTTPS mati",https_port:"Port HTTPS",
https_enable:"Aktifkan HTTPS",https_disable:"Matikan HTTPS",https_apply_port:"Terapkan Port",
https_generate:"Buat Sertifikat",https_regenerate:"Buat Ulang Sertifikat",
https_generate_enable:"Buat Sertifikat & Aktifkan",
https_regen_confirm:"Sertifikat baru akan dibuat dan yang lama tidak berlaku lagi. Browser akan menampilkan peringatan sertifikat lagi dan sidik jari (fingerprint) berubah. Lanjutkan?",
https_cert_none:"Belum ada sertifikat. Buat sertifikat dulu, lalu aktifkan HTTPS.",
https_cert_for:"Sertifikat untuk",https_valid_until:"Berlaku sampai",
https_fingerprint:"Sidik jari SHA-256",https_names:"Nama/alamat di sertifikat",
https_selfsigned_warn:"Sertifikat self-signed tidak dipercaya browser secara bawaan: saat pertama membuka alamat HTTPS, browser menampilkan peringatan “tidak aman / sertifikat tidak valid”. Itu wajar untuk sertifikat buatan sendiri di jaringan rumah; klik Lanjutan (Advanced) lalu Lanjutkan (Proceed) hanya bila alamatnya benar servermu dan sidik jarinya cocok dengan yang tampil di sini. Enkripsinya tetap bekerja setelah itu. Untuk alamat tanpa peringatan, gunakan Cloudflare Tunnel di bawah.",
https_login_note:"Login lewat HTTPS memakai cookie Secure, jadi sesi login HTTP dan HTTPS terpisah: kamu mungkin diminta login lagi saat berpindah alamat. Itu normal.",
https_error:"HTTPS belum jalan",https_saved:"Pengaturan HTTPS disimpan",
https_open:"Buka alamat HTTPS",
cf_title:"Akses dari luar: Cloudflare Tunnel (disarankan)",
cf_hint:"ABAYOS tidak mengubah tunnel Cloudflare-mu. Langkah ini kamu lakukan sendiri di dashboard Cloudflare; hasilnya alamat HTTPS dengan sertifikat valid (tanpa peringatan) untuk membuka ABAYOS dari mana saja.",
cf_step1:"Buka dashboard Cloudflare → Zero Trust → Networks → Tunnels, pilih tunnel yang sudah jalan di server ini.",
cf_step2:"Tab Public Hostname → Add a public hostname. Isi subdomain, mis. abayos, dan pilih domainmu.",
cf_step3:"Service: Type = HTTP, URL = alamat LAN server ini + port ABAYOS (contoh di bawah; port 80 tidak perlu ditulis). Simpan.",
cf_step4:"Lindungi dengan Cloudflare Access: Zero Trust → Access → Applications → Add an application → Self-hosted, isi hostname yang sama, buat policy Allow hanya untuk email kamu.",
cf_step5:"Buka alamat barunya dari HP/laptop mana pun, login Cloudflare Access dulu, lalu login ABAYOS seperti biasa.",
cf_warn:"Jangan lewati langkah Access: tanpa itu, siapa pun yang tahu alamatnya bisa mencoba login ABAYOS, dan terminal admin adalah akses root penuh.",
pwa_title:"Pasang sebagai aplikasi (PWA)",
pwa_hint:"ABAYOS bisa dipasang di layar utama HP seperti aplikasi. Syarat browser: alamat harus HTTPS (Cloudflare Tunnel paling mulus; HTTPS lokal self-signed kadang hanya jadi pintasan karena sertifikatnya tidak tepercaya) — lewat HTTP LAN biasa tombol pasang tidak akan muncul. Di Chrome Android: menu ⋮ → Pasang aplikasi / Tambahkan ke layar utama. Di Safari iPhone: tombol Bagikan → Tambahkan ke Layar Utama.",
pwa_install:"Pasang ABAYOS",pwa_installed:"ABAYOS terpasang sebagai aplikasi.",
move_app:"Pindah ke Node Lain",move_title:"Pindah Aplikasi ke Node Lain",move_preview_loading:"Memeriksa aplikasi dan node tujuan…",
move_from:"Dari node",move_to:"Ke node tujuan",move_data_size:"Ukuran definisi + data",move_files:"file",
move_warn:"Aplikasi dihentikan di node asal, definisi dan folder datanya dikirim ke node tujuan, lalu dipasang dan diverifikasi jalan di sana. Bila gagal, node tujuan dibersihkan dan aplikasi asal dinyalakan lagi seperti semula. Alamat aplikasi bisa berubah bila port di node tujuan bentrok dan digeser otomatis; rute Cloudflare Tunnel yang menunjuk port lama perlu disesuaikan sendiri.",
move_delete_source:"Hapus dari node asal setelah terverifikasi jalan di tujuan",
move_keep_source_hint:"Bila tidak dicentang, aplikasi asal tetap ada dalam keadaan berhenti (jadi salinan). Jangan jalankan keduanya bersamaan agar data tidak bercabang.",
move_now:"Pindah Sekarang",moving:"Memindahkan…",move_done:"Aplikasi berhasil dipindah",
move_done_port:"Port di node tujuan",move_source_deleted:"Aplikasi asal sudah dihapus",
move_source_kept:"Aplikasi asal disimpan dalam keadaan berhenti",
move_source_delete_failed:"Aplikasi sudah jalan di node tujuan, tetapi penghapusan di node asal gagal. Hapus manual lewat menu Uninstall pada aplikasi di node asal.",
move_no_dest:"Belum ada node lain yang online. Tambahkan STB kedua lewat menu Node, pastikan agent-nya online, lalu coba lagi.",
move_not_eligible:"Aplikasi ini tidak bisa dipindah dari ABAYOS",
move_reason_casaos:"Aplikasi CasaOS tidak dipindah dari ABAYOS agar definisinya tidak bentrok dengan CasaOS. Install ulang lewat ABAYOS di node tujuan bila ingin dikelola ABAYOS.",
move_reason_legacy:"Aplikasi legacy/manual tidak dipindah dari ABAYOS karena definisi dan folder datanya tidak dikelola ABAYOS, jadi memindahkannya otomatis tidak aman.",
move_reason_named_volume:"Aplikasi ini memakai named/anonim volume Docker; datanya bukan folder yang bisa dipindah dengan aman.",
move_reason_external_mount:"Aplikasi ini memakai folder di luar folder aplikasi/data teridentifikasi (mis. library di HDD); folder itu mungkin tidak ada di node tujuan.",
move_reason_data_outside_data:"Folder data aplikasi ini tidak berada di /DATA (mis. di HDD /media), jadi tidak dipindah otomatis.",
move_reason_no_compose:"File compose aplikasi ini tidak ditemukan, jadi definisinya tidak bisa dikirim dengan aman.",
move_reason_too_large:"Ukuran/jumlah file aplikasi melebihi batas transfer per operasi.",
placement_recommended:"Disarankan",placement_free_ram:"RAM bebas",
placement_reason:(name,free,total,pct)=>name+" disarankan: RAM bebas paling besar ("+free+" dari "+total+", "+pct+"% bebas).",
node_ram_free:(free,pct)=>"RAM bebas "+free+" ("+pct+"%)",
phase_prepare:"Menyiapkan",phase_stop_source:"Menghentikan aplikasi di node asal",phase_transfer:"Mengirim data",
phase_deliver:"Menerima dan memasang di tujuan",phase_install_dest:"Memasang dan menjalankan di node tujuan",
phase_verify:"Memverifikasi aplikasi jalan",phase_delete_source:"Menghapus dari node asal",phase_done:"Selesai",
files_copy_title:"Salin Antar Node",file_source:"Sumber",file_dest:"Tujuan",
file_select_item:"Pilih file/folder sumber dulu",file_copy:"Salin ke Tujuan",file_copying:"Menyalin…",
file_copy_done:"Salinan selesai",file_policy:"Bila nama sudah ada di tujuan",
policy_fail:"Batalkan (jangan ubah apa pun)",policy_skip:"Lewati yang sudah ada",
policy_overwrite:"Timpa yang sudah ada",policy_rename:"Simpan dengan nama baru",
file_policy_hint:"Batalkan/lewati/timpa berlaku per file di dalam folder; nama baru menyimpan seluruh item sebagai salinan terpisah. Sumber tidak pernah dihapus.",
file_dest_folder:"Folder tujuan saat ini",file_selected:"Terpilih",
file_none_selected:"Belum ada yang dipilih; ketuk nama file/folder di panel sumber.",
file_limit_hint:"Khusus admin. Hanya /DATA dan /media, maksimal 8 GB / 50.000 file per salinan. Symlink relatif ke dalam folder yang disalin dipertahankan sebagai symlink dengan namanya sendiri; symlink absolut/keluar folder dan file khusus (FIFO/socket/device) dilewati dan dilaporkan, file lain tetap tersalin.",
file_result_copied:"item disalin",file_result_skipped:"dilewati",file_result_overwritten:"ditimpa",
file_result_renamed:"disimpan sebagai",file_conflicts:"Konflik di tujuan",
file_refresh:"Muat ulang",file_new_folder_dest:"Folder Baru di Tujuan"},
en:{setup:"Create the first admin account",login:"Sign in to ABAYOS",create_admin:"Create Admin",signin:"Sign In",logout:"Log out",
home:"Home",store:"App Store",files:"Files",users:"Users",nodes:"Nodes",installed:"Installed Apps",
hide_sidebar:"Hide navigation",show_sidebar:"Show navigation",hide_section:"Hide",show_section:"Show",
online:"Online",offline:"Offline",running:"Running",stopped:"Stopped",partial:"Partial",open:"Open",start:"Start",stop:"Stop",
detail:"Details",components:"Components",containers:n=>n+" containers",main_container:"main",more:"App menu",
restart:"Restart",logs:"Logs",install:"Install",uninstall:"Uninstall",search:"Search apps…",refresh_catalog:"Refresh Catalog",
add_user:"Add User",add_node:"Add New Node",pending:"Waiting for Approval",approve:"Approve",reject:"Reject",
add_node_hint:"On the new STB, run the ABAYOS agent with the pairing code below, then approve it here. Code is valid for 15 minutes. Giving a code to an already registered node re-pairs it.",
make_code:"Create Pairing Code",new_folder:"New Folder",up:"Up",cpu:"CPU",ram:"RAM",storage:"Storage",
install_title:"Install",node_auto:"Automatic (freest node)",node_manual:"Choose node myself",
storage_auto:"Automatic (ABAYOS folder)",storage_manual:"Custom folder",storage_path:"Data folder path (under /DATA or /media)",
do_install:"Install Now",cancel:"Cancel",installing:"Installing… downloading the image may take a few minutes",
installed_ok:"Installed! Port",choose_node:"Target node",placement:"Node placement",data_folder:"Data folder",
installed_badge:"Installed",install_another:"Install Another Copy",install_failed:"Install failed",
already_installed:(name,node,port)=>name+" is already installed on "+node+(port?" (port "+port+")":"")+". No need to install again; open it from Installed Apps.",
already_installed_stopped:name=>name+" is already installed but stopped. Start it from Installed Apps on the home page.",
install_another_warn:"This app is already installed. Installing another copy creates a second container on a different port.",
confirm_uninstall:"Uninstall this app?",uninstall_warn:(name,n)=>"This deletes the "+n+" container(s) of \""+name+"\" from this node. This cannot be undone.",uninstall_delete_data:path=>"Also delete data in "+path,uninstall_keep_data:"App data is kept (its data folder could not be identified as safe to delete automatically).",uninstall_done:"Uninstall done",uninstalling:"Uninstalling…",main_node:"main node",hours:"h",system_disk:"System (SD/eMMC)",sd_card:"SD card",data_disk:"Data",hdd_usb:"USB HDD",username:"Username",password:"Password",user_role:"User",admin_role:"Admin",invite_hint:"On the new STB run:",
perm_view_dashboard:"View dashboard",perm_manage_apps:"Start/stop/restart apps",perm_install_apps:"Install/remove apps",
perm_view_logs:"View logs",role:"Role",delete:"Delete",save:"Save",no_apps:"No apps yet",
catalog_info:n=>n+" ARM64 apps from the CasaOS catalog",loading_catalog:"Loading app catalog…",catalog_failed:"Catalog failed to load. Tap to retry.",temp:"Temp",uptime:"Uptime",days:"days",
system_status:"System status",used_label:"Used",total_label:"Total",free_label:"Free",healthy:"Healthy",unhealthy:"Unhealthy",
health_unknown:"Unknown",load:"Load",swap:"Swap",cores:"cores",available:"Available",model:"Model",device:"Device",
mount:"Mount",download:"Download",drag_hint:"Press and hold, then drag icons to rearrange",order_saved:"Order saved",order_failed:"Could not save order",free_of:"free",of_label:"of",power_on:"Power-on hours",reallocated:"Reallocated sectors",pending_sectors:"Pending sectors",system_detail:"System details",disk_detail:"Disk details",eject:"Safely Eject",eject_confirm:name=>"Safely eject \""+name+"\"? Make sure no files are being copied. After ejecting, the disk can be unplugged.",ejecting:"Ejecting disk…",eject_done:"Disk safely ejected; it can be unplugged now",filesystem:"Filesystem",disk_label:"Disk label",automount_yes:"USB automount",
settings:"Settings",set_display:"Display",set_language:"Language",set_interval:"CPU/RAM update interval",set_seconds:"seconds",set_saved:"Settings saved",set_node_time:"Nodes & Time",set_node_name:"Node name",set_node_name_hint:"Leave empty to restore the default name. The real hostname stays visible as info.",set_timezone:"Time zone",set_timezone_hint:"Only affects the clock and time display in ABAYOS for all users. The server system time zone is not changed.",set_account:"My Account",set_current_password:"Current password",set_new_password:"New password",set_new_password_hint:"At least 8 characters. Other login sessions will be signed out.",set_change_password:"Change Password",set_password_changed:"Password changed",set_system:"System Info",set_version:"ABAYOS version",set_server_uptime:"Server uptime",set_access:"Access address",set_system_timezone:"Server system time zone",set_restart:"Restart ABAYOS",set_restart_hint:"Only the ABAYOS service restarts; apps and CasaOS are untouched.",set_restart_confirm:"Restart ABAYOS now? This page will wait and reload once ABAYOS is back.",set_restarting:"ABAYOS is restarting… waiting for it to come back",set_restart_unavailable:"Restart is only available when ABAYOS runs as a service.",set_admin_only:"Admin only",set_loading:"Loading settings…",
wallpaper:"Wallpaper",wallpaper_hint:"Pick a built-in wallpaper or upload your own image. This choice is only for your account.",wp_default:"Default",wp_forest:"Forest",wp_ocean:"Ocean",wp_sunset:"Sunset",wp_violet:"Violet Night",wp_midnight:"Midnight",wp_upload:"Upload Image",wp_upload_hint:"JPG, PNG, GIF, or WebP · max 5 MB",wp_mine:"My Upload",wp_reset:"Back to Default",wp_saved:"Wallpaper saved",wp_uploading:"Uploading wallpaper…",wp_too_big:"Image must be at most 5 MB",update_available:"Update available",check_updates:"Check for Updates",check_all_updates:"Check All Updates",checking_updates:"Checking for updates…",update_now:"Update Now",updating:"Updating… downloading the image may take a few minutes",update_done:"Update done",update_rolled_back:"Update failed and was rolled back to the previous version",update_latest:"Already up to date",update_confirm:"Update this app?",update_warn:name=>"The latest \""+name+"\" image will be downloaded and changed containers recreated. The app stops briefly. The definition and old image are backed up first; if it fails to start, ABAYOS rolls back automatically. Stopped components stay stopped.",update_services:"Components to update",update_unsupported:"One-click update is not available for this app",update_no_new:"No new update",reason_new_image:"new image in registry",reason_recreate_needed:"new image downloaded, container needs recreating",reason_pinned_digest:"image pinned to a digest",reason_local_image:"local image, not in a registry",reason_build_local:"built locally",reason_no_compose:"compose file not found",reason_auth:"registry needs login",reason_not_found:"image/tag not found in registry",reason_registry_unreachable:"registry unreachable",reason_compose_unreadable:"compose file unreadable",reason_check_failed:"update check failed",reason_invalid_ref:"invalid image reference",
custom_install:"Custom Install",custom_title:"Install Custom App",custom_form:"Simple Form",custom_compose_tab:"Docker Compose",custom_name:"App name",custom_image:"Image (e.g. nginx:latest)",custom_host_port:"Host port (empty = automatic)",custom_container_port:"Container port",custom_data_path:"Data folder in container (e.g. /data, optional)",custom_env:"Environment (NAME=value per line, optional)",custom_command:"Command (optional)",custom_compose_hint:"Paste your own docker-compose.yml. Services must use ready images (no build). Host folders are limited to the app folder, /DATA, or /media.",custom_preview:"Preview",custom_previewing:"Checking…",custom_shift_ports:"Shift conflicting ports to free ports automatically",custom_port_conflict:"Port conflict",custom_services:"Services",custom_done:"Custom app installed! Port",custom_preview_first:"Click Preview first to check services and ports",custom_fix_errors:"Fix the errors above before installing",
backup_title:"Backup & Restore",backup_hint:"A backup contains settings, users (password hashes only), icon order, wallpapers, and app definitions. App data, login sessions, and node tokens are not included. The backup file contains password hashes and possibly secrets in app definitions: keep it somewhere safe.",backup_download:"Download Backup",backup_restore:"Restore from File",backup_restore_hint:"Choose an ABAYOS backup file (.zip). You will see a summary before the restore is applied. Containers and app data are untouched; legacy CasaOS definitions are not overwritten.",backup_preview_title:"Restore this backup?",backup_users:"Users",backup_apps:"ABAYOS app definitions",backup_legacy:"Legacy definitions (reference only, not overwritten)",backup_wallpapers:"Wallpapers",backup_conflicts:"Definitions that will be overwritten",backup_kept_apps:"Definitions kept as-is (merge)",backup_merge_note:"App-definition restore is a merge: definitions in the backup overwrite same-named ones, definitions not in the backup are kept. Users and settings are replaced by the backup.",backup_current_missing:"Your account is not in this backup. After restoring you will be logged out and must sign in with an account from the backup.",backup_confirm_label:"I understand current users and settings will be replaced by this backup",backup_password:"Your admin password",backup_apply:"Restore Now",backup_done:"Restore done",backup_relogin:"Please sign in again with an account from the backup",backup_from:"Backup from",backup_none:"none",all_categories:"All",no_results:q=>"No apps match \""+q+"\"",showing:(a,b)=>"Showing "+a+" of "+b+" apps",copy_address:"Copy Address",copied:"Address copied",copy_failed:"Copy failed; copy the address text manually",address:"Access address",managed_by:"Managed by",managed_abayos:"ABAYOS (managed/custom)",managed_casaos:"CasaOS",managed_legacy:"Legacy / manual Docker",edit_app:"Edit Port & Data Folder",edit_warn:"The app stops briefly and is recreated with the new port/folder, without uninstalling. Data is moved (not copy-and-left) to the new folder, which must be empty or not exist yet. If it fails to start, ABAYOS rolls back automatically to the original port, folder, and definition. The old address changes if the port changes; Cloudflare Tunnel routes pointing at the old port must be adjusted manually.",edit_apply:"Apply Changes",editing:"Applying… the app stops briefly",edit_done:"Changes applied",edit_rolled_back:"The change failed and was rolled back",edit_admin_only:"Editing port/data folder is admin only.",edit_casaos_reason:"CasaOS apps are not edited from ABAYOS so their definitions do not clash with CasaOS. Change the port/folder in CasaOS, or uninstall and reinstall through ABAYOS to have ABAYOS manage it.",edit_legacy_reason:"Legacy/manual apps are not edited from ABAYOS because ABAYOS does not manage their definition, so changing it here is not safe. Their info and address above can still be viewed and copied.",edit_no_compose_reason:"This app's compose file was not found, so its port/folder cannot be edited safely.",edit_compose_unreadable_reason:"This app's compose file could not be read, so its port/folder cannot be edited safely.",data_no_bind:"The data folder cannot be moved from ABAYOS: this app does not use a bind-mount folder (e.g. a Docker named volume) or its data is merged with the definition folder.",data_scattered:"The data folder cannot be moved as one folder: its data mounts are scattered across unrelated locations.",data_current:"Current data folder",data_new:"New data folder",data_new_hint:"Leave unchanged = not moved. The destination must be under /DATA or /media and empty or not exist yet.",port_host:"Host port",port_container:"container port",refresh_stats:"Refresh Stats",stats_unavailable:"Stats unavailable",stopped_no_stats:"stopped (using no RAM/CPU)",cpu_ram_total:"Total CPU / RAM",mounts:"Folder mounts",terminal:"Terminal",term_warn_title:"Full root access to the server",
term_warn:"This terminal is a real server shell as root (the ABAYOS process user). Anything you type runs directly on the server and can change or delete anything, including CasaOS and app data. Admin only; regular users cannot open it. Do not leave a session open, and do not expose ABAYOS to the internet without Cloudflare Access.",
term_warn_http:"You opened ABAYOS over plain HTTP: terminal contents are not encrypted on the local network. For access from outside home, use local HTTPS or Cloudflare Tunnel + Access.",
term_open:"Open Terminal",term_close:"Close Session",term_clear:"Clear",
term_connecting:"Connecting…",term_connected:"Connected",term_disconnected:"Disconnected",
term_exit:code=>"Shell exited (code "+code+"). Click Open Terminal for a new session.",
term_timeout_idle:min=>"Session closed automatically after "+min+" minutes idle.",
term_timeout_max:jam=>"Session closed at the "+jam+"-hour duration limit.",
term_hint:"Click the terminal area and type as in SSH. Sessions close automatically after 10 idle minutes or 2 hours; command contents are not recorded in server logs.",
term_failed:"Could not open terminal",term_message_too_large:"Terminal message too large (max 64 KiB per message); message discarded, session stays connected",
access_title:"HTTPS & Remote Access",
https_hint:"Optional local HTTPS on a separate port with a self-signed certificate created on this server. LAN HTTP keeps working and is never force-redirected to HTTPS.",
https_on:"HTTPS running",https_off:"HTTPS off",https_port:"HTTPS port",
https_enable:"Enable HTTPS",https_disable:"Disable HTTPS",https_apply_port:"Apply Port",
https_generate:"Create Certificate",https_regenerate:"Recreate Certificate",
https_generate_enable:"Create Certificate & Enable",
https_regen_confirm:"A new certificate will be created and the old one stops being valid. Browsers will show the certificate warning again and the fingerprint changes. Continue?",
https_cert_none:"No certificate yet. Create one first, then enable HTTPS.",
https_cert_for:"Certificate for",https_valid_until:"Valid until",
https_fingerprint:"SHA-256 fingerprint",https_names:"Names/addresses in certificate",
https_selfsigned_warn:"A self-signed certificate is not trusted by browsers by default: the first time you open the HTTPS address, the browser shows a \"not secure / invalid certificate\" warning. That is expected for a home-made certificate on your home network; click Advanced, then Proceed, only if the address really is your server and the fingerprint matches the one shown here. Encryption works after that. For an address without warnings, use Cloudflare Tunnel below.",
https_login_note:"Signing in over HTTPS uses a Secure cookie, so HTTP and HTTPS logins are separate sessions: you may be asked to sign in again when switching addresses. That is normal.",
https_error:"HTTPS is not running",https_saved:"HTTPS settings saved",
https_open:"Open HTTPS address",
cf_title:"Access from outside: Cloudflare Tunnel (recommended)",
cf_hint:"ABAYOS does not change your Cloudflare tunnel. You do these steps yourself in the Cloudflare dashboard; the result is an HTTPS address with a valid certificate (no warnings) to open ABAYOS from anywhere.",
cf_step1:"Open the Cloudflare dashboard → Zero Trust → Networks → Tunnels, and pick the tunnel already running on this server.",
cf_step2:"Public Hostname tab → Add a public hostname. Enter a subdomain, e.g. abayos, and choose your domain.",
cf_step3:"Service: Type = HTTP, URL = this server's LAN address + the ABAYOS port (example below; port 80 can be omitted). Save.",
cf_step4:"Protect it with Cloudflare Access: Zero Trust → Access → Applications → Add an application → Self-hosted, enter the same hostname, and create an Allow policy for your email only.",
cf_step5:"Open the new address from any phone/laptop, sign in to Cloudflare Access first, then sign in to ABAYOS as usual.",
cf_warn:"Do not skip the Access step: without it, anyone who knows the address can try to sign in to ABAYOS, and the admin terminal is full root access.",
pwa_title:"Install as an app (PWA)",
pwa_hint:"ABAYOS can be installed on your phone home screen like an app. Browser requirement: the address must be HTTPS (Cloudflare Tunnel is smoothest; local self-signed HTTPS sometimes only becomes a shortcut because the certificate is untrusted) — over plain LAN HTTP the install option will not appear. Chrome Android: ⋮ menu → Install app / Add to Home screen. Safari iPhone: Share button → Add to Home Screen.",
pwa_install:"Install ABAYOS",pwa_installed:"ABAYOS installed as an app.",
move_app:"Move to Another Node",move_title:"Move App to Another Node",move_preview_loading:"Checking the app and target nodes…",
move_from:"From node",move_to:"To target node",move_data_size:"Definition + data size",move_files:"files",
move_warn:"The app stops on the source node, its definition and data folder are sent to the target node, then installed and verified running there. If it fails, the target is cleaned up and the source app is started again as before. The app address can change if its port conflicts on the target and is shifted automatically; Cloudflare Tunnel routes pointing at the old port must be adjusted manually.",
move_delete_source:"Delete from the source node after it is verified running on the target",
move_keep_source_hint:"If unchecked, the source app stays stopped as a copy. Do not run both at once or their data will diverge.",
move_now:"Move Now",moving:"Moving…",move_done:"App moved successfully",
move_done_port:"Port on the target node",move_source_deleted:"Source app deleted",
move_source_kept:"Source app kept stopped",
move_source_delete_failed:"The app is running on the target node, but deleting it from the source failed. Delete it manually via Uninstall on the source node.",
move_no_dest:"No other node is online yet. Add the second STB via the Nodes menu, make sure its agent is online, then try again.",
move_not_eligible:"This app cannot be moved from ABAYOS",
move_reason_casaos:"CasaOS apps are not moved from ABAYOS so their definitions do not clash with CasaOS. Reinstall through ABAYOS on the target node to have ABAYOS manage it.",
move_reason_legacy:"Legacy/manual apps are not moved from ABAYOS because ABAYOS does not manage their definition and data folder, so moving them automatically is not safe.",
move_reason_named_volume:"This app uses a Docker named/anonymous volume; its data is not a folder that can be moved safely.",
move_reason_external_mount:"This app uses a folder outside its identified app/data folder (e.g. a library on the HDD); that folder may not exist on the target node.",
move_reason_data_outside_data:"This app's data folder is not under /DATA (e.g. on the /media HDD), so it is not moved automatically.",
move_reason_no_compose:"This app's compose file was not found, so its definition cannot be sent safely.",
move_reason_too_large:"The app size/file count exceeds the per-operation transfer limit.",
placement_recommended:"Recommended",placement_free_ram:"Free RAM",
placement_reason:(name,free,total,pct)=>name+" is recommended: most free RAM ("+free+" of "+total+", "+pct+"% free).",
node_ram_free:(free,pct)=>"Free RAM "+free+" ("+pct+"%)",
phase_prepare:"Preparing",phase_stop_source:"Stopping the app on the source node",phase_transfer:"Sending data",
phase_deliver:"Receiving and installing on the target",phase_install_dest:"Installing and starting on the target node",
phase_verify:"Verifying the app is running",phase_delete_source:"Deleting from the source node",phase_done:"Done",
files_copy_title:"Copy Between Nodes",file_source:"Source",file_dest:"Destination",
file_select_item:"Select a source file/folder first",file_copy:"Copy to Destination",file_copying:"Copying…",
file_copy_done:"Copy finished",file_policy:"If the name already exists at the destination",
policy_fail:"Cancel (change nothing)",policy_skip:"Skip existing files",
policy_overwrite:"Overwrite existing files",policy_rename:"Save with a new name",
file_policy_hint:"Cancel/skip/overwrite apply per file inside a folder; a new name saves the whole item as a separate copy. The source is never deleted.",
file_dest_folder:"Current destination folder",file_selected:"Selected",
file_none_selected:"Nothing selected yet; tap a file/folder name in the source panel.",
file_limit_hint:"Admin only. Only /DATA and /media, at most 8 GB / 50,000 files per copy. Relative symlinks pointing inside the copied folder are kept as symlinks under their own name; absolute/outside symlinks and special files (FIFO/socket/device) are skipped and reported, other files still copy.",
file_result_copied:"items copied",file_result_skipped:"skipped",file_result_overwritten:"overwritten",
file_result_renamed:"saved as",file_conflicts:"Conflicts at the destination",
file_refresh:"Reload",file_new_folder_dest:"New Folder at Destination"}}

// Kunci tambahan tahap 2B (ID/EN seimbang).
Object.assign(I18N.id,{
perm_install_apps:"Install aplikasi",
no_dashboard_title:"Tidak punya izin melihat dashboard",
no_dashboard_body:"Akunmu tidak diberi izin \"Lihat dashboard\", jadi node dan aplikasi terpasang tidak ditampilkan. Minta admin memberi izin itu bila kamu membutuhkannya.",
session_expired:"Sesi berakhir atau akun berubah. Silakan masuk lagi.",
init_failed:"Gagal menghubungi server ABAYOS. Periksa jaringan/server, lalu coba lagi.",
retry:"Coba Lagi",loading_data:"Memuat data…",
data_error:"Data berubah; tampilan dimuat ulang.",
metrics_stale:"Data live gagal diperbarui; angka yang tampil mungkin basi.",
nodes_error:"Daftar node gagal dimuat; data lama tidak ditampilkan sebagai data baru.",
edit:"Edit",edit_user:"Edit Pengguna",reset_password:"Reset Password",
reset_password_hint:"Password baru minimal 8 karakter. Semua sesi login user ini akan dikeluarkan.",
password_reset_done:"Password berhasil direset",user_saved:"Pengguna disimpan",
confirm_delete_user:name=>"Hapus pengguna \""+name+"\"? Akun dan sesinya akan hilang. Tindakan ini tidak bisa dibatalkan.",
confirm_delete_node:name=>"Hapus node \""+name+"\" dari daftar? Agent-nya tidak bisa terhubung lagi dengan token lama.",
last_admin_locked:"Admin terakhir tidak bisa dihapus atau diturunkan.",
self_locked:"Tidak bisa menghapus diri sendiri.",
self_demote_warn:"Kamu menurunkan peranmu sendiri; sesi ini akan dikeluarkan dan kamu harus masuk lagi.",
manual_storage_required:"Folder sendiri wajib diisi bila memilih mode manual.",
manual_node_required:"Pilih node tujuan (belum ada node online untuk dipilih).",
port_pair_required:"Port host dan port container harus diisi berpasangan, atau keduanya dikosongkan.",
port_range_invalid:"Port harus berupa angka 1-65535.",
env_name_invalid:line=>"Baris environment tidak valid: \""+line+"\". Gunakan format NAMA=nilai (nama diawali huruf/underscore).",
data_path_invalid:"Folder data di container harus path absolut, mis. /data.",
job_timeout:"Pekerjaan masih berjalan lebih lama dari batas pantau halaman ini. Tombol diaktifkan lagi; periksa hasilnya sebentar lagi dari beranda/App Store sebelum mencoba lagi agar tidak dobel.",
job_check_failed:"Status pekerjaan gagal diperiksa berulang kali; pantauan dihentikan. Periksa hasilnya dari beranda/App Store.",
store_no_permission:"Tidak punya izin membuka App Store",
store_no_permission_body:"Akunmu tidak diberi izin melihat dashboard maupun install aplikasi, jadi katalog tidak ditampilkan. Minta admin memberi salah satu izin itu.",
open_no_address:"Alamat node aplikasi ini belum diketahui, jadi tidak dibuka agar tidak salah alamat. Lihat Detail untuk port dan nama node, lalu buka dari alamat LAN node itu.",
address_unknown_node:"Alamat IP node belum diketahui",
drag_search_off:"Pencarian aktif: seret untuk mengatur urutan dinonaktifkan. Kosongkan pencarian untuk mengatur urutan.",
move_earlier:"Geser ke Depan",move_later:"Geser ke Belakang",
hostname_label:"Hostname",arch_label:"Arsitektur",smart_label:"SMART",image_label:"Image",
switch_language:"Switch to English",show_more_apps:"Tampilkan Lebih Banyak",
file_special_skipped:"symlink/file khusus dilewati",
term_session_error:"Sesi terminal terputus. Klik Buka Terminal untuk sesi baru.",
err_generic:"Permintaan gagal.",err_unauthorized:"Belum masuk atau sesi berakhir. Silakan masuk lagi.",
err_forbidden:"Tidak punya izin untuk tindakan ini.",err_admin_only:"Tindakan ini khusus admin.",
err_not_found:"Data tidak ditemukan.",err_invalid_data:"Data tidak valid. Periksa isian lalu coba lagi.",
err_timeout:"Server tidak menjawab dalam batas waktu. Coba lagi.",
err_network:"Gagal menghubungi server. Periksa jaringan lalu coba lagi.",
err_username_taken:"Username sudah dipakai.",err_password_short:"Password minimal 8 karakter.",
err_password_long:"Password maksimal 128 karakter.",err_wrong_password:"Username atau password salah.",
err_conflict:"Terjadi konflik dengan data yang sudah ada.",err_too_large:"Data/file terlalu besar.",
err_server:"Kesalahan internal server. Coba lagi nanti.",
default_name_placeholder:name=>"Bawaan: "+name,
checking_all_done:(n,u)=>"Cek update selesai: "+u+" update tersedia dari "+n+" node.",
reorder_keyboard_hint:"Alt+panah kiri/kanan untuk menggeser ikon yang fokus"});
Object.assign(I18N.en,{
perm_install_apps:"Install apps",
no_dashboard_title:"No permission to view the dashboard",
no_dashboard_body:"Your account was not given the \"View dashboard\" permission, so nodes and installed apps are not shown. Ask an admin to grant it if you need it.",
session_expired:"Your session ended or the account changed. Please sign in again.",
init_failed:"Could not reach the ABAYOS server. Check the network/server, then try again.",
retry:"Retry",loading_data:"Loading data…",
data_error:"The data changed; the view was reloaded.",
metrics_stale:"Live data could not be refreshed; the numbers shown may be stale.",
nodes_error:"The node list could not be loaded; old data is not shown as new.",
edit:"Edit",edit_user:"Edit User",reset_password:"Reset Password",
reset_password_hint:"The new password must be at least 8 characters. All of this user's login sessions will be signed out.",
password_reset_done:"Password reset done",user_saved:"User saved",
confirm_delete_user:name=>"Delete user \""+name+"\"? The account and its sessions will be removed. This cannot be undone.",
confirm_delete_node:name=>"Remove node \""+name+"\" from the list? Its agent will no longer connect with the old token.",
last_admin_locked:"The last admin cannot be deleted or demoted.",
self_locked:"You cannot delete yourself.",
self_demote_warn:"You are demoting yourself; this session will be signed out and you will have to sign in again.",
manual_storage_required:"A custom folder is required when manual mode is selected.",
manual_node_required:"Choose a target node (no online node is available to choose).",
port_pair_required:"Host port and container port must both be filled, or both left empty.",
port_range_invalid:"Ports must be numbers from 1 to 65535.",
env_name_invalid:line=>"Invalid environment line: \""+line+"\". Use NAME=value (name starts with a letter/underscore).",
data_path_invalid:"The container data folder must be an absolute path, e.g. /data.",
job_timeout:"The job is taking longer than this page watches for. The button is enabled again; check the result shortly from Home/App Store before retrying so it does not run twice.",
job_check_failed:"The job status could not be checked repeatedly; watching stopped. Check the result from Home/App Store.",
store_no_permission:"No permission to open the App Store",
store_no_permission_body:"Your account has neither dashboard-view nor app-install permission, so the catalog is not shown. Ask an admin to grant one of those permissions.",
open_no_address:"This app's node address is not known yet, so it was not opened to avoid the wrong address. See Details for the port and node name, then open it from that node's LAN address.",
address_unknown_node:"Node IP address not known yet",
drag_search_off:"Search is active: drag-to-reorder is disabled. Clear the search to rearrange.",
move_earlier:"Move Earlier",move_later:"Move Later",
hostname_label:"Hostname",arch_label:"Architecture",smart_label:"SMART",image_label:"Image",
switch_language:"Ganti ke Bahasa Indonesia",show_more_apps:"Show More",
file_special_skipped:"symlinks/special files skipped",
term_session_error:"The terminal session disconnected. Click Open Terminal for a new session.",
err_generic:"The request failed.",err_unauthorized:"Not signed in, or the session ended. Please sign in again.",
err_forbidden:"You do not have permission for this action.",err_admin_only:"This action is admin only.",
err_not_found:"Data not found.",err_invalid_data:"Invalid data. Check the input and try again.",
err_timeout:"The server did not answer in time. Try again.",
err_network:"Could not reach the server. Check the network and try again.",
err_username_taken:"That username is already taken.",err_password_short:"Password must be at least 8 characters.",
err_password_long:"Password must be at most 128 characters.",err_wrong_password:"Wrong username or password.",
err_conflict:"This conflicts with existing data.",err_too_large:"The data/file is too large.",
err_server:"Internal server error. Try again later.",
default_name_placeholder:name=>"Default: "+name,
checking_all_done:(n,u)=>"Update check done: "+u+" update(s) available across "+n+" node(s).",
reorder_keyboard_hint:"Alt+Left/Right arrow moves the focused icon"});
// drag_hint lama ditambah petunjuk keyboard (A14).
I18N.id.drag_hint="Tahan lalu geser ikon untuk mengatur urutan · Alt+panah kiri/kanan untuk ikon yang fokus";
I18N.en.drag_hint="Press and hold, then drag icons to rearrange · Alt+Left/Right for the focused icon";
Object.assign(I18N.id,{network:"Konektivitas",net_loading:"Memuat status jaringan…",net_choose_node:"Pilih Node",net_choose_node_hint:"Mau mengatur koneksi node yang mana?",net_change_node:"Ganti node",net_ap_name:"Nama hotspot (SSID)",net_ap_security:"Keamanan",net_ap_open:"Terbuka (tanpa password)",net_ap_wpa2:"WPA2 (pakai password)",net_ap_password:"Password hotspot",net_ap_password_keep:"Kosongkan bila tidak diganti",net_ap_save:"Simpan Pengaturan Hotspot",net_ap_saved:"Pengaturan hotspot disimpan",net_ap_restart_warn:"Hotspot sedang menyala. Menyimpan akan me-restart hotspot dan klien yang terhubung akan terputus sesaat. Lanjutkan?",net_connect_unverified:ssid=>"Belum terhubung ke "+ssid+". Periksa password lalu coba lagi.",net_node_main:"node utama",net_node_offline:"Node mati, tidak bisa diatur sekarang.",
net_primary:"Jalur utama",net_lan:"LAN (kabel)",net_wifi:"Wi-Fi",
net_connected:"Terhubung",net_disconnected:"Tidak terhubung",
net_ip:"Alamat IP",net_gateway:"Gateway",net_link_speed:"Kecepatan link",
net_ssid:"SSID",net_signal:"Sinyal",net_channel:"Channel",
net_radio_on:"Wi-Fi menyala",net_radio_off:"Wi-Fi mati",
net_turn_on:"Nyalakan Wi-Fi",net_turn_off:"Matikan Wi-Fi",
net_disconnect:"Putuskan Wi-Fi",net_scan:"Pindai Jaringan Wi-Fi",
net_scanning:"Memindai…",net_scan_empty:"Tidak ada jaringan Wi-Fi terlihat.",
net_connect:"Hubungkan",net_connecting:"Menghubungkan…",
net_wifi_password:"Password Wi-Fi",net_password_hint:"Kosongkan bila jaringan terbuka atau sudah pernah tersimpan di server. Password hanya diteruskan ke NetworkManager, tidak disimpan ABAYOS.",
net_admin_only:"Pengaturan jaringan khusus admin.",
net_warn_primary_wifi:"Wi-Fi saat ini adalah jalur utama server. Memutus/mematikannya bisa membuat server tidak terjangkau sampai kabel LAN terhubung. Lanjutkan?",
net_warn_switch:"Server akan berpindah jaringan Wi-Fi. Bila kamu membuka ABAYOS lewat Wi-Fi ini, koneksimu bisa terputus sesaat. Lanjutkan?",
net_done_connect:ssid=>"Terhubung ke "+ssid,net_done_disconnect:"Wi-Fi diputuskan",
net_done_radio_on:"Wi-Fi dinyalakan",net_done_radio_off:"Wi-Fi dimatikan",
net_open:"Terbuka",net_in_use:"terhubung sekarang",net_refresh:"Muat Ulang",
net_internet:"Internet",net_gateway_ping:"Ping gateway",net_dns:"DNS",
net_dns_ok:"Berfungsi",net_dns_bad:"Gagal",net_running:"Berjalan",net_not_running:"Tidak berjalan",
net_tab_wifi:"Wi-Fi",net_tab_hotspot:"Hotspot",net_hotspot_hint:"Bagikan koneksi server ini sebagai Wi-Fi untuk perangkat lain.",net_choose_wifi:"Hubungkan Wi-Fi",net_rescan:"Pindai Ulang",net_more:"Detail & lainnya",net_password_placeholder:"Kosongkan bila sudah tersimpan",net_password_hint_short:"Password hanya diteruskan ke NetworkManager, tidak disimpan ABAYOS.",net_ap_unavailable:"Hotspot belum dikonfigurasi di server ini.",net_ap_active_note:"Access Point sedang menyala, jadi server tidak bisa bergabung ke Wi-Fi lain. Matikan hotspot di tab Hotspot untuk menghubungkan Wi-Fi.",
net_ap:"Access Point (AP)",net_ap_hint:"AP Wi-Fi dari server ini untuk perangkat lain. Menyalakannya memutus Wi-Fi client cadangan karena radio yang sama dipakai; LAN kabel tetap jalur utama.",
net_ap_on:"Nyalakan AP",net_ap_off:"Matikan AP",
net_warn_ap:"Menyalakan AP akan memutus koneksi Wi-Fi client server (cadangan) selama AP menyala. LAN kabel tidak terpengaruh. Lanjutkan?",
net_done_ap_on:"AP dinyalakan",net_done_ap_off:"AP dimatikan, Wi-Fi client dipulihkan",net_manual:"Hubungkan SSID tersembunyi/manual",net_manual_hint:"Untuk jaringan yang tidak muncul di daftar pindai.",net_ap_unsaved_warn:"Pengaturan hotspot belum disimpan. Saklar akan memakai pengaturan lama. Lanjutkan tanpa menyimpan?",net_retry:"Coba Lagi",net_summary_error:"ringkasan tidak terbaca",err_net_password:"Gagal terhubung: password salah atau jaringan tidak terjangkau.",err_net_not_found:"Jaringan tidak ditemukan. Periksa nama SSID; jaringan mungkin mati atau di luar jangkauan.",err_net_ap_active:"Hotspot sedang menyala. Matikan hotspot dulu.",err_net_radio_off:"Radio Wi-Fi sedang mati. Nyalakan Wi-Fi dulu.",err_net_node_dead:"Node sedang mati dan tidak bisa diatur sekarang.",err_net_old_agent:"Node menjalankan ABAYOS versi lama. Perbarui agent di node itu.",err_net_ap_missing:"Hotspot belum dikonfigurasi di server ini."});
Object.assign(I18N.en,{network:"Connectivity",net_loading:"Loading network status…",net_choose_node:"Choose a Node",net_choose_node_hint:"Which node's connection do you want to manage?",net_change_node:"Change node",net_ap_name:"Hotspot name (SSID)",net_ap_security:"Security",net_ap_open:"Open (no password)",net_ap_wpa2:"WPA2 (with password)",net_ap_password:"Hotspot password",net_ap_password_keep:"Leave empty to keep the current one",net_ap_save:"Save Hotspot Settings",net_ap_saved:"Hotspot settings saved",net_ap_restart_warn:"The hotspot is on. Saving will restart it and connected clients will drop briefly. Continue?",net_connect_unverified:ssid=>"Not connected to "+ssid+" yet. Check the password and try again.",net_node_main:"main node",net_node_offline:"Node is offline and cannot be managed right now.",
net_primary:"Primary route",net_lan:"LAN (wired)",net_wifi:"Wi-Fi",
net_connected:"Connected",net_disconnected:"Not connected",
net_ip:"IP address",net_gateway:"Gateway",net_link_speed:"Link speed",
net_ssid:"SSID",net_signal:"Signal",net_channel:"Channel",
net_radio_on:"Wi-Fi is on",net_radio_off:"Wi-Fi is off",
net_turn_on:"Turn Wi-Fi On",net_turn_off:"Turn Wi-Fi Off",
net_disconnect:"Disconnect Wi-Fi",net_scan:"Scan Wi-Fi Networks",
net_scanning:"Scanning…",net_scan_empty:"No Wi-Fi networks visible.",
net_connect:"Connect",net_connecting:"Connecting…",
net_wifi_password:"Wi-Fi password",net_password_hint:"Leave empty for an open network or one already saved on the server. The password is only passed to NetworkManager, never stored by ABAYOS.",
net_admin_only:"Network settings are admin only.",
net_warn_primary_wifi:"Wi-Fi is currently the server's primary route. Disconnecting or turning it off can make the server unreachable until wired LAN is connected. Continue?",
net_warn_switch:"The server will switch Wi-Fi networks. If you opened ABAYOS over this Wi-Fi, your connection may drop briefly. Continue?",
net_done_connect:ssid=>"Connected to "+ssid,net_done_disconnect:"Wi-Fi disconnected",
net_done_radio_on:"Wi-Fi turned on",net_done_radio_off:"Wi-Fi turned off",
net_open:"Open",net_in_use:"connected now",net_refresh:"Reload",
net_internet:"Internet",net_gateway_ping:"Gateway ping",net_dns:"DNS",
net_dns_ok:"Working",net_dns_bad:"Failing",net_running:"Running",net_not_running:"Not running",
net_tab_wifi:"Wi-Fi",net_tab_hotspot:"Hotspot",net_hotspot_hint:"Share this server's connection as Wi-Fi for other devices.",net_choose_wifi:"Connect to Wi-Fi",net_rescan:"Rescan",net_more:"Details & more",net_password_placeholder:"Leave empty if already saved",net_password_hint_short:"The password is only passed to NetworkManager, never stored by ABAYOS.",net_ap_unavailable:"The hotspot is not configured on this server.",net_ap_active_note:"The access point is on, so the server cannot join another Wi-Fi network. Turn the hotspot off in the Hotspot tab to connect to Wi-Fi.",
net_ap:"Access Point (AP)",net_ap_hint:"A Wi-Fi access point from this server for other devices. Turning it on disconnects the backup Wi-Fi client because they share one radio; wired LAN stays primary.",
net_ap_on:"Turn AP On",net_ap_off:"Turn AP Off",
net_warn_ap:"Turning the AP on will disconnect the server's Wi-Fi client (backup) while the AP is on. Wired LAN is unaffected. Continue?",
net_done_ap_on:"AP turned on",net_done_ap_off:"AP turned off, Wi-Fi client restored",net_manual:"Connect to a hidden/manual SSID",net_manual_hint:"For networks that do not appear in the scan list.",net_ap_unsaved_warn:"Hotspot settings are not saved yet. The switch will use the old settings. Continue without saving?",net_retry:"Try Again",net_summary_error:"summary unavailable",err_net_password:"Could not connect: wrong password or network unreachable.",err_net_not_found:"Network not found. Check the SSID; it may be off or out of range.",err_net_ap_active:"The hotspot is on. Turn the hotspot off first.",err_net_radio_off:"The Wi-Fi radio is off. Turn Wi-Fi on first.",err_net_node_dead:"The node is offline and cannot be managed right now.",err_net_old_agent:"The node runs an old ABAYOS version. Update its agent.",err_net_ap_missing:"The hotspot is not configured on this server."});


// localStorage bisa diblokir browser: semua akses lewat lsGet/lsSet agar
// script tidak berhenti sebelum init (A17). Preferensi layout dikunci per
// username setelah login agar tidak bocor ke user berikutnya (A17).
function lsGet(k){try{return localStorage.getItem(k)}catch(e){return null}}
function lsSet(k,v){try{localStorage.setItem(k,v)}catch(e){}}
let lang=["id","en"].includes(lsGet("abayos_lang"))?lsGet("abayos_lang"):"id";
let me=null,nodes=[],appOrder=[],catalog=[],catalogLoaded=false,catalogLoading=false,setupNeeded=false,currentPath="/DATA";
let wallpaper={type:"builtin",id:"default",upload_url:null};
let currentView="home",metricsTimer=null,metricsInflight=false,fullTimer=null;
let nodesLoadedOnce=false,nodesInflight=null,nodesLoadQueued=false,nodesSeq=0;
let metricsSeq=0,metricsErrorStreak=0,nodesErrorShown=false,authBusy=false;
let usersCache=[],storeLimit=60,storeCountsCache=null;
let timezone="Asia/Jakarta",metricsInterval=2,settingsData=null,clockStarted=false;
let storeCategory="";
const $=id=>document.getElementById(id);
const t=k=>I18N[lang][k]||k;
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const ICONS={
menu:'<path d="M4 6h16M4 12h16M4 18h16"/>',
home:'<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.8V21h14V9.8"/><path d="M9.5 21v-6h5v6"/>',
folder:'<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
users:'<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.8-3.2 3.4-5 6.5-5s5.7 1.8 6.5 5"/><path d="M15.8 4.9a3.5 3.5 0 0 1 0 6.2"/><path d="M17.6 15.2c2 .6 3.4 2.3 3.9 4.8"/>',
server:'<rect x="3" y="4" width="18" height="7" rx="2"/><rect x="3" y="13" width="18" height="7" rx="2"/><path d="M7 7.5h.01M7 16.5h.01"/>',
globe:'<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3c2.5 2.6 3.8 5.7 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.7-3.8-9S9.5 5.6 12 3z"/>',
sliders:'<path d="M3 6h9.8M17.2 6H21M3 12h2.8M10.2 12H21M3 18h10.8M18.2 18H21"/><circle cx="15" cy="6" r="2.2"/><circle cx="8" cy="12" r="2.2"/><circle cx="16" cy="18" r="2.2"/>',
store:'<path d="M5 8h14l-1.2 12.2a2 2 0 0 1-2 1.8H8.2a2 2 0 0 1-2-1.8L5 8z"/><path d="M8.5 10.5V6.5a3.5 3.5 0 0 1 7 0v4"/>',
file:'<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/>',
download:'<path d="M12 3v11"/><path d="m6.5 10 5.5 5.5L17.5 10"/><path d="M4 20h16"/>',
kebab:'<circle cx="12" cy="5" r="1.7" fill="currentColor" stroke="none"/><circle cx="12" cy="12" r="1.7" fill="currentColor" stroke="none"/><circle cx="12" cy="19" r="1.7" fill="currentColor" stroke="none"/>',
arrowUp:'<path d="M12 19V5"/><path d="m5 12 7-7 7 7"/>',
image:'<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="2"/><path d="m4 18 5.5-5.5 3 3L17 11l3 3"/>',
upload:'<path d="M12 16V4"/><path d="m6.5 9.5 5.5-5.5 5.5 5.5"/><path d="M4 20h16"/>',
check:'<path d="m4.5 12.5 5 5 10-11"/>',
update:'<path d="M21 12a9 9 0 1 1-2.6-6.4"/><path d="M21 3v6h-6"/>',
archive:'<rect x="3" y="4" width="18" height="5" rx="1"/><path d="M5 9v10a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V9"/><path d="M10 13h4"/>',
code:'<path d="m8 8-4 4 4 4"/><path d="m16 8 4 4-4 4"/>',
plus:'<path d="M12 5v14M5 12h14"/>',
search:'<circle cx="11" cy="11" r="7"/><path d="m20 20-3.8-3.8"/>',
copy:'<rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>',
terminal:'<rect x="3" y="4" width="18" height="16" rx="2"/><path d="m7 9 3 3-3 3"/><path d="M12.5 15H17"/>',
lock:'<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
shield:'<path d="M12 3l7 3v5c0 4.5-3 8.5-7 10-4-1.5-7-5.5-7-10V6z"/><path d="m9 12 2 2 4-4"/>',
phone:'<rect x="7" y="2" width="10" height="20" rx="2"/><path d="M11 18h2"/>',
alert:'<path d="M12 3 2.5 20h19z"/><path d="M12 10v4M12 17.5h.01"/>',
chevL:'<path d="m14.5 5-7 7 7 7"/>',
move:'<path d="M4 7h13"/><path d="m13 3 4 4-4 4"/><path d="M20 17H7"/><path d="m11 13-4 4 4 4"/>'};
const svgIcon=n=>`<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[n]||""}</svg>`;
let toastTimer=null;
function toast(msg){const el=$("toast");if(!el)return;el.textContent=msg;
  el.classList.add("show");clearTimeout(toastTimer);
  toastTimer=setTimeout(()=>el.classList.remove("show"),4500)}
function userKey(base){return me&&me.username
  ?"abayos_u_"+encodeURIComponent(me.username)+"_"+base:"abayos_"+base}
// Terjemahan pesan error backend (selalu Bahasa Indonesia) sebisa mungkin
// lewat pola pesan + status HTTP (A16). Bahasa ID menampilkan aslinya.
function translateErrorText(raw,status){
  const msg=String(raw||"");
  if(lang==="id")return msg||t("err_generic");
  const rules=[
    [/gagal terhubung.*password salah/i,"err_net_password"],
    [/jaringan tidak ditemukan/i,"err_net_not_found"],
    [/hotspot sedang menyala/i,"err_net_ap_active"],
    [/radio wi-fi sedang mati/i,"err_net_radio_off"],
    [/sedang mati/i,"err_net_node_dead"],
    [/versi lama/i,"err_net_old_agent"],
    [/konfigurasi ap tidak ditemukan/i,"err_net_ap_missing"],
    [/belum login|sesi/i,"err_unauthorized"],[/hanya admin/i,"err_admin_only"],
    [/tidak punya izin/i,"err_forbidden"],
    [/password minimal/i,"err_password_short"],[/password maksimal/i,"err_password_long"],
    [/username.*sudah|termasuk beda kapital/i,"err_username_taken"],
    [/sudah terpasang|sudah ada|konflik|bentrok/i,"err_conflict"],
    [/tidak ditemukan|tidak ada|not found/i,"err_not_found"],
    [/terlalu besar|maksimal \d+ ?MB|413/i,"err_too_large"],
    [/tidak valid|wajib|harus|maksimal 64|tidak dikenal/i,"err_invalid_data"],
    [/tidak online|tidak menjawab|tidak terjangkau/i,"err_network"]];
  for(const [re,key] of rules)if(re.test(msg))return t(key);
  if(status===401)return t("err_unauthorized");
  if(status===403)return t("err_forbidden");
  if(status===404)return t("err_not_found");
  if(status===409)return t("err_conflict");
  if(status===413)return t("err_too_large");
  if(status>=500)return t("err_server");
  if(status>=400)return t("err_invalid_data");
  return t("err_generic");
}
function apiError(data,status){
  const e=new Error(translateErrorText(data&&data.error,status));
  e.code=data&&data.code;e.data=data;e.status=status;
  e.rawMessage=data&&data.error;return e;
}
// api() dengan timeout AbortController (A8): request menggantung tidak
// lagi mengunci polling selamanya. 401 saat sudah login = sesi berakhir:
// UI dibersihkan dan diarahkan ke login, bukan zombie data basi (A5).
// opts.noAuthRedirect untuk 401 yang bukan sesi berakhir (password lama
// salah saat ganti password / konfirmasi restore).
async function api(path,opts={}){
  const timeout=opts.timeout==null?60000:opts.timeout;
  const noAuthRedirect=!!opts.noAuthRedirect;
  const fetchOpts={...opts};delete fetchOpts.timeout;delete fetchOpts.noAuthRedirect;
  const ctrl=window.AbortController?new AbortController():null;
  const timer=ctrl&&timeout>0?setTimeout(()=>ctrl.abort(),timeout):null;
  let r;
  try{
    r=await fetch(path,{headers:{"Content-Type":"application/json"},
      ...(ctrl?{signal:ctrl.signal}:{}),...fetchOpts});
  }catch(e){
    if(timer)clearTimeout(timer);
    const timedOut=e&&e.name==="AbortError";
    const err=new Error(t(timedOut?"err_timeout":"err_network"));
    err.code=timedOut?"timeout":"network";throw err;
  }
  if(timer)clearTimeout(timer);
  const data=await r.json().catch(()=>({}));
  if(!r.ok){
    const e=apiError(data,r.status);
    if(r.status===401&&me&&!noAuthRedirect)handleSessionExpired();
    throw e;
  }
  return data;
}
function fmtBytes(b){
  b=Number(b)||0;const units=["B","KB","MB","GB","TB"];let i=0;
  while(b>=1024&&i<units.length-1){b/=1024;i++}
  return (i===0?String(Math.round(b)):b.toFixed(b>=100?0:b>=10?1:2))+" "+units[i];
}
function canViewDashboard(){return !!(me&&(me.role==="admin"||
  (me.permissions||[]).includes("view_dashboard")))}
function showHomeAlert(msg){
  const el=$("home-alert");if(!el)return;
  el.textContent=msg||"";el.classList.toggle("hidden",!msg);
}
function handleSessionExpired(){
  if(!me)return;
  me=null;nodes=[];catalog=[];catalogLoaded=false;nodesLoadedOnce=false;
  placementData=null;settingsData=null;usersCache=[];fileState=null;
  if(metricsTimer){clearTimeout(metricsTimer);metricsTimer=null}
  if(fullTimer){clearInterval(fullTimer);fullTimer=null}
  closeMenus();closeModal(true);
  $("app").classList.add("hidden");$("auth").classList.remove("hidden");
  $("auth-pass").value="";$("auth-err").textContent=t("session_expired");
  applyLang();
}
const fmtGB=b=>b?(b/1073741824).toFixed(1)+" GB":"0 GB";
function bar(used,total){const p=total?Math.min(100,used/total*100):0;const cls=p>90?"bad":p>75?"warn":"";
  return `<div class="bar"><i class="${cls}" style="width:${p}%"></i></div>`}
function applyLang(){
  document.documentElement.lang=lang;
  document.querySelectorAll("[data-i18n]").forEach(el=>el.textContent=t(el.dataset.i18n));
  document.querySelectorAll("#sidebar button").forEach(b=>{const k=b.querySelector("[data-i18n]");if(k){b.title=t(k.dataset.i18n);b.setAttribute("aria-label",t(k.dataset.i18n))}});
  // Tombol bahasa menampilkan bahasa TUJUAN, bukan yang sedang aktif (D4).
  const langLabel=svgIcon("globe")+"<span>"+(lang==="id"?"English":"Indonesia")+"</span>";
  $("lang-btn-auth").innerHTML=langLabel;
  $("lang-btn-auth").setAttribute("aria-label",t("switch_language"));
  $("lang-btn-auth").title=t("switch_language");
  $("auth-user").placeholder=t("username");$("auth-pass").placeholder=t("password");
  $("auth-user").setAttribute("aria-label",t("username"));
  $("auth-pass").setAttribute("aria-label",t("password"));
  $("new-user").placeholder=t("username");$("new-pass").placeholder=t("password");
  $("new-user").setAttribute("aria-label",t("username"));
  $("new-pass").setAttribute("aria-label",t("password"));
  $("store-search").setAttribute("aria-label",t("search"));
  $("home-search").setAttribute("aria-label",t("search"));
  document.querySelectorAll("#file-src-up,#file-dst-up").forEach(b=>{
    b.title=t("up");b.setAttribute("aria-label",t("up"))});
  const retry=$("auth-retry");if(retry)retry.textContent=t("retry");
  document.querySelectorAll("#new-role option").forEach(o=>o.textContent=o.value==="admin"?t("admin_role"):t("user_role"));
  $("logout").textContent=t("logout");$("store-search").placeholder=t("search");
  $("home-search").placeholder=t("search");
  $("catalog-refresh").textContent=t("refresh_catalog");
  $("file-mkdir").textContent=t("file_new_folder_dest");
  $("file-copy").innerHTML=svgIcon("copy")+"<span>"+t("file_copy")+"</span>";
  $("check-all-updates").innerHTML=svgIcon("update")+"<span>"+t("check_all_updates")+"</span>";
  $("custom-install-btn").innerHTML=svgIcon("plus")+"<span>"+t("custom_install")+"</span>";
  $("add-user").textContent=t("add_user");$("invite-btn").textContent=t("make_code");
  $("auth-sub").textContent=setupNeeded?t("setup"):t("login");
  $("auth-btn").textContent=setupNeeded?t("create_admin"):t("signin");
  applySidebar();applySections();
}
function toggleLang(){lang=lang==="id"?"en":"id";
  lsSet(me?userKey("lang"):"abayos_lang",lang);applyLang();renderAll()}
// Tombol bahasa hanya tersisa di layar login; setelah login bahasa diatur
// dari Pengaturan dan tersimpan per user di server.
$("lang-btn-auth").onclick=toggleLang;
function updateClock(){
  const locale=lang==="id"?"id-ID":"en-US",nowDate=new Date();
  const fmt={hour:"2-digit",minute:"2-digit",second:"2-digit",hour12:false};
  try{$("clock").textContent=nowDate.toLocaleTimeString(locale,{timeZone:timezone,...fmt})}
  catch(e){$("clock").textContent=nowDate.toLocaleTimeString(locale,fmt)}
}
function applySidebar(){
  const hidden=lsGet(userKey("sidebar_hidden"))==="1";
  document.body.classList.toggle("sidebar-hidden",hidden);
  const btn=$("sidebar-toggle"),label=t(hidden?"show_sidebar":"hide_sidebar");
  btn.title=label;btn.setAttribute("aria-label",label);
  btn.setAttribute("aria-expanded",hidden?"false":"true");
  // Sidebar tersembunyi tidak boleh masuk urutan Tab (A7).
  const sb=$("sidebar");
  sb.setAttribute("aria-hidden",hidden?"true":"false");
  try{sb.inert=hidden}catch(e){}
  sb.querySelectorAll("button").forEach(b=>{
    if(hidden)b.setAttribute("tabindex","-1");else b.removeAttribute("tabindex")});
}
$("sidebar-toggle").onclick=()=>{
  const hidden=document.body.classList.contains("sidebar-hidden");
  lsSet(userKey("sidebar_hidden"),hidden?"0":"1");applySidebar();
};
applySidebar();
// Lipat/buka bagian Nodes dan Aplikasi Terpasang di beranda; pilihan
// tersimpan di localStorage seperti sidebar, bertahan setelah refresh.
function sectionHidden(name){return lsGet(userKey("section_"+name+"_hidden"))==="1"}
function applySections(){
  document.querySelectorAll(".section-toggle").forEach(btn=>{
    const name=btn.dataset.section,hidden=sectionHidden(name);
    const section=$("section-"+name);if(section)section.classList.toggle("collapsed",hidden);
    const label=t(hidden?"show_section":"hide_section")+": "+
      t(name==="nodes"?"nodes":"installed");
    btn.title=label;btn.setAttribute("aria-label",label);
    btn.setAttribute("aria-expanded",hidden?"false":"true");
    const body=$("section-"+name+"-body");
    if(body){try{body.inert=hidden}catch(e){}
      body.setAttribute("aria-hidden",hidden?"true":"false")}
  });
  // Pencarian + cek update tidak berguna saat section Aplikasi dilipat.
  const appsHidden=sectionHidden("apps");
  const search=$("home-search"),check=$("check-all-updates");
  if(search){search.classList.toggle("hidden",appsHidden);search.disabled=appsHidden}
  if(check)check.classList.toggle("hidden",appsHidden||!can("manage_apps"));
  updateDragHint();
}
document.querySelectorAll(".section-toggle").forEach(btn=>btn.onclick=()=>{
  const name=btn.dataset.section,hidden=!sectionHidden(name);
  lsSet(userKey("section_"+name+"_hidden"),hidden?"1":"0");
  applySections();
  if(name==="nodes"&&hidden&&metricsTimer){clearTimeout(metricsTimer);metricsTimer=null}
  if(!hidden&&currentView==="home"){loadNodes();if(name==="nodes")scheduleMetrics(0)}
});
applySections();
initDrag();

async function init(){
  // Jam jalan duluan; init tidak menunggu loadNodes/docker (A8).
  updateClock();
  if(!clockStarted){clockStarted=true;setInterval(updateClock,1000)}
  let st;
  try{
    st=await api("/api/status",{timeout:15000,noAuthRedirect:true});
  }catch(e){
    // Server/jaringan gagal: pesan + retry, bukan halaman kosong (A17).
    me=null;applyLang();
    $("auth").classList.remove("hidden");$("app").classList.add("hidden");
    $("auth-err").textContent=t("init_failed");
    const retry=$("auth-retry");if(retry)retry.classList.remove("hidden");
    return;
  }
  const retry=$("auth-retry");if(retry)retry.classList.add("hidden");
  setupNeeded=st.setup_needed;me=st.user;appOrder=(me&&me.app_order)||[];
  if(st.timezone)timezone=st.timezone;
  const prefs=(me&&me.preferences)||{};
  if(prefs.language==="id"||prefs.language==="en"){
    lang=prefs.language;lsSet(userKey("lang"),lang);
  }else if(me&&["id","en"].includes(lsGet(userKey("lang")))){
    lang=lsGet(userKey("lang"));
  }
  if([1,2,5,10].includes(prefs.metrics_interval))metricsInterval=prefs.metrics_interval;
  wallpaper=(me&&me.wallpaper)||{type:"builtin",id:"default",upload_url:null};
  applyWallpaper();applyLang();
  if(!me){$("auth").classList.remove("hidden");$("app").classList.add("hidden");return}
  $("auth").classList.add("hidden");$("app").classList.remove("hidden");
  $("who").textContent=me.username+" ("+t(me.role==="admin"?"admin_role":"user_role")+")";
  const admin=me.role==="admin";
  $("nav-files").classList.toggle("hidden",!admin);
  $("nav-users").classList.toggle("hidden",!admin);
  $("nav-nodes").classList.toggle("hidden",!admin);
  $("nav-terminal").classList.toggle("hidden",!admin);
  $("nav-network").classList.toggle("hidden",!admin);
  $("catalog-refresh").classList.toggle("hidden",!admin);
  $("custom-install-btn").classList.toggle("hidden",!can("install_apps"));
  applySidebar();applySections();
  if(!canViewDashboard()){
    // User tanpa view_dashboard: penjelasan jelas, bukan beranda kosong (A5).
    nodes=[];renderNodes();renderApps();
  }else{
    loadNodes();scheduleMetrics(0);
  }
  if(fullTimer)clearInterval(fullTimer);
  fullTimer=setInterval(()=>{
    // Render ulang berkala hanya di view yang membutuhkannya (A8).
    if(!me||document.visibilityState!=="visible"||!canViewDashboard())return;
    if(currentView==="home"&&!(sectionHidden("nodes")&&sectionHidden("apps")))loadNodes();
    else if(currentView==="store"&&catalogLoaded)loadNodes();
  },15000);
  updateClock();
}
$("auth-retry")&&($("auth-retry").onclick=()=>init());
$("auth-btn").onclick=async()=>{
  if(authBusy)return;authBusy=true;$("auth-btn").disabled=true;
  $("auth-err").textContent="";
  try{
    await api(setupNeeded?"/api/setup":"/api/login",{method:"POST",
      timeout:30000,noAuthRedirect:true,
      body:JSON.stringify({username:$("auth-user").value.trim(),
        password:$("auth-pass").value})});
    $("auth-pass").value="";
    await init();
  }catch(e){
    $("auth-err").textContent=(e.status===401&&!setupNeeded)
      ?t("err_wrong_password"):e.message;
  }finally{authBusy=false;$("auth-btn").disabled=false}};
["auth-user","auth-pass"].forEach(id=>$(id).addEventListener("keydown",e=>{
  if(e.key==="Enter"){e.preventDefault();$("auth-btn").click()}}));
$("logout").onclick=async()=>{
  try{await api("/api/logout",{method:"POST",noAuthRedirect:true})}catch(e){}
  location.reload()};

function showView(view){
  currentView=view;closeMenus();
  document.querySelectorAll("#sidebar button").forEach(x=>{
    x.classList.toggle("active",x.dataset.view===view);
    if(x.dataset.view===view)x.setAttribute("aria-current","page");
    else x.removeAttribute("aria-current")});
  document.querySelectorAll(".view").forEach(v=>v.classList.add("hidden"));
  $("view-"+view).classList.remove("hidden");
  if(view==="store"){
    if(!canViewDashboard()&&!can("install_apps"))renderStoreNoPermission();
    else if(!catalogLoaded&&!catalogLoading)loadCatalog();
    else renderStore();
  }
  if(view==="files")initFileManager();
  if(view==="users")loadUsers();
  if(view==="nodes")loadNodeManage();
  if(view==="terminal")renderTerminalView();
  if(view==="network")loadNetwork();
  if(view==="settings")loadSettings();
  if(view==="home"&&canViewDashboard()){loadNodes();scheduleMetrics(0)}
}
document.querySelectorAll("#sidebar button").forEach(b=>b.onclick=()=>showView(b.dataset.view));

let placementData=null;
// Guard inflight + antrean force + nomor urut: respons lama tidak menimpa
// yang baru dan request tidak bertumpuk saat docker lambat (A8).
function loadNodes(opts={}){
  if(!me||!canViewDashboard())return Promise.resolve(false);
  if(nodesInflight){
    if(opts.force)nodesLoadQueued=true;
    return nodesInflight;
  }
  const seq=++nodesSeq;
  nodesInflight=(async()=>{
    try{
      const d=await api("/api/nodes",{timeout:90000});
      if(seq!==nodesSeq||!me)return false;
      nodes=d.nodes||[];placementData=d.placement||null;
      nodesLoadedOnce=true;nodesErrorShown=false;showHomeAlert("");
      renderNodes();renderApps();
      if(catalogLoaded&&currentView==="store")renderStore();
      return true;
    }catch(e){
      if(e.status===401)return false; // sudah diarahkan ke login
      if(e.status===403){renderNodes();renderApps();return false}
      // Error tidak ditelan diam-diam (A5): banner + toast sekali per rentetan.
      showHomeAlert(t("nodes_error")+" "+e.message);
      if(!nodesErrorShown){nodesErrorShown=true;toast(e.message)}
      return false;
    }finally{
      nodesInflight=null;
      if(nodesLoadQueued){nodesLoadQueued=false;loadNodes({force:true})}
    }
  })();
  return nodesInflight;
}
// Polling metrics live sesuai interval Pengaturan (1/2/5/10 detik),
// hanya saat beranda terlihat; request berikutnya dijadwalkan setelah
// yang sebelumnya selesai (tidak menumpuk).
function scheduleMetrics(delay){
  if(metricsTimer)clearTimeout(metricsTimer);
  metricsTimer=null;
  if(!me||!canViewDashboard()||sectionHidden("nodes"))return;
  metricsTimer=setTimeout(pollMetrics,delay==null?metricsInterval*1000:delay);
}
function diskKey(d){
  return [d.device||"",d.path||"",d.fs_label||"",d.model||"",d.total||""].join("|");
}
async function pollMetrics(){
  metricsTimer=null;
  if(!me||currentView!=="home"||document.visibilityState!=="visible"||
     sectionHidden("nodes")||metricsInflight||!canViewDashboard()){
    if(me)scheduleMetrics();return;
  }
  metricsInflight=true;
  const seq=++metricsSeq;
  try{
    const d=await api("/api/metrics",{timeout:20000});
    if(seq!==metricsSeq||!me)return;
    metricsErrorStreak=0;
    if(nodesErrorShown===false)showHomeAlert("");
    // Panel gauge bisa tampil dari metrics sebelum loadNodes selesai (A8).
    if(!nodes.length&&d.nodes.length){
      nodes=d.nodes.map(n=>({...n,apps:[]}));
    }
    let structureChanged=d.nodes.length!==nodes.length;
    d.nodes.forEach(fresh=>{
      const n=nodes.find(x=>x.id===fresh.id);
      if(!n){structureChanged=true;return}
      const wasOnline=!!(n.online&&n.metrics),isOnline=!!(fresh.online&&fresh.metrics);
      // Identitas disk dibandingkan, bukan hanya jumlahnya (D01).
      const oldKeys=((n.metrics||{}).disks||[]).map(diskKey).join(";");
      const newKeys=((fresh.metrics||{}).disks||[]).map(diskKey).join(";");
      if(wasOnline!==isOnline||oldKeys!==newKeys)structureChanged=true;
      n.online=fresh.online;n.metrics=fresh.metrics;n.last_seen=fresh.last_seen;
      if(fresh.address)n.address=fresh.address;
      if(fresh.name)n.name=fresh.name;
    });
    if(structureChanged)renderNodes();else updateNodePanels();
  }catch(e){
    if(e.status!==401){
      metricsErrorStreak++;
      // Sekali per rentetan error: banner basi + toast, tidak spam (A5).
      if(metricsErrorStreak===1){
        showHomeAlert(t("metrics_stale")+" "+e.message);toast(e.message);
      }
    }
  }finally{
    metricsInflight=false;
    if(me)scheduleMetrics();
  }
}
document.addEventListener("visibilitychange",()=>{
  if(document.visibilityState==="visible")scheduleMetrics(0);
});
const GAUGE_COLORS=["#4ade80","#facc15","#f87171"];
function clampGauge(p){p=Number(p);return isFinite(p)?Math.max(0,Math.min(100,p)):0}
function gaugeLevelFor(p){return p>=90?2:p>=75?1:0}
function nextGaugeLevel(level,p){
  // Hysteresis: warna hanya turun setelah melewati ambang bawah, jadi nilai
  // yang berosilasi di sekitar 75/90 tidak membuat warna berkedip.
  if(level===2)return p<72?0:p<87?1:2;
  if(level===1)return p>=90?2:p<72?0:1;
  return gaugeLevelFor(p);
}
function gaugeStep(display,target,dtMs){
  // Bergerak menuju target tanpa overshoot: kecepatan dibatasi agar lonjakan
  // ekstrem tidak melompat, lalu melambat halus saat mendekati target.
  const diff=target-display;
  if(Math.abs(diff)<0.05)return target;
  const dt=Math.max(0,Math.min(50,dtMs))/1000;
  const rate=Math.max(-200,Math.min(200,diff*7));
  const next=display+rate*dt;
  return (diff>0&&next>target)||(diff<0&&next<target)?target:next;
}
const gaugeStates=new Map();
const gaugeReducedMotion=window.matchMedia&&
  window.matchMedia("(prefers-reduced-motion: reduce)").matches;
function paintGauge(st){
  if(!st.arc||!st.arc.isConnected)return;
  const p=clampGauge(st.display);
  st.level=nextGaugeLevel(st.level,p);
  st.arc.setAttribute("stroke-dasharray",p.toFixed(2)+" 100");
  st.arc.setAttribute("stroke",GAUGE_COLORS[st.level]);
  const shown=Math.round(p);
  if(st.shown!==shown){
    st.shown=shown;
    st.pctEl.innerHTML=shown+"<small>%</small>";
    if(st.svg)st.svg.setAttribute("aria-label",st.label+" "+shown+"%");
  }
}
function runGauge(st,ts){
  st.raf=null;
  if(!st.arc||!st.arc.isConnected){st.last=null;return}
  const dt=st.last==null?16.7:ts-st.last;
  st.last=ts;
  st.display=gaugeStep(st.display,st.target,dt);
  paintGauge(st);
  if(st.display!==st.target)st.raf=requestAnimationFrame(t=>runGauge(st,t));
  else st.last=null;
}
function setGauge(panel,kind,pct,sub,label){
  const wrap=panel.querySelector(`[data-ring="${kind}"]`);if(!wrap)return;
  const key=panel.dataset.nodeId+":"+kind;
  let st=gaugeStates.get(key);
  const target=clampGauge(pct);
  if(!st){
    st={display:target,target,level:gaugeLevelFor(target),raf:null,last:null,shown:null};
    gaugeStates.set(key,st);
  }
  st.target=target;
  st.label=label||kind.toUpperCase();
  st.arc=wrap.querySelector(".ring-arc");
  st.pctEl=wrap.querySelector(".ring-pct");
  st.svg=wrap.querySelector("svg");
  wrap.querySelector(".ring-sub").textContent=sub;
  if(gaugeReducedMotion){
    if(st.raf)cancelAnimationFrame(st.raf);
    st.raf=null;st.last=null;st.display=st.target;paintGauge(st);return;
  }
  paintGauge(st);
  if(st.display!==st.target&&!st.raf)
    st.raf=requestAnimationFrame(t=>runGauge(st,t));
}
function gaugeColor(p){return GAUGE_COLORS[gaugeLevelFor(clampGauge(p))]}
function updateNodePanels(){
  document.querySelectorAll(".node-panel[data-node-id]").forEach(panel=>{
    const n=nodes.find(x=>x.id===panel.dataset.nodeId);
    if(!n||!n.online||!n.metrics)return;
    const m=n.metrics,ram=m.ram||{};
    const ramPct=ram.total?ram.used/ram.total*100:0;
    setGauge(panel,"cpu",m.cpu_percent,(m.cpu_cores||1)+" "+t("cores"),t("cpu"));
    setGauge(panel,"ram",ramPct,fmtGB2(ram.used)+" / "+fmtGB2(ram.total),t("ram"));
    const swapPct=ram.swap_total?Math.round(ram.swap_used/ram.swap_total*100):null;
    const loadVal=(m.load||[])[0]!=null?Number(m.load[0]).toLocaleString(
      lang==="id"?"id-ID":"en-US",{minimumFractionDigits:2,maximumFractionDigits:2}):"—";
    const vals=[m.temp_c!=null?Math.round(m.temp_c)+"°C":"—",loadVal,
      swapPct!=null?swapPct+"%":"—",fmtUptime(m.uptime)];
    panel.querySelectorAll(".stat-item b").forEach((el,i)=>{if(vals[i]!=null)el.textContent=vals[i]});
    panel.querySelectorAll(".disk-row").forEach(row=>{
      const d=(m.disks||[]).find(x=>diskKey(x)===row.dataset.diskKey);
      if(!d)return;
      const pct=d.total?Math.min(100,d.used/d.total*100):0;
      row.querySelector(".disk-bar i").style.width=pct+"%";
      row.querySelector(".disk-pct").textContent=Math.round(pct)+"%";
      row.querySelector(".disk-nums").textContent=
        fmtGB2(d.used)+" "+t("of_label")+" "+fmtGB2(d.total)+" · "+fmtGB2(d.free)+" "+t("free_of");
    });
  });
}
const fmtGB2=b=>((Number(b)||0)/1073741824).toLocaleString(
  lang==="id"?"id-ID":"en-US",{minimumFractionDigits:2,maximumFractionDigits:2})+" GB";
// Render ulang tidak menghancurkan fokus/input (A8): catat elemen fokus
// (data-focus-key/id) + posisi kursor, pulihkan setelah innerHTML diganti.
function captureFocus(container){
  const a=document.activeElement;
  if(!a||!container||!container.contains(a))return ()=>{};
  const key=a.dataset?a.dataset.focusKey:null,id=a.id||null;
  const val=("value" in a)?a.value:null;
  const sel=(typeof a.selectionStart==="number")?a.selectionStart:null;
  const selEnd=(typeof a.selectionEnd==="number")?a.selectionEnd:null;
  return ()=>{
    let el=null;
    if(key)el=container.querySelector(
      '[data-focus-key="'+CSS.escape(key)+'"]');
    if(!el&&id)el=document.getElementById(id);
    if(!el)return;
    if(val!=null&&"value" in el&&el.value!==val&&
       (el.tagName==="INPUT"||el.tagName==="TEXTAREA"))el.value=val;
    el.focus({preventScroll:true});
    if(sel!=null&&el.setSelectionRange){
      try{el.setSelectionRange(sel,selEnd)}catch(e){}}
  };
}
function displayNodeName(n){
  return String((n&&n.name)||"").replace("(node utama)","("+t("main_node")+")");
}
function nodeById(id){return nodes.find(x=>x.id===id)||null}
// Alamat aplikasi dari alamat node tujuan (B8), bukan hostname controller/
// tunnel. Backend menyediakan node.address; fallback hanya untuk node lokal
// bila ABAYOS dibuka lewat IP/localhost/.local (bukan domain tunnel).
function validHost(h){
  return typeof h==="string"&&/^[A-Za-z0-9._-]+$/.test(h)||
    (typeof h==="string"&&/^[0-9a-fA-F:]+$/.test(h)&&h.includes(":"));
}
function appAddress(node,port){
  if(!node||!port)return null;
  let host=node.address||null;
  if(!validHost(host)){
    host=null;
    if(node.id==="local"){
      const h=location.hostname;
      if(/^\d+\.\d+\.\d+\.\d+$/.test(h)||h==="localhost"||
         h.endsWith(".local"))host=h;
    }
  }
  if(!host)return null;
  const shown=host.includes(":")?"["+host+"]":host;
  return "http://"+shown+":"+port;
}
function openAppAddress(node,port){
  const url=appAddress(node,port);
  if(!url){toast(t("open_no_address"));return false}
  window.open(url,"_blank","noopener");return true;
}
function ring(pct,label,sub,kind){
  const p=Math.max(0,Math.min(100,pct||0));
  const col=gaugeColor(p);
  const arc="M10 64 A54 54 0 0 1 118 64";
  return `<div class="ring-wrap" data-ring="${kind}">
    <div class="ring-gauge">
    <svg viewBox="0 0 128 72" role="img" aria-label="${esc(label)} ${Math.round(p)}%">
      <path d="${arc}" class="ring-track"/>
      <path d="${arc}" class="ring-arc" stroke="${col}" pathLength="100"
        stroke-dasharray="${p} 100"/>
    </svg>
    <div class="ring-center"><div class="ring-pct">${Math.round(p)}<small>%</small></div>
      <div class="ring-label">${esc(label)}</div></div>
    </div>
    <div class="ring-sub">${esc(sub)}</div>
  </div>`;
}
function diskIcon(kind){
  const usb=kind==="usb";
  return `<span class="disk-tile${usb?" usb":""}" aria-hidden="true">
    <svg viewBox="0 0 48 48"><ellipse cx="24" cy="12" rx="14" ry="5.5" class="disk-top"/>
    <path d="M10 12v20c0 3 6.3 5.5 14 5.5S38 35 38 32V12" class="disk-side"/>
    <path d="M10 22c0 3 6.3 5.5 14 5.5S38 25 38 22" class="disk-line"/>
    ${usb?'<circle cx="24" cy="30" r="2.2" class="disk-dot"/><path d="M24 27.5V19M24 22l-4-3M24 22l4-3" class="disk-usb"/>':""}
    </svg></span>`;
}
function healthBadge(d){
  if(d.health==="passed")return `<span class="health ok">${t("healthy")}</span>`;
  if(d.health==="failed")return `<span class="health bad">${t("unhealthy")}</span>`;
  return `<span class="health unknown">${t("health_unknown")}</span>`;
}
function fmtUptime(sec){
  sec=sec||0;const d=Math.floor(sec/86400),h=Math.floor(sec%86400/3600);
  const dayWord=lang==="en"&&d===1?"day":t("days");
  return (d?d+" "+dayWord+" ":"")+h+" "+t("hours");
}
function renderNodes(){
  const box=$("nodes");if(!box)return;
  const restoreFocus=captureFocus(box);
  if(me&&!canViewDashboard()){
    box.innerHTML=`<div class="warn-box">${svgIcon("lock")}<div>
      <p><b>${t("no_dashboard_title")}</b></p><p>${t("no_dashboard_body")}</p>
      </div></div>`;
    restoreFocus();return;
  }
  if(!nodes.length&&!nodesLoadedOnce){
    box.innerHTML=`<p class="muted">${t("loading_data")}</p>`;return;
  }
  // State gauge node yang hilang dibersihkan (A18).
  const liveKeys=new Set(nodes.flatMap(n=>[n.id+":cpu",n.id+":ram"]));
  for(const k of [...gaugeStates.keys()])if(!liveKeys.has(k))gaugeStates.delete(k);
  box.innerHTML=nodes.map(n=>{
    const name=esc(displayNodeName(n));
    if(!n.online||!n.metrics)return `<section class="node-panel offline" data-node-id="${esc(n.id)}">
      <div class="node-head"><div class="node-title"><span class="dot off"></span>${name}
        ${n.hostname?`<small>${esc(n.hostname)}</small>`:""}</div>
      <span class="node-pill off">${t("offline")}</span></div></section>`;
    const m=n.metrics,ram=m.ram||{};
    const ramPct=ram.total?ram.used/ram.total*100:0;
    const swapPct=ram.swap_total?Math.round(ram.swap_used/ram.swap_total*100):null;
    const loadVal=(m.load||[])[0]!=null?Number(m.load[0]).toLocaleString(
      lang==="id"?"id-ID":"en-US",{minimumFractionDigits:2,maximumFractionDigits:2}):"—";
    const stats=[
      [t("temp"),m.temp_c!=null?Math.round(m.temp_c)+"°C":"—"],
      [t("load"),loadVal],
      [t("swap"),swapPct!=null?swapPct+"%":"—"],
      [t("uptime"),fmtUptime(m.uptime)],
    ].map(c=>`<span class="stat-item"><small>${esc(c[0])}</small> <b>${esc(c[1])}</b></span>`)
      .join('<span class="stat-sep" aria-hidden="true">·</span>');
    const disks=(m.disks||[]).map((d,i)=>{
      const title=d.kind==="system"?t("system_disk"):d.kind==="sdcard"?(t("sd_card")+(d.fs_label?" ("+d.fs_label+")":"")):(d.fs_label||d.model||d.label||t("storage"));
      const pct=d.total?Math.min(100,d.used/d.total*100):0;
      return `<button type="button" class="disk-row" title="${t("disk_detail")}"
          data-act="disk-detail" data-node="${esc(n.id)}"
          data-disk-key="${esc(diskKey(d))}"
          data-focus-key="disk:${esc(n.id)}:${esc(diskKey(d))}">
        ${diskIcon(d.kind)}
        <span class="disk-main">
          <span class="disk-top-row"><b>${esc(title)}</b>${healthBadge(d)}</span>
          <span class="disk-bar"><i style="width:${pct}%"></i></span>
          <span class="disk-nums">${fmtGB2(d.used)} ${t("of_label")} ${fmtGB2(d.total)}
            · ${fmtGB2(d.free)} ${t("free_of")}</span>
        </span>
        <span class="disk-pct">${Math.round(pct)}%</span>
        <span class="disk-chev">›</span>
      </button>`}).join("");
    return `<section class="node-panel" data-node-id="${esc(n.id)}">
      <div class="node-head">
        <div class="node-title"><span class="dot"></span>${name}
          <small>${esc([m.hostname,m.arch].filter(Boolean).join(" · "))}</small></div>
        <span class="node-pill">${t("online")}</span>
        <button class="icon-btn" title="${t("system_detail")}" aria-label="${t("system_detail")}"
          data-act="node-detail" data-node="${esc(n.id)}"
          data-focus-key="node-detail:${esc(n.id)}">${svgIcon("sliders")}</button>
      </div>
      <div class="node-body">
        <div class="node-vitals">
          <div class="rings">
            ${ring(m.cpu_percent,t("cpu"),(m.cpu_cores||1)+" "+t("cores"),"cpu")}
            ${ring(ramPct,t("ram"),fmtGB2(ram.used)+" / "+fmtGB2(ram.total),"ram")}
          </div>
          <div class="stat-line">${stats}</div>
        </div>
        <div class="node-storage">
          <h3>${t("storage")}</h3>
          <div class="disk-list">${disks}</div>
        </div>
      </div>
    </section>`}).join("");
  // Ikat gauge ke DOM baru tanpa membuang nilai tampilan animasi sebelumnya,
  // jadi render ulang panel tidak membuat busur melompat ke target.
  updateNodePanels();restoreFocus();
}
function detailRows(rows){
  return rows.filter(r=>r[1]!=null&&r[1]!=="").map(r=>
    `<div class="metric"><span>${esc(r[0])}</span><span>${esc(r[1])}</span></div>`).join("");
}
function nodeDetail(id){
  const n=nodes.find(x=>x.id===id);if(!n||!n.metrics)return;
  const m=n.metrics,ram=m.ram||{};
  showModal(`<h3>${t("system_detail")} — ${esc(n.name)}</h3>
    ${detailRows([
      [t("cpu"),Math.round(m.cpu_percent||0)+"% ("+(m.cpu_cores||1)+" "+t("cores")+")"],
      [t("temp"),m.temp_c!=null?m.temp_c+"°C":null],
      [t("ram"),fmtGB2(ram.used)+" / "+fmtGB2(ram.total)],
      [t("available"),fmtGB2(ram.available)],
      [t("swap"),ram.swap_total?fmtGB2(ram.swap_used)+" / "+fmtGB2(ram.swap_total):null],
      [t("load"),(m.load||[]).join(" / ")||null],
      [t("uptime"),Math.floor((m.uptime||0)/86400)+" "+t("days")+" "+
        Math.floor((m.uptime||0)%86400/3600)+" "+t("hours")],
      [t("hostname_label"),m.hostname],[t("arch_label"),m.arch]])}
    <div class="card-actions"><button data-act="close-modal">${t("cancel")}</button></div>`);
}
function diskDetail(id,key){
  const n=nodeById(id);
  const d=n&&n.metrics&&(n.metrics.disks||[]).find(x=>diskKey(x)===key);
  if(!d){toast(t("data_error"));loadNodes({force:true});return}
  const sm=d.smart||{};
  const ejectBtn=(d.ejectable&&me&&me.role==="admin")
    ?`<button class="danger" data-act="disk-eject" data-node="${esc(id)}"
        data-disk-key="${esc(key)}">${t("eject")}</button>`:"";
  showModal(`<h3>${t("disk_detail")}</h3>
    ${detailRows([
      [t("disk_label"),d.fs_label||null],[t("model"),d.model||null],
      [t("filesystem"),d.fstype?d.fstype.toUpperCase()+(d.automount?" · "+t("automount_yes"):""):null],
      [t("device"),d.device?"/dev/"+d.device:null],
      [t("mount"),d.path],
      [t("used_label"),fmtGB2(d.used)],[t("free_label"),fmtGB2(d.free)],
      [t("total_label"),fmtGB2(d.total)],
      [t("smart_label"),d.health==="passed"?t("healthy"):d.health==="failed"?t("unhealthy"):t("health_unknown")],
      [t("temp"),sm.temp_c!=null?sm.temp_c+"°C":null],
      [t("power_on"),sm.power_on_hours!=null?sm.power_on_hours:null],
      [t("reallocated"),sm.reallocated!=null?sm.reallocated:null],
      [t("pending_sectors"),sm.pending!=null?sm.pending:null]])}
    <div class="card-actions">${ejectBtn}<button data-act="close-modal">${t("cancel")}</button></div>`);
}
async function ejectDisk(id,key){
  const n=nodeById(id);
  const d=n&&n.metrics&&(n.metrics.disks||[]).find(x=>diskKey(x)===key);
  if(!d){toast(t("data_error"));loadNodes({force:true});return}
  if(!confirm(t("eject_confirm")(d.fs_label||d.model||d.label||d.path)))return;
  toast(t("ejecting"));
  try{
    await api("/api/disks/eject",{method:"POST",timeout:120000,
      body:JSON.stringify({node:id,path:d.path})});
    closeModal();toast(t("eject_done"));loadNodes({force:true});
  }catch(e){toast(e.message)}
}
function can(p){return me&&(me.role==="admin"||me.permissions.includes(p))}
function appState(a){return a.state||(a.running?"running":"stopped")}
function stateBadge(a){
  const s=appState(a),total=a.container_count||1,run=a.running_count??(a.running?1:0);
  if(s==="running")return `<span class="badge on">${t("running")}${total>1?" "+run+"/"+total:""}</span>`;
  if(s==="partial")return `<span class="badge partial">${t("partial")} ${run}/${total}</span>`;
  return `<span class="badge off">${t("stopped")}</span>`;
}
let menuKey=null,menuAnchor=null,appsRenderPending=false;
const menuItems={};
function menuEl(){
  let m=document.getElementById("app-menu");
  if(!m){m=document.createElement("div");m.id="app-menu";
    m.className="app-menu hidden";m.setAttribute("role","menu");
    document.body.appendChild(m)}
  return m;
}
function closeMenus(returnFocus){
  const wasOpen=menuKey!==null;
  menuKey=null;
  const m=document.getElementById("app-menu");
  if(m)m.classList.add("hidden");
  document.querySelectorAll(".kebab[aria-expanded='true']")
    .forEach(b=>b.setAttribute("aria-expanded","false"));
  if(returnFocus&&menuAnchor&&menuAnchor.isConnected)
    menuAnchor.focus({preventScroll:true});
  menuAnchor=null;
  if(wasOpen&&appsRenderPending){appsRenderPending=false;renderApps()}
}
function toggleMenu(ev,btn,key){
  if(ev)ev.stopPropagation();
  const m=menuEl();
  if(menuKey===key&&!m.classList.contains("hidden")){closeMenus(true);return}
  menuKey=key;menuAnchor=btn;
  const items=menuItems[key]||[];
  m.innerHTML=items.map((it,i)=>
    `<button type="button" role="menuitem" class="${it.danger?"danger":""}"
      data-act="menu-item" data-menu-idx="${i}"
      ${it.disabled?"disabled":""}>${esc(it.label)}</button>`).join("");
  m.classList.remove("hidden");
  document.querySelectorAll(".kebab").forEach(b=>
    b.setAttribute("aria-expanded",b===btn?"true":"false"));
  const r=btn.getBoundingClientRect(),mw=m.offsetWidth,mh=m.offsetHeight;
  let left=Math.min(r.right-mw,window.innerWidth-mw-8);left=Math.max(8,left);
  let top=r.bottom+6;
  if(top+mh>window.innerHeight-8)top=Math.max(8,r.top-mh-6);
  m.style.left=left+"px";m.style.top=top+"px";
  const first=m.querySelector("button:not(:disabled)");
  if(first)first.focus({preventScroll:true});
}
function runMenuItem(idx){
  const items=menuItems[menuKey]||[],it=items[idx];
  const anchor=menuAnchor;
  closeMenus(false);
  if(anchor&&anchor.isConnected)anchor.focus({preventScroll:true});
  if(!it)return;
  const node=nodeById(it.node),app=findApp(it.node,it.appId);
  switch(it.act){
    case "open":if(app)openAppAddress(node,app.port);break;
    case "group-action":groupAction(it.node,it.appId,it.arg);break;
    case "detail":appDetail(it.node,it.appId);break;
    case "logs":groupLogs(it.node,it.appId);break;
    case "check-updates":checkUpdates(it.node,it.appId);break;
    case "update":updateDialog(it.node,it.appId);break;
    case "move":moveDialog(it.node,it.appId);break;
    case "uninstall":uninstallDialog(it.node,it.appId);break;
    case "move-earlier":moveAppByKey(it.key,-1);break;
    case "move-later":moveAppByKey(it.key,1);break;
  }
}
document.addEventListener("click",e=>{
  if(!e.target.closest("#app-menu")&&!e.target.closest(".kebab"))closeMenus()});
document.addEventListener("keydown",e=>{
  const m=document.getElementById("app-menu");
  const menuOpen=m&&!m.classList.contains("hidden");
  if(e.key==="Escape"&&menuOpen){e.preventDefault();closeMenus(true);return}
  if(menuOpen&&(e.key==="ArrowDown"||e.key==="ArrowUp")){
    e.preventDefault();
    const btns=[...m.querySelectorAll("button:not(:disabled)")];
    if(!btns.length)return;
    const i=btns.indexOf(document.activeElement);
    const next=e.key==="ArrowDown"
      ?btns[(i+1)%btns.length]:btns[(i-1+btns.length)%btns.length];
    next.focus({preventScroll:true});
  }
});
window.addEventListener("resize",()=>closeMenus());
window.addEventListener("scroll",e=>{
  if(e.target&&e.target.id==="app-menu")return;closeMenus()},true);
function updateDragHint(){
  const hint=document.querySelector(".drag-hint");if(!hint)return;
  const q=($("home-search")&&$("home-search").value||"").trim();
  hint.textContent=q?t("drag_search_off"):t("drag_hint");
}
function renderApps(){
  const grid=$("apps");if(!grid||!me)return;
  if(dragState&&dragState.active)return;  // jangan ganggu kartu yang diseret
  if(menuKey!==null){appsRenderPending=true;return} // menu tidak basi/dihancurkan
  const restoreFocus=captureFocus(grid);
  const query=($("home-search").value||"").trim().toLowerCase();
  updateDragHint();
  const entries=[{key:"__store__",search:t("store").toLowerCase(),
    html:`<div class="app-card store-card" data-key="__store__">
    <div class="clickable" tabindex="0" role="button" data-act="open-store"
      data-focus-key="app:__store__" aria-label="${esc(t("store"))}"
      title="${esc(t("store"))}">
      <div class="fallback store-icon">${svgIcon("store")}</div><h4>${t("store")}</h4></div><div class="card-badges" aria-hidden="true"></div>
  </div>`}];
  if(canViewDashboard())for(const n of nodes)for(const a of n.apps||[]){
    const title=a.title||a.name||a.app_id||"?";
    const icon=a.icon
      ?`<img src="${esc(a.icon)}" alt="" draggable="false" data-fallback="${esc(title[0].toUpperCase())}">`
      :`<div class="fallback">${esc(title[0].toUpperCase())}</div>`;
    const address=appAddress(n,a.port);
    const openable=!!(a.main_running&&a.port&&address);
    const key=n.id+"|"+a.id;
    const items=[];
    if(a.main_running&&a.port)items.push({label:t("open"),act:"open",
      node:n.id,appId:a.id,disabled:!address});
    if(can("manage_apps")){
      if(a.running){
        items.push({label:t("stop"),act:"group-action",node:n.id,appId:a.id,arg:"stop"});
        items.push({label:t("restart"),act:"group-action",node:n.id,appId:a.id,arg:"restart"});
      }else items.push({label:t("start"),act:"group-action",node:n.id,appId:a.id,arg:"start"});
    }
    // Detail hanya bila berhak melihat dashboard (B14).
    if(canViewDashboard())
      items.push({label:t("detail"),act:"detail",node:n.id,appId:a.id});
    if(can("view_logs"))
      items.push({label:t("logs"),act:"logs",node:n.id,appId:a.id});
    if(can("manage_apps"))
      items.push({label:t("check_updates"),act:"check-updates",node:n.id,appId:a.id});
    if(me.role==="admin"&&a.update&&a.update.update_available&&a.update.update_supported)
      items.push({label:t("update_now"),act:"update",node:n.id,appId:a.id});
    if(!query){
      items.push({label:t("move_earlier"),act:"move-earlier",key});
      items.push({label:t("move_later"),act:"move-later",key});
    }
    if(me.role==="admin"){
      items.push({label:t("move_app"),act:"move",node:n.id,appId:a.id});
      items.push({label:t("uninstall"),act:"uninstall",node:n.id,appId:a.id,danger:true});
    }
    menuItems[key]=items;
    const stateText=appState(a)==="running"?t("running")
      :appState(a)==="partial"?t("partial"):t("stopped");
    const search=[title,a.app_id,a.name,a.category,displayNodeName(n),
      n.hostname,stateText,
      a.update&&a.update.update_available?t("update_available"):"",
      ...(a.containers||[]).map(c=>c.name)]
      .filter(Boolean).join(" ").toLowerCase();
    entries.push({key,search,html:`<div class="app-card" data-key="${esc(key)}">
      ${items.length?`<button type="button" class="kebab"
        aria-label="${esc(t("more")+": "+title)}" aria-haspopup="menu"
        aria-expanded="false" data-act="app-menu" data-key="${esc(key)}"
        data-focus-key="kebab:${esc(key)}">${svgIcon("kebab")}</button>`:""}
      <div class="${openable?"clickable":""}" tabindex="0" role="button"
        data-act="open-app" data-node="${esc(n.id)}" data-app="${esc(a.id)}"
        data-focus-key="app:${esc(key)}"
        aria-label="${esc(title+" · "+stateText+" · "+displayNodeName(n))}"
        title="${esc(openable?t("open"):title)}">
        ${icon}<h4 title="${esc(title)}">${esc(title)}</h4></div>
      <div class="card-badges">${stateBadge(a)}${a.update&&a.update.update_available?`<span class="badge update-badge">${svgIcon("arrowUp")}${t("update_available")}</span>`:""}</div>
    </div>`});
  }
  const visible=query?entries.filter(e=>e.search.includes(query)):entries;
  // Urutan tersimpan per user; aplikasi baru tampil di akhir.
  const rank=new Map(appOrder.map((k,i)=>[k,i]));
  visible.sort((x,y)=>(rank.has(x.key)?rank.get(x.key):1e9)-
    (rank.has(y.key)?rank.get(y.key):1e9));
  grid.innerHTML=visible.length?visible.map(e=>e.html).join("")
    :`<p class="muted">${esc(I18N[lang].no_results(query))}</p>`;
  restoreFocus();
}
// ---- geser-geser urutan ikon (drag and drop) ----
// HP: tahan sebentar lalu geser. Desktop: seret dengan mouse.
let dragState=null,suppressClickUntil=0;
function gridCards(){return [...$("apps").querySelectorAll(".app-card")]}
function flipMove(mutate){
  const before=new Map(gridCards().map(c=>[c,c.getBoundingClientRect()]));
  mutate();
  for(const c of gridCards()){
    const b=before.get(c);if(!b||c===dragState.card)continue;
    const a=c.getBoundingClientRect(),dx=b.left-a.left,dy=b.top-a.top;
    if(dx||dy){c.style.transition="none";c.style.transform=`translate(${dx}px,${dy}px)`;
      requestAnimationFrame(()=>{c.style.transition="transform .18s ease";c.style.transform="";
        setTimeout(()=>{c.style.transition=""},200)})}
  }
}
function startDrag(e){
  const d=dragState;if(!d||d.active)return;
  d.active=true;closeMenus();
  const card=d.card,r=card.getBoundingClientRect();
  d.offsetX=d.lastX-r.left;d.offsetY=d.lastY-r.top;
  const ph=document.createElement("div");
  ph.className="drag-placeholder";ph.style.height=r.height+"px";
  card.after(ph);d.placeholder=ph;
  card.classList.add("dragging");
  Object.assign(card.style,{width:r.width+"px",height:r.height+"px",
    left:(d.lastX-d.offsetX)+"px",top:(d.lastY-d.offsetY)+"px"});
  document.body.classList.add("dragging-app");
  if(navigator.vibrate)navigator.vibrate(30);
}
function moveDrag(e){
  const d=dragState;if(!d)return;
  d.lastX=e.clientX;d.lastY=e.clientY;
  if(!d.active){
    const dist=Math.hypot(e.clientX-d.startX,e.clientY-d.startY);
    if(d.pointerType==="mouse"){if(dist>6)startDrag(e)}
    else if(dist>12){clearTimeout(d.timer);dragState=null}  // gerakan awal = scroll
    return;
  }
  e.preventDefault();
  const card=d.card;
  card.style.left=(e.clientX-d.offsetX)+"px";
  card.style.top=(e.clientY-d.offsetY)+"px";
  // auto-scroll dekat tepi layar
  if(e.clientY<70)window.scrollBy(0,-12);
  else if(e.clientY>window.innerHeight-70)window.scrollBy(0,12);
  const under=document.elementFromPoint(e.clientX,e.clientY);
  const target=under&&under.closest?under.closest("#apps .app-card"):null;
  if(target&&target!==card){
    const r=target.getBoundingClientRect();
    const after=e.clientY>r.top+r.height*0.75||(e.clientY>r.top&&e.clientX>r.left+r.width/2&&e.clientY<r.bottom);
    const ref=after?target.nextSibling:target;
    if(ref!==d.placeholder&&d.placeholder.nextSibling!==ref)
      flipMove(()=>$("apps").insertBefore(d.placeholder,ref));
  }
}
async function endDrag(commit){
  const d=dragState;if(!d)return;
  clearTimeout(d.timer);dragState=null;
  if(!d.active)return;
  const card=d.card;
  card.classList.remove("dragging");
  card.removeAttribute("style");
  document.body.classList.remove("dragging-app");
  suppressClickUntil=Date.now()+400;
  if(commit&&d.placeholder){d.placeholder.replaceWith(card)}
  else{if(d.placeholder)d.placeholder.remove();
    if(d.origNext&&d.origNext.parentNode===$("apps"))$("apps").insertBefore(card,d.origNext);
    else $("apps").appendChild(card)}
  if(!commit)return;
  const order=gridCards().map(c=>c.dataset.key);
  // Drag berakhir di posisi sama: tidak POST, tidak toast (A14).
  if(d.origOrder&&order.join("\n")===d.origOrder.join("\n"))return;
  await saveAppOrder(order);
}
async function saveAppOrder(order){
  const prev=appOrder;appOrder=order;
  try{await api("/api/app-order",{method:"POST",timeout:30000,
      body:JSON.stringify({order})});
    toast(t("order_saved"));return true}
  catch(err){appOrder=prev;toast(t("order_failed")+": "+err.message);
    renderApps();return false}
}
// Alternatif keyboard/menu untuk mengatur urutan (A14).
async function moveAppByKey(key,dir){
  if(($("home-search").value||"").trim()){toast(t("drag_search_off"));return}
  const cards=gridCards();
  const order=cards.map(c=>c.dataset.key);
  const i=order.indexOf(key),j=i+dir;
  if(i<0||j<0||j>=order.length)return;
  [order[i],order[j]]=[order[j],order[i]];
  const prev=appOrder;appOrder=order;renderApps();
  const focusEl=document.querySelector(
    '[data-focus-key="app:'+CSS.escape(key)+'"]');
  if(focusEl)focusEl.focus({preventScroll:true});
  if(!await saveAppOrder(order)){appOrder=prev;renderApps()}
}
function initDrag(){
  const grid=$("apps");if(!grid||grid.dataset.dragReady)return;
  grid.dataset.dragReady="1";
  grid.addEventListener("pointerdown",e=>{
    if(dragState)return; // sentuhan kedua tidak merusak drag aktif (A14)
    if(e.isPrimary===false)return;
    if(e.button!==undefined&&e.button!==0)return;
    if(e.target.closest(".kebab"))return;
    if(($("home-search").value||"").trim())return;
    const card=e.target.closest(".app-card");if(!card)return;
    dragState={card,pointerId:e.pointerId,pointerType:e.pointerType||"mouse",
      startX:e.clientX,startY:e.clientY,lastX:e.clientX,lastY:e.clientY,
      active:false,origNext:card.nextSibling,timer:null,placeholder:null,
      origOrder:gridCards().map(c=>c.dataset.key)};
    if(dragState.pointerType!=="mouse")
      dragState.timer=setTimeout(()=>startDrag(e),380);
  });
  document.addEventListener("pointermove",e=>{
    if(dragState&&e.pointerId===dragState.pointerId)moveDrag(e)},{passive:false});
  document.addEventListener("pointerup",e=>{
    if(dragState&&e.pointerId===dragState.pointerId)endDrag(true)});
  document.addEventListener("pointercancel",e=>{
    if(dragState&&e.pointerId===dragState.pointerId)endDrag(false)});
  document.addEventListener("touchmove",e=>{
    if(dragState&&dragState.active)e.preventDefault()},{passive:false});
  grid.addEventListener("contextmenu",e=>{
    if(dragState||Date.now()<suppressClickUntil)e.preventDefault()});
  document.addEventListener("click",e=>{
    if(Date.now()<suppressClickUntil&&e.target.closest("#apps")){
      e.preventDefault();e.stopPropagation()}},true);
  grid.addEventListener("keydown",e=>{
    const card=e.target.closest(".app-card");if(!card)return;
    if(e.altKey&&(e.key==="ArrowLeft"||e.key==="ArrowRight")){
      e.preventDefault();
      moveAppByKey(card.dataset.key,e.key==="ArrowLeft"?-1:1);
    }
  });
}
// Delegasi event: id dari katalog/container/user tidak pernah disisipkan
// ke string JS inline (D07); semua lewat data-* yang di-esc sebagai atribut.
document.addEventListener("click",e=>{
  const el=e.target.closest("[data-act]");if(!el)return;
  const d=el.dataset;
  switch(d.act){
    case "close-modal":closeModal();break;
    case "open-store":showView("store");break;
    case "open-app":{
      const node=nodeById(d.node),app=findApp(d.node,d.app);
      if(app&&app.main_running&&app.port)openAppAddress(node,app.port);
      else if(app&&canViewDashboard())appDetail(d.node,d.app);
      break}
    case "app-menu":toggleMenu(e,el,d.key);break;
    case "menu-item":runMenuItem(parseInt(d.menuIdx,10));break;
    case "disk-detail":diskDetail(d.node,d.diskKey);break;
    case "disk-eject":ejectDisk(d.node,d.diskKey);break;
    case "node-detail":nodeDetail(d.node);break;
    case "store-detail":storeDetail(d.app);break;
    case "store-install":e.stopPropagation();installDialog(d.app);break;
    case "store-open":e.stopPropagation();openInstalled(d.app);break;
    case "store-category":e.stopPropagation();setStoreCategory(d.category||"");break;
    case "catalog-retry":loadCatalog();break;
    case "store-more":storeLimit+=60;renderStore();break;
    case "user-edit":editUserDialog(d.username);break;
    case "user-delete":deleteUser(d.username);break;
    case "pending-act":pendingAct(d.id,d.arg);break;
    case "node-delete":deleteNode(d.id,d.name);break;
    case "wp-builtin":setWallpaper({type:"builtin",id:d.id}).catch(err=>toast(err.message));break;
    case "wp-mine":setWallpaper({type:"upload"}).catch(err=>toast(err.message));break;
    case "wp-reset":setWallpaper({type:"builtin",id:"default"}).catch(err=>toast(err.message));break;
    case "set-lang":setLanguage(d.value).catch(err=>toast(err.message));break;
    case "set-interval":setMetricsInterval(parseInt(d.value,10)).catch(err=>toast(err.message));break;
    case "save-node-name":saveNodeName(d.node).catch(err=>toast(err.message));break;
    case "save-timezone":saveTimezone().catch(err=>toast(err.message));break;
    case "change-password":changePassword();break;
    case "restart-abayos":restartAbayos();break;
    case "backup-download":window.location="/api/backup/download";break;
    case "app-action":appAction(d.node,d.name,d.arg,true);break;
    case "app-logs":appLogs(d.node,d.name);break;
    case "group-action":groupAction(d.node,d.app,d.arg);break;
    case "refresh-detail":appDetail(d.node,d.app);break;
    case "open-url":window.open(d.url,"_blank","noopener");break;
    case "select-input":el.select&&el.select();break;
  }
});
document.addEventListener("keydown",e=>{
  const el=e.target.closest&&e.target.closest('[role="button"][data-act]');
  if(!el)return;
  if(e.key==="Enter"||e.key===" "){
    if(e.altKey)return;
    e.preventDefault();el.click();
  }
});
// Ikon gagal dimuat -> fallback huruf, tanpa onerror inline.
document.addEventListener("error",e=>{
  const img=e.target;
  if(img&&img.tagName==="IMG"&&img.dataset&&img.dataset.fallback!=null){
    const div=document.createElement("div");
    div.className="fallback";div.textContent=img.dataset.fallback||"?";
    img.replaceWith(div);
  }
},true);
function findApp(nodeId,appId){
  const n=nodes.find(x=>x.id===nodeId);
  return n?(n.apps||[]).find(a=>a.id===appId):null;
}
async function groupAction(node,appId,action){
  const a=findApp(node,appId);if(!a)return;
  try{await api(`/api/apps/${node}/group/action`,{method:"POST",
      body:JSON.stringify({containers:(a.containers||[]).map(c=>c.name),action})});
    toast(a.title+": "+action);closeModal();loadNodes({force:true})}catch(e){toast(e.message)}}
async function groupLogs(node,appId){
  const a=findApp(node,appId);if(!a)return;
  try{const d=await api(`/api/apps/${node}/group/logs`,{method:"POST",
      body:JSON.stringify({containers:(a.containers||[]).map(c=>c.name)})});
    showModal(`<h3>${esc(a.title)} — ${t("logs")}</h3><pre>${esc(d.logs||"")}</pre>
      <button data-act="close-modal">${t("cancel")}</button>`)}catch(e){toast(e.message)}}
async function copyText(text){
  try{
    if(navigator.clipboard&&window.isSecureContext){
      await navigator.clipboard.writeText(text);
    }else{
      const ta=document.createElement("textarea");
      ta.value=text;ta.style.position="fixed";ta.style.opacity="0";
      document.body.appendChild(ta);ta.select();
      const ok=document.execCommand("copy");ta.remove();
      if(!ok)throw new Error("copy failed");
    }
    toast(t("copied"));
  }catch(e){toast(t("copy_failed"))}
}
function managedLabel(a){
  return a.managed_by==="abayos"?t("managed_abayos")
    :a.managed_by==="casaos"?t("managed_casaos"):t("managed_legacy");
}
async function appDetail(node,appId){
  if(!canViewDashboard()){toast(t("err_forbidden"));return}
  const a=findApp(node,appId);if(!a)return;
  showModal(`<h3>${esc(a.title)}</h3><p class="muted">…</p>`,true);
  let detail=null;
  try{
    detail=await api("/api/apps/detail",{method:"POST",
      body:JSON.stringify({node_id:node,group_id:appId})});
  }catch(e){toast(e.message)}
  const app=(detail&&detail.app)||a;
  const nodeObj=nodeById(node);
  const address=appAddress(nodeObj,app.port);
  const stats=detail&&detail.stats;
  const rows=(app.containers||[]).map(c=>{
    const st=c.stats;
    const statText=c.running
      ?(st?`CPU ${st.cpu_percent}% · RAM ${fmtBytes(st.mem_bytes)}`:t("stats_unavailable"))
      :t("stopped_no_stats");
    return `<div class="list-item">
    <span class="dot ${c.running?"":"off"}"></span>
    <span style="flex:1;word-break:break-all"><b>${esc(c.name)}</b>${c.is_main?` <span class="badge">${t("main_container")}</span>`:""}
    <br><span class="muted">${esc(c.image)} · ${esc(c.status)}</span>
    <br><span class="muted">${esc(statText)}${c.ports&&c.ports.length?" · :"+c.ports.join(", :"):""}</span></span>
    ${can("manage_apps")?(c.running?`<button data-act="app-action" data-node="${esc(node)}" data-name="${esc(c.name)}" data-arg="stop">${t("stop")}</button>
      <button data-act="app-action" data-node="${esc(node)}" data-name="${esc(c.name)}" data-arg="restart">${t("restart")}</button>`
      :`<button data-act="app-action" data-node="${esc(node)}" data-name="${esc(c.name)}" data-arg="start">${t("start")}</button>`):""}
    ${can("view_logs")?`<button data-act="app-logs" data-node="${esc(node)}" data-name="${esc(c.name)}">${t("logs")}</button>`:""}
  </div>`}).join("");
  const mounts=((detail&&detail.mounts)||[]).map(m=>
    `<div class="metric"><span style="word-break:break-all">${esc(m.source)} → ${esc(m.destination)}${m.rw?"":" (ro)"}</span>
     <span>${esc(m.container)}</span></div>`).join("");
  // Bagian edit: hanya aplikasi managed/custom + admin; selain itu alasan jujur.
  let editHTML="";
  if(detail&&detail.editable){
    if(me.role!=="admin"){
      editHTML=`<h4>${t("edit_app")}</h4><p class="muted">${t("edit_admin_only")}</p>`;
    }else{
      const portRows=(detail.ports_edit||[]).map((p,i)=>`
        <div class="row edit-port-row">
          <span style="flex:1"><b>${esc(p.service)}</b>
            <span class="muted">· ${t("port_container")} ${p.container}/${esc(p.protocol)}</span></span>
          <label class="edit-port-label">${t("port_host")}
            <input type="number" min="1" max="65535" class="edit-port-input"
              data-service="${esc(p.service)}" data-container="${p.container}"
              data-protocol="${esc(p.protocol)}" value="${p.host||""}"></label>
        </div>`).join("");
      const dataPart=detail.data_editable?`
        <p class="muted">${t("data_current")}: <b style="word-break:break-all">${esc(detail.data_root)}</b></p>
        <label>${t("data_new")}</label>
        <input id="edit-data-path" style="width:100%" value="${esc(detail.data_root)}">
        <p class="muted">${t("data_new_hint")}</p>`
        :`<p class="muted">${t(detail.data_reason==="scattered_data"?"data_scattered":"data_no_bind")}</p>`;
      editHTML=`<h4>${t("edit_app")}</h4>
        <p class="muted">${t("edit_warn")}</p>
        ${portRows}${dataPart}
        <div class="row" style="margin-top:14px">
          <button class="primary" id="edit-apply">${t("edit_apply")}</button></div>
        <p id="edit-status" class="muted"></p>`;
    }
  }else if(detail){
    const reasonKey="edit_"+(detail.edit_reason||"legacy")+"_reason";
    editHTML=`<h4>${t("edit_app")}</h4><p class="muted">${t(reasonKey)}</p>`;
  }
  showModal(`<h3>${esc(app.title)}</h3>
    <p>${stateBadge(app)} <span class="muted">${I18N[lang].containers(app.container_count||1)}</span></p>
    ${detailRows([
      [t("cpu_ram_total"),stats&&stats.available
        ?`CPU ${stats.cpu_percent}% · RAM ${fmtBytes(stats.mem_bytes)}`
        :t("stats_unavailable")],
      [t("managed_by"),managedLabel(app)],
      [t("data_folder"),app.data_path||null],
      [t("image_label"),app.image||null]])}
    ${app.port?`<label>${t("address")}</label>
      ${address?`<div class="row"><input readonly value="${esc(address)}" style="flex:1;min-width:180px"
        data-act="select-input" aria-label="${esc(t("address"))}">
      <button id="copy-address">${svgIcon("copy")} ${t("copy_address")}</button>
      ${app.main_running?`<button data-act="open-url" data-url="${esc(address)}">${t("open")}</button>`:""}
      </div>`
      :`<p class="muted">${t("address_unknown_node")} · ${esc(displayNodeName(nodeObj||{name:node}))} · ${t("port_host")} ${app.port}</p>
        <p class="muted">${t("open_no_address")}</p>`}`:""}
    <h4>${t("components")}</h4><div class="list">${rows}</div>
    ${mounts?`<h4>${t("mounts")}</h4>${mounts}`:""}
    ${editHTML}
    <div class="row" style="margin-top:16px">
    ${can("manage_apps")?(app.running?`<button data-act="group-action" data-node="${esc(node)}" data-app="${esc(app.id)}" data-arg="stop">${t("stop")}</button>
      <button data-act="group-action" data-node="${esc(node)}" data-app="${esc(app.id)}" data-arg="restart">${t("restart")}</button>`
      :`<button data-act="group-action" data-node="${esc(node)}" data-app="${esc(app.id)}" data-arg="start">${t("start")}</button>`):""}
    <button data-act="refresh-detail" data-node="${esc(node)}" data-app="${esc(app.id)}">${t("refresh_stats")}</button>
    <button data-act="close-modal">${t("cancel")}</button></div>`,true);
  const copyBtn=$("copy-address");
  if(copyBtn)copyBtn.onclick=()=>copyText(address);
  const applyBtn=$("edit-apply");
  if(applyBtn)applyBtn.onclick=async()=>{
    const ports=[...document.querySelectorAll(".edit-port-input")].map(input=>({
      service:input.dataset.service,
      container:Number(input.dataset.container),
      protocol:input.dataset.protocol,
      host:Number(input.value)}));
    if(ports.some(p=>!Number.isInteger(p.host)||p.host<1||p.host>65535)){
      $("edit-status").textContent=t("port_host")+" 1-65535";return;
    }
    const dataInput=$("edit-data-path");
    applyBtn.disabled=true;$("edit-status").textContent=t("editing");
    try{
      const d=await api("/api/apps/edit",{method:"POST",body:JSON.stringify({
        node_id:node,group_id:appId,ports,
        data_path:dataInput?dataInput.value.trim():""})});
      pollJob(d.job.id,{statusId:"edit-status",btnId:"edit-apply",onDone:result=>{
        if(result.rolled_back){
          $("edit-status").textContent=t("edit_rolled_back")+
            (result.error?": "+result.error:"");
          applyBtn.disabled=false;loadNodes({force:true});
        }else{
          toast(app.title+": "+t("edit_done"));
          loadNodes({force:true}).then(()=>appDetail(node,appId));
        }
      }});
    }catch(e){$("edit-status").textContent=e.message;applyBtn.disabled=false}};
}
async function appAction(node,name,action,refreshDetail){
  try{await api(`/api/apps/${node}/${encodeURIComponent(name)}/action`,{method:"POST",body:JSON.stringify({action})});
    toast(name+": "+action);await loadNodes({force:true});
    if(refreshDetail){const a=nodes.find(x=>x.id===node)?.apps?.find(x=>(x.containers||[]).some(c=>c.name===name));
      if(a)appDetail(node,a.id)}}catch(e){toast(e.message)}}
async function appLogs(node,name){
  try{const d=await api(`/api/apps/${node}/${encodeURIComponent(name)}/logs`);
    showModal(`<h3>${esc(name)} — ${t("logs")}</h3><pre>${esc(d.logs||"")}</pre>
      <button data-act="close-modal">${t("cancel")}</button>`)}catch(e){toast(e.message)}}
function uninstallDialog(node,appId){
  const a=findApp(node,appId);if(!a)return;
  const dataChoice=a.data_path
    ?`<label style="display:flex;gap:8px;align-items:flex-start">
        <input type="checkbox" id="uninst-data" style="margin-top:3px">
        <span>${esc(I18N[lang].uninstall_delete_data(a.data_path))}</span></label>`
    :`<p class="muted">${t("uninstall_keep_data")}</p>`;
  showModal(`<h3>${t("confirm_uninstall")}</h3>
    <p>${esc(I18N[lang].uninstall_warn(a.title,a.container_count||1))}</p>
    ${dataChoice}
    <div class="row" style="margin-top:18px">
      <button class="danger" id="uninst-go">${t("uninstall")}</button>
      <button data-act="close-modal">${t("cancel")}</button></div>
    <p id="uninst-status" class="muted"></p>`);
  $("uninst-go").onclick=async()=>{
    $("uninst-go").disabled=true;$("uninst-status").textContent=t("uninstalling");
    try{
      const d=await api("/api/uninstall",{method:"POST",body:JSON.stringify({
        node_id:node,app_id:a.app_id,group_id:a.id,
        delete_data:!!($("uninst-data")&&$("uninst-data").checked)})});
      const r=d.result||{};
      toast(t("uninstall_done")+(r.data_deleted?" · "+r.data_deleted:""));
      closeModal();await loadNodes({force:true});
      if(catalogLoaded)renderStore();
    }catch(e){$("uninst-status").textContent=e.message;$("uninst-go").disabled=false}};
}
async function moveDialog(nodeId,appId){
  const a=findApp(nodeId,appId);if(!a)return;
  showModal(`<h3>${svgIcon("move")} ${t("move_title")}</h3>
    <p><b>${esc(a.title)}</b></p><p class="muted">${t("move_preview_loading")}</p>`,true);
  let preview=null;
  try{
    preview=await api("/api/apps/move/preview",{method:"POST",
      body:JSON.stringify({src_node:nodeId,group_id:appId})});
  }catch(e){
    showModal(`<h3>${t("move_title")}</h3><p class="err">${esc(e.message)}</p>
      <button data-act="close-modal">${t("cancel")}</button>`,true);
    return;
  }
  const plan=preview.plan||{};
  const srcNode=nodes.find(n=>n.id===nodeId);
  if(!plan.eligible){
    const reasonKey="move_reason_"+(plan.reason||"");
    const reason=I18N[lang][reasonKey]||plan.reason_detail||t("move_not_eligible");
    showModal(`<h3>${svgIcon("move")} ${t("move_title")}</h3>
      <p><b>${esc(a.title)}</b> · ${esc(srcNode?srcNode.name:nodeId)}</p>
      <div class="warn-box">${svgIcon("alert")}<div>
        <p><b>${t("move_not_eligible")}</b></p><p>${esc(reason)}</p>
        ${plan.reason_detail&&I18N[lang][reasonKey]?`<p class="muted">${esc(plan.reason_detail)}</p>`:""}
      </div></div>
      <button data-act="close-modal">${t("cancel")}</button>`,true);
    return;
  }
  const destOptions=nodeOptionsHTML(preview.placement,nodeId);
  const warnings=(plan.warnings||[]).map(w=>
    `<div class="warn-box">${svgIcon("alert")}<div><p>${esc(w)}</p></div></div>`).join("");
  showModal(`<h3>${svgIcon("move")} ${t("move_title")}</h3>
    ${detailRows([
      [t("move_from"),srcNode?srcNode.name:nodeId],
      [t("move_data_size"),fmtBytes(plan.total_size||0)+" · "+(plan.file_count||0)+" "+t("move_files")],
      [t("components"),I18N[lang].containers((plan.containers||[]).length)],
      [t("data_folder"),plan.data_separate||plan.workdir||null]])}
    ${warnings}
    <p class="muted">${t("move_warn")}</p>
    ${destOptions?`
    <label>${t("move_to")}</label>
    ${placementHTML(preview.placement,nodeId)}
    <select id="move-dest" style="width:100%">${destOptions}</select>
    <label style="display:flex;gap:8px;align-items:flex-start">
      <input type="checkbox" id="move-delete-source" checked style="margin-top:3px">
      <span>${t("move_delete_source")}</span></label>
    <p class="muted">${t("move_keep_source_hint")}</p>
    <div class="row" style="margin-top:18px">
      <button class="primary" id="move-go">${svgIcon("move")} ${t("move_now")}</button>
      <button data-act="close-modal">${t("cancel")}</button></div>`
    :`<div class="warn-box">${svgIcon("alert")}<div><p>${t("move_no_dest")}</p></div></div>
      <button data-act="close-modal">${t("cancel")}</button>`}
    <div id="move-progress"></div>
    <p id="move-status" class="muted"></p>`,true);
  const go=$("move-go");
  if(!go)return;
  go.onclick=async()=>{
    go.disabled=true;$("move-status").textContent=t("moving");
    $("move-progress").innerHTML=progressHTML({phase:"prepare",percent:0});
    try{
      const d=await api("/api/apps/move",{method:"POST",body:JSON.stringify({
        src_node:nodeId,dst_node:$("move-dest").value,group_id:appId,
        delete_source:$("move-delete-source").checked})});
      pollTransferJob(d.job.id,{
        onProgress:p=>{const el=$("move-progress");
          if(el)el.innerHTML=progressHTML(p)},
        onDone:result=>{
          const shifted=(result.shifted_ports||[]).map(s=>
            s.service+": "+s.from+" → "+s.to).join(", ");
          showModal(`<h3>${t("move_done")}</h3>
            ${detailRows([
              [t("move_from"),result.src_node_name],
              [t("move_to"),result.dst_node_name],
              [t("move_done_port"),result.port||null],
              [t("custom_port_conflict"),shifted||null]])}
            <p>${result.deleted_source?t("move_source_deleted"):t("move_source_kept")}</p>
            ${result.source_delete_error?`<p class="err">${t("move_source_delete_failed")}<br><span class="muted">${esc(result.source_delete_error)}</span></p>`:""}
            <button class="primary" data-act="close-modal">${t("cancel")}</button>`,true);
          toast(a.title+": "+t("move_done"));
        },
        onError:(err)=>{
          $("move-status").textContent=err;go.disabled=false;
        }});
    }catch(e){$("move-status").textContent=e.message;go.disabled=false}};
}
function renderStoreNoPermission(){
  $("catalog-info").textContent="";
  $("store-categories").innerHTML="";
  $("store").innerHTML=`<div class="warn-box">${svgIcon("lock")}<div>
    <p><b>${t("store_no_permission")}</b></p>
    <p>${t("store_no_permission_body")}</p></div></div>`;
}
async function loadCatalog(){
  if(catalogLoading)return;
  if(!canViewDashboard()&&!can("install_apps")){
    renderStoreNoPermission();return;
  }
  catalogLoading=true;
  $("catalog-info").textContent=t("loading_catalog");
  $("store").innerHTML=`<p class="muted">${t("loading_catalog")}</p>`;
  try{
    const d=await api("/api/catalog",{timeout:90000});
    catalog=d.apps||[];catalogLoaded=true;storeCountsCache=null;storeLimit=60;
    renderStore();
  }catch(e){
    $("catalog-info").textContent="";
    if(e.status===403)renderStoreNoPermission();
    else $("store").innerHTML=
      `<p class="err">${esc(e.message)}</p>
       <button data-act="catalog-retry">${t("retry")}</button>`;
  }finally{catalogLoading=false}
}
function setStoreCategory(cat){storeCategory=cat;storeLimit=60;renderStore()}
// Peta aplikasi terpasang dibangun SEKALI per render (D06), bukan per kartu.
// Setelah nodes pernah termuat, badge hanya dari nodes segar: fallback
// katalog lama tidak dipakai lagi agar badge tidak basi sesudah
// uninstall/install (B7). Fallback hanya sebelum nodes termuat (mis.
// user install-only yang tidak boleh melihat dashboard).
const appKey=v=>String(v||"").toLowerCase().replace(/[^a-z0-9]/g,"");
function buildInstalledMap(){
  const map=new Map();
  for(const n of nodes)for(const app of n.apps||[]){
    const info={node_id:n.id,node_name:displayNodeName(n),
      node_address:n.address||null,port:app.port,state:app.state,
      running:!!app.running,main_running:!!app.main_running,title:app.title};
    const keys=[appKey(app.app_id),appKey(app.title),appKey(app.name),
      appKey(String(app.project||"").replace(/^abayos-/,"")),
      ...(app.containers||[]).map(c=>appKey(c.name))].filter(Boolean);
    for(const k of keys)if(!map.has(k))map.set(k,info);
    if(app.app_id)map.set("id:"+app.app_id,info);
  }
  return map;
}
function installedInfo(a,map){
  map=map||buildInstalledMap();
  const hit=map.get("id:"+a.id)||
    [appKey(a.id),appKey(String(a.id||"").split(".").pop()),appKey(a.title)]
      .filter(Boolean).map(k=>map.get(k)).find(Boolean);
  if(hit)return hit;
  if(nodesLoadedOnce)return null;
  return a.installed||null;
}
function openInstalled(appId){
  const a=catalog.find(x=>x.id===appId);if(!a)return;
  const info=installedInfo(a);if(!info)return;
  if(info.main_running&&info.port){
    const node=nodeById(info.node_id)||
      {id:info.node_id,address:info.node_address,name:info.node_name};
    openAppAddress(node,info.port);
  }else toast(I18N[lang].already_installed_stopped(a.title));
}
function storeButtonHTML(a,info){
  if(info)return `<button type="button" class="primary store-install"
    data-act="store-open" data-app="${esc(a.id)}">${
    info.main_running&&info.port?t("open"):t("installed_badge")}</button>`;
  return can("install_apps")?`<button type="button" class="primary store-install"
    data-act="store-install" data-app="${esc(a.id)}">${t("install")}</button>`:"";
}
function renderStore(){
  if(!catalogLoaded){
    if(me&&!canViewDashboard()&&!can("install_apps"))renderStoreNoPermission();
    return;
  }
  const grid=$("store");if(!grid)return;
  const restoreFocus=captureFocus(grid);
  const q=($("store-search").value||"").trim().toLowerCase();
  if(!storeCountsCache){
    storeCountsCache=new Map();
    for(const a of catalog){
      const cat=(a.category||"").trim();
      if(cat)storeCountsCache.set(cat,(storeCountsCache.get(cat)||0)+1);
    }
  }
  const counts=storeCountsCache;
  const cats=[...counts.keys()].sort((a,b)=>a.localeCompare(b));
  if(storeCategory&&!counts.has(storeCategory))storeCategory="";
  $("store-categories").innerHTML=
    `<button type="button" class="category-chip${storeCategory?"":" selected"}"
       data-act="store-category" data-category=""
       aria-pressed="${storeCategory?"false":"true"}">${t("all_categories")} (${catalog.length})</button>`+
    cats.map(cat=>`<button type="button" class="category-chip${storeCategory===cat?" selected":""}"
       data-act="store-category" data-category="${esc(cat)}"
       aria-pressed="${storeCategory===cat?"true":"false"}">${esc(cat)} (${counts.get(cat)})</button>`).join("");
  const installedMap=buildInstalledMap();
  const list=catalog.filter(a=>{
    if(storeCategory&&(a.category||"").trim()!==storeCategory)return false;
    if(!q)return true;
    const info=installedInfo(a,installedMap);
    return [a.title,a.category,a.tagline,a.description,a.id,
      info?info.node_name:"",info?t("installed_badge"):""]
      .filter(Boolean).join(" ").toLowerCase().includes(q);
  });
  $("catalog-info").textContent=I18N[lang].catalog_info(catalog.length)+
    ((q||storeCategory)?" · "+I18N[lang].showing(list.length,catalog.length):"");
  const shown=list.slice(0,storeLimit);
  grid.innerHTML=list.length?shown.map(a=>{
    const info=installedInfo(a,installedMap);
    const title=a.title||a.id||"?";
    return `<div class="store-card" tabindex="0" role="button"
      data-act="store-detail" data-app="${esc(a.id)}"
      data-focus-key="store:${esc(a.id)}" aria-label="${esc(title)}">
    <div class="store-head">
      ${a.icon?`<img src="${esc(a.icon)}" loading="lazy" alt="" data-fallback="${esc(title[0].toUpperCase())}">`
        :`<div class="fallback">${esc(title[0].toUpperCase())}</div>`}
      <div class="store-title"><h4 title="${esc(title)}">${esc(title)}</h4>
      <span class="store-badges">${a.category?`<button type="button" class="badge category-badge" data-act="store-category" data-category="${esc(a.category.trim())}">${esc(a.category)}</button>`:""}${info?`<span class="badge installed-badge">${t("installed_badge")}</span>`:""}</span></div>
    </div>
    <p class="store-desc">${esc(a.tagline||a.description||"")}</p>
    ${storeButtonHTML(a,info)}
  </div>`}).join("")+
    (list.length>shown.length
      ?`<div class="store-more"><button type="button" data-act="store-more">
          ${t("show_more_apps")} (${shown.length}/${list.length})</button></div>`:"")
    :`<p class="muted">${esc(I18N[lang].no_results(q||storeCategory))}</p>`;
  restoreFocus();
}
function storeDetail(appId){
  const a=catalog.find(x=>x.id===appId);if(!a)return;
  const info=installedInfo(a);
  const title=a.title||a.id||"?";
  showModal(`<div class="store-head" style="margin-bottom:12px">
    ${a.icon?`<img src="${esc(a.icon)}" alt="" data-fallback="${esc(title[0].toUpperCase())}">`
      :`<div class="fallback">${esc(title[0].toUpperCase())}</div>`}
    <div class="store-title"><h3 style="margin:0">${esc(title)}</h3>
    <span class="store-badges">${a.category?`<span class="badge category-badge">${esc(a.category)}</span>`:""}${info?`<span class="badge installed-badge">${t("installed_badge")}</span>`:""}</span></div></div>
    <p style="line-height:1.55">${esc(a.tagline||a.description||"")}</p>
    ${info?`<p class="installed-note">${esc(I18N[lang].already_installed(title,info.node_name||"",info.port))}</p>`:""}
    <div class="row" style="margin-top:18px">
    ${info?`<button class="primary" data-act="store-open" data-app="${esc(a.id)}">${info.main_running&&info.port?t("open"):t("installed_badge")}</button>
    ${can("install_apps")?`<button id="store-install-another">${t("install_another")}</button>`:""}`
      :can("install_apps")?`<button class="primary" data-act="store-install" data-app="${esc(a.id)}">${t("install")}</button>`:""}
    <button data-act="close-modal">${t("cancel")}</button></div>`);
  const another=$("store-install-another");
  if(another)another.onclick=()=>installDialog(appId,true);
}
let storeSearchTimer=null,homeSearchTimer=null;
$("store-search").oninput=()=>{
  clearTimeout(storeSearchTimer);
  storeSearchTimer=setTimeout(()=>{storeLimit=60;renderStore()},150);
};
$("home-search").oninput=()=>{
  updateDragHint();
  clearTimeout(homeSearchTimer);
  homeSearchTimer=setTimeout(renderApps,120);
};
$("catalog-refresh").onclick=async()=>{
  const btn=$("catalog-refresh");btn.disabled=true;
  try{toast("…");await api("/api/catalog/refresh",{method:"POST",timeout:120000});
    catalogLoaded=false;storeCountsCache=null;await loadCatalog();
    loadNodes({force:true});
  }catch(e){toast(e.message)}finally{btn.disabled=false}};

// ---- saran penempatan berdasarkan RAM bebas (v0.6.0) ----
function placementEntries(placement,exclude){
  let entries=(placement&&placement.nodes)||placementData&&placementData.nodes||null;
  if(!entries){
    entries=nodes.map(n=>{
      const ram=(n.metrics&&n.metrics.ram)||{};
      return {id:n.id,name:n.name,online:n.online,
        ram_total:ram.total||0,ram_available:ram.available||0,
        ram_free_percent:ram.total?Math.round(1000*(ram.available||0)/ram.total)/10:0};
    });
  }
  return entries.filter(e=>e.id!==exclude);
}
function recommendedEntry(placement,exclude){
  const candidates=placementEntries(placement,exclude)
    .filter(e=>e.online&&e.ram_total);
  if(!candidates.length)return null;
  return candidates.reduce((best,e)=>
    (e.ram_available>best.ram_available||
     (e.ram_available===best.ram_available&&
      e.ram_free_percent>best.ram_free_percent))?e:best);
}
function placementHTML(placement,exclude){
  const rec=recommendedEntry(placement,exclude);
  if(!rec)return "";
  return `<p class="placement-hint">${svgIcon("check")} ${esc(I18N[lang].placement_reason(
    rec.name,fmtBytes(rec.ram_available),fmtBytes(rec.ram_total),
    rec.ram_free_percent))}</p>`;
}
function nodeOptionsHTML(placement,exclude){
  const rec=recommendedEntry(placement,exclude);
  return placementEntries(placement,exclude).filter(e=>e.online).map(e=>
    `<option value="${esc(e.id)}"${rec&&e.id===rec.id?" selected":""}>${esc(e.name)} — ${esc(I18N[lang].node_ram_free(fmtBytes(e.ram_available),e.ram_free_percent))}${rec&&e.id===rec.id?" · "+t("placement_recommended"):""}</option>`
  ).join("");
}
function progressHTML(progress){
  const p=progress||{};
  const pct=Math.max(0,Math.min(100,p.percent||0));
  const phase=t("phase_"+(p.phase||"prepare"));
  const bytes=p.bytes_total?` · ${fmtBytes(p.bytes_done||0)} / ${fmtBytes(p.bytes_total)}`:"";
  return `<div class="transfer-progress"><div class="bar"><i style="width:${pct}%"></i></div>
    <p class="muted">${esc(phase)} — ${pct}%${bytes}</p></div>`;
}
async function pollTransferJob(id,opts={}){
  const deadline=Date.now()+(opts.timeoutMs||3*3600*1000);
  let errors=0;
  while(Date.now()<deadline){
    await new Promise(r=>setTimeout(r,1500));
    try{
      const j=await api("/api/jobs/"+id,{timeout:30000});
      errors=0;
      if(opts.onProgress)opts.onProgress(j.progress||{});
      if(j.status==="done"){if(opts.onDone)opts.onDone(j.result||{});
        loadNodes({force:true});return j.result||{}}
      if(j.status==="error"){
        const msg=translateErrorText(j.error||"");
        if(opts.onError)opts.onError(msg,j.result||{});
        loadNodes({force:true});return null;
      }
    }catch(e){
      if(e.status===401)return null;
      if(e.status===404||++errors>=8){
        if(opts.onError)opts.onError(t("job_check_failed"),{});
        return null;
      }
    }
  }
  if(opts.onError)opts.onError(t("job_timeout"),{});
  return null;
}
// Pilihan manual hanya tampil saat mode manual (B10); validasi kosong
// ditandai sebelum submit.
function bindManualToggles(prefix){
  const nodeMode=$(prefix+"-node-mode"),nodeWrap=$(prefix+"-node-wrap");
  const storageMode=$(prefix+"-storage-mode"),storageWrap=$(prefix+"-storage-wrap");
  const sync=()=>{
    if(nodeWrap)nodeWrap.classList.toggle("hidden",nodeMode.value!=="manual");
    if(storageWrap)storageWrap.classList.toggle("hidden",storageMode.value!=="manual");
  };
  nodeMode.addEventListener("change",sync);
  storageMode.addEventListener("change",sync);
  sync();return sync;
}
function validateManualChoices(prefix,statusEl){
  const nodeMode=$(prefix+"-node-mode"),storageMode=$(prefix+"-storage-mode");
  const nodeSel=$(prefix+"-node"),storage=$(prefix+"-storage");
  let bad=null,msg="";
  if(nodeMode.value==="manual"&&(!nodeSel.value)){
    bad=nodeSel;msg=t("manual_node_required");
  }else if(storageMode.value==="manual"&&!storage.value.trim()){
    bad=storage;msg=t("manual_storage_required");
  }
  [nodeSel,storage].forEach(el=>{if(el)el.removeAttribute("aria-invalid")});
  if(bad){
    bad.setAttribute("aria-invalid","true");
    if(statusEl){statusEl.textContent=msg;statusEl.classList.add("error-text")}
    bad.focus();return false;
  }
  return true;
}
function installDialog(appId,force){
  const app=catalog.find(a=>a.id===appId);if(!app)return;
  const info=installedInfo(app);
  if(info&&!force){storeDetail(appId);return}
  showModal(`<h3>${t("install_title")} ${esc(app.title)}</h3>
    ${info?`<p class="installed-note">${esc(t("install_another_warn"))}</p>`:""}
    <label for="inst-node-mode">${t("placement")}</label>
    ${placementHTML(null,null)}
    <select id="inst-node-mode" style="width:100%">
      <option value="auto">${t("node_auto")}</option><option value="manual">${t("node_manual")}</option></select>
    <div id="inst-node-wrap" class="hidden">
      <label for="inst-node">${t("choose_node")}</label>
      <select id="inst-node" style="width:100%">${nodeOptionsHTML(null,null)}</select>
    </div>
    <label for="inst-storage-mode">${t("data_folder")}</label>
    <select id="inst-storage-mode" style="width:100%">
      <option value="auto">${t("storage_auto")}</option><option value="manual">${t("storage_manual")}</option></select>
    <div id="inst-storage-wrap" class="hidden">
      <label for="inst-storage">${t("storage_path")}</label>
      <input id="inst-storage" style="width:100%" placeholder="/DATA/AppData/abayos/${esc(String(app.title||"app").toLowerCase())}">
    </div>
    <div class="row" style="margin-top:18px"><button class="primary" id="inst-go">${t("do_install")}</button>
    <button data-act="close-modal">${t("cancel")}</button></div>
    <p id="inst-status" class="muted" aria-live="polite"></p>`);
  bindManualToggles("inst");
  $("inst-go").onclick=async()=>{
    const status=$("inst-status");
    status.classList.remove("error-text");
    if(!validateManualChoices("inst",status))return;
    status.textContent=t("installing");$("inst-go").disabled=true;
    try{
      const d=await api("/api/install",{method:"POST",timeout:120000,
        body:JSON.stringify({app_id:appId,force:!!force,
        node_mode:$("inst-node-mode").value,node_id:$("inst-node").value,
        storage_mode:$("inst-storage-mode").value,
        storage_path:$("inst-storage").value.trim()})});
      await pollJob(d.job.id,{statusId:"inst-status",btnId:"inst-go",prefix:t("install_failed")});
    }catch(e){
      const st=$("inst-status"),btn=$("inst-go");
      if(st){st.textContent=e.code==="already_installed"&&e.data&&e.data.installed
        ?I18N[lang].already_installed(app.title,e.data.installed.node_name||"",e.data.installed.port)
        :t("install_failed")+": "+e.message;
        st.classList.add("error-text")}
      if(btn)btn.disabled=false}};
}
// pollJob mengembalikan Promise; elemen status/tombol dicari ulang tiap
// poll (tidak basi), timeout memberi pesan jelas + tombol pulih (B11).
async function pollJob(id,opts={}){
  const deadline=Date.now()+(opts.timeoutMs||60*60*1000);
  let errors=0;
  const statusEl=()=>opts.statusId?$(opts.statusId):null;
  const btnEl=()=>opts.btnId?$(opts.btnId):null;
  while(Date.now()<deadline){
    await new Promise(r=>setTimeout(r,3000));
    try{
      const j=await api("/api/jobs/"+id,{timeout:30000});
      errors=0;
      if(j.status==="done"){
        if(opts.onDone)opts.onDone(j.result||{});
        else{toast(t("installed_ok")+" "+((j.result||{}).port||""));closeModal()}
        loadNodes({force:true});
        if(catalogLoaded&&currentView==="store")renderStore();
        return j.result||{};
      }
      if(j.status==="error"){
        const msg=translateErrorText(j.error||"");
        const st=statusEl(),btn=btnEl();
        if(st){st.textContent=(opts.prefix?opts.prefix+": ":"")+msg;
          st.classList.add("error-text")}
        if(btn)btn.disabled=false;
        if(opts.onError)opts.onError(msg,j.result||{});
        loadNodes({force:true});
        return null;
      }
    }catch(e){
      if(e.status===401)return null;
      if(e.status===404||++errors>=8){
        const st=statusEl(),btn=btnEl();
        if(st){st.textContent=t("job_check_failed");st.classList.add("error-text")}
        if(btn)btn.disabled=false;
        if(opts.onError)opts.onError(t("job_check_failed"),{});
        return null;
      }
    }
  }
  const st=statusEl(),btn=btnEl();
  if(st){st.textContent=t("job_timeout");st.classList.add("error-text")}
  if(btn)btn.disabled=false;
  if(opts.onError)opts.onError(t("job_timeout"),{});
  toast(t("job_timeout"));
  return null;
}
// ---- update aplikasi ----
function updateReason(code){
  const key="reason_"+(code||"");
  return I18N[lang][key]||code||"";
}
async function checkUpdates(nodeId,groupId,opts={}){
  if(!opts.quiet)toast(t("checking_updates"));
  try{
    const d=await api("/api/apps/check-updates",{method:"POST",timeout:120000,
      body:JSON.stringify({node_id:nodeId,group_id:groupId||null})});
    let outcome=null;
    await pollJob(d.job.id,{
      onDone:result=>{
        const apps=Object.values(result.apps||{});
        const avail=apps.filter(a=>a.update_available);
        outcome={apps,avail:avail.length};
        if(opts.quiet)return;
        if(groupId){
          const a=apps[0];
          if(a&&a.update_available)toast(a.title+": "+t("update_available"));
          else if(a&&!a.update_supported)toast(a.title+": "+t("update_unsupported")+
            (a.reason?" ("+updateReason(a.reason)+")":""));
          else toast((a?a.title+": ":"")+t("update_latest"));
        }else{
          toast(avail.length?avail.length+" "+t("update_available"):t("update_latest"));
        }
      },
      onError:e=>{outcome={apps:[],avail:0,error:e};if(!opts.quiet)toast(e)}});
    return outcome||{apps:[],avail:0};
  }catch(e){if(!opts.quiet)toast(e.message);return {apps:[],avail:0,error:e.message}}
}
$("check-all-updates").onclick=async()=>{
  // Cek semua node online benar-benar berurutan, satu ringkasan (B11).
  const btn=$("check-all-updates");
  if(btn.disabled)return;btn.disabled=true;
  toast(t("checking_updates"));
  let totalAvail=0;const online=nodes.filter(x=>x.online);
  try{
    for(const n of online){
      const r=await checkUpdates(n.id,null,{quiet:true});
      totalAvail+=r.avail||0;
    }
    toast(I18N[lang].checking_all_done(online.length,totalAvail));
  }finally{btn.disabled=false}
};
function updateDialog(nodeId,groupId){
  const a=findApp(nodeId,groupId);if(!a)return;
  const services=((a.update||{}).services||[])
    .filter(s=>s.status==="update_available")
    .map(s=>`<div class="list-item"><span style="flex:1"><b>${esc(s.service)}</b>
      <br><span class="muted">${esc(s.image)} · ${esc(updateReason(s.reason))}</span></span></div>`)
    .join("");
  showModal(`<h3>${t("update_confirm")}</h3>
    <p>${esc(I18N[lang].update_warn(a.title))}</p>
    <h4>${t("update_services")}</h4><div class="list">${services}</div>
    <div class="row" style="margin-top:18px">
      <button class="primary" id="upd-go">${t("update_now")}</button>
      <button data-act="close-modal">${t("cancel")}</button></div>
    <p id="upd-status" class="muted"></p>`);
  $("upd-go").onclick=async()=>{
    $("upd-go").disabled=true;$("upd-status").textContent=t("updating");
    try{
      const d=await api("/api/apps/update",{method:"POST",
        body:JSON.stringify({node_id:nodeId,group_id:groupId})});
      pollJob(d.job.id,{statusId:"upd-status",btnId:"upd-go",onDone:result=>{
        if(result.rolled_back){
          $("upd-status").textContent=t("update_rolled_back")+
            (result.error?": "+result.error:"");
          $("upd-go").disabled=false;
        }else{
          toast(a.title+": "+(result.already_latest?t("update_latest"):t("update_done")));
          closeModal();
        }
      }});
    }catch(e){$("upd-status").textContent=e.message;$("upd-go").disabled=false}};
}

// ---- install aplikasi custom ----
let customMode="form",customPreviewOk=false,customLastPreview=null;
function customPayload(){
  const online=nodes.filter(n=>n.online);
  const base={mode:customMode,
    node_mode:$("cust-node-mode").value,node_id:$("cust-node").value,
    storage_mode:$("cust-storage-mode").value,storage_path:$("cust-storage").value.trim(),
    port_mode:$("cust-shift").checked?"auto":"strict"};
  if(customMode==="form"){
    return {...base,title:$("cust-name").value,image:$("cust-image").value,
      host_port:$("cust-host-port").value,container_port:$("cust-container-port").value,
      container_data_path:$("cust-data-path").value,env:$("cust-env").value,
      command:$("cust-command").value};
  }
  return {...base,title:$("cust-compose-name").value,compose:$("cust-compose").value};
}
function customDialog(){
  const online=nodes.filter(n=>n.online);
  customMode="form";customPreviewOk=false;
  showModal(`<h3>${t("custom_title")}</h3>
    <div class="seg" role="tablist">
      <button type="button" class="seg-btn selected" id="cust-tab-form" role="tab" aria-selected="true" aria-pressed="true">${t("custom_form")}</button>
      <button type="button" class="seg-btn" id="cust-tab-compose" role="tab" aria-selected="false" aria-pressed="false">${t("custom_compose_tab")}</button>
    </div>
    <div id="cust-form-fields">
      <label for="cust-name">${t("custom_name")}</label>
      <input id="cust-name" style="width:100%">
      <label for="cust-image">${t("custom_image")}</label>
      <input id="cust-image" style="width:100%" placeholder="nginx:latest">
      <div class="row">
        <span style="flex:1"><label for="cust-host-port">${t("custom_host_port")}</label>
        <input id="cust-host-port" type="number" min="1" max="65535" style="width:100%"></span>
        <span style="flex:1"><label for="cust-container-port">${t("custom_container_port")}</label>
        <input id="cust-container-port" type="number" min="1" max="65535" style="width:100%"></span>
      </div>
      <label for="cust-data-path">${t("custom_data_path")}</label>
      <input id="cust-data-path" style="width:100%" placeholder="/data">
      <label for="cust-env">${t("custom_env")}</label>
      <textarea id="cust-env" rows="3" style="width:100%"></textarea>
      <label for="cust-command">${t("custom_command")}</label>
      <input id="cust-command" style="width:100%">
    </div>
    <div id="cust-compose-fields" class="hidden">
      <label for="cust-compose-name">${t("custom_name")}</label>
      <input id="cust-compose-name" style="width:100%">
      <p class="muted">${t("custom_compose_hint")}</p>
      <textarea id="cust-compose" rows="12" style="width:100%" spellcheck="false"
        placeholder="services:&#10;  web:&#10;    image: nginx:latest&#10;    ports:&#10;      - &quot;8080:80&quot;"></textarea>
    </div>
    <label for="cust-node-mode">${t("placement")}</label>
    ${placementHTML(null,null)}
    <select id="cust-node-mode" style="width:100%">
      <option value="auto">${t("node_auto")}</option><option value="manual">${t("node_manual")}</option></select>
    <div id="cust-node-wrap" class="hidden">
      <label for="cust-node">${t("choose_node")}</label>
      <select id="cust-node" style="width:100%">${nodeOptionsHTML(null,null)}</select>
    </div>
    <label for="cust-storage-mode">${t("data_folder")}</label>
    <select id="cust-storage-mode" style="width:100%">
      <option value="auto">${t("storage_auto")}</option><option value="manual">${t("storage_manual")}</option></select>
    <div id="cust-storage-wrap" class="hidden">
      <label for="cust-storage">${t("storage_path")}</label>
      <input id="cust-storage" style="width:100%" placeholder="/DATA/AppData/abayos/nama-app">
    </div>
    <label style="display:flex;gap:8px;align-items:flex-start">
      <input type="checkbox" id="cust-shift" checked style="margin-top:3px">
      <span>${t("custom_shift_ports")}</span></label>
    <div id="cust-preview" style="margin-top:12px"></div>
    <div class="row" style="margin-top:18px">
      <button id="cust-preview-btn">${t("custom_preview")}</button>
      <button class="primary" id="cust-go" disabled>${t("do_install")}</button>
      <button data-act="close-modal">${t("cancel")}</button></div>
    <p id="cust-status" class="muted" aria-live="polite">${t("custom_preview_first")}</p>`,true);
  bindManualToggles("cust");
  const setMode=mode=>{
    customMode=mode;customPreviewOk=false;$("cust-go").disabled=true;
    $("cust-tab-form").classList.toggle("selected",mode==="form");
    $("cust-tab-compose").classList.toggle("selected",mode==="compose");
    $("cust-tab-form").setAttribute("aria-selected",mode==="form"?"true":"false");
    $("cust-tab-compose").setAttribute("aria-selected",mode==="compose"?"true":"false");
    $("cust-tab-form").setAttribute("aria-pressed",mode==="form"?"true":"false");
    $("cust-tab-compose").setAttribute("aria-pressed",mode==="compose"?"true":"false");
    customLastPreview=null;
    $("cust-form-fields").classList.toggle("hidden",mode!=="form");
    $("cust-compose-fields").classList.toggle("hidden",mode!=="compose");
    $("cust-preview").innerHTML="";$("cust-status").textContent=t("custom_preview_first");
  };
  $("cust-tab-form").onclick=()=>setMode("form");
  $("cust-tab-compose").onclick=()=>setMode("compose");
  // Perubahan isian membatalkan pratinjau sebelumnya.
  $("modal-card").querySelectorAll("input,textarea,select").forEach(el=>{
    if(el.id==="cust-shift")return;
    const invalidate=()=>{customPreviewOk=false;customLastPreview=null;
      $("cust-go").disabled=true;el.removeAttribute("aria-invalid")};
    el.addEventListener("input",invalidate);
    el.addEventListener("change",invalidate);
  });
  // Geser otomatis dimatikan + port bentrok dari preview = strict:
  // tombol Install nonaktif sampai konflik hilang (B10).
  const applyPreviewGate=()=>{
    const conflicts=(customLastPreview&&customLastPreview.port_conflicts)||[];
    const strictBlocked=!!(customLastPreview&&customLastPreview.ok&&
      conflicts.length&&!$("cust-shift").checked);
    customPreviewOk=!!(customLastPreview&&customLastPreview.ok&&!strictBlocked);
    $("cust-go").disabled=!customPreviewOk;
    const status=$("cust-status");
    if(strictBlocked){
      status.textContent=t("custom_port_conflict")+": "+conflicts.join(", ")+
        " — "+t("custom_fix_errors");
      status.classList.add("error-text");
    }else if(customLastPreview&&customLastPreview.ok){
      status.textContent="";status.classList.remove("error-text");
    }
  };
  $("cust-shift").addEventListener("change",applyPreviewGate);
  const validateCustomForm=()=>{
    const status=$("cust-status");
    const fail=(el,msg)=>{if(el){el.setAttribute("aria-invalid","true");el.focus()}
      status.textContent=msg;status.classList.add("error-text");return false};
    status.classList.remove("error-text");
    if(!validateManualChoices("cust",status))return false;
    if(customMode!=="form")return true;
    const host=$("cust-host-port").value.trim(),
      cont=$("cust-container-port").value.trim();
    if((host&&!cont)||(!host&&cont))
      return fail(host?$("cust-container-port"):$("cust-host-port"),
        t("port_pair_required"));
    for(const [el,v] of [[$("cust-host-port"),host],
        [$("cust-container-port"),cont]]){
      if(v&&(!/^\d+$/.test(v)||+v<1||+v>65535))
        return fail(el,t("port_range_invalid"));
    }
    const dataPath=$("cust-data-path").value.trim();
    if(dataPath&&!dataPath.startsWith("/"))
      return fail($("cust-data-path"),t("data_path_invalid"));
    for(const line of $("cust-env").value.split("\n")){
      const trimmed=line.trim();if(!trimmed)continue;
      if(!/^[A-Za-z_][A-Za-z0-9_]*=/.test(trimmed))
        return fail($("cust-env"),I18N[lang].env_name_invalid(trimmed));
    }
    return true;
  };
  $("cust-preview-btn").onclick=async()=>{
    if(!validateCustomForm())return;
    $("cust-status").textContent=t("custom_previewing");
    $("cust-preview-btn").disabled=true;
    try{
      const d=await api("/api/custom/preview",{method:"POST",timeout:90000,
        body:JSON.stringify(customPayload())});
      const rows=(d.services||[]).map(s=>`<div class="list-item">
        <span style="flex:1"><b>${esc(s.service)}</b>
        <br><span class="muted">${esc(s.image)}</span>
        ${(s.ports||[]).map(p=>`<br><span class="${p.conflict?"err":"muted"}">${p.host?p.host+" → ":""}${p.container}/${esc(p.protocol)}${p.conflict?" · "+t("custom_port_conflict"):""}</span>`).join("")}
        ${(s.volumes||[]).map(v=>`<br><span class="muted">${esc(v)}</span>`).join("")}
        </span></div>`).join("");
      $("cust-preview").innerHTML=
        (d.errors||[]).map(e=>`<p class="err">${esc(translateErrorText(e))}</p>`).join("")+
        (d.warnings||[]).map(w=>`<p class="muted">${esc(w)}</p>`).join("")+
        (rows?`<h4>${t("custom_services")} — ${esc(d.title||"")}</h4><div class="list">${rows}</div>`:"");
      customLastPreview=d;
      if(!d.ok){
        customPreviewOk=false;$("cust-go").disabled=true;
        $("cust-status").textContent=t("custom_fix_errors");
        $("cust-status").classList.add("error-text");
      }else applyPreviewGate();
    }catch(e){$("cust-status").textContent=e.message;
      $("cust-status").classList.add("error-text")}
    finally{$("cust-preview-btn").disabled=false}};
  $("cust-go").onclick=async()=>{
    if(!validateCustomForm())return;
    if(!customPreviewOk){applyPreviewGate();return}
    $("cust-go").disabled=true;$("cust-status").textContent=t("installing");
    try{
      const d=await api("/api/custom/install",{method:"POST",timeout:120000,
        body:JSON.stringify(customPayload())});
      await pollJob(d.job.id,{statusId:"cust-status",btnId:"cust-go",prefix:t("install_failed"),onDone:result=>{
        toast(t("custom_done")+" "+(result.port||""));closeModal();
      }});
    }catch(e){$("cust-status").textContent=e.message;$("cust-go").disabled=false}};
}
$("custom-install-btn").onclick=customDialog;

// ---- backup & restore (admin, di Pengaturan) ----
function backupHTML(){
  return `<p class="muted">${t("backup_hint")}</p>
    <div class="row">
      <button class="primary" data-act="backup-download">${svgIcon("download")} ${t("backup_download")}</button>
    </div>
    <h4>${t("backup_restore")}</h4>
    <p class="muted">${t("backup_restore_hint")}</p>
    <div class="row">
      <button id="backup-restore-btn">${svgIcon("upload")} ${t("backup_restore")}</button>
      <input type="file" id="backup-file" accept=".zip,application/zip" class="hidden">
    </div>
    <p id="backup-status" class="muted"></p>`;
}
function bindBackup(){
  const btn=$("backup-restore-btn");if(!btn)return;
  btn.onclick=()=>$("backup-file").click();
  $("backup-file").onchange=async()=>{
    const file=$("backup-file").files[0];if(!file)return;
    $("backup-status").textContent=t("custom_previewing");btn.disabled=true;
    try{
      const r=await fetch("/api/backup/restore/preview",{method:"POST",
        headers:{"Content-Type":"application/zip"},body:file});
      const d=await r.json().catch(()=>({}));
      if(!r.ok)throw apiError(d,r.status);
      restoreDialog(d.token,d.summary||{});
    }catch(e){$("backup-status").textContent=e.message}
    btn.disabled=false;$("backup-file").value="";
  };
}
function restoreDialog(token,s){
  const list=v=>(v&&v.length)?esc(v.join(", ")):t("backup_none");
  const created=s.created_at?new Date(s.created_at*1000).toLocaleString(
    lang==="id"?"id-ID":"en-US",{timeZone:timezone}):"";
  showModal(`<h3>${t("backup_preview_title")}</h3>
    ${detailRows([
      [t("backup_from"),(s.hostname||"")+(created?" · "+created:"")],
      [t("set_version"),s.abayos_version],
      [t("backup_users"),list(s.users)],
      [t("backup_apps"),list(s.apps)],
      [t("backup_conflicts"),list(s.app_conflicts)],
      [t("backup_legacy"),list(s.legacy_apps)],
      [t("backup_kept_apps"),list(s.kept_existing_apps)],
      [t("backup_wallpapers"),list(s.wallpapers)]])}
    <p class="muted">${t("backup_merge_note")}</p>
    ${s.current_user_in_backup?"":`<p class="err">${t("backup_current_missing")}</p>`}
    <label style="display:flex;gap:8px;align-items:flex-start">
      <input type="checkbox" id="restore-confirm" style="margin-top:3px">
      <span>${t("backup_confirm_label")}</span></label>
    <label>${t("backup_password")}</label>
    <input id="restore-password" type="password" autocomplete="current-password" style="width:100%">
    <div class="row" style="margin-top:18px">
      <button class="danger" id="restore-go">${t("backup_apply")}</button>
      <button data-act="close-modal">${t("cancel")}</button></div>
    <p id="restore-status" class="muted"></p>`,true);
  $("restore-go").onclick=async()=>{
    $("restore-go").disabled=true;$("restore-status").textContent="…";
    try{
      const d=await api("/api/backup/restore/confirm",{method:"POST",
        body:JSON.stringify({token,confirm:$("restore-confirm").checked,
          password:$("restore-password").value})});
      toast(t("backup_done"));
      if(d.summary&&d.summary.relogin_required){
        showModal(`<h3>${t("backup_done")}</h3><p>${t("backup_relogin")}</p>
          <div class="row"><button class="primary" id="restore-relogin">${t("signin")}</button></div>`);
        $("restore-relogin").onclick=()=>location.reload();
      }else{closeModal();init()}
    }catch(e){$("restore-status").textContent=e.message;$("restore-go").disabled=false}};
}

// ---- wallpaper per user ----
const WALLPAPER_BUILTINS=["default","forest","ocean","sunset","violet","midnight"];
function applyWallpaper(){
  const b=document.body;
  if(wallpaper.type==="upload"&&wallpaper.upload_url){
    b.dataset.wallpaper="upload";
    b.style.backgroundImage=`linear-gradient(rgba(0,0,0,.34),rgba(0,0,0,.48)),url("${wallpaper.upload_url}")`;
  }else{
    b.dataset.wallpaper=WALLPAPER_BUILTINS.includes(wallpaper.id)?wallpaper.id:"default";
    b.style.backgroundImage="";
  }
}
async function setWallpaper(payload){
  const d=await api("/api/wallpaper",{method:"POST",body:JSON.stringify(payload)});
  wallpaper=d.wallpaper;applyWallpaper();toast(t("wp_saved"));
  // Perbarui tile di tempat: render ulang Pengaturan menghapus isian
  // belum tersimpan (password/nama node/zona waktu) (A10).
  document.querySelectorAll(".wp-tile[data-wp]").forEach(tile=>{
    const selected=(wallpaper.type==="builtin"&&tile.dataset.wp===wallpaper.id)||
      (wallpaper.type==="upload"&&tile.dataset.wp==="__upload__");
    tile.classList.toggle("selected",selected);
    tile.setAttribute("aria-pressed",selected?"true":"false");
  });
}
function wallpaperHTML(){
  const tile=(id,label)=>`<button type="button" class="wp-tile wp-preview-${id}${
      wallpaper.type==="builtin"&&wallpaper.id===id?" selected":""}"
      data-act="wp-builtin" data-id="${id}" data-wp="${id}"
      aria-pressed="${wallpaper.type==="builtin"&&wallpaper.id===id?"true":"false"}"
      aria-label="${esc(label)}"><span>${esc(label)}</span>
      <span class="wp-check">${svgIcon("check")}</span></button>`;
  const mine=wallpaper.upload_url?`<button type="button" class="wp-tile${
      wallpaper.type==="upload"?" selected":""}"
      style="background-image:url('${esc(wallpaper.upload_url)}')"
      data-act="wp-mine" data-wp="__upload__"
      aria-pressed="${wallpaper.type==="upload"?"true":"false"}"
      aria-label="${t("wp_mine")}"><span>${t("wp_mine")}</span>
      <span class="wp-check">${svgIcon("check")}</span></button>`:"";
  return `<p class="muted">${t("wallpaper_hint")}</p>
    <div class="wp-grid">
      ${WALLPAPER_BUILTINS.map(id=>tile(id,t("wp_"+id))).join("")}
      ${mine}
      <button type="button" class="wp-tile wp-upload" id="wp-upload-btn">
        ${svgIcon("upload")}${t("wp_upload")}<small>${t("wp_upload_hint")}</small></button>
    </div>
    <input type="file" id="wp-file" accept="image/jpeg,image/png,image/gif,image/webp" class="hidden">
    <p id="wp-status" class="muted"></p>
    <div class="row">
      <button data-act="wp-reset">${t("wp_reset")}</button>
    </div>`;
}
function bindWallpaper(){
  const btn=$("wp-upload-btn");if(!btn)return;
  btn.onclick=()=>$("wp-file").click();
  $("wp-file").onchange=async()=>{
    const file=$("wp-file").files[0];if(!file)return;
    if(file.size>5*1024*1024){$("wp-status").textContent=t("wp_too_big");return}
    $("wp-status").textContent=t("wp_uploading");btn.disabled=true;
    try{
      const r=await fetch("/api/wallpaper/upload",{method:"POST",
        headers:{"Content-Type":file.type||"application/octet-stream"},body:file});
      const d=await r.json().catch(()=>({}));
      if(!r.ok)throw apiError(d,r.status);
      wallpaper=d.wallpaper;applyWallpaper();toast(t("wp_saved"));
      renderSettings({preserve:true});
    }catch(e){$("wp-status").textContent=e.message;btn.disabled=false}};
}
// ---- pengaturan ----
const TIMEZONE_LABELS={
  "Asia/Jakarta":"WIB — Jakarta (UTC+7)","Asia/Makassar":"WITA — Makassar (UTC+8)",
  "Asia/Jayapura":"WIT — Jayapura (UTC+9)","Asia/Singapore":"Singapore (UTC+8)",
  "Asia/Kuala_Lumpur":"Kuala Lumpur (UTC+8)","Asia/Bangkok":"Bangkok (UTC+7)",
  "Asia/Tokyo":"Tokyo (UTC+9)","Asia/Shanghai":"Shanghai (UTC+8)",
  "Asia/Kolkata":"Kolkata (UTC+5:30)","Asia/Dubai":"Dubai (UTC+4)",
  "Europe/London":"London","Europe/Berlin":"Berlin",
  "America/New_York":"New York","America/Chicago":"Chicago",
  "America/Denver":"Denver","America/Los_Angeles":"Los Angeles",
  "Australia/Sydney":"Sydney","Pacific/Auckland":"Auckland","UTC":"UTC"};
async function loadSettings(){
  $("settings-body").innerHTML=`<p class="muted">${t("set_loading")}</p>`;
  try{
    settingsData=await api("/api/settings",{timeout:30000});
    timezone=settingsData.timezone||timezone;
    if(settingsData.wallpaper)wallpaper=settingsData.wallpaper;
    renderSettings();
  }catch(e){$("settings-body").innerHTML=
    `<p class="err">${esc(e.message)}</p>
     <button id="settings-retry">${t("retry")}</button>`;
    $("settings-retry").onclick=loadSettings}
}
function settingsGroup(icon,title,body){
  return `<section class="settings-card"><h3>${svgIcon(icon)}${esc(title)}</h3>${body}</section>`;
}
function snapshotSettingsForm(){
  const body=$("settings-body");if(!body)return null;
  const values={};
  body.querySelectorAll("input,select,textarea").forEach(el=>{
    if(el.type==="file")return;
    const key=el.id||(el.className+"|"+(el.dataset.nodeId||""));
    if(!key)return;
    values[key]={value:el.value,checked:el.checked};
  });
  return {values,restoreFocus:captureFocus(body)};
}
function restoreSettingsForm(snap){
  if(!snap)return;
  const body=$("settings-body");if(!body)return;
  body.querySelectorAll("input,select,textarea").forEach(el=>{
    if(el.type==="file")return;
    const key=el.id||(el.className+"|"+(el.dataset.nodeId||""));
    const saved=snap.values[key];if(!saved)return;
    if(el.type==="checkbox"||el.type==="radio")el.checked=saved.checked;
    else if(el.value!==saved.value)el.value=saved.value;
  });
  snap.restoreFocus();
}
function renderSettings(opts={}){
  if(!settingsData||!me)return;
  const snap=opts.preserve?snapshotSettingsForm():null;
  const admin=me.role==="admin";
  const langBtn=(value,label)=>`<button type="button" class="seg-btn${lang===value?" selected":""}"
    data-act="set-lang" data-value="${value}"
    aria-pressed="${lang===value?"true":"false"}">${label}</button>`;
  const intervalBtn=v=>`<button type="button" class="seg-btn${metricsInterval===v?" selected":""}"
    data-act="set-interval" data-value="${v}"
    aria-pressed="${metricsInterval===v?"true":"false"}">${v} ${t("set_seconds")}</button>`;
  const display=settingsGroup("image",t("set_display"),`
    <h4>${t("wallpaper")}</h4>${wallpaperHTML()}
    <div class="settings-row"><div><h4>${t("set_language")}</h4></div>
      <div class="seg">${langBtn("id","Indonesia")}${langBtn("en","English")}</div></div>
    <div class="settings-row"><div><h4>${t("set_interval")}</h4></div>
      <div class="seg">${[1,2,5,10].map(intervalBtn).join("")}</div></div>`);
  let nodeTime="";
  if(admin){
    const nodeRows=(settingsData.nodes||[]).map(n=>{
      // Input hanya nama custom; kosong = bawaan (placeholder) (A10).
      const custom=n.custom_name!=null?n.custom_name:
        (n.name&&n.name!==n.hostname&&!String(n.name).endsWith("(node utama)")
          ?n.name:"");
      const defName=n.default_name||
        (n.role==="controller"?(n.hostname||"")+" (node utama)":n.hostname||n.id);
      const defShown=String(defName).replace("(node utama)","("+t("main_node")+")");
      return `
      <div class="settings-row node-name-row">
        <div class="node-name-info"><b>${esc(n.hostname||defShown)}</b>
          <span class="muted">${n.role==="controller"?t("main_node"):t("nodes")} · ${n.online?t("online"):t("offline")}${n.address?" · "+esc(n.address):""}</span></div>
        <input class="node-name-input" data-node-id="${esc(n.id)}" maxlength="64"
          value="${esc(custom)}"
          placeholder="${esc(I18N[lang].default_name_placeholder(defShown))}"
          aria-label="${esc(t("set_node_name")+": "+defShown)}">
        <button class="primary" data-act="save-node-name" data-node="${esc(n.id)}">${t("save")}</button>
      </div>`}).join("");
    const tzOptions=(settingsData.timezones||[]).map(z=>
      `<option value="${esc(z)}"${z===timezone?" selected":""}>${esc(TIMEZONE_LABELS[z]||z)}</option>`).join("");
    nodeTime=settingsGroup("server",t("set_node_time"),`
      <h4>${t("set_node_name")}</h4><p class="muted">${t("set_node_name_hint")}</p>${nodeRows}
      <div class="settings-row"><div><h4>${t("set_timezone")}</h4>
        <p class="muted">${t("set_timezone_hint")}</p></div>
        <div class="settings-control"><select id="set-timezone" aria-label="${t("set_timezone")}">${tzOptions}</select>
        <button class="primary" data-act="save-timezone">${t("save")}</button></div>
      </div>`);
  }
  const account=settingsGroup("users",t("set_account"),`
    <div class="form settings-form">
      <label for="pw-current">${t("set_current_password")}</label>
      <input id="pw-current" type="password" autocomplete="current-password">
      <label for="pw-new">${t("set_new_password")}</label>
      <input id="pw-new" type="password" autocomplete="new-password">
      <p class="muted">${t("set_new_password_hint")}</p>
      <p id="pw-status" class="err" aria-live="polite"></p>
      <button class="primary" data-act="change-password">${t("set_change_password")}</button>
    </div>`);
  const system=settingsGroup("sliders",t("set_system"),`
    ${detailRows([
      [t("set_version"),settingsData.version],
      [t("set_server_uptime"),settingsData.server_uptime!=null
        ?fmtUptime(settingsData.server_uptime):null],
      [t("set_access"),location.origin],
      [t("set_timezone"),TIMEZONE_LABELS[timezone]||timezone],
      [t("set_system_timezone"),settingsData.system_timezone],
      [t("hostname_label"),settingsData.hostname]])}
    ${admin?`<div class="settings-row"><div><h4>${t("set_restart")}</h4>
      <p class="muted">${t("set_restart_hint")}</p></div>
      <button class="danger" ${settingsData.restart_available?"":"disabled"}
        data-act="restart-abayos">${t("set_restart")}</button></div>
      ${settingsData.restart_available?"":`<p class="muted">${t("set_restart_unavailable")}</p>`}`:""}`);
  const backup=admin?settingsGroup("archive",t("backup_title"),backupHTML()):"";
  const access=admin?settingsGroup("lock",t("access_title"),accessHTML()):"";
  $("settings-body").innerHTML=display+nodeTime+account+backup+access+system;
  bindWallpaper();bindBackup();bindAccess();
  restoreSettingsForm(snap);
}
async function setLanguage(value){
  const d=await api("/api/settings/preferences",{method:"POST",
    body:JSON.stringify({language:value})});
  lang=value;lsSet(userKey("lang"),lang);
  if(me)me.preferences=d.preferences;
  applyLang();renderAll();renderSettings({preserve:true});
  updateClock();toast(t("set_saved"));
}
async function setMetricsInterval(value){
  const d=await api("/api/settings/preferences",{method:"POST",
    body:JSON.stringify({metrics_interval:value})});
  metricsInterval=value;
  if(me)me.preferences=d.preferences;
  scheduleMetrics(0);
  // Tombol interval diperbarui di tempat agar isian lain utuh (A10).
  document.querySelectorAll('[data-act="set-interval"]').forEach(b=>{
    const sel=parseInt(b.dataset.value,10)===value;
    b.classList.toggle("selected",sel);
    b.setAttribute("aria-pressed",sel?"true":"false");
  });
  toast(t("set_saved"));
}
async function saveNodeName(nodeId){
  const input=document.querySelector(`.node-name-input[data-node-id="${nodeId}"]`);
  const d=await api("/api/settings/node-name",{method:"POST",
    body:JSON.stringify({node_id:nodeId,name:input?input.value:""})});
  toast(t("set_saved"));
  await loadNodes({force:true});
  // Muat ulang daftar node di Pengaturan tanpa menghapus isian lain.
  try{settingsData=await api("/api/settings",{timeout:30000});
    renderSettings({preserve:true})}catch(e){}
  return d;
}
async function saveTimezone(){
  const value=$("set-timezone").value;
  const d=await api("/api/settings/timezone",{method:"POST",
    body:JSON.stringify({timezone:value})});
  timezone=d.timezone;if(settingsData)settingsData.timezone=timezone;
  updateClock();
  // Info Sistem + jam ikut diperbarui, isian lain dipertahankan (A10).
  renderSettings({preserve:true});toast(t("set_saved"));
}
async function changePassword(){
  const status=$("pw-status");status.textContent="";
  const btn=document.querySelector('[data-act="change-password"]');
  if(btn)btn.disabled=true;
  try{
    await api("/api/settings/password",{method:"POST",noAuthRedirect:true,
      body:JSON.stringify({
        current_password:$("pw-current").value,
        new_password:$("pw-new").value})});
    $("pw-current").value="";$("pw-new").value="";
    toast(t("set_password_changed"));
  }catch(e){status.textContent=e.message}
  finally{if(btn)btn.disabled=false}
}
function restartAbayos(){
  showModal(`<h3>${t("set_restart")}</h3><p>${t("set_restart_confirm")}</p>
    <div class="row"><button class="danger" id="restart-go">${t("set_restart")}</button>
    <div class="spacer"></div><button data-act="close-modal">${t("cancel")}</button></div>`);
  $("restart-go").onclick=async()=>{
    $("restart-go").disabled=true;
    try{
      await api("/api/settings/restart",{method:"POST",body:"{}"});
      showModal(`<h3>${t("set_restart")}</h3><p class="muted">${t("set_restarting")}</p>`);
      // Tunggu ABAYOS mati lalu hidup lagi; bila tidak sempat terlihat mati,
      // status yang menjawab setelah beberapa detik tetap dianggap hidup.
      let sawDown=false;
      for(let i=0;i<90;i++){
        await new Promise(r=>setTimeout(r,1000));
        try{
          const r=await fetch("/api/status",{cache:"no-store"});
          if(r.ok&&(sawDown||i>=4)){location.reload();return}
        }catch(e){sawDown=true}
      }
      location.reload();
    }catch(e){toast(e.message);closeModal()}};
}
let modalReturnFocus=null;
function showModal(html,wide){
  const modal=$("modal"),card=$("modal-card");
  if(modal.classList.contains("hidden"))
    modalReturnFocus=document.activeElement;
  card.className="modal-card"+(wide?" wide":"");
  card.innerHTML=html;
  card.setAttribute("role","dialog");
  card.setAttribute("aria-modal","true");
  card.setAttribute("tabindex","-1");
  const heading=card.querySelector("h3,h2");
  if(heading){heading.id="modal-title";
    card.setAttribute("aria-labelledby","modal-title")}
  else card.removeAttribute("aria-labelledby");
  card.querySelectorAll('[id$="-status"]').forEach(el=>
    el.setAttribute("aria-live","polite"));
  modal.classList.remove("hidden");
  const first=card.querySelector(
    "input:not([type=hidden]):not(:disabled),select:not(:disabled),"+
    "textarea:not(:disabled),button:not(:disabled)");
  (first||card).focus({preventScroll:true});
}
function closeModal(skipFocus){
  const modal=$("modal");
  if(modal.classList.contains("hidden"))return;
  modal.classList.add("hidden");
  if(!skipFocus&&modalReturnFocus&&modalReturnFocus.isConnected)
    modalReturnFocus.focus({preventScroll:true});
  modalReturnFocus=null;
}
$("modal").addEventListener("click",e=>{
  if(e.target.id==="modal")closeModal()});
document.addEventListener("keydown",e=>{
  const modal=$("modal");
  if(modal.classList.contains("hidden"))return;
  if(e.key==="Escape"){e.preventDefault();closeModal();return}
  if(e.key!=="Tab")return;
  // Focus trap di dalam modal (A17).
  const focusables=[...$("modal-card").querySelectorAll(
    "a[href],button:not(:disabled),input:not(:disabled),"+
    "select:not(:disabled),textarea:not(:disabled),[tabindex]:not([tabindex='-1'])")]
    .filter(el=>el.offsetParent!==null||el===document.activeElement);
  if(!focusables.length){e.preventDefault();$("modal-card").focus();return}
  const first=focusables[0],last=focusables[focusables.length-1];
  if(e.shiftKey&&document.activeElement===first){
    e.preventDefault();last.focus();
  }else if(!e.shiftKey&&document.activeElement===last){
    e.preventDefault();first.focus();
  }
});

// file manager antar node (admin): panel sumber + panel tujuan satu layar
let fileState=null,fileManagerReady=false;
function defaultFileState(){
  const other=nodes.find(n=>n.id!=="local"&&n.online);
  return {
    src:{node:"local",path:"/DATA",parent:null,items:[],selected:null},
    dst:{node:other?other.id:"local",path:"/DATA",parent:null,items:[]}};
}
async function initFileManager(){
  if(!fileState)fileState=defaultFileState();
  renderFileNodeSelects();
  await Promise.all([loadFilePanel("src",fileState.src.path),
                     loadFilePanel("dst",fileState.dst.path)]);
  fileManagerReady=true;
}
function renderFileNodeSelects(){
  if(!fileState)return;
  for(const side of ["src","dst"]){
    const select=$("file-"+side+"-node");
    select.innerHTML=nodes.map(n=>
      `<option value="${esc(n.id)}"${n.online?"":" disabled"}>${esc(n.name)}${n.online?"":" ("+t("offline")+")"}</option>`
    ).join("");
    select.value=fileState[side].node;
    if(select.value!==fileState[side].node&&nodes.length){
      fileState[side].node=nodes[0].id;select.value=nodes[0].id;
    }
  }
}
async function loadFilePanel(side,path){
  const panel=fileState[side];
  const seq=(panel.seq=(panel.seq||0)+1);
  const nodeAtStart=panel.node;
  try{
    const d=await api("/api/files?node="+encodeURIComponent(nodeAtStart)+
      "&path="+encodeURIComponent(path),{timeout:90000});
    // Respons lama tidak menimpa panel yang sudah pindah node/folder (D02).
    if(seq!==panel.seq||panel.node!==nodeAtStart)return;
    panel.path=d.path;panel.parent=d.parent;panel.items=d.items||[];
    if(side==="src"){currentPath=d.path;
      if(panel.selected&&!panel.items.some(i=>i.path===panel.selected.path))
        panel.selected=null;}
  }catch(e){
    if(seq!==panel.seq||panel.node!==nodeAtStart)return;
    panel.items=[];toast(e.message);
  }
  renderFilePanel(side);
}
function renderFilePanel(side){
  if(!fileState)return;
  const panel=fileState[side];
  $("file-"+side+"-path").textContent=panel.path;
  $("file-"+side+"-up").disabled=!panel.parent;
  const list=$("file-"+side+"-list");
  list.innerHTML=panel.items.map(i=>{
    const selected=side==="src"&&panel.selected&&panel.selected.path===i.path;
    return `<div class="list-item file-item${selected?" selected":""}">
      <span class="file-ico">${svgIcon(i.dir?"folder":"file")}</span>
      <button class="file-name" data-side="${side}" data-path="${esc(i.path)}"
        title="${esc(i.path)}">${esc(i.name)}${i.link?" ↗":""}</button>
      <span class="muted">${i.dir?"":fmtBytes(i.size)}</span>
      ${i.dir?`<button class="file-open" data-side="${side}" data-path="${esc(i.path)}">${t("open")}</button>`:""}
      ${side==="src"&&panel.node==="local"&&!i.dir
        ?`<button class="icon-btn file-download" data-path="${esc(i.path)}"
            title="${t("download")}" aria-label="${t("download")}">${svgIcon("download")}</button>`:""}
    </div>`}).join("")||`<p class="muted">—</p>`;
  list.querySelectorAll(".file-name").forEach(btn=>btn.onclick=()=>{
    if(side!=="src")return;
    const item=panel.items.find(i=>i.path===btn.dataset.path);
    panel.selected=item||null;renderFilePanel("src");
  });
  list.querySelectorAll(".file-open").forEach(btn=>btn.onclick=()=>{
    if(side==="src")panel.selected=null;
    loadFilePanel(side,btn.dataset.path);
  });
  list.querySelectorAll(".file-download").forEach(btn=>btn.onclick=()=>
    window.open("/api/files/download?path="+encodeURIComponent(btn.dataset.path)));
  if(side==="src"){
    $("file-selected").textContent=panel.selected
      ?t("file_selected")+": "+panel.selected.path
      :t("file_none_selected");
  }
}
function renderFileManager(){
  if(!fileState)return;
  renderFileNodeSelects();renderFilePanel("src");renderFilePanel("dst");
}
for(const side of ["src","dst"]){
  $("file-"+side+"-node").onchange=e=>{
    if(!fileState)fileState=defaultFileState();
    fileState[side].node=e.target.value;
    fileState[side].path="/DATA";
    if(side==="src")fileState.src.selected=null;
    loadFilePanel(side,"/DATA");
  };
  $("file-"+side+"-up").onclick=()=>{
    if(fileState&&fileState[side].parent){
      if(side==="src")fileState.src.selected=null;
      loadFilePanel(side,fileState[side].parent);
    }};
}
document.querySelectorAll(".file-root").forEach(btn=>btn.onclick=()=>{
  if(!fileState)fileState=defaultFileState();
  if(btn.dataset.side==="src")fileState.src.selected=null;
  loadFilePanel(btn.dataset.side,btn.dataset.root);
});
$("file-mkdir").onclick=async()=>{
  if(!fileState)await initFileManager();
  const name=prompt(t("new_folder"));if(!name)return;
  try{
    await api("/api/files/mkdir",{method:"POST",body:JSON.stringify({
      node:fileState.dst.node,
      path:fileState.dst.path.replace(/\/$/,"")+"/"+name})});
    loadFilePanel("dst",fileState.dst.path);
  }catch(e){toast(e.message)}};
$("file-copy").onclick=async()=>{
  if(!fileState)await initFileManager();
  const selected=fileState.src.selected;
  if(!selected){toast(t("file_select_item"));return}
  const btn=$("file-copy");btn.disabled=true;
  $("file-result").innerHTML="";
  $("file-status").textContent=t("file_copying");
  $("file-progress").innerHTML=progressHTML({phase:"prepare",percent:0});
  try{
    const d=await api("/api/files/copy",{method:"POST",body:JSON.stringify({
      src_node:fileState.src.node,src_path:selected.path,
      dst_node:fileState.dst.node,dst_dir:fileState.dst.path,
      policy:$("file-policy").value})});
    pollTransferJob(d.job.id,{
      onProgress:p=>{const el=$("file-progress");
        if(el)el.innerHTML=progressHTML(p)},
      onDone:result=>{
        btn.disabled=false;
        $("file-status").textContent=t("file_copy_done");
        const lines=[
          (result.copied||0)+" "+t("file_result_copied"),
          (result.skipped||[]).length
            ?result.skipped.length+" "+t("file_result_skipped")+": "+
              result.skipped.join(", "):"",
          (result.overwritten||[]).length
            ?result.overwritten.length+" "+t("file_result_overwritten")+": "+
              result.overwritten.join(", "):"",
          result.renamed_to
            ?t("file_result_renamed")+" "+result.renamed_to:"",
          (result.skipped_special||[]).length
            ?t("file_special_skipped")+": "+
              result.skipped_special.join(", "):""].filter(Boolean);
        $("file-result").innerHTML=lines.map(line=>
          `<p class="muted" style="word-break:break-all">${esc(line)}</p>`).join("");
        toast(t("file_copy_done"));
        loadFilePanel("dst",fileState.dst.path);
      },
      onError:(err,result)=>{
        btn.disabled=false;
        $("file-status").textContent=err;
        if(result&&result.conflicts&&result.conflicts.length){
          $("file-result").innerHTML=
            `<p class="err">${t("file_conflicts")}:</p>`+
            result.conflicts.map(c=>
              `<p class="muted" style="word-break:break-all">${esc(c)}</p>`).join("");
        }
      }});
  }catch(e){$("file-status").textContent=e.message;btn.disabled=false}};

// users (admin)
const PERMS=["view_dashboard","manage_apps","install_apps","view_logs"];
function adminCount(){return usersCache.filter(u=>u.role==="admin").length}
function renderNewPerms(){
  const checked=new Set([...document.querySelectorAll("#new-perms input:checked")]
    .map(x=>x.value));
  const first=!$("new-perms").children.length;
  $("new-perms").innerHTML=PERMS.map(p=>
    `<label><input type="checkbox" value="${p}" ${
      (first?p==="view_dashboard":checked.has(p))?"checked":""}> ${t("perm_"+p)}</label>`
  ).join("");
}
function renderUsers(){
  const admins=adminCount();
  $("user-list").innerHTML=usersCache.map(u=>{
    const isSelf=me&&u.username===me.username;
    const isLastAdmin=u.role==="admin"&&admins<=1;
    const deleteBtn=isSelf
      ?`<button class="danger" disabled title="${esc(t("self_locked"))}">${t("delete")}</button>`
      :isLastAdmin
        ?`<button class="danger" disabled title="${esc(t("last_admin_locked"))}">${t("delete")}</button>`
        :`<button class="danger" data-act="user-delete" data-username="${esc(u.username)}">${t("delete")}</button>`;
    return `<div class="list-item">
    <b>${esc(u.username)}</b>
    <span class="badge">${esc(t(u.role==="admin"?"admin_role":"user_role"))}</span>
    <span class="muted">${(u.permissions||[]).map(p=>t("perm_"+p)).join(", ")}</span>
    <div class="spacer"></div>
    <button data-act="user-edit" data-username="${esc(u.username)}">${t("edit")}</button>
    ${deleteBtn}
  </div>`}).join("")||`<p class="muted">—</p>`;
  renderNewPerms();
}
let usersSeq=0;
async function loadUsers(){
  const seq=++usersSeq;
  try{
    const d=await api("/api/users",{timeout:30000});
    if(seq!==usersSeq)return;
    usersCache=d.users||[];
    renderUsers();
  }catch(e){
    if(seq!==usersSeq)return;
    $("user-list").innerHTML=
      `<p class="err">${esc(e.message)}</p>
       <button id="users-retry">${t("retry")}</button>`;
    $("users-retry").onclick=loadUsers;
  }
}
function editUserDialog(username){
  const u=usersCache.find(x=>x.username===username);if(!u)return;
  const isSelf=me&&u.username===me.username;
  const isLastAdmin=u.role==="admin"&&adminCount()<=1;
  showModal(`<h3>${t("edit_user")} — ${esc(u.username)}</h3>
    <label for="edit-user-role">${t("role")}</label>
    <select id="edit-user-role" style="width:100%" ${isLastAdmin?"disabled":""}>
      <option value="user" ${u.role==="user"?"selected":""}>${t("user_role")}</option>
      <option value="admin" ${u.role==="admin"?"selected":""}>${t("admin_role")}</option>
    </select>
    ${isLastAdmin?`<p class="muted">${t("last_admin_locked")}</p>`:""}
    ${isSelf?`<p class="muted">${t("self_demote_warn")}</p>`:""}
    <div id="edit-user-perms" style="margin-top:10px">
      ${PERMS.map(p=>`<label style="display:flex;gap:8px;align-items:center">
        <input type="checkbox" value="${p}" ${
          (u.permissions||[]).includes(p)?"checked":""}> ${t("perm_"+p)}</label>`).join("")}
    </div>
    <div class="row" style="margin-top:16px">
      <button class="primary" id="edit-user-save">${t("save")}</button>
      <button data-act="close-modal">${t("cancel")}</button></div>
    <p id="edit-user-status" class="muted" aria-live="polite"></p>
    <h4>${t("reset_password")}</h4>
    <p class="muted">${t("reset_password_hint")}</p>
    <label for="reset-user-pass">${t("set_new_password")}</label>
    <input id="reset-user-pass" type="password" autocomplete="new-password"
      style="width:100%">
    <div class="row" style="margin-top:12px">
      <button class="danger" id="reset-user-go">${t("reset_password")}</button></div>
    <p id="reset-user-status" class="muted" aria-live="polite"></p>`);
  $("edit-user-save").onclick=async()=>{
    const role=$("edit-user-role").value;
    const perms=[...document.querySelectorAll("#edit-user-perms input:checked")]
      .map(x=>x.value);
    if(isLastAdmin&&role!=="admin"){
      $("edit-user-status").textContent=t("last_admin_locked");return;
    }
    $("edit-user-save").disabled=true;
    try{
      await api("/api/users/"+encodeURIComponent(username)+"/permissions",
        {method:"POST",body:JSON.stringify({role,permissions:perms})});
      toast(t("user_saved"));
      if(isSelf&&role!=="admin"){closeModal(true);handleSessionExpired();return}
      closeModal();await loadUsers();
      if(isSelf)await init();
    }catch(e){
      $("edit-user-status").textContent=e.message;
      $("edit-user-status").classList.add("error-text");
      $("edit-user-save").disabled=false;
    }
  };
  $("reset-user-go").onclick=async()=>{
    const input=$("reset-user-pass"),status=$("reset-user-status");
    status.classList.remove("error-text");
    if(input.value.length<8){
      status.textContent=t("err_password_short");
      status.classList.add("error-text");input.focus();return;
    }
    $("reset-user-go").disabled=true;
    try{
      await api("/api/users/"+encodeURIComponent(username)+"/reset-password",
        {method:"POST",body:JSON.stringify({password:input.value})});
      input.value="";
      status.textContent=t("password_reset_done");
      toast(t("password_reset_done"));
    }catch(e){
      status.textContent=e.message;status.classList.add("error-text");
    }finally{$("reset-user-go").disabled=false}
  };
}
async function deleteUser(u){
  if(me&&u===me.username){toast(t("self_locked"));return}
  const target=usersCache.find(x=>x.username===u);
  if(target&&target.role==="admin"&&adminCount()<=1){
    toast(t("last_admin_locked"));return;
  }
  if(!confirm(I18N[lang].confirm_delete_user(u)))return;
  try{
    await api("/api/users/"+encodeURIComponent(u),{method:"DELETE"});
    toast(t("user_saved"));await loadUsers();
  }catch(e){toast(e.message)}
}
$("add-user").onclick=async()=>{
  const btn=$("add-user");if(btn.disabled)return;
  const perms=[...document.querySelectorAll("#new-perms input:checked")]
    .map(x=>x.value);
  btn.disabled=true;
  try{
    await api("/api/users",{method:"POST",body:JSON.stringify({
      username:$("new-user").value.trim(),
      password:$("new-pass").value,
      role:$("new-role").value,permissions:perms})});
    // Form dibersihkan termasuk password (A9).
    $("new-user").value="";$("new-pass").value="";
    $("new-role").value="user";
    document.querySelectorAll("#new-perms input").forEach(x=>
      x.checked=x.value==="view_dashboard");
    toast(t("user_saved"));await loadUsers();
  }catch(e){toast(e.message)}
  finally{btn.disabled=false}
};

// nodes (admin)
$("invite-btn").onclick=async()=>{
  try{const d=await api("/api/nodes/invite",{method:"POST"});
    $("invite-box").innerHTML=`<div class="code-big">${esc(d.code)}</div>
    <p class="muted">${t("invite_hint")} <code>python3 /opt/abayos/abayos.py --agent --controller http://${location.host} --code ${esc(d.code)}</code></p>`;
  }catch(e){toast(e.message)}};
async function loadNodeManage(){
  try{
    const d=await api("/api/nodes/pending",{timeout:30000});
    $("pending-list").innerHTML=d.pending.map(p=>`<div class="list-item">
      <b>${esc(p.name)}</b>
      <span class="muted">${esc(p.hostname||"")}</span><div class="spacer"></div>
      <button class="primary" data-act="pending-act" data-id="${esc(p.id)}" data-arg="approve">${t("approve")}</button>
      <button class="danger" data-act="pending-act" data-id="${esc(p.id)}" data-arg="reject">${t("reject")}</button></div>`).join("")
      ||`<p class="muted">—</p>`;
  }catch(e){
    $("pending-list").innerHTML=`<p class="err">${esc(e.message)}</p>`;
  }
  $("node-manage").innerHTML=nodes.map(n=>`<div class="list-item">
    <span class="dot ${n.online?"":"off"}"></span><b>${esc(displayNodeName(n))}</b>
    ${n.hostname?`<span class="muted">${esc(n.hostname)}</span>`:""}
    ${n.address?`<span class="muted">${esc(n.address)}</span>`:""}
    <span class="muted">${n.online?t("online"):t("offline")}</span><div class="spacer"></div>
    ${n.id!=="local"?`<button class="danger" data-act="node-delete" data-id="${esc(n.id)}" data-name="${esc(displayNodeName(n))}">${t("delete")}</button>`:""}</div>`).join("")
    ||`<p class="muted">${t("loading_data")}</p>`;
}
async function pendingAct(id,act){
  try{
    await api("/api/nodes/pending/"+encodeURIComponent(id)+"/"+act,
      {method:"POST"});
    await loadNodes({force:true});loadNodeManage();
  }catch(e){toast(e.message)}
}
async function deleteNode(id,name){
  if(!confirm(I18N[lang].confirm_delete_node(name||id)))return;
  try{
    await api("/api/nodes/"+encodeURIComponent(id),{method:"DELETE"});
    await loadNodes({force:true});loadNodeManage();
  }catch(e){toast(e.message)}
}

// ---------- HTTPS lokal, Cloudflare Tunnel, PWA (Pengaturan, admin) ----------
let deferredInstall=null;
window.addEventListener("beforeinstallprompt",e=>{
  e.preventDefault();deferredInstall=e;
  const btn=$("pwa-install");if(btn)btn.classList.remove("hidden");
});
window.addEventListener("appinstalled",()=>{
  deferredInstall=null;toast(t("pwa_installed"));
  const btn=$("pwa-install");if(btn)btn.classList.add("hidden");
});
if("serviceWorker" in navigator&&window.isSecureContext){
  navigator.serviceWorker.register("/sw.js").catch(()=>{});
}
function accessHTML(){
  const h=(settingsData&&settingsData.https)||{};
  const cert=h.cert||null;
  const httpsAddr="https://"+location.hostname+":"+(h.port||8443);
  const lanAddr=/^\d+\.\d+\.\d+\.\d+$/.test(location.hostname)
    ?location.host:"<IP-server>"+(location.port?":"+location.port:"");
  const status=h.running
    ?`<span class="badge on">${t("https_on")}</span>
      <a class="https-link" href="${esc(httpsAddr)}" target="_blank" rel="noopener">${esc(httpsAddr)}</a>`
    :`<span class="badge off">${t("https_off")}</span>`+
      (h.enabled&&h.error?` <span class="err">${t("https_error")}: ${esc(h.error)}</span>`:"");
  const certInfo=cert?detailRows([
      [t("https_cert_for"),cert.common_name||"-"],
      [t("https_valid_until"),cert.not_after||"-"],
      [t("https_names"),(cert.san||[]).join(", ")||"-"],
      [t("https_fingerprint"),cert.fingerprint_sha256||"-"]])
    :`<p class="muted">${t("https_cert_none")}</p>`;
  const mainBtn=!cert
    ?`<button class="primary" id="https-main">${svgIcon("lock")}<span>${t("https_generate_enable")}</span></button>`
    :h.enabled
      ?`<button class="primary" id="https-main">${t("https_apply_port")}</button>
        <button class="danger" id="https-disable">${t("https_disable")}</button>`
      :`<button class="primary" id="https-main">${svgIcon("lock")}<span>${t("https_enable")}</span></button>`;
  return `
    <p class="muted">${t("https_hint")}</p>
    <div class="row https-status">${status}</div>
    <div class="settings-row"><div><h4>${t("https_port")}</h4></div>
      <div class="settings-control">
        <input id="https-port" type="number" min="1024" max="65535"
          value="${h.port||8443}" aria-label="${t("https_port")}">
        ${mainBtn}
      </div></div>
    ${cert?`<div class="row"><button id="https-regen">${svgIcon("update")}<span>${t("https_regenerate")}</span></button></div>`:""}
    ${certInfo}
    <div class="warn-box">${svgIcon("alert")}<p>${t("https_selfsigned_warn")}</p></div>
    <p class="muted">${t("https_login_note")}</p>
    <h4>${t("cf_title")}</h4>
    <p class="muted">${t("cf_hint")}</p>
    <ol class="cf-steps">
      <li>${t("cf_step1")}</li>
      <li>${t("cf_step2")}</li>
      <li>${t("cf_step3")} <code>http://${esc(lanAddr)}</code></li>
      <li>${t("cf_step4")}</li>
      <li>${t("cf_step5")}</li>
    </ol>
    <div class="warn-box">${svgIcon("shield")}<p>${t("cf_warn")}</p></div>
    <h4>${t("pwa_title")}</h4>
    <p class="muted">${t("pwa_hint")}</p>
    <div class="row"><button class="primary${deferredInstall?"":" hidden"}"
      id="pwa-install">${svgIcon("phone")}<span>${t("pwa_install")}</span></button></div>`;
}
async function httpsAction(payload){
  const d=await api("/api/settings/https",{method:"POST",
    body:JSON.stringify(payload)});
  if(settingsData)settingsData.https=d.https;
  renderSettings({preserve:true});
  if(d.https&&d.https.enabled&&!d.https.running&&d.https.error){
    toast(t("https_error")+": "+d.https.error);
  }else toast(t("https_saved"));
  return d;
}
function bindAccess(){
  const main=$("https-main");if(!main)return;
  const h=(settingsData&&settingsData.https)||{};
  main.onclick=async()=>{
    const port=parseInt(($("https-port")||{}).value,10);
    main.disabled=true;
    try{
      await httpsAction({enabled:true,port:port,
        generate_cert:!h.cert});
    }catch(e){toast(e.message);main.disabled=false}
  };
  const disable=$("https-disable");
  if(disable)disable.onclick=async()=>{
    disable.disabled=true;
    try{await httpsAction({enabled:false})}
    catch(e){toast(e.message);disable.disabled=false}
  };
  const regen=$("https-regen");
  if(regen)regen.onclick=()=>{
    showModal(`<h3>${t("https_regenerate")}</h3><p>${t("https_regen_confirm")}</p>
      <div class="row"><button class="danger" id="https-regen-go">${t("https_regenerate")}</button>
      <div class="spacer"></div><button data-act="close-modal">${t("cancel")}</button></div>`);
    $("https-regen-go").onclick=async()=>{
      $("https-regen-go").disabled=true;
      try{await httpsAction({generate_cert:true});closeModal()}
      catch(e){toast(e.message);closeModal()}
    };
  };
  const install=$("pwa-install");
  if(install)install.onclick=async()=>{
    if(!deferredInstall)return;
    deferredInstall.prompt();
    try{await deferredInstall.userChoice}catch(e){}
    deferredInstall=null;install.classList.add("hidden");
  };
}

// ---------- terminal web (khusus admin) ----------
// Emulator terminal ringan bawaan (tanpa library): grid sel + scrollback,
// warna ANSI 16/256/truecolor, layar alternatif untuk aplikasi TUI umum.
// Cukup untuk shell sehari-hari; TUI sangat kompleks mungkin tidak sempurna.
const TERM_COLORS=["#1f2937","#ef4444","#22c55e","#eab308","#3b82f6","#d946ef",
  "#06b6d4","#e5e7eb","#6b7280","#f87171","#4ade80","#fde047","#60a5fa",
  "#f0abfc","#67e8f9","#ffffff"];
function termColor256(n){
  if(n<16)return TERM_COLORS[n];
  if(n>=232){const v=8+(n-232)*10;return `rgb(${v},${v},${v})`}
  n-=16;const c=v=>v?55+v*40:0;
  return `rgb(${c(Math.floor(n/36))},${c(Math.floor(n/6)%6)},${c(n%6)})`;
}
function blankCell(){return {ch:" ",fg:null,bg:null,b:0,d:0,i:0,u:0,r:0}}
class TermEmu{
  constructor(cols,rows){
    this.cols=cols;this.rows=rows;
    this.scrollback=[];this.maxScrollback=500;
    this.screen=this.newGrid();this.alt=null;
    this.cx=0;this.cy=0;this.saved={x:0,y:0};
    this.attrs={fg:null,bg:null,b:0,d:0,i:0,u:0,r:0};
    this.top=0;this.bottom=rows-1;
    this.pendingWrap=false;this.cursorVisible=true;
    this.appCursor=false;this.bracketedPaste=false;
    this.state="normal";this.csi="";this.escInter="";
  }
  newGrid(){return Array.from({length:this.rows},
    ()=>Array.from({length:this.cols},blankCell))}
  grid(){return this.alt||this.screen}
  resize(cols,rows){
    if(cols===this.cols&&rows===this.rows)return;
    const fit=grid=>{
      const out=Array.from({length:rows},
        ()=>Array.from({length:cols},blankCell));
      for(let y=0;y<Math.min(rows,grid.length);y++)
        for(let x=0;x<Math.min(cols,grid[y].length);x++)out[y][x]=grid[y][x];
      return out};
    this.screen=fit(this.screen);
    if(this.alt)this.alt=fit(this.alt);
    this.cols=cols;this.rows=rows;
    this.cx=Math.min(this.cx,cols-1);this.cy=Math.min(this.cy,rows-1);
    this.top=0;this.bottom=rows-1;
  }
  reset(){
    this.scrollback=[];this.screen=this.newGrid();this.alt=null;
    this.cx=0;this.cy=0;this.top=0;this.bottom=this.rows-1;
    this.attrs={fg:null,bg:null,b:0,d:0,i:0,u:0,r:0};
    this.pendingWrap=false;this.cursorVisible=true;
  }
  scrollUp(n){
    const g=this.grid();
    for(let k=0;k<n;k++){
      const removed=g.splice(this.top,1)[0];
      if(this.top===0&&!this.alt){
        this.scrollback.push(removed);
        if(this.scrollback.length>this.maxScrollback)this.scrollback.shift();
      }
      g.splice(this.bottom,0,Array.from({length:this.cols},blankCell));
    }
  }
  scrollDown(n){
    const g=this.grid();
    for(let k=0;k<n;k++){
      g.splice(this.bottom,1);
      g.splice(this.top,0,Array.from({length:this.cols},blankCell));
    }
  }
  newline(){
    this.pendingWrap=false;
    if(this.cy===this.bottom)this.scrollUp(1);
    else if(this.cy<this.rows-1)this.cy++;
  }
  putChar(ch){
    if(this.pendingWrap){this.cx=0;this.newline()}
    const g=this.grid();
    if(this.cy>=0&&this.cy<this.rows&&this.cx>=0&&this.cx<this.cols){
      g[this.cy][this.cx]={ch:ch,...this.attrs};
    }
    if(this.cx>=this.cols-1)this.pendingWrap=true;else this.cx++;
  }
  feed(text){
    for(const ch of text){
      const code=ch.codePointAt(0);
      if(this.state==="osc"){
        if(code===7)this.state="normal";
        else if(code===27)this.state="osc-esc";
        continue;
      }
      if(this.state==="osc-esc"){this.state="normal";continue}
      if(this.state==="charset"){this.state="normal";continue}
      if(this.state==="esc"){
        this.state="normal";
        if(ch==="["){this.state="csi";this.csi="";continue}
        if(ch==="]"){this.state="osc";continue}
        if(ch==="("||ch===")"||ch==="#"||ch==="*"){this.state="charset";continue}
        if(ch==="M"){ // reverse index
          if(this.cy===this.top)this.scrollDown(1);
          else if(this.cy>0)this.cy--;
          this.pendingWrap=false;continue}
        if(ch==="D"){this.newline();continue}
        if(ch==="E"){this.cx=0;this.newline();continue}
        if(ch==="7"){this.saved={x:this.cx,y:this.cy};continue}
        if(ch==="8"){this.cx=this.saved.x;this.cy=this.saved.y;
          this.pendingWrap=false;continue}
        if(ch==="c"){this.reset();continue}
        continue;
      }
      if(this.state==="csi"){
        if(code>=0x40&&code<=0x7e){this.handleCsi(this.csi,ch);this.state="normal"}
        else this.csi+=ch;
        continue;
      }
      if(code===27){this.state="esc";continue}
      if(ch==="\n"||ch==="\v"||ch==="\f"){this.newline();continue}
      if(ch==="\r"){this.cx=0;this.pendingWrap=false;continue}
      if(ch==="\b"){this.cx=Math.max(0,this.cx-1);this.pendingWrap=false;continue}
      if(ch==="\t"){
        this.cx=Math.min(this.cols-1,(Math.floor(this.cx/8)+1)*8);
        this.pendingWrap=false;continue}
      if(code<32||code===127)continue;
      this.putChar(ch);
    }
  }
  handleCsi(raw,final){
    const priv=raw.startsWith("?");
    const parts=raw.replace(/^[?>!]/,"").split(";")
      .map(s=>s===""?null:parseInt(s,10));
    const p=(i,def)=>parts[i]==null||isNaN(parts[i])?def:parts[i];
    const n=Math.max(1,p(0,1));
    const g=this.grid();
    this.pendingWrap=false;
    switch(final){
      case "A":this.cy=Math.max(0,this.cy-n);break;
      case "B":case "e":this.cy=Math.min(this.rows-1,this.cy+n);break;
      case "C":case "a":this.cx=Math.min(this.cols-1,this.cx+n);break;
      case "D":this.cx=Math.max(0,this.cx-n);break;
      case "E":this.cy=Math.min(this.rows-1,this.cy+n);this.cx=0;break;
      case "F":this.cy=Math.max(0,this.cy-n);this.cx=0;break;
      case "G":case "`":this.cx=Math.min(this.cols-1,Math.max(0,p(0,1)-1));break;
      case "d":this.cy=Math.min(this.rows-1,Math.max(0,p(0,1)-1));break;
      case "H":case "f":
        this.cy=Math.min(this.rows-1,Math.max(0,p(0,1)-1));
        this.cx=Math.min(this.cols-1,Math.max(0,p(1,1)-1));break;
      case "J":{
        const mode=p(0,0);
        if(mode===0){this.eraseLine(0);
          for(let y=this.cy+1;y<this.rows;y++)g[y]=g[y].map(blankCell)}
        else if(mode===1){this.eraseLine(1);
          for(let y=0;y<this.cy;y++)g[y]=g[y].map(blankCell)}
        else if(mode===2||mode===3){
          for(let y=0;y<this.rows;y++)g[y]=g[y].map(blankCell);
          if(mode===3)this.scrollback=[]}
        break}
      case "K":this.eraseLine(p(0,0));break;
      case "L":if(this.cy>=this.top&&this.cy<=this.bottom){
        for(let k=0;k<n;k++){g.splice(this.bottom,1);
          g.splice(this.cy,0,Array.from({length:this.cols},blankCell))}}break;
      case "M":if(this.cy>=this.top&&this.cy<=this.bottom){
        for(let k=0;k<n;k++){g.splice(this.cy,1);
          g.splice(this.bottom,0,Array.from({length:this.cols},blankCell))}}break;
      case "P":{const line=g[this.cy];line.splice(this.cx,n);
        while(line.length<this.cols)line.push(blankCell());break}
      case "@":{const line=g[this.cy];
        for(let k=0;k<n;k++)line.splice(this.cx,0,blankCell());
        line.length=this.cols;break}
      case "X":for(let x=this.cx;x<Math.min(this.cols,this.cx+n);x++)
        g[this.cy][x]=blankCell();break;
      case "S":this.scrollUp(n);break;
      case "T":this.scrollDown(n);break;
      case "r":this.top=Math.max(0,p(0,1)-1);
        this.bottom=Math.min(this.rows-1,p(1,this.rows)-1);
        if(this.bottom<this.top){this.top=0;this.bottom=this.rows-1}
        this.cx=0;this.cy=0;break;
      case "s":this.saved={x:this.cx,y:this.cy};break;
      case "u":this.cx=this.saved.x;this.cy=this.saved.y;break;
      case "m":this.handleSgr(parts);break;
      case "h":case "l":{
        const on=final==="h";
        parts.forEach(v=>{
          if(priv&&v===25)this.cursorVisible=on;
          if(priv&&v===1)this.appCursor=on;
          if(priv&&v===2004)this.bracketedPaste=on;
          if(priv&&(v===1049||v===47||v===1047)){
            if(on&&!this.alt){this.alt=this.newGrid();
              this.saved={x:this.cx,y:this.cy};this.cx=0;this.cy=0}
            if(!on&&this.alt){this.alt=null;
              this.cx=this.saved.x;this.cy=this.saved.y}
          }
        });break}
      default:break;
    }
  }
  eraseLine(mode){
    const line=this.grid()[this.cy];
    if(mode===0)for(let x=this.cx;x<this.cols;x++)line[x]=blankCell();
    else if(mode===1)for(let x=0;x<=this.cx;x++)line[x]=blankCell();
    else for(let x=0;x<this.cols;x++)line[x]=blankCell();
  }
  handleSgr(parts){
    if(!parts.length||parts[0]==null)parts=[0];
    for(let i=0;i<parts.length;i++){
      const v=parts[i]==null?0:parts[i];
      if(v===0)this.attrs={fg:null,bg:null,b:0,d:0,i:0,u:0,r:0};
      else if(v===1)this.attrs.b=1;
      else if(v===2)this.attrs.d=1;
      else if(v===3)this.attrs.i=1;
      else if(v===4)this.attrs.u=1;
      else if(v===7)this.attrs.r=1;
      else if(v===22){this.attrs.b=0;this.attrs.d=0}
      else if(v===23)this.attrs.i=0;
      else if(v===24)this.attrs.u=0;
      else if(v===27)this.attrs.r=0;
      else if(v>=30&&v<=37)this.attrs.fg=TERM_COLORS[v-30];
      else if(v===39)this.attrs.fg=null;
      else if(v>=40&&v<=47)this.attrs.bg=TERM_COLORS[v-40];
      else if(v===49)this.attrs.bg=null;
      else if(v>=90&&v<=97)this.attrs.fg=TERM_COLORS[v-90+8];
      else if(v>=100&&v<=107)this.attrs.bg=TERM_COLORS[v-100+8];
      else if((v===38||v===48)&&parts[i+1]===5&&parts[i+2]!=null){
        this.attrs[v===38?"fg":"bg"]=termColor256(parts[i+2]);i+=2}
      else if((v===38||v===48)&&parts[i+1]===2&&parts[i+4]!=null){
        this.attrs[v===38?"fg":"bg"]=
          `rgb(${parts[i+2]},${parts[i+3]},${parts[i+4]})`;i+=4}
    }
  }
  cellStyle(cell,isCursor){
    let fg=cell.fg||"#e5e7eb",bg=cell.bg;
    if(cell.r){const tmp=fg;fg=bg||"#0b1220";bg=tmp}
    if(isCursor){const tmp=fg;fg="#0b1220";bg="#4ade80"}
    let style="color:"+fg;
    if(bg)style+=";background:"+bg;
    if(cell.b)style+=";font-weight:700";
    if(cell.d)style+=";opacity:.65";
    if(cell.i)style+=";font-style:italic";
    if(cell.u)style+=";text-decoration:underline";
    return style;
  }
  lineHTML(line,cursorX){
    let end=line.length;
    while(end>0&&line[end-1].ch===" "&&!line[end-1].bg&&end-1!==cursorX)end--;
    let html="",curStyle=null,buf="";
    const flush=()=>{if(buf){html+=curStyle===null?esc(buf)
      :`<span style="${curStyle}">${esc(buf)}</span>`;buf=""}};
    for(let x=0;x<end;x++){
      const cell=line[x];
      const style=this.cellStyle(cell,x===cursorX&&this.cursorVisible);
      if(style!==curStyle){flush();curStyle=style}
      buf+=cell.ch;
    }
    flush();
    return html||" ";
  }
  renderHTML(){
    const lines=[];
    if(!this.alt)for(const line of this.scrollback)lines.push(this.lineHTML(line,-1));
    const g=this.grid();
    for(let y=0;y<this.rows;y++)
      lines.push(this.lineHTML(g[y],y===this.cy?this.cx:-1));
    return lines.join("\n");
  }
}
let termWS=null,termEmu=null,termBuilt=false,termCtrlLatch=false;
let termStatusKey="term_disconnected",termStatusText="";
let termRenderQueued=false,termDecoder=null;
function renderTerminalView(){
  if(!termBuilt)buildTerminalDOM();
  updateTerminalLabels();
  fitTerminal();
  renderTerminalScreen(true);
}
function buildTerminalDOM(){
  termBuilt=true;
  termEmu=new TermEmu(80,24);
  $("terminal-body").innerHTML=`
    <div class="warn-box term-warn">${svgIcon("alert")}<div>
      <b id="term-warn-title"></b><p id="term-warn-text"></p>
      <p id="term-warn-http" class="${location.protocol==="https:"?"hidden":""}"></p>
    </div></div>
    <div class="row term-bar">
      <button class="primary" id="term-open">${svgIcon("terminal")}<span></span></button>
      <button id="term-close" class="danger hidden"></button>
      <button id="term-clear"></button>
      <span id="term-status" class="muted"></span>
    </div>
    <div id="term-screen" class="term-screen">
      <pre id="term-output" aria-label="Terminal"></pre>
      <textarea id="term-input" rows="1" autocomplete="off" autocorrect="off"
        autocapitalize="off" spellcheck="false" aria-label="Terminal input"></textarea>
    </div>
    <div class="term-keys" id="term-keys"></div>
    <p class="muted" id="term-hint"></p>`;
  const keys=[["Esc","\x1b"],["Tab","\t"],["Ctrl",null],["^C","\x03"],
    ["←","\x1b[D"],["↑","\x1b[A"],["↓","\x1b[B"],["→","\x1b[C"],
    ["|","|"],["/","/"],["~","~"],["-","-"],["Home","\x1b[H"],["End","\x1b[F"]];
  $("term-keys").innerHTML=keys.map((k,i)=>
    `<button type="button" data-term-key="${i}">${k[0]}</button>`).join("");
  $("term-keys").querySelectorAll("button").forEach(btn=>{
    btn.addEventListener("mousedown",e=>e.preventDefault());
    btn.onclick=()=>{
      const k=keys[parseInt(btn.dataset.termKey,10)];
      if(k[1]===null){
        termCtrlLatch=!termCtrlLatch;
        btn.classList.toggle("selected",termCtrlLatch);
        btn.setAttribute("aria-pressed",termCtrlLatch?"true":"false");
      }else sendTerminal(k[1]);
      focusTerminalInput();
    };
  });
  $("term-open").onclick=()=>connectTerminal().catch(e=>{
    setTermStatus("term_disconnected",t("term_failed")+": "+e.message)});
  $("term-close").onclick=()=>closeTerminal();
  $("term-clear").onclick=()=>{sendTerminal("\x0c");focusTerminalInput()};
  $("term-screen").addEventListener("click",()=>{
    if(!window.getSelection()||!String(window.getSelection()))
      focusTerminalInput();
  });
  const input=$("term-input");
  input.addEventListener("keydown",termKeyDown);
  input.addEventListener("input",()=>{
    const value=input.value;input.value="";
    if(value)sendTerminalText(value);
  });
  input.addEventListener("paste",e=>{
    e.preventDefault();
    const text=(e.clipboardData||window.clipboardData).getData("text");
    if(text)sendTerminalText(text,true);
  });
  window.addEventListener("resize",()=>{
    if(currentView==="terminal")fitTerminal();
  });
}
function updateTerminalLabels(){
  if(!termBuilt)return;
  $("term-warn-title").textContent=t("term_warn_title");
  $("term-warn-text").textContent=t("term_warn");
  $("term-warn-http").textContent=t("term_warn_http");
  $("term-open").querySelector("span").textContent=t("term_open");
  $("term-close").textContent=t("term_close");
  $("term-clear").textContent=t("term_clear");
  $("term-hint").textContent=t("term_hint");
  $("term-status").textContent=termStatusText||t(termStatusKey);
}
function setTermStatus(key,text){
  termStatusKey=key;termStatusText=text||"";
  if(termBuilt)$("term-status").textContent=termStatusText||t(termStatusKey);
  const connected=key==="term_connected"||key==="term_connecting";
  if(termBuilt){
    $("term-open").classList.toggle("hidden",connected);
    $("term-close").classList.toggle("hidden",!connected);
  }
}
function focusTerminalInput(){
  const input=$("term-input");if(input)input.focus({preventScroll:true});
}
function measureTerminal(){
  const screen=$("term-screen"),output=$("term-output");
  if(!screen||!output)return null;
  const probe=document.createElement("span");
  probe.textContent="MMMMMMMMMM";
  probe.style.cssText="position:absolute;visibility:hidden;white-space:pre";
  output.appendChild(probe);
  const charW=probe.getBoundingClientRect().width/10;
  probe.remove();
  const style=getComputedStyle(output);
  const lineH=parseFloat(style.lineHeight)||16;
  const cols=Math.max(20,Math.floor((screen.clientWidth-18)/charW));
  const rows=Math.max(8,Math.floor((screen.clientHeight-14)/lineH));
  return {cols:Math.min(300,cols),rows:Math.min(120,rows)};
}
function fitTerminal(){
  if(!termBuilt||!termEmu)return;
  const size=measureTerminal();if(!size)return;
  if(size.cols!==termEmu.cols||size.rows!==termEmu.rows){
    termEmu.resize(size.cols,size.rows);
    if(termWS&&termWS.readyState===WebSocket.OPEN)
      termWS.send(JSON.stringify({t:"r",c:size.cols,r:size.rows}));
    renderTerminalScreen(true);
  }
}
function renderTerminalScreen(force){
  if(!termBuilt||!termEmu)return;
  if(currentView!=="terminal"&&!force)return;
  if(termRenderQueued&&!force)return;
  termRenderQueued=true;
  requestAnimationFrame(()=>{
    setTimeout(()=>{
      termRenderQueued=false;
      const screen=$("term-screen"),output=$("term-output");
      if(!screen||!output)return;
      const nearBottom=screen.scrollHeight-screen.scrollTop
        -screen.clientHeight<60;
      output.innerHTML=termEmu.renderHTML();
      if(nearBottom)screen.scrollTop=screen.scrollHeight;
    },30);
  });
}
const TERM_MAX_BYTES=60000; // di bawah batas server 64 KiB (C8)
function sendTerminal(data){
  if(!termWS||termWS.readyState!==WebSocket.OPEN){
    if(data)setTermStatus("term_disconnected",t("term_session_error"));
    return;
  }
  // Paste besar dipecah per potongan UTF-8 <64KiB agar sesi tidak putus.
  const encoder=new TextEncoder();
  let chunk="",bytes=0;
  const flush=()=>{
    if(chunk)termWS.send(JSON.stringify({t:"i",d:chunk}));
    chunk="";bytes=0;
  };
  for(const ch of String(data)){
    const n=encoder.encode(ch).length;
    // JSON escaping bisa menggandakan sebagian karakter; beri margin.
    if(bytes+n*2>TERM_MAX_BYTES&&chunk)flush();
    chunk+=ch;bytes+=n*2;
  }
  flush();
}
function sendTerminalText(text,isPaste){
  if(termCtrlLatch&&text.length===1){
    termCtrlLatch=false;
    document.querySelectorAll("#term-keys button.selected")
      .forEach(b=>b.classList.remove("selected"));
    const code=text.toUpperCase().charCodeAt(0);
    if(code>=64&&code<=95){sendTerminal(String.fromCharCode(code-64));return}
  }
  if(isPaste&&termEmu&&termEmu.bracketedPaste)
    text="\x1b[200~"+text+"\x1b[201~";
  sendTerminal(text);
}
function termKeyDown(e){
  const app=termEmu&&termEmu.appCursor;
  const seq={
    Enter:"\r",Backspace:"\x7f",Tab:"\t",Escape:"\x1b",
    ArrowUp:app?"\x1bOA":"\x1b[A",ArrowDown:app?"\x1bOB":"\x1b[B",
    ArrowRight:app?"\x1bOC":"\x1b[C",ArrowLeft:app?"\x1bOD":"\x1b[D",
    Home:app?"\x1bOH":"\x1b[H",End:app?"\x1bOF":"\x1b[F",
    PageUp:"\x1b[5~",PageDown:"\x1b[6~",Delete:"\x1b[3~",Insert:"\x1b[2~",
    F1:"\x1bOP",F2:"\x1bOQ",F3:"\x1bOR",F4:"\x1bOS",F5:"\x1b[15~",
    F6:"\x1b[17~",F7:"\x1b[18~",F8:"\x1b[19~",F9:"\x1b[20~",
    F10:"\x1b[21~",F11:"\x1b[23~",F12:"\x1b[24~"};
  if(e.ctrlKey&&!e.altKey&&e.key.length===1){
    const code=e.key.toUpperCase().charCodeAt(0);
    if(code>=64&&code<=95){
      // Ctrl+C menyalin teks terpilih bila ada, selain itu SIGINT.
      if(e.key.toLowerCase()==="c"&&window.getSelection()
          &&String(window.getSelection()))return;
      if(e.key.toLowerCase()==="v")return; // paste ditangani event paste
      e.preventDefault();
      sendTerminal(String.fromCharCode(code-64));
      return;
    }
  }
  if(seq[e.key]){e.preventDefault();sendTerminal(seq[e.key]);return}
  if(e.altKey&&e.key.length===1){
    e.preventDefault();sendTerminal("\x1b"+e.key);return}
  // Karakter biasa masuk lewat event input pada textarea.
}
async function connectTerminal(){
  if(termWS&&(termWS.readyState===WebSocket.OPEN
      ||termWS.readyState===WebSocket.CONNECTING))return;
  setTermStatus("term_connecting");
  const d=await api("/api/terminal/ticket",{method:"POST",body:"{}"});
  const proto=location.protocol==="https:"?"wss://":"ws://";
  const ws=new WebSocket(proto+location.host
    +"/api/terminal/ws?ticket="+encodeURIComponent(d.ticket));
  termWS=ws;ws.binaryType="arraybuffer";
  termDecoder=new TextDecoder("utf-8");
  ws.onopen=()=>{
    setTermStatus("term_connected");
    fitTerminal();
    if(termEmu)ws.send(JSON.stringify(
      {t:"r",c:termEmu.cols,r:termEmu.rows}));
    focusTerminalInput();
  };
  ws.onmessage=event=>{
    if(event.data instanceof ArrayBuffer){
      termEmu.feed(termDecoder.decode(event.data,{stream:true}));
      renderTerminalScreen();
      return;
    }
    try{
      const msg=JSON.parse(event.data);
      if(msg.t==="exit")
        setTermStatus("term_disconnected",t("term_exit")(msg.code));
      else if(msg.t==="timeout"&&msg.kind==="idle")
        setTermStatus("term_disconnected",
          t("term_timeout_idle")(Math.round(msg.seconds/60)));
      else if(msg.t==="timeout")
        setTermStatus("term_disconnected",
          t("term_timeout_max")(Math.round(msg.seconds/3600)));
      else if(msg.t==="error"&&msg.fatal===false){
        // Pesan ditolak (mis. paste >64 KiB) tetapi sesi tetap hidup.
        const text=msg.code==="message_too_large"
          ?t("term_message_too_large"):(msg.error||t("term_failed"));
        setTermStatus("term_connected",text);toast(text);
      }
      else if(msg.t==="error"){
        const text=translateErrorText(msg.error||"")||t("term_failed");
        setTermStatus("term_disconnected",text);toast(text);
      }
    }catch(e){}
  };
  ws.onclose=()=>{
    const wasActive=termStatusKey==="term_connected"||
      termStatusKey==="term_connecting";
    if(termWS===ws)termWS=null;
    if(wasActive){
      setTermStatus("term_disconnected",t("term_session_error"));
      toast(t("term_session_error"));
    }else setTermStatus(termStatusKey,termStatusText);
  };
  ws.onerror=()=>{
    setTermStatus("term_disconnected",t("term_session_error"));
  };
}
function closeTerminal(){
  setTermStatus("term_disconnected");
  if(termWS){const ws=termWS;termWS=null;try{ws.close()}catch(e){}}
}

function renderAll(){
  if(!me)return;
  renderNodes();renderApps();renderStore();
  if(fileState)renderFileManager();
  if(usersCache.length)renderUsers();else renderNewPerms();
  if(currentView==="nodes")loadNodeManage();
  if(currentView==="network"){if(netNodeId&&netStatus)renderNetwork();
    else if(netNodes)renderNetNodes()}
  if(termBuilt){updateTerminalLabels();renderTerminalScreen(true)}
}
init();


// ---------- Jaringan (LAN/Wi-Fi, khusus admin) ----------
// Satu menu, fokus menghubungkan Wi-Fi. Status LAN/Wi-Fi diringkas
// jadi dua baris; detail teknis, AP, dan aksi jarang dipakai dilipat.
let netStatus=null,netBusy=false,netTab="wifi",netNetworks=null,netSelected=null,
    netScanErr="",netFormErr="",netFormMsg="",netConnecting=false,
    netNodes=null,netNodeId=null,netApForm=null,netSeq=0,netGlobalErr="",
    netMoreOpen=false,netPassValue="",netManual={ssid:"",password:""};
function netRow(k,v){return `<div class="row"><span class="k">${esc(k)}</span><span>${esc(v==null||v===""?"-":v)}</span></div>`}
function netDot(on){return `<span class="net-dot ${on?"on":"off"}" aria-hidden="true"></span>`}
function netSignalIcon(signal){
  const bars=signal>=75?4:signal>=50?3:signal>=25?2:1;
  let paths="";
  for(let i=0;i<4;i++){const h=5+i*4,x=3+i*5;
    paths+=`<path d="M${x} 20v-${h}" opacity="${i<bars?1:.25}"/>`}
  return `<svg class="ic net-signal" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" aria-hidden="true">${paths}</svg>`;
}
async function loadNetwork(resetNode){
  const body=$("network-body");if(!body)return;
  if(!me||me.role!=="admin"){body.innerHTML=`<p class="muted">${esc(t("net_admin_only"))}</p>`;return}
  // Menu dibuka: pilih node dulu, baru atur LAN/Wi-Fi/Hotspot node itu.
  // Nomor urut mencegah respons lama menimpa pilihan node yang baru.
  const seq=++netSeq;
  if(resetNode!==false){netNodeId=null;netStatus=null;netNetworks=null;
    netSelected=null;netTab="wifi";netFormErr="";netFormMsg="";netApForm=null;
    netGlobalErr="";netScanErr="";netPassValue=""}
  const nodeId=netNodeId;
  body.innerHTML=`<p class="muted">${esc(t("net_loading"))}</p>`;
  try{
    if(!nodeId){
      const d=await api("/api/network/nodes",{timeout:60000});
      if(seq!==netSeq)return;
      netNodes=d.nodes||[];renderNetNodes();return;
    }
    const st=await api("/api/network?node="+encodeURIComponent(nodeId),
      {timeout:90000});
    if(seq!==netSeq||netNodeId!==nodeId)return;
    netStatus=st;renderNetwork();
    if(netNetworks===null&&netStatus.wifi_radio&&!(netStatus.ap&&netStatus.ap.active))netScan();
  }catch(e){
    if(seq!==netSeq)return;
    body.innerHTML=`<div class="net-wrap">`
      +(netNodeId?`<button id="net-back" class="ghost small net-back">${svgIcon("chevL")}${esc(t("net_change_node"))}</button>`:"")
      +`<p class="err" role="alert">${esc(e.message)}</p>`
      +`<button id="net-retry" class="ghost small">${esc(t("net_retry"))}</button></div>`;
    const back=$("net-back");
    if(back)back.onclick=()=>loadNetwork();
    $("net-retry").onclick=()=>loadNetwork(netNodeId?false:true);
  }
}
function netNodeSummary(n){
  if(!n.online)return t("net_node_offline");
  const sm=n.summary,parts=[];
  if(n.role==="controller")parts.push(t("net_node_main"));
  if(sm){
    if(sm.lan_connected&&sm.lan_ip)parts.push("LAN "+sm.lan_ip);
    if(sm.ap_active)parts.push(t("net_tab_hotspot")+(sm.ap_ssid?" "+sm.ap_ssid:""));
    else if(sm.wifi_connected&&sm.wifi_ssid)parts.push("Wi-Fi "+sm.wifi_ssid);
    else if(sm.wifi_radio===false)parts.push(t("net_radio_off"));
  }else if(n.address)parts.push(n.address);
  if(n.summary_error)parts.push(t("net_summary_error"));
  return parts.join(" · ")||t("online");
}
function renderNetNodes(){
  const body=$("network-body");if(!body)return;
  let html=`<div class="net-wrap"><div class="net-card net-wifi-card">`
    +`<div class="net-card-head"><h3>${esc(t("net_choose_node"))}</h3>`
    +`<button id="net-nodes-refresh" class="ghost small">${svgIcon("update")}${esc(t("net_refresh"))}</button></div>`
    +`<p class="muted">${esc(t("net_choose_node_hint"))}</p><div class="net-list">`;
  html+=(netNodes||[]).map(n=>
    `<button class="net-item" data-net-node="${esc(n.id)}" ${n.online?"":"disabled"}>`
    +svgIcon("server")
    +`<span class="net-item-main"><b>${esc(n.name||n.id)}</b>`
    +`<span class="muted">${esc(netNodeSummary(n))}</span></span>`
    +`<span class="badge ${n.online?"on":"off"}">${esc(t(n.online?"online":"offline"))}</span>`
    +`</button>`).join("");
  html+=`</div></div></div>`;
  body.innerHTML=html;
  $("net-nodes-refresh").onclick=()=>loadNetwork();
  body.querySelectorAll("[data-net-node]").forEach(b=>b.onclick=()=>{
    netNodeId=b.dataset.netNode;netStatus=null;netNetworks=null;
    netSelected=null;netTab="wifi";netFormErr="";netFormMsg="";netApForm=null;
    loadNetwork(false)});
}
function renderNetwork(){
  const body=$("network-body");if(!body||!netStatus)return;
  const lan=netStatus.lan,wifi=netStatus.wifi,primary=netStatus.primary,
        radio=netStatus.wifi_radio,ap=netStatus.ap,inet=netStatus.internet;
  const ipOnly=v=>v?String(v).split("/")[0]:null;
  const nodeMeta=netStatus.node||(netNodes||[]).find(n=>n.id===netNodeId)||{};
  let html=`<div class="net-wrap" aria-busy="${netBusy}">`;
  html+=`<div class="net-detail-head"><button id="net-back" class="ghost small net-back" ${netBusy?"disabled":""}>${svgIcon("chevL")}${esc(t("net_change_node"))}</button>`
    +`<b>${esc(nodeMeta.name||netNodeId||"")}</b>`
    +`<button id="net-refresh-top" class="ghost small" ${netBusy?"disabled":""}>${svgIcon("update")}${esc(t("net_refresh"))}</button></div>`
    +(netGlobalErr?`<p class="err" role="alert">${esc(netGlobalErr)}</p>`:"");
  // Ringkasan dua baris: LAN lalu Wi-Fi.
  html+=`<div class="net-summary">`;
  if(lan)html+=`<div class="net-line">${netDot(lan.connected)}<div class="net-line-main"><b>${esc(t("net_lan"))}</b><span class="muted">${esc(lan.connected?(ipOnly(lan.ip)||t("net_connected")):t("net_disconnected"))}</span></div>`
    +(primary===lan.device?`<span class="badge on">${esc(t("net_primary"))}</span>`:"")+`</div>`;
  if(wifi)html+=`<div class="net-line">${netDot(wifi.connected)}<div class="net-line-main"><b>${esc(wifi.ssid||t("net_wifi"))}</b><span class="muted">${esc(wifi.connected?(ipOnly(wifi.ip)||t("net_connected"))+(wifi.signal_dbm!=null?" · "+wifi.signal_dbm+" dBm":""):t(radio?"net_disconnected":"net_radio_off"))}</span></div>`
    +(primary===wifi.device?`<span class="badge on">${esc(t("net_primary"))}</span>`:"")+`</div>`;
  html+=`</div>`;
  // Dua tab di dalam menu yang sama: Wi-Fi dan Hotspot terpisah.
  html+=`<div class="net-tabs" role="tablist">`
    +`<button role="tab" id="net-tab-wifi" aria-controls="net-panel" aria-selected="${netTab==="wifi"}" class="net-tab${netTab==="wifi"?" active":""}" data-net-tab="wifi" ${netBusy?"disabled":""}>${esc(t("net_tab_wifi"))}</button>`
    +`<button role="tab" id="net-tab-hotspot" aria-controls="net-panel" aria-selected="${netTab==="hotspot"}" class="net-tab${netTab==="hotspot"?" active":""}" data-net-tab="hotspot" ${netBusy?"disabled":""}>${esc(t("net_tab_hotspot"))}</button></div>`
    +`<div id="net-panel" role="tabpanel" aria-labelledby="net-tab-${netTab}">`;
  if(netTab==="hotspot"){
    if(!netApForm)netApForm={ssid:(ap&&ap.ssid)||"",
      security:(ap&&ap.security)||"wpa2",password:""};
    html+=`<div class="net-card"><div class="net-card-head"><h3>${esc(ap&&ap.ssid?ap.ssid:t("net_tab_hotspot"))}</h3>`
      +`<span class="badge ${ap&&ap.active?"on":"off"}">${esc(t(ap&&ap.active?"net_running":"net_not_running"))}</span></div>`
      +`<p class="muted">${esc(t("net_hotspot_hint"))}</p>`
      +`<p class="muted">${esc(t("net_ap_hint"))}</p>`
      +(ap&&ap.available?
        `<div class="net-connect-form net-ap-form">`
        +`<label for="net-ap-ssid">${esc(t("net_ap_name"))}</label>`
        +`<input id="net-ap-ssid" type="text" autocomplete="off" value="${esc(netApForm.ssid)}">`
        +`<label for="net-ap-security">${esc(t("net_ap_security"))}</label>`
        +`<select id="net-ap-security">`
        +`<option value="wpa2" ${netApForm.security==="wpa2"?"selected":""}>${esc(t("net_ap_wpa2"))}</option>`
        +`<option value="open" ${netApForm.security==="open"?"selected":""}>${esc(t("net_ap_open"))}</option></select>`
        +(netApForm.security==="wpa2"
          ?`<label for="net-ap-pass">${esc(t("net_ap_password"))}</label>`
           +`<input id="net-ap-pass" type="password" autocomplete="new-password" maxlength="63" value="${esc(netApForm.password)}" placeholder="${esc(ap.has_password?t("net_ap_password_keep"):"")}">`
          :"")
        +(netFormErr?`<p class="err" role="alert">${esc(netFormErr)}</p>`:"")
        +`<button id="net-ap-save" class="ghost" ${netBusy?"disabled":""}>${esc(t("net_ap_save"))}</button>`
        +`<button id="net-ap" class="primary" ${netBusy?"disabled":""}>${esc(t(ap.active?"net_ap_off":"net_ap_on"))}</button></div>`
        :`<p class="muted">${esc(t("net_ap_unavailable"))}</p>`)
      +`</div></div></div>`;
    body.innerHTML=html;
    $("net-back").onclick=()=>loadNetwork();
    $("net-refresh-top").onclick=()=>loadNetwork(false);
    body.querySelectorAll("[data-net-tab]").forEach(b=>{b.onclick=()=>{netTab=b.dataset.netTab;renderNetwork()};
      b.onkeydown=e=>{if(e.key==="ArrowRight"||e.key==="ArrowLeft"){e.preventDefault();
        netTab=netTab==="wifi"?"hotspot":"wifi";renderNetwork();
        const el=$("net-tab-"+netTab);if(el)el.focus()}}});
    const apBtn=$("net-ap");
    if(apBtn)apBtn.onclick=netApToggle;
    const ssidEl=$("net-ap-ssid"),secEl=$("net-ap-security"),passEl=$("net-ap-pass");
    if(ssidEl)ssidEl.oninput=()=>{netApForm.ssid=ssidEl.value};
    if(secEl)secEl.onchange=()=>{netApForm.security=secEl.value;netApForm.password="";renderNetwork()};
    if(passEl)passEl.oninput=()=>{netApForm.password=passEl.value};
    const saveBtn=$("net-ap-save");
    if(saveBtn)saveBtn.onclick=netApSave;
    return;
  }
  // Fokus utama: daftar Wi-Fi untuk dihubungkan.
  html+=`<div class="net-card net-wifi-card"><div class="net-card-head"><h3>${esc(t("net_choose_wifi"))}</h3>`
    +`<button id="net-scan" class="ghost small" ${netBusy||!radio||(ap&&ap.active)?"disabled":""}>${svgIcon("update")}${esc(t(netNetworks===null?"net_scan":"net_rescan"))}</button></div>`;
  if(ap&&ap.active){
    html+=`<p class="muted">${esc(t("net_ap_active_note"))}</p>`;
  }else if(!radio){
    html+=`<p class="muted">${esc(t("net_radio_off"))}.</p>`
      +`<button id="net-radio-on" class="primary" ${netBusy?"disabled":""}>${esc(t("net_turn_on"))}</button>`;
  }else if(netNetworks===null){
    html+=`<p class="muted">${esc(t("net_scanning"))}</p>`;
  }else if(!netNetworks.length){
    if(netScanErr)html+=`<p class="err" role="alert">${esc(netScanErr)}</p>`;
    html+=`<p class="muted">${esc(t("net_scan_empty"))}</p>`;
  }else{
    if(netScanErr)html+=`<p class="err" role="alert">${esc(netScanErr)}</p>`;
    html+=`<div class="net-list">`+netNetworks.map(n=>{
      const key=n.ssid+"\n"+(n.security||"");
      const sel=netSelected===key;
      let item=`<button class="net-item${sel?" selected":""}" data-ssid="${esc(n.ssid)}" data-key="${esc(key)}" aria-expanded="${sel}" ${netBusy?"disabled":""}>`
        +netSignalIcon(n.signal)
        +`<span class="net-item-main"><b>${esc(n.ssid)}</b><span class="muted">${esc(n.in_use?t("net_in_use"):(n.security||t("net_open")))}</span></span>`
        +(n.in_use?svgIcon("check"):n.security?svgIcon("lock"):"")
        +`</button>`;
      if(sel){
        item+=`<div class="net-connect-form">`
          +(n.security?`<label for="net-pass">${esc(t("net_wifi_password"))}</label>`
            +`<input id="net-pass" type="password" autocomplete="new-password" maxlength="64" value="${esc(netPassValue)}" placeholder="${esc(t("net_password_placeholder"))}">`
            +`<p class="muted net-hint">${esc(t("net_password_hint_short"))}</p>`:"")
          +(netFormErr?`<p class="err" role="alert">${esc(netFormErr)}</p>`:"")
          +(netFormMsg?`<p class="net-msg" role="status">${esc(netFormMsg)}</p>`:"")
          +`<button id="net-connect" class="primary" ${netBusy?"disabled":""}>${esc(t(netConnecting?"net_connecting":"net_connect"))}</button></div>`;
      }
      return item}).join("")+`</div>`;
  }
  html+=`</div>`;
  if(radio&&!(ap&&ap.active)){
    html+=`<details class="net-more" ${netManual.ssid?"open":""}><summary>${esc(t("net_manual"))}</summary>`
      +`<div class="net-connect-form net-ap-form"><p class="muted net-hint">${esc(t("net_manual_hint"))}</p>`
      +`<label for="net-manual-ssid">${esc(t("net_ssid"))}</label>`
      +`<input id="net-manual-ssid" type="text" autocomplete="off" value="${esc(netManual.ssid)}">`
      +`<label for="net-manual-pass">${esc(t("net_wifi_password"))}</label>`
      +`<input id="net-manual-pass" type="password" autocomplete="new-password" maxlength="64" value="${esc(netManual.password)}" placeholder="${esc(t("net_password_placeholder"))}">`
      +(netFormErr?`<p class="err" role="alert">${esc(netFormErr)}</p>`:"")
      +`<button id="net-manual-connect" class="primary" ${netBusy?"disabled":""}>${esc(t(netConnecting?"net_connecting":"net_connect"))}</button></div></details>`;
  }
  // Sisanya dilipat: detail teknis, AP, aksi jarang dipakai.
  html+=`<details class="net-more" id="net-more" ${netMoreOpen?"open":""}><summary>${esc(t("net_more"))}</summary><div class="net-rows">`;
  if(lan){html+=netRow(t("net_lan")+" · "+t("device"),lan.device)
    +netRow(t("net_gateway"),lan.gateway)
    +netRow(t("net_link_speed"),lan.speed_mbps?lan.speed_mbps+" Mbps":null);}
  if(wifi){html+=netRow(t("net_wifi")+" · "+t("device"),wifi.device)
    +netRow(t("net_channel"),wifi.channel);}
  if(inet)html+=netRow(t("net_gateway_ping"),inet.gateway_ping_ms!=null?inet.gateway_ping_ms+" ms":null)
    +netRow(t("net_dns"),inet.dns_ok==null?null:t(inet.dns_ok?"net_dns_ok":"net_dns_bad"));
  html+=`</div><div class="net-more-actions">`;
  if(wifi&&wifi.connected)html+=`<button id="net-disconnect" class="ghost small" ${netBusy?"disabled":""}>${esc(t("net_disconnect"))}</button>`;
  if(radio)html+=`<button id="net-radio-off" class="ghost small" ${netBusy?"disabled":""}>${esc(t("net_turn_off"))}</button>`;
  html+=`<button id="net-refresh" class="ghost small" ${netBusy?"disabled":""}>${esc(t("net_refresh"))}</button></div></details></div></div>`;
  body.innerHTML=html;
  $("net-back").onclick=()=>loadNetwork();
  $("net-refresh-top").onclick=()=>{netNetworks=null;netSelected=null;loadNetwork(false)};
  const more=$("net-more");if(more)more.ontoggle=()=>{netMoreOpen=more.open};
  const scanBtn=$("net-scan");if(scanBtn)scanBtn.onclick=netScan;
  body.querySelectorAll(".net-item").forEach(b=>b.onclick=()=>{
    const key=b.dataset.key;
    netSelected=netSelected===key?null:key;netFormErr="";netFormMsg="";netPassValue="";
    renderNetwork();
    const pass=$("net-pass");if(pass)pass.focus()});
  const pass=$("net-pass");
  if(pass){pass.oninput=()=>{netPassValue=pass.value};
    pass.onkeydown=e=>{if(e.key==="Enter")netConnect()}}
  const conn=$("net-connect");if(conn)conn.onclick=()=>netConnect();
  const manSsid=$("net-manual-ssid"),manPass=$("net-manual-pass");
  if(manSsid)manSsid.oninput=()=>{netManual.ssid=manSsid.value};
  if(manPass){manPass.oninput=()=>{netManual.password=manPass.value};
    manPass.onkeydown=e=>{if(e.key==="Enter")netConnect(netManual.ssid,netManual.password)}}
  const manConn=$("net-manual-connect");
  if(manConn)manConn.onclick=()=>netConnect(netManual.ssid,netManual.password);
  $("net-refresh").onclick=()=>{netNetworks=null;netSelected=null;loadNetwork(false)};
  const radioOn=$("net-radio-on");
  if(radioOn)radioOn.onclick=()=>netRadio(true);
  const radioOff=$("net-radio-off");
  if(radioOff)radioOff.onclick=()=>netRadio(false);
  const disc=$("net-disconnect");
  if(disc)disc.onclick=()=>netAction(async()=>{
    if(wifiPrimary()&&!confirm(t("net_warn_primary_wifi")))return false;
    const d=await api("/api/network/wifi/disconnect",{method:"POST",timeout:120000,
      body:JSON.stringify({node:netNodeId})});
    netStatus=d.status;netSelected=null;netPassValue="";
    if(netNetworks)netNetworks.forEach(n=>n.in_use=false);
    toast(t("net_done_disconnect"));return true});
  body.querySelectorAll("[data-net-tab]").forEach(b=>{b.onclick=()=>{
    netTab=b.dataset.netTab;renderNetwork();
    if(netTab==="wifi"&&netNetworks===null&&netStatus.wifi_radio&&!(netStatus.ap&&netStatus.ap.active))netScan()};
    b.onkeydown=e=>{if(e.key==="ArrowRight"||e.key==="ArrowLeft"){e.preventDefault();
      netTab=netTab==="wifi"?"hotspot":"wifi";renderNetwork();
      const el=$("net-tab-"+netTab);if(el)el.focus()}}});
}
function netApSave(){
  netAction(async()=>{
    if(netStatus.ap&&netStatus.ap.active&&!confirm(t("net_ap_restart_warn")))return false;
    const d=await api("/api/network/ap/config",{method:"POST",timeout:150000,
      body:JSON.stringify({node:netNodeId,ssid:netApForm.ssid,
        security:netApForm.security,password:netApForm.password||""})});
    netStatus=d.status;netApForm=null;netFormErr="";
    toast(t("net_ap_saved"));return true},"form");
}
function netApToggle(){
  netAction(async()=>{
    const apNow=netStatus.ap;
    const dirty=netApForm&&(netApForm.ssid!==(apNow.ssid||"")
      ||netApForm.security!==(apNow.security||"wpa2")||netApForm.password);
    if(dirty&&!confirm(t("net_ap_unsaved_warn")))return false;
    if(!apNow.active&&!confirm(t("net_warn_ap")))return false;
    const d=await api("/api/network/ap",{method:"POST",timeout:120000,
      body:JSON.stringify({node:netNodeId,enabled:!apNow.active})});
    netStatus=d.status;netNetworks=null;netSelected=null;netApForm=null;
    toast(t(apNow.active?"net_done_ap_off":"net_done_ap_on"));
    if(apNow.active){const nid=netNodeId;setTimeout(()=>{if(currentView==="network"&&netNodeId===nid&&netTab==="wifi"&&netStatus&&netStatus.wifi_radio&&!(netStatus.ap&&netStatus.ap.active)&&!netBusy)netScan()},3000)}
    return true});
}
function wifiPrimary(){return !!(netStatus&&netStatus.wifi&&netStatus.primary===netStatus.wifi.device)}
async function netAction(fn,errTarget){
  if(netBusy)return;netBusy=true;netGlobalErr="";
  if(errTarget==="form")netFormErr="";
  const nodeId=netNodeId,focusId=document.activeElement&&document.activeElement.id;
  renderNetwork();
  try{const done=await fn();
    if(netNodeId!==nodeId)return;
    if(done!==false)renderNetwork()}
  catch(e){if(netNodeId!==nodeId)return;
    if(errTarget==="form")netFormErr=e.message;else netGlobalErr=e.message;
    netFormMsg="";renderNetwork();toast(e.message)}
  finally{netBusy=false;netConnecting=false;
    if(netNodeId===nodeId&&currentView==="network"){renderNetwork();
      if(focusId){const el=$(focusId);if(el)el.focus()}}}
}
async function netRadio(enabled){
  await netAction(async()=>{
    if(!enabled&&wifiPrimary()&&!confirm(t("net_warn_primary_wifi")))return false;
    const d=await api("/api/network/wifi/radio",{method:"POST",timeout:90000,
      body:JSON.stringify({node:netNodeId,enabled})});
    netStatus=d.status;netNetworks=null;netSelected=null;
    toast(t(enabled?"net_done_radio_on":"net_done_radio_off"));
    if(enabled){const nid=netNodeId;setTimeout(()=>{if(currentView==="network"&&netNodeId===nid&&netTab==="wifi"&&netStatus&&netStatus.wifi_radio&&!(netStatus.ap&&netStatus.ap.active)&&!netBusy)netScan()},1500)}
    return true});
}
async function netScan(){
  if(netBusy)return;netBusy=true;netScanErr="";
  const nodeId=netNodeId;renderNetwork();
  try{
    const d=await api("/api/network/wifi/scan",{method:"POST",timeout:150000,
      body:JSON.stringify({node:nodeId})});
    if(netNodeId!==nodeId)return;
    netNetworks=d.networks||[];
  }catch(e){if(netNodeId!==nodeId)return;
    if(netNetworks===null)netNetworks=[];
    netScanErr=e.message}
  finally{netBusy=false;
    if(netNodeId===nodeId&&currentView==="network")renderNetwork()}
}
async function netConnect(ssidArg,passArg){
  const ssid=ssidArg!=null?ssidArg:(netSelected?netSelected.split("\n")[0]:null);
  if(!ssid||!String(ssid).trim()){netFormErr=t("net_manual_hint");renderNetwork();return}
  const passEl=$("net-pass"),pass=passArg!=null?passArg:(passEl?passEl.value:"");
  const current=netStatus&&netStatus.wifi&&netStatus.wifi.ssid;
  if(current&&current!==ssid&&!confirm(t("net_warn_switch")))return;
  netConnecting=true;netFormErr="";netFormMsg=t("net_connecting");
  await netAction(async()=>{
    const d=await api("/api/network/wifi/connect",{method:"POST",timeout:330000,
      body:JSON.stringify({node:netNodeId,ssid,password:pass})});
    // Jangan optimistis: hanya tandai terhubung bila status dari
    // server membuktikan SSID aktif sama dan IP sudah didapat.
    const wifi=d.status&&d.status.wifi;
    netStatus=d.status;
    if(!wifi||!wifi.connected||wifi.ssid!==ssid||!wifi.ip)
      throw new Error(t("net_connect_unverified")(ssid));
    netSelected=null;netFormMsg="";netPassValue="";netManual={ssid:"",password:""};
    if(netNetworks)netNetworks.forEach(n=>n.in_use=n.ssid===ssid);
    toast(t("net_done_connect")(ssid));return true},"form");
}
