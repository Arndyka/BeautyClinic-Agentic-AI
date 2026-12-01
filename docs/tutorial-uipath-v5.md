# Panduan Pembuatan dan Rekaman BeautyClinic dengan UiPath

Versi 5 untuk UiPath Maestro di VS Code

Panduan ini membantu kelompok membangun ulang alur BeautyClinic pada kanvas UiPath dan merekam proses pembuatannya. Fokus video adalah menambah node, mengisi parameter, menghubungkan langkah, memasang alat pada agent, menjalankan trigger, serta membuktikan hasilnya melalui website. Rekam interaksi nyata di editor; presentasi hasil akhir menjadi bagian penutup.

Judul proyek: Implementasi Agen Penjadwalan Konsultasi Klinik Kecantikan Rekomendasi Perawatan dan Produk serta Manajemen Slot Berbasis Agentic AI. Kelompok beranggotakan tiga orang. Angel Lastriani Munthe, NIM 101012580020, sudah tercantum. Nama dan NIM anggota kedua serta ketiga diisi sebelum pengumpulan.

Platform yang digunakan adalah UiPath Maestro Flow. File berakhiran `.flow` dibuka di extension UiPath pada VS Code. Editor ini berbeda dari UiPath Studio Desktop yang memakai activity XAML. Gunakan nama menu yang muncul di Maestro, seperti Add node, Parameters, Variables, dan Run Debug.

## 1 Hasil yang perlu ditunjukkan

- Flow utama menerima kebutuhan pengunjung dan data katalog serta slot dari backend.
- Percabangan memisahkan permintaan yang boleh diproses agent dari permintaan yang perlu arahan aman.
- Autonomous agent menggunakan model Azure dan memilih alat baca katalog, rekomendasi, atau slot.
- Tiga subflow menyediakan data baca sesuai input. Agent tidak mempunyai alat untuk membuat atau membatalkan reservasi.
- Website menampilkan hasil, lalu meminta konfirmasi sebelum backend menyimpan reservasi simulasi.
- Login pengunjung dan admin memperlihatkan hak akses berbeda.

Contoh demonstrasi utama menggunakan kulit kering, sudah memiliki pembersih, dan anggaran produk Rp200.000. Dua kandidat produk yang totalnya Rp215.000 harus dijelaskan sebagai pilihan alternatif apabila keduanya melebihi anggaran. Biaya konsultasi terpisah dari anggaran produk.

Seluruh nama klinik, tenaga konsultasi, produk, dan transaksi merupakan data contoh. Jangan memakai data pasien. Proyek tidak memberikan diagnosis, resep, persetujuan tindakan medis, pembayaran, atau pengiriman produk nyata.

## 2 Pembagian tugas dan susunan video

Pembagian berikut merupakan usulan agar ketiga anggota mendapat bagian yang jelas.

- Angel Lastriani Munthe menjelaskan masalah, tujuan, input pengunjung, dan demonstrasi user.
- Anggota kedua, nama dan NIM diisi, membangun Flow utama, percabangan, serta tiga subflow alat baca.
- Anggota ketiga, nama dan NIM diisi, menjelaskan koneksi Azure, agent, pengujian, akses admin, dan penyuntingan video.

Target durasi 25 sampai 35 menit merupakan saran produksi, bukan ketentuan dosen. Durasi dapat disesuaikan setelah latihan. Utamakan langkah pembuatan yang dapat diikuti penonton. Bagian menunggu proses atau mengetik kode panjang dapat dipercepat dengan label yang jelas.

Ketentuan pengumpulan: video tutorial pembuatan, presentasi proyek, dan file proyek dikumpulkan 7 Desember 2026 pukul 12.00 WIB. Jadwal presentasi 7 sampai 22 Desember 2026. Ketentuan pengajuan judul serta anggota yang diberikan adalah 25 November 2026 pukul 12.00 WIB. Jangan menyatakan pengajuan sudah dilakukan jika belum ada bukti pengumpulan.

## 3 Persiapan sebelum rekaman

Pastikan VS Code dan extension UiPath Maestro tersedia, akun sudah masuk ke tenant BeautyClinic, serta internet aktif. Model berjalan melalui UiPath Cloud dan Azure; laptop tetap menjalankan website dan database lokal. Sediakan project final sebagai referensi dan project latihan sebagai tempat rekonstruksi.

