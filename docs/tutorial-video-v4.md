# Panduan Pembuatan dan Naskah Video BeautyClinic

Versi 4 | 1 Desember 2026 | Acuan kode 508df52

Panduan ini membantu kelompok merekam tutorial pembuatan website BeautyClinic, mulai dari susunan halaman, logika aplikasi, database, akun user dan admin, workflow n8n, koneksi Azure, sampai pengujian dan publikasi. Setiap adegan menyediakan langkah di layar, narasi siap baca, bukti yang harus terlihat, dan petunjuk penyuntingan. Gunakan naskah sebagai panduan rekaman, lalu sesuaikan ucapan dengan hasil yang benar-benar muncul.

Judul proyek yang dapat ditampilkan: Implementasi Agen Penjadwalan Konsultasi Klinik Kecantikan Rekomendasi Perawatan dan Produk serta Manajemen Slot Berbasis Agentic AI.

Anggota 1: Angel Lastriani Munthe, NIM 101012580020. Anggota 2: [Nama dan NIM]. Anggota 3: [Nama dan NIM]. Nama mata kuliah dan dosen: [Lengkapi].

## 1 Cara menggunakan panduan

Target video utama adalah sekitar 30 menit. Durasi ini merupakan usulan produksi, bukan ketentuan dosen. Narasi sengaja menyisakan waktu untuk mengetik perintah, memperlihatkan kode, berpindah jendela, dan menunggu hasil. Latih sekali; jika membutuhkan 35 menit, pertahankan bukti penting dan pangkas jeda yang tidak membantu.

Video harus memperlihatkan proses penyusunan dan konfigurasi, bukan hanya menjelajahi hasil akhir. Rekam cara HTML membentuk halaman, CSS mengatur tampilan, JavaScript mengirim request, Python memeriksa aturan, SQLite menyimpan data, dan n8n menghubungkan agent dengan model serta alat. Menjalankan git clone saja tidak menjelaskan proses pembuatan.

Proyek sudah tersedia. Gunakan pendekatan rekonstruksi tutorial: jelaskan modul yang ada, peragakan penyusunan satu bagian antarmuka pada salinan latihan, lalu tunjukkan integrasinya dengan aplikasi lengkap. Tidak perlu mengaku merekam proses asli sejak hari pertama. Jika ada bantuan AI dalam penyusunan kode, jelaskan sesuai kenyataan dan kebijakan mata kuliah. Setiap anggota harus mampu menerangkan bagian yang ditampilkan.

Bagian berlabel Narasi siap baca dapat dibacakan. Instruksi rekaman, langkah layar, kode, dan catatan penyuntingan tidak perlu dibaca seluruhnya. Versi teleprompter hanya memuat narasi agar lebih nyaman dipakai saat merekam.

## 2 Ketentuan tugas dan pembagian peran

- Kelompok berisi tiga orang. Proyek harus terkait cara menghasilkan uang dari Agentic AI atau topik yang diajukan ke hackathon Indosat. Proyek ini menggunakan jalur monetisasi jasa implementasi dan pemeliharaan; jangan menyatakan telah mengikuti hackathon jika belum.
- Platform bebas. Implementasi memakai HTML, CSS, JavaScript, Python, SQLite, Docker, n8n, Azure, GitHub Actions dan GitHub Pages.
- Pengumpulan terdiri dari video tutorial pembuatan, presentasi proyek, dan file proyek. Tenggat sesuai instruksi yang diberikan adalah 7 Desember 2026 pukul 12.00 WIB. Link pengumpulan mengikuti pengumuman dosen.
- Tenggat judul dan anggota adalah 25 November 2026 pukul 12.00 WIB. Jadwal presentasi 7–22 Desember 2026 sesuai undian. Panduan ini tidak menyatakan bahwa judul atau tugas sudah dikumpulkan.

Usulan pembagian pembawa materi: Angel membuka video dan menjelaskan kebutuhan serta antarmuka; anggota 2 menjelaskan backend, autentikasi dan Docker; anggota 3 menjelaskan n8n, Azure, pengujian dan deployment. Ketiganya menutup dengan kontribusi aktual. Ini pembagian rekaman yang disarankan, bukan bukti siapa yang menulis kode. Nama dua anggota dan pembagian sebenarnya perlu diisi sebelum ekspor final.

Operator layar boleh satu orang agar gerakan mouse dan resolusi konsisten. Narasi tiap anggota dapat direkam terpisah. Bila setiap anggota merekam bagian sendiri, gunakan ukuran layar, font editor, volume suara, dan format nama berkas yang sama.

## 3 Tiga hal yang wajib dijelaskan dengan benar

Alur rekomendasi tombol: formulir pengunjung → /api/recommend → aturan Python → pilihan produk. Tombol Lihat rekomendasi saya tidak otomatis memanggil LLM. Penyaringan kebutuhan, stok, anggaran dan batas klinis tetap diperiksa oleh aplikasi.

Alur chat AI lokal: pengunjung login → /api/chat → pemeriksaan preferensi dan batas klinis → webhook n8n → verifikasi konteks → AI Agent dan Azure → alat baca backend → jawaban dengan jejak alat. Agent dapat memilih get_catalog, recommend_products, atau get_available_slots. Semua alat tersebut hanya membaca data; booking baru dibuat setelah pengunjung menekan konfirmasi pada aplikasi.

Alur GitHub Pages: halaman statis → adapter simulasi browser → data pada perangkat tersebut. Login user/admin pada Pages memperagakan peran, tetapi bukan autentikasi server. Pages tidak menjalankan Python, n8n, atau Azure. Untuk merekam bukti LLM, gunakan http://127.0.0.1:8765, bukan alamat github.io.

Model monetisasi tidak sama dengan pembayaran yang sudah terjadi. Prototipe menyediakan nilai reservasi simulasi; belum ada payment gateway, order produk nyata, pengiriman, WhatsApp atau pengingat otomatis.

## 4 Persiapan sebelum tombol rekam ditekan

Siapkan Docker Desktop yang sudah berjalan, Python 3.10 atau lebih baru untuk helper dan tes, Git, editor kode, browser, serta aplikasi perekam layar. Container memakai Python tersendiri. Git dan editor diperlukan untuk demonstrasi sumber, bukan berarti harus menginstal framework web tambahan. Proyek Python memakai standard library; tidak ada langkah wajib pip install untuk backend.

Pada komputer proyek yang sudah dikonfigurasi, buka PowerShell di folder berikut. Perintah Set-Location menggunakan path komputer ini; pada komputer lain, ganti dengan folder hasil clone.

```powershell
Set-Location -LiteralPath 'D:\KULIAH\Arn\ARNOLD-PROJECT\BeautyClinic-Agentic-AI'
docker compose up -d
docker compose ps
Invoke-RestMethod http://127.0.0.1:8765/health
```

Hasil health untuk alur AI yang sudah aktif harus menampilkan status ok dan mode n8n_ai. Perintah ini tidak melakukan inference. Jangan mengimpor ulang workflow simulasi hanya untuk mengikuti tutorial lama; mesin ini sudah memiliki workflow AI aktif. Jangan menjalankan docker compose down -v atau menghapus database untuk membuat layar terlihat kosong.

Tab yang disiapkan: aplikasi lokal, editor n8n pada http://127.0.0.1:5678, repository GitHub, GitHub Actions, dan website Pages. Di editor, siapkan README.md, static/index.html, static/style.css, static/app.js, static/browser-demo.js, server.py, compose.yaml, n8n/generate_workflows.py, n8n/workflow-ai.json, .env.example dan tests/test_auth.py.

Login editor n8n sebelum merekam. Akun editor berbeda dari beauty.user dan beauty.admin. Jangan membuka file akses pemilik n8n ketika layar direkam. Akun aplikasi berikut merupakan akun demo yang boleh ditampilkan dalam tutorial: beauty.user dengan password admin123, serta beauty.admin dengan password admin123.

Gunakan profil fiktif berikut: nama Pengunjung Demo Video; keluhan kulit terasa kering; jenis kulit Kering; anggaran produk Rp200.000; alergi kosong; sudah memiliki Pembersih; kotak perlu peninjauan tidak dicentang. Anggaran produk terpisah dari konsultasi. Jika katalog berubah, gunakan nominal yang benar-benar tampil; jangan memaksakan hasil narasi lama.