Simpan salinan project sebelum latihan. Jangan menghapus Flow final untuk merekam ulang. Buka lembar konfigurasi node dalam paket proyek pada jendela terpisah. Lembar tersebut memuat nama node, jenis, parameter, ekspresi, input, output, dan koneksinya. Salin ekspresi dari lembar itu agar referensi variabel tidak salah ketik.

Jalankan launcher `uipath/start-uipath.bat` dari folder repository. Alamat versi UiPath adalah `http://127.0.0.1:8766`. Launcher menggunakan PowerShell untuk proses ini tanpa mengubah kebijakan komputer secara permanen. Gunakan launcher dan project yang sama ketika merekam pengujian. Versi sebelumnya pada 8765 dapat tetap ada, sehingga perhatikan alamat browser dan badge mode.

Sebelum merekam, tutup halaman yang menampilkan secret, email pribadi, dan aplikasi yang berpotensi memunculkan notifikasi. Jangan membuka `.env`, `.uipath/.auth`, password manager, atau isi mentah folder `.flow-debug` pada rekaman. Pengaturan API key cukup dijelaskan melalui nama credential asset yang tersimpan.

Siapkan data contoh dan hasil yang diharapkan. Tanggal slot harus masih berada dalam rentang kalender aplikasi. Gunakan generator contoh input proyek agar timestamp dan tanggal tetap sesuai ketika video direkam beberapa hari kemudian.

## 4 Adegan pembuka dan masalah bisnis

Waktu usulan dua menit. Tampilkan judul, tiga anggota, dan halaman login website. Setelah itu pindah ke kanvas UiPath yang sudah selesai selama beberapa detik untuk memberi gambaran tujuan.

**Narasi siap dibaca**

> Kami membuat BeautyClinic untuk membantu pengunjung memahami pilihan perawatan, melihat produk tambahan yang sesuai kebutuhan dan anggaran, serta menjadwalkan konsultasi. Produk tambahan bersifat opsional. Pada proyek ini, UiPath mengatur alur agent, sedangkan website menjadi tempat pengunjung dan admin berinteraksi.
>
> Video ini memperlihatkan proses pembuatannya. Kami akan menambahkan node, mengisi parameter, menghubungkan alur, memasang alat pada agent, lalu menjalankan trigger dan memeriksa hasilnya.

Jelaskan rencana pendapatan sebagai layanan implementasi dan pemeliharaan otomasi kepada klinik. Penawaran produk dapat menjadi indikator bisnis, tetapi nilai reservasi simulasi tidak boleh disebut pendapatan yang telah diperoleh. Tampilkan biaya operasional model sebagai komponen yang perlu diukur.

## 5 Membuka editor dan membuat alur dasar

Waktu usulan dua menit. Buka ikon UiPath pada Activity Bar VS Code. Tunjukkan area Connect, daftar project, Resources, Issues, serta Build and Deploy. Buka file `Beauty_Clinic.flow`. Pada kanvas awal terdapat Manual trigger berbentuk lingkaran dengan ikon segitiga.

Untuk rekonstruksi, gunakan project latihan yang terpisah. Pilih Create New dan jenis Flow yang tersedia pada extension. Isi nama latihan yang berbeda dari project final. Pastikan editor menampilkan Manual trigger sebelum menambah langkah lain.

Klik Manual trigger untuk memunculkan Parameters. Tambahkan input bernama `request` bertipe Object. Input ini membawa pesan, profil kebutuhan, rekomendasi yang lolos aturan, katalog, slot, dan identitas permintaan. Jangan memasukkan API key atau username aplikasi sebagai input Flow.

**Narasi siap dibaca**

> Manual trigger merupakan titik awal proses. Saat diuji dari editor, kita mengisi input melalui dialog Run Debug. Saat dijalankan dari website, backend menyiapkan input yang sama dan memanggil UiPath. Jadi trigger manual juga dapat digunakan oleh integrasi, bukan hanya melalui klik manusia.

Perlihatkan bahwa menyimpan file belum menjalankan proses. Tombol Run Debug menjalankan pengujian, sedangkan Deploy menerbitkan versi solusi. Keduanya memiliki tujuan berbeda.

## 6 Menambah node dan menghubungkan panah

Waktu usulan tiga menit. Klik tombol **+ Add node** pada toolbar bawah atau tombol tambah pada output node. Pada pencarian, ketik `Script`. Pilih node tersebut lalu beri label **Validasi kebutuhan dan snapshot**.

Klik node dan buka Parameters. Isi script dari lembar konfigurasi untuk `validateRequest`. Script memeriksa bentuk input, batas waktu data, persetujuan produk, dan apakah permintaan perlu arahan aman. Penonton perlu melihat field yang diisi dan memahami tujuannya; kode lengkap dapat disediakan sebagai lampiran.

Tunjukkan cara mengatur posisi node. Arahkan pointer ke badan atau judul node, tahan tombol kiri mouse, lalu seret ke posisi baru. Menyeret badan node hanya mengubah tata letak. Untuk menghubungkan proses, arahkan pointer ke handle output node, tahan, lalu tarik ke handle input node tujuan. Lepas saat target tersorot.

Hubungkan **Manual trigger → Validasi kebutuhan dan snapshot**. Klik garis sambungan untuk melihat parameter edge bila tersedia. Pilih Fit to screen agar seluruh alur terlihat. Gunakan Undo jika sambungan salah, kemudian ulangi; hindari menghapus node final tanpa cadangan.

**Narasi siap dibaca**

> Ada dua gerakan yang berbeda. Menyeret badan node merapikan posisi, sedangkan menyeret handle membuat hubungan proses. Panah dari trigger menuju validasi berarti data diterima lebih dahulu, lalu diperiksa sebelum diteruskan.

Bila editor menambahkan sambungan otomatis melalui tombol tambah pada output, jelaskan bahwa langkah tersebut menghasilkan hubungan yang sama. Jangan mengaku menarik panah manual jika yang direkam adalah sambungan otomatis.

## 7 Membuat percabangan proses

Waktu usulan tiga menit. Tambahkan node **Decision** dan beri label **Boleh dibantu agen**. Hubungkan output validasi ke Decision. Pada Parameters, gunakan kondisi sesuai lembar konfigurasi sehingga cabang yang diizinkan menuju agent dan cabang lain menuju script arahan aman.

Tambahkan Script dengan label **Arahan aman tanpa panggilan LLM**. Hubungkan cabang yang tidak diizinkan ke script ini. Tambahkan End untuk menyelesaikan cabang tersebut. Node End menandai akhir proses; ia tidak berarti reservasi sudah dibuat.

Jelaskan aliran variabel melalui contoh referensi yang dipakai proyek, yaitu `$vars.start.output.request`. Nama setelah `$vars` harus sesuai ID node. Mengganti label tampilan tidak selalu mengubah ID node. Karena itu, salin ekspresi dari lembar konfigurasi dan sesuaikan jika ID pada project latihan berbeda.

**Narasi siap dibaca**

> Decision menentukan jalur proses berdasarkan hasil pemeriksaan. Permintaan yang memerlukan peninjauan mendapat arahan yang sesuai tanpa memanggil model. Dalam penggunaan melalui website, pemeriksaan awal juga dilakukan di backend sebelum data dikirim ke UiPath.

Tampilkan dua panah keluar dari Decision dan sebutkan kondisi masing-masing. Jangan hanya menunjukkan bentuk belah ketupat tanpa memperlihatkan ekspresi yang mengendalikan cabangnya.

## 8 Membuat tiga alat baca sebagai subflow

Waktu usulan empat menit. Buat tiga project Flow di dalam solusi: `Clinic_Read_Catalog`, `Clinic_Recommend_Products`, dan `Clinic_Read_Slots`. Masing-masing menerima data yang telah disiapkan untuk permintaan tersebut, menjalankan Script, mengisi variabel output, lalu selesai.

Bangun subflow katalog lebih dahulu. Tampilkan trigger, input Object, Script, pemetaan output `result`, dan End. Hubungkan node secara berurutan. Script hanya mengembalikan bagian data yang diizinkan; tidak melakukan transaksi. Jalankan subflow dengan input fiktif dan tunjukkan output yang sama bentuknya dengan kontrak.

Ulangi pola untuk rekomendasi dan slot. Subflow rekomendasi menggunakan kandidat yang telah disaring backend, termasuk penjelasan anggaran. Subflow slot menggunakan daftar slot pada snapshot tanggal yang diminta. Ketersediaan tersebut dibaca saat permintaan dibuat dan diperiksa kembali saat reservasi dikonfirmasi.

**Narasi siap dibaca**