Pilih tanggal mendatang yang tersedia di aplikasi, bukan tanggal tetap dari screenshot. Jadwal contoh berjalan 21 hari, Senin–Sabtu, pukul 09.00–17.00 WIB dengan jeda 12.00–13.00. Hindari Minggu dan jam yang sudah lewat. Catat tanggal pilihan agar pertanyaan chat dan klik kalender konsisten.

Tutup notifikasi, tab pribadi, email, password manager, .env dan riwayat terminal yang berisi rahasia. Tampilkan .env.example dengan placeholder saat membahas konfigurasi. Jangan merekam API key Azure, cookie sesi, token konteks, password pemilik n8n, ekspor credential, atau perintah docker compose config karena outputnya dapat memuat nilai rahasia.

## 5 Cara merekam layar dan suara

OBS Studio dapat digunakan bila kompatibel dengan komputer. Jalankan Auto Configuration Wizard dan prioritaskan recording. Pilih sumber mikrofon yang benar; jangan mengandalkan mikrofon yang dipilih otomatis tanpa mendengarkan hasilnya. Gunakan kamera kecil di sudut hanya bila tidak menutupi teks, tombol, atau hasil tes.

Siapkan scene Pembukaan untuk judul dan kamera, scene Tutorial untuk layar/editor/browser serta mikrofon, dan scene Penutup untuk rangkuman. Window Capture sesuai untuk satu jendela; Display Capture lebih praktis untuk perpindahan editor, terminal dan browser, tetapi seluruh layar yang dipilih akan terlihat. Pilih satu monitor khusus proyek bila tersedia.

Target rekaman 1920 × 1080, 30 fps, rasio 16:9. Jika perangkat tidak sanggup, 1280 × 720 dengan teks lebih besar lebih berguna daripada video tajam tetapi patah-patah. Besarkan editor sekitar 18–22 px, terminal sekitar 18–20 px, dan browser 110–125 persen sesuai ruang. Periksa hasil rekaman, bukan hanya preview kecil.

Pada OBS, pilihan aman untuk rekaman awal adalah MKV; setelah selesai, gunakan File → Remux Recordings untuk membuat MP4 tanpa menyunting isi. Pilih pengaturan rekaman kualitas baik melalui wizard atau preset perangkat. H.264 dan AAC dalam MP4 biasanya praktis untuk pemutaran, tetapi ikuti format dan batas ukuran yang diumumkan dosen.

Rekam uji 15–20 detik: ucapkan dua kalimat, klik menu, ketik perintah pendek, lalu putar hasilnya. Pastikan mikrofon tidak pecah, teks terbaca, cursor terlihat, dan tidak terjadi gema dari Desktop Audio. Matikan suara notifikasi. Jika tidak membutuhkan suara sistem, rekam mikrofon saja. Hindari musik saat menjelaskan kode.

Rekam per adegan, bukan satu take panjang. Contoh nama file: 01_pembukaan.mkv, 05_html.mkv, 11_n8n.mkv, 13_demo_ai.mkv. Sisakan diam sekitar dua detik sebelum dan sesudah narasi. Saat salah bicara, berhenti sebentar dan ulangi kalimat lengkap; potong bagian salah saat penyuntingan. Tidak perlu mengulang panggilan LLM hanya karena pengucapan keliru: rekam ulang suara untuk gambar yang sudah benar.

Untuk pengisian credential, hentikan rekaman atau pindah ke scene judul tanpa tangkapan desktop. Isi di luar rekaman, tutup jendela yang memuat rahasia, lalu lanjutkan. Memasang blur setelah ekspor bukan pengganti langkah ini karena rekaman mentah tetap menyimpan rahasia.

Pada Windows ARM, rilis resmi OBS menyediakan paket ARM64 berbentuk ZIP; pilih paket yang cocok dengan arsitektur komputer pada halaman rilis resmi. Dukungan perangkat capture dan encoder dapat berbeda, sehingga lakukan tes singkat. Jika OBS tidak cocok dengan perangkat, gunakan Snipping Tool Windows yang memiliki perekaman layar jika versi terpasang mendukungnya. Rekam narasi terpisah bila pilihan mikrofon tidak tersedia. Tidak perlu menginstal ulang komputer atau membeli perangkat lunak hanya untuk tugas ini.

## 6 Rundown video utama

01 — 00.00–01.00 — Pembukaan dan anggota — Angel.

02 — 01.00–02.30 — Masalah dan model bisnis — Angel.

03 — 02.30–04.00 — Arsitektur dan batas AI — Angel.

04 — 04.00–06.00 — Persiapan proyek dan struktur file — Angel atau operator.

05 — 06.00–08.00 — Menyusun halaman HTML — Angel.

06 — 08.00–09.00 — Mengatur tampilan CSS — Angel.

07 — 09.00–11.00 — Menghubungkan interaksi JavaScript — Angel.

08 — 11.00–13.00 — Backend dan database — Anggota 2.

09 — 13.00–14.30 — Akun dan pembatasan akses — Anggota 2.

10 — 14.30–16.00 — Menjalankan Docker — Anggota 2.

11 — 16.00–20.00 — Menyusun workflow n8n — Anggota 3.

12 — 20.00–22.00 — Menghubungkan Azure — Anggota 3.

13 — 22.00–24.00 — Demonstrasi produk dan chat AI — Anggota 3.

14 — 24.00–26.00 — Reservasi dan panel admin — Anggota 2.

15 — 26.00–27.30 — Pengujian dan batas hasil — Anggota 3.

16 — 27.30–29.00 — Publikasi GitHub Pages — Anggota 3.

17 — 29.00–30.00 — Kontribusi dan penutup — Ketiga anggota.

Rentang waktu merupakan target hasil suntingan. Perekaman mentah bisa lebih lama, terutama ketika instalasi atau menunggu provider. Jangan mempercepat narasi hingga tidak dapat dipahami hanya untuk mengejar 30 menit.

## Adegan 1 Pembukaan dan anggota

Waktu 00.00–01.00. Pembicara Angel. Tampilkan judul dan nama tiga anggota; kamera boleh memenuhi layar pada pembukaan lalu mengecil ketika masuk demo.

**Langkah di layar**

- Tampilkan judul proyek, mata kuliah dan ketiga nama/NIM.
- Perlihatkan sekilas halaman login serta tampilan konsultasi selama beberapa detik sebagai gambaran hasil akhir.
- Kembali ke judul sebelum masuk penjelasan proses.

**Narasi siap baca**

> Halo, kami dari kelompok [nomor kelompok]. Saya Angel Lastriani Munthe, NIM 101012580020, bersama [nama anggota kedua dan NIM] serta [nama anggota ketiga dan NIM]. Pada video ini kami menjelaskan pembuatan BeautyClinic, aplikasi konsultasi dan penjadwalan klinik kecantikan dengan rekomendasi produk tambahan.
>
> Tutorial ini mencakup antarmuka website, backend dan database, akses user serta admin, workflow n8n, dan koneksi model Azure. Kami juga menunjukkan pengujian dan cara memublikasikan demo. Seluruh klinik, dokter, produk dan transaksi yang digunakan merupakan data contoh untuk tugas besar. Bagian yang kami peragakan adalah rekonstruksi implementasi agar alurnya bisa dipelajari dan dijalankan kembali.

**Bukti dan penyuntingan**: identitas lengkap terbaca. Jangan membacakan placeholder yang belum diisi. Jika ingin menyebut penggunaan bantuan AI, tambahkan satu kalimat sesuai proses sebenarnya dan kebijakan dosen.

## Adegan 2 Masalah dan model bisnis

Waktu 01.00–02.30. Pembicara Angel. Tampilkan satu slide masalah, lalu alur pengunjung sampai reservasi.

**Langkah di layar**

- Sorot tiga kebutuhan: memperoleh informasi awal, menemukan slot konsultasi, dan memilih produk tambahan yang relevan.
- Perlihatkan bahwa produk dapat dilewati.
- Tampilkan contoh perhitungan pendapatan jasa dengan label simulasi.

**Narasi siap baca**

> Masalah yang ingin kami bantu adalah pertanyaan pengunjung yang berulang, pemilihan jadwal, serta pemberian informasi produk yang sesuai kebutuhan. Pengunjung tidak selalu ingin membeli produk. Karena itu aplikasi tetap menyediakan konsultasi tanpa mewajibkan pembelian tambahan.
>
> Untuk memenuhi ketentuan proyek kelompok yang terkait menghasilkan uang dari Agentic AI, model bisnis yang kami usulkan adalah jasa implementasi dan pemeliharaan aplikasi bagi klinik. Sebagai ilustrasi, biaya pemasangan dapat diasumsikan satu juta lima ratus ribu rupiah per klinik, dan pemeliharaan lima ratus ribu rupiah per bulan. Untuk tiga klinik, ilustrasinya empat juta lima ratus ribu rupiah pemasangan dan satu juta lima ratus ribu rupiah pendapatan bulanan sebelum biaya server, API, dukungan dan pajak. Ini asumsi untuk diskusi, bukan pendapatan yang sudah kami terima atau harga pasar yang sudah divalidasi.
>
> Manfaat cross-selling bagi klinik juga perlu diukur. Produk yang masuk reservasi belum berarti dibayar. Pada prototipe ini, nilai reservasi ditampilkan sebagai nilai simulasi dan pendapatan aktual belum dicatat.

**Bukti dan penyuntingan**: tampilkan 3 × Rp1.500.000 dan 3 × Rp500.000. Jangan memberi label laba pada angka pendapatan kotor.

## Adegan 3 Arsitektur aplikasi

Waktu 02.30–04.00. Pembicara Angel. Tampilkan diagram sederhana dan tiga mode aplikasi.

**Langkah di layar**

- Sorot browser, backend Python, SQLite, n8n dan Azure secara berurutan.
- Bedakan jalur rekomendasi tombol dari jalur chat.
- Letakkan GitHub Pages pada jalur demo browser terpisah.

**Narasi siap baca**

> Browser menampilkan halaman yang dibuat dengan HTML, CSS dan JavaScript. Ketika pengguna mengisi formulir atau mengonfirmasi reservasi pada aplikasi lokal, JavaScript mengirim request ke backend Python. Backend memeriksa aturan dan menggunakan SQLite untuk menyimpan data.
>
> Untuk percakapan AI, backend terlebih dahulu memeriksa preferensi pengunjung dan batas klinis. Permintaan yang sesuai diteruskan ke n8n. Di dalam n8n, AI Agent menggunakan model Azure untuk memilih alat baca, memperoleh hasilnya, lalu menyusun jawaban dalam bahasa Indonesia. Alat yang tersedia adalah pembacaan katalog, rekomendasi produk dan pencarian slot.
>
> Agent tidak memiliki alat untuk membuat reservasi atau pembayaran. Pengunjung tetap memilih dan mengonfirmasi melalui aplikasi. Website GitHub Pages memperagakan antarmuka dengan data browser dan tidak memanggil Azure. Jadi pada video ini, bukti pemakaian model akan kami tunjukkan dari aplikasi lokal.

**Bukti dan penyuntingan**: tampilkan tiga baris alur pada bagian 3. Jangan menyebut proyek sebagai kumpulan banyak agent otonom; implementasinya satu AI Agent dengan tiga alat baca.

## Adegan 4 Persiapan proyek dan struktur file

Waktu 04.00–06.00. Pembicara Angel. Rekam editor dan terminal dengan font besar.

**Langkah di layar**

- Pada komputer baru, tunjukkan clone berikut. Jika folder sudah tersedia, jangan clone ke dalam folder yang sama; cukup buka repository yang ada.
- Jalankan pemeriksaan versi, kemudian buka tree folder di editor.
- Sorot file per modul, tidak perlu membuka semuanya sekaligus.

```powershell
git clone https://github.com/Arndyka/BeautyClinic-Agentic-AI.git
cd BeautyClinic-Agentic-AI
git --version
python --version
docker --version
docker compose version
```

**Narasi siap baca**

> Kami mulai dengan menyiapkan sumber proyek yang dapat direproduksi. Repository ini berisi kode aplikasi dan dokumentasi. Git clone mengambil sumber yang sudah tersedia; setelah itu kami akan menjelaskan bagaimana setiap modul dibentuk dan saling terhubung.
>
> Folder static berisi index.html, style.css dan app.js untuk antarmuka, serta browser-demo.js untuk demo mandiri di GitHub Pages. File server.py memuat API, aturan bisnis, autentikasi dan akses database. Folder n8n berisi generator workflow, template JSON dan helper konfigurasi Azure. Dockerfile dan compose.yaml menyiapkan layanan lokal, sedangkan folder tests berisi pengujian. File .env.example adalah contoh konfigurasi tanpa credential pribadi. Nilai rahasia hanya dimasukkan pada .env lokal di luar rekaman.

**Bukti dan penyuntingan**: tree folder dan versi perangkat terlihat. Proses unduh boleh dipercepat dengan caption Proses unduh dipercepat. Jangan menyebut clone sebagai menulis seluruh aplikasi dari nol.

## Adegan 5 Menyusun halaman HTML

Waktu 06.00–08.00. Pembicara Angel. Fokus pada struktur form dan panel.

**Langkah di layar**

- Buka static/index.html dan gunakan pencarian editor untuk login-form, profile-form, chat-form, tab-bookings dan tab-admin.
- Tunjukkan label dan input yang saling terhubung melalui atribut for dan id.
- Untuk memperlihatkan proses mengetik, buat halaman latihan terpisah sesuai Lampiran A. Ketik satu form sederhana, buka hasilnya, lalu kembali ke halaman lengkap.
- Pada aplikasi lengkap, sorot modal konfirmasi yang memisahkan pilihan awal dari penyimpanan reservasi.

**Narasi siap baca**

> Tahap pertama antarmuka adalah menentukan informasi yang perlu diisi dan hasil yang ingin dilihat. Kami membagi halaman menjadi login, konsultasi, reservasi milik akun, serta panel klinik untuk admin. Form konsultasi menampung keluhan, jenis kulit, anggaran produk, alergi dan kategori produk yang sudah dimiliki.
>
> Pada contoh ini, label Jenis kulit terhubung dengan input menggunakan id yang sama. Struktur seperti ini membuat halaman lebih mudah digunakan dan memberi JavaScript penanda elemen yang jelas. Kami memakai elemen form agar tombol submit dan penggunaan keyboard mengikuti perilaku browser.
>
> Setelah struktur dasar disusun, kami menambahkan area hasil rekomendasi, pilihan slot, dan dialog konfirmasi. Data belum disimpan hanya karena pengguna mengeklik suatu produk atau jam. Penyimpanan baru terjadi setelah ringkasan reservasi diperiksa dan dikonfirmasi.

**Bukti dan penyuntingan**: tampilkan hasil halaman latihan dan padanannya pada aplikasi. Halaman latihan hanya menjelaskan struktur; jangan mengklaim contoh singkat itu sudah memiliki backend atau AI.

## Adegan 6 Mengatur tampilan CSS

Waktu 08.00–09.00. Pembicara Angel. Rekam berdampingan kode CSS dan browser bila teks tetap terbaca.

**Langkah di layar**

- Tunjukkan .login-screen, .workspace, .card, .button dan media query pada static/style.css.
- Jelaskan grid dua kolom dan pengaturan menjadi satu kolom pada layar kecil.
- Ubah lebar browser atau gunakan mode perangkat pada developer tools dengan lebar sekitar 390 piksel. Jangan membuka tab Application atau Cookies.

**Narasi siap baca**

> CSS mengatur jarak, warna, ukuran huruf dan susunan komponen. Halaman konsultasi memakai ruang yang berbeda untuk profil dan hasil supaya pengunjung bisa mengikuti langkah secara berurutan. Tombol utama dibuat mudah dibedakan dari tindakan tambahan.
>
> Untuk layar kecil, media query mengubah tata letak agar form dan kartu tidak saling menutupi. Kami juga mempertahankan label, indikator fokus keyboard dan pesan kesalahan. Di sini kami memperkecil layar untuk memeriksa apakah teks, tombol login, serta navigasi akun tetap terlihat tanpa perlu menggulir ke samping.

**Bukti dan penyuntingan**: hasil desktop dan ponsel terlihat. Tahan tampilan ponsel sekitar lima detik agar penonton sempat membandingkan.

## Adegan 7 Menghubungkan JavaScript dan API

Waktu 09.00–11.00. Pembicara Angel. Rekam static/app.js dengan pencarian nama fungsi.