> Agent mempunyai tiga alat yang berbeda. Alat katalog menjelaskan layanan dan produk contoh, alat rekomendasi membaca pilihan yang lolos aturan kebutuhan dan anggaran, sedangkan alat slot membaca waktu konsultasi. Ketiganya hanya membaca data. Agent tidak diberi alat untuk menulis reservasi atau mengurangi stok.

Perlihatkan bahwa ketiga subflow muncul sebagai resource yang dapat digunakan oleh agent. Penjelasan ini penting agar penonton memahami hubungan antara project Flow dan alat yang dipanggil model.

## 9 Menghubungkan model Azure dan Autonomous agent

Waktu usulan empat menit. Konfigurasi credential dilakukan sebelum rekaman atau pada adegan terpisah tanpa menampilkan nilainya. Pada Automation Cloud, buka Admin, AI Trust Layer, lalu LLM configurations. Pilih DefaultTenant, product Agents, dan feature Design Evaluate and Deploy.

Gunakan model `gpt-5.4-mini-2026-03-17`, API Type **OpenAI Responses**, konektor **Microsoft Azure OpenAI**, serta deployment `gpt-5.4-mini-TaskForce`. Pada koneksi Azure, field API key dapat menggunakan **Use credential asset**. Pilih asset `BeautyClinic_AzureOpenAI`. Tampilkan nama asset saja; nilai key tidak diperlukan dalam video. Jalankan Test configuration, lalu Save setelah validasi berhasil.

Kembali ke Flow utama. Tambahkan **Autonomous agent** dan beri label **Agen Konsultasi Beauty Clinic**. Hubungkan cabang Decision yang diizinkan ke node agent. Pada Parameters, pilih model yang sudah dikonfigurasi. Masukkan system prompt dan user prompt dari lembar konfigurasi.

System prompt menetapkan peran, batas penggunaan katalog, kebutuhan memanggil alat, larangan mengarang ID, dan penawaran produk yang opsional. User prompt membawa pesan pengunjung dan konteks permintaan. Atur batas iterasi sesuai project agar satu percakapan tidak melakukan pemanggilan tanpa batas.

Tambahkan ketiga subflow sebagai tool resource agent. Hubungkan handle Tools milik agent ke resource alat, bukan ke panah urutan utama. Petakan input alat dari data permintaan yang sudah tervalidasi. Jangan menyerahkan identitas akun atau akses tulis kepada model.

**Narasi siap dibaca**

> Model Azure membantu memahami pertanyaan dan memilih alat yang diperlukan. Bagian agentic terlihat ketika agent memanggil alat, membaca hasilnya, lalu menyusun jawaban. Hubungan Tools berbeda dari panah urutan proses. Panah urutan menentukan langkah berikutnya, sedangkan koneksi Tools memberi kemampuan yang boleh digunakan agent.

Jangan menyebut satu HTTP request biasa sebagai agent yang memilih alat. Dalam demonstrasi, buka detail eksekusi untuk memperlihatkan pemanggilan alat yang benar-benar terjadi.

## 10 Memeriksa hasil dan membuat output

Waktu usulan dua menit. Tambahkan Script berlabel **Periksa ID produk dan slot** setelah agent. Isi script pemeriksaan dari lembar konfigurasi. Script memeriksa hasil agent dan memastikan ID yang dikembalikan berasal dari data yang diberikan.

Tambahkan pemetaan output yang digunakan project, lalu End berlabel **Selesai tampilkan pilihan**. Variabel keluaran utama bernama `result` dan bertipe Object. Isinya mencakup identitas permintaan, rute jawaban, teks, ID produk atau slot yang dipilih, serta penanda apakah model dipanggil.

**Narasi siap dibaca**

> Jawaban model masih harus diperiksa. Jika ID produk atau slot tidak ada dalam data permintaan, proses tidak boleh dianggap berhasil. Output Flow merupakan informasi dan usulan pilihan. Reservasi baru dibuat melalui konfirmasi terpisah pada website.

Tunjukkan pemetaan variabel output secara nyata. Variabel yang terlihat pada sebuah node belum tentu otomatis menjadi output proses. Pada Script `formatResult` dan `guardedResult`, buka **Advanced → Update Variable**, pilih target `result`, dan isi ekspresi output Script masing-masing. Ini merupakan pengaturan pada node, bukan node terpisah. Periksa juga pemetaan output pada kedua End sesuai lembar konfigurasi.