**Langkah di layar**

- Tunjukkan request, profile, renderProducts, loadSlots dan prepareBooking.
- Sorot event submit profile-form yang mengirim POST /api/recommend.
- Sorot event chat-form yang mengirim POST /api/chat.
- Tunjukkan clearPrivateState serta penanganan 401 tanpa memperlihatkan cookie.

**Narasi siap baca**

> JavaScript menghubungkan aksi pengguna dengan data aplikasi. Fungsi profile membaca isian form. Fungsi request mengirim permintaan JSON ke backend lokal dan membaca hasil atau pesan kesalahannya. RenderProducts menampilkan pilihan produk tanpa memilihkannya secara otomatis.
>
> Dua tombol ini memiliki jalur berbeda. Lihat rekomendasi saya memanggil endpoint recommend yang menjalankan aturan aplikasi. Tombol Kirim pada chat memanggil endpoint chat, yang dapat menuju n8n dan Azure ketika mode AI aktif. Pemisahan ini membuat hasil aturan dan percakapan model tidak tercampur dalam penjelasan.
>
> Saat pengguna memilih tanggal, loadSlots memuat jadwal yang tersedia. PrepareBooking membuat ringkasan untuk ditinjau. Setelah konfirmasi, backend menerima pilihan tersebut dan tetap menghitung ulang total. Ketika logout atau sesi berakhir, state dan tampilan privat dibersihkan. Respons lama yang datang setelah pergantian akun juga diabaikan agar tidak mengisi kembali panel pengguna sebelumnya.

**Bukti dan penyuntingan**: tampilkan fungsi dan elemen UI yang bersesuaian. Bila menggunakan Network untuk menunjukkan endpoint, crop ke nama request, status dan waktu; jangan buka Request Headers atau Cookie.

## Adegan 8 Membuat backend dan database

Waktu 11.00–13.00. Pembicara anggota 2. Rekam server.py dan skema tabel.

**Langkah di layar**

- Tunjukkan ClinicStore.initialize dan CREATE TABLE untuk accounts, auth_sessions, sessions, products, slots, bookings dan booking_items.
- Tunjukkan recommendation_result, book, reschedule dan cancel melalui pencarian editor.
- Sorot BEGIN IMMEDIATE, pemeriksaan slot serta request_id yang digunakan untuk idempotency.
- Tampilkan pemetaan endpoint di do_GET dan do_POST.

**Narasi siap baca**

> Backend bertugas memeriksa data, bukan sekadar menerima angka dari browser. SQLite menyimpan katalog contoh, slot, akun dan reservasi. Tabel accounts menyimpan identitas dan peran, auth_sessions menyimpan sesi login, sedangkan sessions digunakan sebagai pemilik profil serta data bisnis.
>
> Ketika rekomendasi diminta, backend menyaring produk berdasarkan kebutuhan, anggaran, stok, kategori yang sudah dimiliki dan kebutuhan peninjauan. Saat reservasi dikonfirmasi, harga dan stok dibaca kembali dari database. Nilai total yang dikirim browser tidak dijadikan sumber kebenaran.
>
> Untuk mencegah dua reservasi aktif pada slot yang sama, penyimpanan dilakukan dalam transaksi SQLite dan dilindungi batas unik slot aktif. Request id membantu mencegah pengiriman ulang membuat transaksi ganda. Perubahan jadwal juga dilakukan dalam satu transaksi; bila slot baru tidak tersedia, reservasi awal tetap dipertahankan. Ketika dibatalkan, slot dan stok yang dicadangkan secara simulasi dikembalikan sesuai aturan.

**Bukti dan penyuntingan**: tampilkan skema dan validasi, bukan seluruh isi database pengguna. Istilah transaksi database tidak berarti transaksi pembayaran.

## Adegan 9 Membuat akun user dan admin

Waktu 13.00–14.30. Pembicara anggota 2. Gabungkan kode auth dan demonstrasi singkat login.

**Langkah di layar**

- Tunjukkan fungsi login, authenticate, logout dan require_admin.
- Login beauty.user; tunjukkan menu Panel Klinik tidak terlihat.
- Keluar, tunggu konfirmasi logout, kemudian login beauty.admin; Panel Klinik menjadi halaman awal.
- Jelaskan bahwa demonstrasi ini menggunakan aplikasi lokal.

**Narasi siap baca**

> Aplikasi memiliki dua akun demo: beauty.user untuk pengunjung dan beauty.admin untuk pengelola, dengan password awal admin123 sesuai kebutuhan demonstrasi. Password lokal disimpan sebagai hash dengan salt, bukan dikembalikan kepada browser.
>
> Setelah login, server menerbitkan sesi yang berlaku delapan jam. Peran diperiksa kembali pada endpoint admin. Jadi menyembunyikan tombol di halaman bukan satu-satunya pembatas. Pengguna biasa yang mencoba API admin ditolak oleh server. Logout mencabut sesi, sementara pemilik reservasi tetap terikat pada akun sehingga dapat dilihat kembali saat login ulang.
>
> Kedua akun ini adalah akun bersama untuk prototipe, belum registrasi pasien per orang. Akun tersebut juga berbeda dari akun pemilik editor n8n. Pada GitHub Pages, login hanya mensimulasikan alur dan peran di browser.

**Bukti dan penyuntingan**: perbedaan menu nyata terlihat. Hindari mengulang login berkali-kali untuk mengambil gambar; pembatasan server adalah sepuluh percobaan per IP per menit.

## Adegan 10 Menjalankan layanan Docker

Waktu 14.30–16.00. Pembicara anggota 2. Tampilkan Dockerfile dan compose.yaml terlebih dahulu, lalu terminal.

**Langkah di layar**

- Jelaskan layanan clinic dan n8n serta volume database yang bertahan ketika container dibuat ulang.
- Untuk instalasi baru, jalankan perintah di bawah. Untuk mesin yang sudah aktif, gunakan perintah persiapan pada bagian 4 dan jelaskan bahwa setup tidak menimpa .env yang sudah ada.
- Buka aplikasi lokal dan editor n8n; login pemilik n8n dilakukan di luar rekaman.

```powershell
python n8n/setup.py
docker compose up -d --build
docker compose ps
docker compose exec -T n8n n8n --version
```

**Narasi siap baca**

> Docker Compose menyiapkan dua layanan: backend klinik dan n8n. Di dalam jaringan Docker, n8n dapat membaca alat backend melalui nama layanan clinic. Browser tetap membuka alamat lokal komputer. Port aplikasi adalah 8765 dan editor n8n menggunakan 5678.
>
> Helper setup membuat konfigurasi lokal bila belum tersedia. Data disimpan dalam volume terpisah agar tidak hilang hanya karena container diperbarui. Runtime n8n yang dipakai proyek ini dipatok pada versi 2.49.8. ZIP n8n-master yang pernah disediakan berisi source dan tidak menjadi installer yang harus diekstrak ke folder website.
>
> Status container berjalan merupakan langkah awal. Untuk membuktikan agent bekerja, kita tetap perlu menguji percakapan yang benar-benar melewati workflow dan alatnya. Tahap berikutnya adalah menyiapkan workflow tersebut.

**Bukti dan penyuntingan**: versi dan dua layanan terlihat. Instalasi pertama dapat dipercepat dengan label; jangan menghapus volume demi mengulangi proses untuk kamera.

## Adegan 11 Menyusun workflow n8n

Waktu 16.00–20.00. Pembicara anggota 3. Rekam canvas dan konfigurasi node yang tidak berisi rahasia. Lampiran B memuat parameter rinci.

**Langkah di layar**

- Tunjukkan n8n/generate_workflows.py sebagai sumber template yang dapat direproduksi.
- Pada canvas latihan yang belum dipublikasikan, tambahkan Webhook, HTTP Request untuk Verify context, AI Agent, Microsoft Foundry Chat Model, tiga HTTP Request Tool, Code, dan Respond to Webhook. Susun serta hubungkan node; perlihatkan pengisian parameter kunci.
- Jika memakai workflow yang sudah ada, cukup jelaskan node satu per satu. Jangan menimpa atau memublikasikan latihan dengan path yang sama. Untuk rekonstruksi, gunakan nama BeautyClinic Tutorial Draft dan path beautyclinic-tutorial-draft pada canvas yang tetap nonaktif.
- Buka canvas utama BeautyClinic AI Agent with bounded tools untuk memperlihatkan hasil akhirnya. Workflow aktif diinstal oleh helper pada adegan berikutnya bila instalasi benar-benar baru.

**Narasi siap baca**

> Workflow dimulai dari Webhook yang menerima pesan dan konteks dari backend. Node Verify context memastikan permintaan berasal dari integrasi yang sah dan konteksnya masih berlaku. Kami tidak membiarkan model menentukan sendiri identitas pengunjung atau memilih sesi pengguna lain.
>
> Setelah verifikasi, AI Agent menerima pesan beserta konteks profil. Model Azure terhubung pada port Chat Model. Tiga HTTP Request Tool dihubungkan pada port Tool: get_catalog, recommend_products, dan get_available_slots. Nama alat dan penjelasannya membantu model memilih data yang diperlukan untuk menjawab.
>
> Tool rekomendasi menggunakan profil yang sudah ditetapkan backend. Tool jadwal menerima tanggal yang diminta dan mengembalikan slot yang tersedia. Tidak ada alat untuk melakukan booking, mengubah stok, atau menjalankan pembayaran. Karena itu agent dapat mencari informasi, tetapi transaksi tetap dilakukan melalui alur konfirmasi aplikasi.
>
> System message meminta agent menjawab dalam bahasa Indonesia, menggunakan data katalog, memanggil alat sebelum menjawab pertanyaan terkait produk atau jadwal, dan menghormati penolakan produk serta anggaran. Ketika total beberapa kandidat melebihi anggaran, kandidat harus dijelaskan sebagai alternatif, bukan paket yang semuanya dapat dibeli.
>
> Hasil akhir agent diformat menjadi JSON yang berisi reply, mode dan request id, kemudian dikirim melalui Respond to Webhook. Backend mencocokkan hasil dengan konteks permintaan dan jejak alat yang benar-benar dijalankan. Inilah bagian agentic pada proyek: model memilih alat, membaca hasilnya dan menyusun jawaban dalam batas yang sudah ditentukan.

**Bukti dan penyuntingan**: perlihatkan proses menambahkan dan menghubungkan node, bukan hanya screenshot canvas jadi. Boleh potong jeda pencarian node, tetapi pertahankan konfigurasi metode POST, responseNode, prompt, koneksi model dan koneksi tools.

## Adegan 12 Menghubungkan Azure ke n8n

Waktu 20.00–22.00. Pembicara anggota 3. Tampilkan .env.example dan bagian model pada template publik.

**Langkah di layar**

- Tunjukkan nama variabel AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_DEPLOYMENT dan AZURE_OPENAI_API_KEY pada .env.example. Jangan membuka .env asli.
- Untuk instalasi baru, hentikan capture, masukkan nilai credential lokal dan selesaikan setup pemilik n8n. Lanjutkan capture setelah file rahasia ditutup.
- Jalankan validasi helper. Jalankan --apply hanya ketika memang mengonfigurasi atau memperbarui integrasi; jangan menjalankannya berulang hanya untuk mendapatkan beberapa take.
- Perlihatkan node model terhubung dan status published pada workflow utama, tanpa membuka isi credential.

```powershell
python n8n/configure_azure.py
python n8n/configure_azure.py --apply
```

**Narasi siap baca**

> Konfigurasi Azure memerlukan endpoint resource, nama deployment dan API key. Template publik hanya berisi placeholder. Dalam proyek ini, deployment yang telah diuji bernama gpt-5.4-mini-TaskForce. Credential sebenarnya disimpan lokal dan tidak dimasukkan ke halaman website atau repository.
>
> Node Microsoft Foundry Chat Model menggunakan Azure Responses dengan base URL resource yang diikuti openai garis miring v1. Workflow memakai AI Agent versi 3.1 dan node model versi 1.1 yang sesuai dengan runtime proyek. Contoh chat completions dan endpoint preview tidak perlu dicampurkan ke konfigurasi node ini.
>
> Helper tanpa apply memvalidasi konfigurasi dan menyiapkan workflow privat. Dengan apply, helper mengimpor credential dan workflow, memublikasikannya, merestart n8n, lalu mengaktifkan backend dalam mode AI. Langkah konfigurasi ini belum melakukan inference. Pemakaian model terjadi ketika ada chat yang diteruskan ke agent atau smoke test live dijalankan.
>
> Agent dibatasi empat iterasi dan model memiliki batas output. Pembatas tersebut membantu mengendalikan proses, tetapi bukan ukuran biaya pasti. Biaya mengikuti penggunaan akun provider.

**Bukti dan penyuntingan**: gunakan caption Credential diisi di luar rekaman. Tampilkan konfigurasi berhasil hanya jika perintah benar-benar berhasil. Bila mesin sudah aktif, sebut ini penjelasan konfigurasi yang digunakan, bukan instalasi baru.

## Adegan 13 Demo rekomendasi dan chat AI

Waktu 22.00–24.00. Pembicara anggota 3. Gunakan aplikasi lokal dan akun beauty.user.

**Langkah di layar**

- Jika adegan sebelumnya masih menggunakan akun admin, keluar lalu login sebagai beauty.user sebelum melanjutkan.
- Isi profil fiktif dari bagian 4 dan klik Lihat rekomendasi saya. Perlihatkan kandidat, harga, stok dan alasan. Langkah ini memakai aturan backend.
- Kirim pesan pertama di bawah. Tunggu jawaban asli, lalu buka Aktivitas alat agent dan sorot n8n_workflow serta recommend_products. Model boleh memanggil alat baca tambahan yang relevan.
- Jika harga masih sama dengan katalog acuan, jelaskan Rp95.000 + Rp120.000 = Rp215.000, melebihi Rp200.000. Jangan pilih kedua produk sebagai paket sesuai anggaran.
- Kirim permintaan slot menggunakan tanggal mendatang yang sudah dipilih. Sorot get_available_slots pada trace.

```text
Saya punya kulit kering, sudah memiliki cleanser, dan anggaran produk Rp200.000. Periksa pilihan dari katalog, jelaskan harga dan alasannya. Jangan buat reservasi.

Periksa slot konsultasi yang tersedia pada [YYYY-MM-DD yang dipilih di kalender]. Sebutkan pilihan jam dan dokter, tanpa membuat reservasi.
```

**Narasi siap baca**

> Saya mengisi profil contoh dan meminta pilihan produk. Hasil pada kartu ini berasal dari aturan backend. Sekarang saya mengirim pertanyaan melalui chat agar permintaan diteruskan ke agent n8n dan model Azure.
>
> Setelah jawaban muncul, saya membuka aktivitas alat. Jejak ini menunjukkan bahwa workflow dijalankan dan alat rekomendasi membaca data backend. Harga yang disebut harus sesuai katalog. Pada contoh harga ini, pelembap sembilan puluh lima ribu dan sunscreen seratus dua puluh ribu berjumlah dua ratus lima belas ribu rupiah. Anggaran produk hanya dua ratus ribu, sehingga keduanya merupakan alternatif dan tidak boleh dianggap muat sebagai satu paket.
>
> Selanjutnya saya meminta jadwal pada tanggal yang tersedia. Agent menggunakan alat pencarian slot untuk memperoleh pilihan jam dan dokter. Jawaban chat memberikan informasi; sampai tahap ini belum ada reservasi yang dibuat.

**Bukti dan penyuntingan**: tampilkan alamat lokal, jawaban dan trace. Durasi tunggu dapat dipotong dengan caption Waktu tunggu dipersingkat. Jangan mengganti respons gagal dengan jawaban buatan atau memberi label live pada rekaman lama.

## Adegan 14 Reservasi dan panel admin

Waktu 24.00–26.00. Pembicara anggota 2. Rekam satu alur yang lengkap dan singkat.

**Langkah di layar**

- Pilih satu produk yang sesuai atau lanjut tanpa produk. Pilih slot mendatang dan nama Pengunjung Demo Video.
- Klik Tinjau reservasi, tunjukkan rincian, kemudian Konfirmasi reservasi. Buka Reservasi Saya dan tunjukkan kode booking.
- Peragakan perubahan jadwal ke slot kosong. Setelah itu batalkan booking demo dan tunjukkan status Dibatalkan.
- Keluar, login beauty.admin, lihat reservasi demo dan statistik. Pada slot kosong lain, blokir lalu buka kembali agar perubahan latihan tidak tertinggal.
- Bila waktu cukup, tunjukkan penolakan produk lewat chat; setelahnya gunakan tombol rekomendasi lagi bila ingin membuka kembali pilihan produk.