## 11 Menjalankan trigger dan membaca bukti

Waktu usulan tiga menit. Simpan project, lalu periksa panel Issues. Selesaikan error referensi variabel atau node yang belum terhubung sebelum menekan Run Debug.

Klik ikon segitiga **Run Debug** pada toolbar bawah. Pilih entry point Manual trigger bila diminta. Tempel contoh objek `request` dari paket atau generator. Jalankan sekali dan tunggu hasil. Jangan mengulang tombol hanya karena model belum selesai merespons.

Buka panel **Executions**. Pilih eksekusi yang baru dijalankan dan tampilkan urutan node, jalur Decision, pemanggilan agent, alat yang dipakai, serta output `result`. Status Completed dan keluaran yang terbaca harus ditunjukkan bersama. Jika hasil belum dapat dibaca atau proses gagal, tampilkan sebagai masalah yang harus diperbaiki.

**Narasi siap dibaca**

> Sekarang saya menjalankan Flow dari Manual trigger. Data contoh masuk ke validasi, melewati percabangan, dan diteruskan ke agent. Pada detail eksekusi kita memeriksa alat yang dipanggil dan hasil akhirnya. Tampilan kanvas saja belum menjadi bukti bahwa integrasi sudah berhasil.

Lakukan pengujian kedua untuk pertanyaan slot dengan tanggal yang valid. Catat perbedaan rute serta alat yang dipakai. Hasil dua contoh ini dapat dimasukkan ke slide pengujian.

## 12 Demonstrasi website dan akses admin

Waktu usulan empat menit. Buka website lokal versi UiPath pada port 8766. Login sebagai `beauty.user` dengan password demo `admin123`. Tunjukkan badge mode UiPath. Isi profil contoh, lalu klik Lihat rekomendasi saya.

Kirim pertanyaan produk di chat. Setelah hasil muncul, buka jejak aktivitas dan perlihatkan identitas eksekusi UiPath. Jelaskan bahwa rekomendasi pada tombol formulir menggunakan aturan backend, sementara chat yang memenuhi syarat menjalankan Flow dan model.

Pilih satu produk yang sesuai anggaran, atau lewati produk. Pilih slot yang tersedia. Tampilkan ringkasan dan tekan konfirmasi hanya setelah pilihan diperiksa. Buka Reservasi Saya untuk menunjukkan transaksi simulasi tersimpan.

Keluar, lalu masuk sebagai `beauty.admin` dengan password demo yang sama. Buka Panel Klinik, lihat reservasi, dan peragakan pengelolaan satu slot contoh. Jangan memblokir slot yang dipakai pengujian lain. Kembali sebagai user bila ingin menunjukkan bahwa panel admin tidak tersedia bagi pengunjung.

**Narasi siap dibaca**

> Website menjadi antarmuka penggunaan sehari-hari. Pengunjung dapat melihat rekomendasi, berdiskusi dengan agent, lalu memilih konsultasi dan produk secara sukarela. Saat konfirmasi, backend memeriksa ulang slot, stok, dan anggaran. Admin memiliki panel pengelolaan yang tidak tersedia pada akun pengunjung.

Jika menampilkan GitHub Pages, jelaskan bahwa halaman publik tersebut adalah simulasi browser. Untuk membuktikan koneksi UiPath dan Azure, gunakan website lokal dan bukti eksekusi Flow.

## 13 Skenario pemeriksaan sebelum video final

- Produk sesuai kebutuhan: jenis kulit kering, sudah punya pembersih, tidak ada kebutuhan peninjauan; hasil memakai kandidat yang diizinkan.
- Anggaran terbatas: kandidat total Rp215.000 dengan anggaran Rp200.000; jangan menjanjikan semua produk masuk anggaran.
- Produk ditolak: pengunjung menyatakan tidak ingin produk; penawaran tambahan berhenti sampai ia memberi persetujuan kembali melalui tindakan rekomendasi.
- Perlu peninjauan: data contoh yang ditandai perlu penilaian tenaga medis mendapat arahan tanpa proses model yang tidak diperlukan.
- Slot konsultasi: pertanyaan tanggal valid menghasilkan daftar dari snapshot, lalu pemesanan memeriksa ulang kondisi saat konfirmasi.
- Hak akses: user tidak bisa memakai endpoint admin; admin dapat membuka Panel Klinik.
- Integrasi gagal: koneksi atau output yang gagal tidak diam-diam diganti dengan jawaban n8n atau model lain.