**Narasi siap baca**

> Sekarang saya memilih satu produk tambahan dan slot konsultasi. Sebelum menyimpan, aplikasi menampilkan ringkasan agar pengunjung dapat memeriksa dokter, waktu, layanan, produk dan total. Biaya konsultasi terpisah dari batas anggaran produk.
>
> Setelah saya menekan konfirmasi, backend memeriksa ulang pilihan dan menyimpan reservasi. Di Reservasi Saya, saya dapat melihat kode booking, mengganti jadwal atau membatalkannya. Perubahan ini dilakukan melalui aplikasi, bukan melalui instruksi bebas kepada model.
>
> Berikutnya saya masuk sebagai admin. Panel Klinik memperlihatkan reservasi dan memungkinkan pengelola memblokir slot yang belum terisi. Slot yang memiliki reservasi aktif tidak boleh diblokir. Nilai pada dashboard merupakan nilai reservasi simulasi; belum ada pembayaran atau pendapatan nyata dari demo ini. Setelah demonstrasi, slot latihan saya buka kembali dan reservasi contoh saya batalkan.

**Bukti dan penyuntingan**: gunakan nama fiktif dan jangan mengubah booking lain. Produk tidak wajib dipilih. Adegan membuktikan pengelolaan jadwal, bukan diagnosis atau pelaksanaan perawatan medis.

## Adegan 15 Pengujian dan batas hasil

Waktu 26.00–27.30. Pembicara anggota 3. Siapkan terminal bersih dan hasil uji yang sudah diketahui lokasinya.

**Langkah di layar**

- Jalankan tes offline berikut dan rekam ringkasan hasilnya. Tes menggunakan database sementara.
- Tunjukkan docs/user-access-verification.md serta JSON runtime AI sebagai bukti bertanggal 1 Desember 2026.
- Jelaskan smoke live sebagai opsi, bukan perintah yang harus berulang kali dijalankan saat take.

```powershell
python -m unittest test_server -v
python -m unittest discover -s tests -p "test_auth.py" -v
python -m unittest discover -s tests -p "test_configure_azure.py" -v
```

**Narasi siap baca**

> Pengujian kami pisahkan antara aturan backend, akses akun, konfigurasi model dan integrasi nyata. Pada acuan proyek ini, dua puluh tes backend, enam tes autentikasi, serta tujuh tes konfigurasi sudah tercatat lulus. Pemeriksaan antarmuka juga mencakup login, logout, peran admin dan tampilan ponsel. Jika hasil yang baru dijalankan berbeda, angka pada video harus mengikuti hasil tersebut.
>
> Untuk integrasi Azure setelah login, laporan tanggal satu Desember mencatat delapan pemeriksaan lulus, termasuk dua percakapan yang memakai model dan alat backend. Percobaan awal sempat mengalami timeout dan menghasilkan error; pengulangan terkontrol kemudian berhasil. Kami tidak menyamarkan error provider sebagai jawaban simulasi.
>
> Hasil tersebut membuktikan skenario yang diuji, bukan semua kemungkinan jawaban model atau kesiapan sistem untuk klinik nyata. Proyek ini belum melakukan validasi klinis, pembayaran nyata, atau pendaftaran pasien per orang.

**Bukti dan penyuntingan**: hasil arsip diberi tanggal dan label Bukti pengujian sebelumnya. Jika merekam ulang, tahan ringkasan hasil beberapa detik. Jangan membaca angka lulus ketika terminal justru menunjukkan gagal.

## Adegan 16 Publikasi GitHub Pages

Waktu 27.30–29.00. Pembicara anggota 3. Tampilkan repository, file workflow Actions, tab Actions dan website publik.

**Langkah di layar**

- Tunjukkan .gitignore dan pastikan .env, .runtime serta database tidak disertakan.
- Jelaskan bahwa repository proyek ini sudah terhubung. Untuk repository baru, ikuti Lampiran C dan pilih GitHub Actions sebagai sumber Pages.
- Tunjukkan .github/workflows/pages.yml yang menjalankan tes dan mengunggah folder static.
- Buka run yang berhasil untuk commit yang ditampilkan, lalu website Pages. Login user dan admin boleh ditunjukkan singkat dengan label demo browser.

**Narasi siap baca**

> Sumber proyek disimpan pada GitHub agar dapat dibagikan dan ditinjau. Sebelum mengunggah, kami memeriksa bahwa credential, file environment, database lokal dan file runtime tidak ikut masuk. Yang dibagikan adalah sumber aplikasi, template workflow, konfigurasi contoh, dokumen dan hasil uji yang tidak memuat rahasia.
>
> GitHub Actions menjalankan pemeriksaan backend, autentikasi dan konfigurasi, lalu menerbitkan folder static ke GitHub Pages. Setelah status berhasil, kami membuka alamat website untuk memeriksa bahwa halaman yang baru benar-benar tersedia.
>
> Pada alamat publik ini, login dan seluruh alur adalah simulasi browser. n8n dan Azure tetap berjalan melalui backend lokal yang tadi kami peragakan. Karena itu deploy halaman berhasil tidak boleh disamakan dengan menempatkan seluruh backend AI di internet.

**Bukti dan penyuntingan**: tunjukkan status success dan halaman yang dimuat. Jangan membacakan access token atau melakukan login GitHub di dalam rekaman.

## Adegan 17 Kontribusi dan penutup

Waktu 29.00–30.00. Ketiga anggota dapat tampil bergantian atau bersama pada satu slide.

**Langkah di layar**

- Tampilkan tiga nama dan kontribusi yang telah disesuaikan dengan pekerjaan aktual.
- Sorot paket video, presentasi dan file sumber.
- Akhiri pada tautan repository dan identitas kelompok.

**Narasi siap baca**

> Dari tutorial ini, kita dapat melihat hubungan antara antarmuka, backend, database, akun, workflow n8n dan model Azure. Agent membantu memperoleh informasi dari alat, sedangkan keputusan transaksi tetap diperiksa aplikasi dan dikonfirmasi pengunjung.
>
> Kontribusi saya, Angel, adalah [isi pekerjaan yang benar-benar dilakukan]. Kontribusi [anggota kedua] adalah [isi pekerjaan aktual]. Kontribusi [anggota ketiga] adalah [isi pekerjaan aktual]. Kami menyiapkan video tutorial, presentasi dan sumber proyek sebagai berkas tugas besar.
>
> Pengembangan berikutnya dapat mencakup validasi katalog bersama klinik, akun pasien per orang dan hosting backend yang sesuai. Fitur tersebut belum kami klaim sudah tersedia. Terima kasih telah menyimak tutorial BeautyClinic.

**Bukti dan penyuntingan**: isi semua placeholder sebelum merekam. Jangan menyebut tugas sudah disubmit kecuali pengumpulan benar-benar selesai.

## Lampiran A Latihan penyusunan antarmuka

Latihan ini memberi footage proses mengetik tanpa mengubah aplikasi utama. Buat folder terpisah, misalnya BeautyClinic-Latihan-Video, di luar repository. Buka folder tersebut pada jendela editor lain. Buat index.html, style.css dan app.js. Contoh sengaja hanya memperlihatkan struktur form dan interaksi sederhana, bukan versi lengkap aplikasi.

Isi index.html berikut, lalu buka di browser. Menampilkan halaman latihan ini tidak membutuhkan Docker atau credential.

```html
<!doctype html>
<html lang="id">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Latihan BeautyClinic</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <main class="card">
    <h1>Kebutuhan pengunjung</h1>
    <form id="profile-form">
      <label for="concern">Keluhan atau kebutuhan</label>
      <textarea id="concern" required></textarea>
      <label for="budget">Anggaran produk tambahan</label>
      <input id="budget" type="number" min="0" value="200000">
      <button type="submit">Lihat ringkasan</button>
    </form>
    <p id="result" role="status"></p>
  </main>
  <script src="app.js"></script>
</body>
</html>
```

Isi style.css untuk memperlihatkan perubahan hasil sebelum dan sesudah CSS ditambahkan.

```css
body { margin: 0; background: #f4f6f1; color: #173f39;
       font-family: Arial, sans-serif; padding: 24px; }
.card { max-width: 560px; margin: 40px auto;
        padding: 28px; background: white; border-radius: 16px; }
form { display: grid; gap: 12px; }
input, textarea, button { font: inherit; padding: 12px; }
button { background: #173f39; color: white; border: 0; }
```

Isi app.js dan peragakan submit. Ringkasan ini dibuat di browser tanpa API.

```javascript
document.getElementById('profile-form').addEventListener('submit', event => {
  event.preventDefault();
  const concern = document.getElementById('concern').value.trim();
  const budget = Number(document.getElementById('budget').value);
  document.getElementById('result').textContent =
    `${concern}. Anggaran produk Rp${budget.toLocaleString('id-ID')}.`;
});
```

Setelah demonstrasi, kembali ke file static pada proyek lengkap. Tunjukkan bahwa pola form, label, event submit dan textContent yang baru dibuat dipakai dalam aplikasi, dengan tambahan login, request API, hasil katalog dan konfirmasi booking. Jangan menimpa tiga file aplikasi utama dengan contoh latihan ini.

## Lampiran B Parameter workflow untuk dijelaskan

Gunakan n8n/workflow-ai.json sebagai sumber parameter lengkap. Nama menu UI bisa mengikuti versi terpasang; identifier node dan parameter pada JSON menjadi acuan. Workflow latihan tetap nonaktif dan menggunakan path berbeda. Workflow utama menggunakan ID beautyclinic-ai yang dipasang helper.

- Webhook: metode POST, path beautyclinic-ai untuk workflow utama, response mode menggunakan Respond to Webhook. Untuk latihan nonaktif gunakan beautyclinic-tutorial-draft.
- Verify context: HTTP Request POST ke http://clinic:8765/internal/tools. Header X-Clinic-Bridge mengambil nilai dari header request Webhook melalui expression. Jangan mengetik nilai rahasia secara literal.
- Clinic AI Agent: promptType define; text = {{ $json.message }}. System message berasal dari n8n/generate_workflows.py, membatasi rekomendasi opsional, penggunaan alat, anggaran dan klaim tindakan. Maksimum empat iterasi. Gunakan agent 3.1 sesuai template yang diuji.
- Microsoft Foundry Chat Model: node 1.1, autentikasi Azure OpenAI, endpoint type Foundry, base URL https://RESOURCE_ANDA.cognitiveservices.azure.com/openai/v1, model berupa nama deployment Azure, Responses API aktif. Isi credential di luar rekaman.
- Model options: timeout 30000 ms, maxRetries 0, maxTokens 1200. Extra body pada template mengatur store false, reasoning effort low, dan include reasoning.encrypted_content. Pengaturan store false tidak menghapus kebijakan retensi provider.
- get_catalog dan recommend_products: HTTP Request Tool POST ke endpoint internal yang sama; body berisi context_token, nama tool dan args object kosong. Profil pengguna tetap ditentukan backend.
- get_available_slots: HTTP Request Tool POST; args berisi date yang dipilih model menggunakan $fromAI. Tidak menerima perintah membuat booking.
- Format AI response: Code node mengubah output menjadi reply, mode n8n_ai dan request_id dari Verify context.
- Respond: Respond to Webhook dengan body JSON dari item saat ini.

Expression header yang boleh ditampilkan karena hanya membaca nilai runtime, bukan menulis key literal:

```javascript
{{ $('Webhook').first().json.headers['x-clinic-bridge'] }}
```

Contoh body expression Verify context. Pada tampilan JSON workflow, expression diawali tanda sama dengan; editor expression n8n dapat menampilkan bagian kurung kurawalnya saja.

```javascript
={{ JSON.stringify({
  context_token: $('Webhook').first().json.body.context_token,
  tool: 'verify_context',
  args: {}
}) }}
```

Untuk get_catalog atau recommend_products, ganti tool sesuai nama alat dan pertahankan args kosong. Contoh body alat jadwal:

```javascript
={{ JSON.stringify({
  context_token: $('Webhook').first().json.body.context_token,
  tool: 'get_available_slots',
  args: {
    date: $fromAI('date', 'Requested consultation date YYYY-MM-DD', 'string')
  }
}) }}
```

Jalur koneksi utama: Webhook → Verify context → Clinic AI Agent → Format AI response → Respond. Koneksi model memakai ai_languageModel menuju agent. Tiga tool masing-masing memakai ai_tool menuju agent. Agent tidak memakai memory chat node tambahan pada template ini; jangan menyebutnya mengingat seluruh percakapan tanpa batas.

Code pada Format AI response:

```javascript
return [{ json: {
  reply: String($json.output || ''),
  mode: 'n8n_ai',
  request_id: $('Verify context').first().json.request_id
} }];
```

Contoh isi system message pendek untuk penjelasan lisan: jawab bahasa Indonesia, gunakan minimal satu alat baca untuk fakta katalog atau jadwal, tawarkan produk secara opsional sesuai profil, bedakan kandidat dari paket, jangan mendiagnosis, jangan mengklaim booking atau pembayaran selesai, dan arahkan konfirmasi ke aplikasi. Template lengkap pada generator tetap menjadi sumber yang digunakan untuk runtime.

## Lampiran C Urutan instalasi baru dan publikasi

Pada komputer baru: siapkan Docker Desktop, Git dan Python; clone repository; jalankan python n8n/setup.py; jalankan docker compose up -d --build. Selesaikan setup akun pemilik n8n di port 5678 di luar rekaman. Isi tiga variabel Azure pada .env lokal berdasarkan .env.example. Jalankan helper validasi lalu --apply. Buka aplikasi port 8765, login beauty.user, isi profil fiktif dan uji chat. Lihat docs/azure-setup.md serta docs/user-access.md jika terjadi perbedaan.

Jangan mengisi AZURE_OPENAI_API_KEY melalui perintah terminal yang sedang direkam. Jangan menyalin seluruh source ZIP n8n ke repository proyek. Image Docker yang dipatok sudah menyediakan runtime n8n; JSON workflow proyek merupakan bagian yang dibagikan.

Repository saat ini sudah terhubung ke https://github.com/Arndyka/BeautyClinic-Agentic-AI. Untuk menjelaskan publikasi yang sudah dilakukan, tampilkan source workflow, riwayat commit, run Actions berhasil dan website. Tidak perlu membuat commit kosong atau mengunggah ulang hanya untuk mendapatkan footage.

Untuk peserta yang ingin membuat salinan pada akun GitHub sendiri, gunakan Fork atau buat repository baru, kemudian pastikan remote mengarah ke repository miliknya. Git clone dari repository ini tidak otomatis memberi hak push ke akun pemilik. Jangan menjalankan git init di dalam checkout yang sudah memiliki .git.

Pada Settings → Pages, pilih GitHub Actions sebagai sumber build/deployment jika diperlukan. Jika memakai fork, aktifkan workflow Actions pada repository tersebut. Nama default branch pada workflow adalah main; sesuaikan dengan branch repository bila berbeda. Link Pages berasal dari hasil deployment, bukan URL yang diasumsikan sebelum berhasil.

Untuk mengunggah perubahan yang memang sudah ditinjau, pilih file secara eksplisit. Contoh berikut hanya untuk perubahan antarmuka; ganti daftar file sesuai pekerjaan sebenarnya.

```powershell
git status --short
git diff -- static/index.html static/style.css static/app.js
git add static/index.html static/style.css static/app.js
git diff --cached --check
git diff --cached
git commit -m "docs: demonstrate clinic interface"
git push origin main
```

Periksa output sebelum direkam atau dibagikan. Hindari git add . tanpa pemeriksaan saat baru belajar karena dapat menyertakan file yang tidak dimaksudkan. Jangan membuka isi .env untuk membuktikan key tersedia.

## Lampiran D Perintah pengujian tambahan

Perintah berikut memanggil model nyata dan dapat memakai kuota atau menimbulkan biaya. Jalankan satu kali bila memang memerlukan bukti baru, bukan untuk setiap potongan video.

```powershell
docker compose exec -T n8n n8n --version
python tests/n8n_ai_smoke.py --live --runtime docker --n8n-version 2.49.8
```