Jangan mengklaim semua skenario lulus hanya karena satu percakapan berhasil. Gunakan laporan verifikasi yang disertakan dan jalankan ulang contoh utama sebelum merekam.

## 14 Cara mengambil dan menyunting video

Gunakan perekam layar yang tersedia, misalnya OBS Studio atau Snipping Tool Windows. Untuk OBS, tambahkan Window Capture untuk VS Code dan browser, atau Display Capture bila perpindahan jendela perlu direkam. Atur hasil 1920 kali 1080, 30 fps, dan mikrofon yang jelas. Pengaturan ini merupakan usulan produksi.

Rekam uji 15 detik, lalu putar ulang. Pastikan tulisan Parameters terbaca, pointer terlihat, suara tidak terlalu kecil, dan tidak ada notifikasi pribadi. Rekam satu adegan per berkas agar bagian yang salah mudah diulang. Beri nama berkas berurutan, misalnya `01_pembuka`, `02_trigger`, dan `03_node_dan_koneksi`.

Ketika menarik koneksi, gerakkan pointer perlahan dan berhenti satu detik sebelum serta sesudah melepasnya. Perbesar kanvas saat mengisi parameter. Saat menunjukkan keseluruhan arsitektur, gunakan Fit to screen. Tutup sidebar chat yang tidak diperlukan supaya kanvas lebih luas.

Narasi dapat direkam langsung atau sebagai voice-over. Jika menggunakan voice-over, ikuti tindakan yang benar-benar terlihat. Jangan menyebut klik, drag, hasil sukses, atau alat yang dipanggil apabila rekaman tidak memperlihatkannya.

Pada penyuntingan, potong bagian menunggu yang panjang, tambah judul adegan, dan beri label saat video dipercepat. Pertahankan urutan input, proses, dan hasil. Jika menggunakan OBS dengan format MKV, lakukan remux ke MP4 setelah selesai. Putar MP4 hasil ekspor dari awal sampai akhir sebelum pengumpulan.

Video final harus menyisakan waktu cukup untuk memperlihatkan hasil pengujian dan batas proyek. Hindari menutup video hanya dengan kalimat bahwa aplikasi berhasil tanpa menunjukkan buktinya.

## 15 Daftar berkas untuk pengumpulan

Siapkan video MP4 hasil rekaman, slide presentasi versi UiPath, source website dan backend, solusi UiPath beserta tiga subflow, panduan menjalankan, lembar konfigurasi node, contoh input, dan laporan verifikasi. Isi nama serta NIM anggota yang masih kosong.

Jangan sertakan `.env`, credential export, `.auth`, database berisi data pribadi, folder `.runtime`, `.flow-debug`, cache, atau `node_modules`. Koneksi Azure dan model yang terikat ke tenant perlu dikonfigurasi kembali bila project dipindahkan ke akun lain. File Flow yang dapat dibuka belum berarti credential ikut tersedia.

**Narasi penutup siap dibaca**

> Proyek ini menggabungkan website, aturan backend, UiPath Maestro, dan model Azure. Kami telah menunjukkan proses menambahkan node, menghubungkan alur dan alat agent, mengatur parameter, menjalankan trigger, serta memeriksa hasil melalui website. Pengembangan berikutnya dapat menambahkan integrasi klinik nyata setelah kebutuhan akses, data, dan operasional disepakati.

## 16 Referensi teknis

- UiPath Maestro di VS Code: https://docs.uipath.com/maestro-automate/automation-cloud/latest/user-guide/build-in-vs-code
- Manual trigger: https://docs.uipath.com/maestro-automate/automation-cloud/latest/user-guide/node-manual-trigger
- Autonomous Agent: https://docs.uipath.com/maestro-automate/automation-cloud/latest/user-guide/node-agent
- Konfigurasi LLM: https://docs.uipath.com/automation-cloud/automation-cloud/latest/admin-guide/configuring-llms
- Azure OpenAI authentication: https://docs.uipath.com/integration-service/automation-cloud/latest/user-guide/uipath-microsoft-azureopenai-authentication
- OBS Quick Start: https://obsproject.com/kb/quick-start-guide
- OBS Recording Output: https://obsproject.com/kb/standard-recording-output-guide