Smoke login sebagai beauty.user, menjalankan dua chat yang dapat melewati model, memeriksa tiga gate lokal, lalu logout. Satu chat dapat memerlukan beberapa panggilan model. Jika akun demo memiliki password awal berbeda, helper tes memakai environment BEAUTYCLINIC_TEST_PASSWORD; pengisiannya dilakukan di luar rekaman. Jangan menampilkan laporan runtime mentah yang belum diperiksa isinya.

Tes browser memerlukan Node, Playwright dan Chromium yang sudah tersedia pada lingkungan pengujian. Perintah ini bukan prasyarat menjalankan aplikasi. Untuk video utama cukup tunjukkan laporan tes dan demonstrasi UI. Jika menjalankannya, user_access tidak membuat booking atau chat model; browser_demo dan local_frontend menguji transaksi contoh sehingga jalankan pada data uji yang sesuai.

```powershell
node tests/user_access.cjs http://127.0.0.1:8765/
node tests/user_access.cjs https://arndyka.github.io/BeautyClinic-Agentic-AI/
```

Hasil acuan pada 1 Desember 2026: 20 backend, 6 auth, 7 konfigurasi; 23 pemeriksaan akses pada Docker dan Pages; 20 regresi browser; 7 alur UI backend terisolasi; serta 8 pemeriksaan Azure setelah login. Angka-angka ini memiliki cakupan berbeda, sehingga jangan dijumlahkan lalu diklaim sebagai satu suite yang dijalankan sekaligus.

## Lampiran E Jika rekaman mengalami kendala

- Docker belum siap: buka Docker Desktop dan tunggu engine siap. Jalankan docker compose ps. Jangan menghapus volume sebagai langkah pertama.
- Port sudah dipakai: gunakan aplikasi proyek yang sedang berjalan atau cari proses milik proyek. Jangan menghentikan proses lain yang tidak dikenal.
- python tidak ditemukan: pastikan Python tersedia di PATH atau gunakan peluncur Python yang memang terpasang. Ganti awalan perintah secara konsisten, misalnya py -3 pada Windows bila tersedia.
- Akun baru tidak bisa login: periksa huruf username, password demo dan mode website. Variabel password awal hanya berlaku saat akun pertama dibuat; mengubah environment tidak mereset akun lama.
- Terlalu banyak percobaan login: tunggu sekitar satu menit sebelum mencoba lagi. Jangan menghapus pembatasan hanya untuk mempercepat pengambilan gambar.
- AI error 502 atau timeout: hentikan narasi klaim sukses, periksa status n8n dan konfigurasi tanpa memperlihatkan secret. Jika mencoba lagi, lakukan satu pengulangan terkontrol. Jika tetap gagal, tampilkan keterbatasan dan gunakan bukti sebelumnya dengan label tanggal; jangan menyebutnya live.
- Label masih n8n_simulation: mode tersebut memang tanpa LLM. Ikuti helper Azure untuk aktivasi bila credential tersedia. Jangan hanya mengganti label tampilan.
- Produk tidak muncul: periksa anggaran, alergi, kategori dimiliki, stok dan kebutuhan peninjauan. Setelah menolak produk, tombol rekomendasi merupakan permintaan eksplisit untuk membuka pilihan kembali.
- Slot kosong: pilih tanggal mendatang yang tersedia dalam 21 hari dan bukan Minggu. Jangan mengubah jam komputer untuk memaksa jadwal.
- Panel admin tidak muncul: pastikan login beauty.admin. Tombol user yang disembunyikan bukan error.
- Tidak ada daftar execution n8n: proyek menonaktifkan penyimpanan execution secara default. Gunakan jawaban aplikasi, jejak alat backend, dan laporan uji; jangan mengaktifkan penyimpanan chat sensitif hanya demi screenshot.
- Halaman Pages berbeda: tunggu Actions selesai dan muat ulang. GitHub Pages tetap tidak menyediakan backend lokal atau Azure.
- Teks video kecil atau suara buruk: ulangi bagian tersebut setelah memperbesar font atau memperbaiki sumber audio. Jangan mengorbankan keterbacaan hanya agar semua jendela muat dalam satu layar.

## Lampiran F Menyunting dan menyiapkan pengumpulan

Susun klip sesuai rundown. Clipchamp dapat digunakan untuk memangkas, menggabungkan klip dan mengekspor MP4; editor lain yang sudah dikuasai juga dapat dipakai. Potong diam, salah ucapan dan proses instalasi panjang. Tambahkan kartu judul tiap bab dan caption untuk perintah penting. Bedakan label Rekaman aplikasi lokal dengan Demo GitHub Pages. Ketika memakai screenshot atau laporan lama, tampilkan tanggal bukti. Hindari efek transisi panjang yang mengurangi waktu penjelasan.

Pilih gambar layar lebih dahulu, kemudian rapikan narasi. Bila merekam suara terpisah, selaraskan kalimat dengan tindakan yang terlihat. Tambahkan subtitle bila memungkinkan dan koreksi ejaan n8n, Azure, SQLite, deployment, username serta nominal rupiah. Tidak perlu membacakan setiap baris kode; jelaskan input, proses, keluaran dan alasan aturan penting.

Ekspor video akhir, misalnya Video_Tutorial_BeautyClinic_Kelompok_[Nomor].mp4. Putar hasil ekspor dari awal hingga akhir, termasuk pada ukuran layar laptop biasa. Periksa semua nama, suara, teks, hasil tes, dan bagian saat credential diisi. Pastikan tidak ada frame yang memperlihatkan rahasia. Jangan hanya memeriksa file project editor.

Siapkan folder pengumpulan berisi video final, Presentasi_BeautyClinic_Agentic_AI_v3.pptx yang telah disesuaikan bila perlu, ZIP sumber terbaru, serta README/panduan akun. Presentasi v3 mendahului layar login, sehingga tambahkan penjelasan akses user/admin pada presentasi sebelum digunakan. Jangan menyebut materi v3 sudah memuat perubahan login bila belum diperbarui.

Jika dosen meminta link, gunakan layanan dan pengaturan akses yang ditentukan dosen. YouTube, Drive atau layanan lain bukan format wajib yang sudah ditetapkan dalam instruksi awal. Periksa link dari browser tanpa akun untuk memastikan dapat diakses pihak yang dituju, sesuai kebijakan privasi layanan. Simpan file master dan cadangan sebelum pengumpulan.

Usulan jadwal: 2 Desember meninjau naskah dan melengkapi anggota; 3 Desember merekam bagian kode serta workflow; 4 Desember merekam demo dan narasi; 5 Desember menyunting; 6 Desember meninjau ekspor dan paket; 7 Desember mengumpulkan sebelum pukul 12.00 WIB. Ini rencana kerja, bukan laporan pekerjaan yang sudah terjadi.

## Referensi

- Sumber proyek dan README: https://github.com/Arndyka/BeautyClinic-Agentic-AI
- Panduan akun dan bukti: docs/user-access.md dan docs/user-access-verification.md pada repository.
- Konfigurasi dan bukti Azure: docs/azure-setup.md, docs/azure-verification.md dan docs/n8n-ai-auth-runtime-result.json.
- OBS Quick Start Guide: https://obsproject.com/kb/quick-start-guide
- OBS Standard Recording Output Guide: https://obsproject.com/kb/standard-recording-output-guide
- OBS Window Capture Sources: https://obsproject.com/kb/window-capture-sources
- Rilis resmi OBS dan paket ARM64: https://github.com/obsproject/obs-studio/releases/latest
- Panduan OBS Windows on ARM: https://obsproject.com/kb/windows-on-arm
- Perekaman layar Windows 11: https://www.microsoft.com/en-us/windows/learning-center/how-to-record-screen-windows-11
- Penyuntingan Clipchamp: https://support.microsoft.com/en-us/clipchamp/how-to-edit-a-video-in-clipchamp
- Ekspor Clipchamp: https://support.microsoft.com/en-us/clipchamp/exporting-and-saving-a-video-in-clipchamp
- GitHub Pages workflow: https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages
- n8n Docker: https://docs.n8n.io/hosting/installation/docker/
- Azure Responses: https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/responses

Rujukan teknis mengikuti dokumentasi resmi dan kode proyek. Ketentuan akademik serta tenggat berasal dari instruksi tugas yang diberikan, bukan dari dokumentasi produk.
