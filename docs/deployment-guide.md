# Panduan GitHub Pages dan n8n lokal

Versi 2, 27 November 2026. Gunakan [VERIFICATION.md](VERIFICATION.md) untuk status publikasi dan hasil pemeriksaan terbaru. Dokumen ini menjelaskan cara menjalankan; adanya berkas konfigurasi tidak membuktikan layanan sudah aktif.

**Pembaruan akses akun 1 Desember:** aplikasi kini meminta login `beauty.user` atau `beauty.admin`, dengan password demo `admin123`. Login lokal menggunakan autentikasi server; login Pages merupakan simulasi. Ikuti [panduan akses akun](user-access.md). Login aplikasi ini terpisah dari akun pemilik n8n.

**Pembaruan 1 Desember 2026 pukul 20.21 WIB:** integrasi Azure Responses melalui n8n lokal telah lulus tujuh pemeriksaan setelah perbaikan penjelasan anggaran, termasuk dua percakapan yang memanggil model dan alat backend. Gunakan [panduan Azure](azure-setup.md) untuk konfigurasi model saat ini dan [bukti runtime AI](n8n-ai-runtime-result.json) untuk hasilnya. GitHub Pages tetap demo browser. Materi v3 mengikuti hasil Azure terbaru; Word, PPT, dan video v2 tetap menjadi arsip kondisi 27 November 2026.

Runtime lokal n8n **2.49.8 melalui Docker** telah diverifikasi pada 27 November 2026 pukul 20.40 WIB: tujuh pemeriksaan lulus, termasuk pemanggilan alat rekomendasi produk dan slot backend melalui workflow simulasi. Bukti historis ini memverifikasi `n8n_simulation`; pada tanggal tersebut API model eksternal untuk `n8n_ai` belum diuji.

## Tiga mode utama

| Mode | Tempat berjalan | Data reservasi | Pemakaian AI |
| --- | --- | --- | --- |
| Demo GitHub Pages | Browser pengunjung | Penyimpanan browser pada perangkat itu | Aturan simulasi; tanpa model API |
| `n8n_simulation` | Backend Python dan n8n lokal | SQLite backend lokal | Workflow aturan; tanpa LLM |
| `n8n_ai` | Backend Python dan n8n lokal | SQLite backend lokal | AI Agent, model API, dan alat baca |

Demo Pages adalah demonstrasi publik, bukan layanan pemesanan bersama. Dua browser atau perangkat tidak berbagi jadwal, stok, dan reservasi. Panel admin demo juga hanya memengaruhi data perangkat itu. [GitHub Pages menyediakan hosting statis HTML, CSS, dan JavaScript](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages).

Demo publik: <https://arndyka.github.io/BeautyClinic-Agentic-AI/>. Akses HTTP 200 serta alur rekomendasi, reservasi, pembatalan, dan tampilan ponsel pada situs publik telah diperiksa pada 27 November 2026. Rincian hasil berada pada laporan verifikasi. Situs tersebut tidak otomatis terhubung ke backend atau n8n pada komputer tim. `localhost` di perangkat pengunjung menunjuk perangkat pengunjung sendiri.

Jalur Python langsung dari versi 1 dapat tetap digunakan untuk kompatibilitas. Jalur tersebut bukan bukti bahwa workflow n8n berjalan; gunakan label mode serta jejak eksekusi untuk membedakannya.

## Siapkan proyek lokal

Prasyarat: Git, Python 3.10 atau lebih baru, Docker dengan Compose, dan browser. Docker Desktop harus telah berjalan bila menggunakan Windows. Port lokal 8765 dan 5678 harus tersedia.

```powershell
git clone https://github.com/Arndyka/BeautyClinic-Agentic-AI.git
cd BeautyClinic-Agentic-AI
python n8n/setup.py
docker compose up -d --build
docker compose ps
```

`n8n/setup.py` membuat `.env` lokal jika belum ada. Berkas yang sudah ada tidak ditimpa. Skrip menyiapkan nilai rahasia lokal, termasuk kunci penghubung backend dan workflow. Baca contoh konfigurasi di repo bila perlu menyesuaikan mode.

Compose menggunakan layanan `clinic` dan `n8n`. Aplikasi lokal berada di <http://127.0.0.1:8765> dan editor n8n di <http://127.0.0.1:5678>. Keduanya dibatasi ke loopback komputer tim. Jika server Python versi 1 masih berjalan pada port 8765, hentikan proses milik proyek tersebut dahulu.

Keberhasilan `docker compose ps` hanya menunjukkan keadaan container. Uji alur chat diperlukan untuk membuktikan webhook dan alat baca bekerja. Panduan resmi n8n menjelaskan penggunaan [Docker Compose](https://docs.n8n.io/hosting/installation/server-setups/docker-compose/); konfigurasi dalam repo ini disesuaikan untuk demo lokal.

## Impor dan aktifkan workflow simulasi

1. Buka editor n8n lokal. Selesaikan pembuatan akun pemilik lokal jika diminta.
2. Pada menu workflow, pilih **Import from File** dan pilih `n8n/workflow-simulation.json`.
3. Periksa node Webhook, verifikasi konteks, alat baca backend, penyusunan respons, dan respons webhook. Jangan mengganti alamat internal dengan URL dari pesan pengunjung.
4. Simpan, lalu pilih **Publish** atau **Activate** sesuai versi n8n. Gunakan URL webhook produksi, bukan URL pengujian yang hanya mendengarkan ketika sesi pengujian aktif.
5. Pastikan konfigurasi backend memakai nilai berikut. Host `n8n` merupakan nama layanan pada jaringan Compose; browser tetap menggunakan `127.0.0.1`.

```dotenv
AGENT_BACKEND=n8n
N8N_WORKFLOW_MODE=simulation
N8N_WEBHOOK_URL=http://n8n:5678/webhook/beautyclinic-simulation
```

6. Jika konfigurasi `.env` diubah, buat ulang layanan backend agar nilai baru terbaca.

```powershell
docker compose up -d --force-recreate clinic
```

7. Buka aplikasi lokal dan kirim pertanyaan kebutuhan produk atau jadwal. Pastikan label menunjukkan `n8n_simulation` dan jejak alat tampil pada aplikasi. Konfigurasi proyek tidak menyimpan execution data n8n secara default; jangan mengandalkan riwayat tersimpan sebagai satu-satunya bukti. Padankan respons aplikasi, hasil uji webhook, dan canvas workflow.

Workflow simulasi tidak memerlukan credential model dan tidak memakai LLM. Jangan menyebutnya AI model aktif saat presentasi. n8n mendukung [impor workflow dalam format JSON](https://docs.n8n.io/workflows/export-import/).

Jika mengimpor dan memublikasikan melalui CLI Docker, jalankan urutan berikut. Pada runtime proyek yang diuji, restart n8n setelah perintah publish diperlukan agar webhook produksi terdaftar pada proses yang berjalan.

```powershell
docker compose exec n8n n8n import:workflow --input=/workflows/workflow-simulation.json
docker compose exec n8n n8n publish:workflow --id=beautyclinic-simulation
docker compose restart n8n
```

Tunggu layanan kembali siap, kemudian uji chat dari aplikasi lokal. Jika workflow AI dipublikasikan melalui CLI, lakukan restart yang sama setelah publish dan tetap uji credential model secara terpisah.

## Autentikasi dan alat baca

Backend mengirim header `X-Clinic-Bridge` dan token konteks opak. Nilai rahasia `N8N_BRIDGE_SECRET` harus konsisten pada konfigurasi penghubung dan backend. Node verifikasi meneruskan header serta token ke `/internal/tools`; backend memverifikasi rahasia dan konteks yang ditandatangani.

Token konteks berumur pendek, terikat pada konteks permintaan di server, dan tidak memberi model kemampuan mengganti sesi atau profil. Model hanya memakai alat baca yang disediakan. Kunci admin tidak diteruskan ke model. Jika token tidak valid atau kedaluwarsa, permintaan ditolak; jangan menghapus pemeriksaan tersebut untuk melewati error.

Pembuatan, pembatalan, dan pemindahan reservasi tetap ditangani endpoint backend setelah konfirmasi pengunjung. SQLite menjadi sumber utama ketersediaan lokal. n8n dan LLM tidak mengganti validasi harga, stok, kepemilikan sesi, atau transaksi slot.

## Aktifkan workflow AI

Jalur saat ini memakai Azure Responses, node **Microsoft Foundry Chat Model 1.1**, dan **AI Agent 3.1** pada n8n Docker 2.49.8. Ikuti [panduan Azure lengkap](azure-setup.md) untuk penjelasan credential, biaya, alat, rotasi key, dan hasil pengujian.

1. Pastikan container berjalan. Pada clone baru, buka editor n8n di `http://127.0.0.1:5678` dan selesaikan pembuatan akun pemilik sebelum mengimpor credential. Akun pemilik pada komputer demo proyek sudah disiapkan.
2. Isi `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_DEPLOYMENT`, dan `AZURE_OPENAI_API_KEY` pada `.env` lokal menggunakan editor. Jangan memasukkan key pada workflow atau file contoh publik.
3. Jalankan validasi helper, kemudian terapkan konfigurasi:

```powershell
python n8n/configure_azure.py
python n8n/configure_azure.py --apply
```

Tanpa `--apply`, helper memvalidasi konfigurasi dan menyiapkan workflow lokal tanpa memanggil Docker atau model. Dengan `--apply`, helper mengimpor credential terenkripsi serta workflow, memublikasikan workflow, memulai ulang n8n, lalu mengubah mode backend menjadi `n8n_ai` dan membuat ulang `clinic` setelah langkah sebelumnya berhasil. Template publik tidak memuat key atau ID credential; referensi credential berada pada salinan runtime lokal.

4. Buka aplikasi lokal dan uji profil fiktif. Pastikan label `n8n_ai`, jejak alat, dan jawaban akhir sesuai data backend. Untuk menjalankan pemeriksaan integrasi dengan model nyata secara eksplisit:

```powershell
python tests/n8n_ai_smoke.py --live --n8n-version 2.49.8
```

Perintah smoke test memanggil layanan Azure dan dapat menimbulkan biaya. Periksa versi runtime aktual sebelum mengubah argumen versi. Catat model/deployment, tanggal, hasil, dan biaya hanya jika tersedia, tanpa menampilkan rahasia. Riwayat execution n8n tidak disimpan secara default.

Pengujian nyata pada 1 Desember 2026 telah lulus; rincian dan batasnya ada di [panduan Azure](azure-setup.md#uji-menggunakan-data-fiktif). Tes dengan penyedia stub tetap merupakan bukti terpisah. Jika akses model gagal pada penggunaan berikutnya, tampilkan kegagalan secara jujur dan periksa credential atau deployment; jangan menyamarkan kegagalan dengan simulasi berlabel AI.

Alat rekomendasi menyediakan `budget_summary` yang dihitung backend agar model memakai anggaran dan total harga yang pasti. Kandidat produk merupakan alternatif: Rp95.000 + Rp120.000 melebihi anggaran Rp200.000, sehingga keduanya tidak boleh disebut muat sekaligus. Respons pada kasus ini telah diperiksa melalui antarmuka; hasil uji tetap terbatas pada skenario yang dijalankan dan tidak menjamin semua jawaban model.

## Alternatif npm jika Docker belum dapat dipakai

Pada mesin Windows ARM64 yang digunakan untuk proyek ini, pemasangan npm versi tersebut belum berhasil: dependensi `isolated-vm@7.0.2` tidak menyediakan prebuild `win32-arm64`, sedangkan build dari sumber memerlukan Visual Studio C++ yang belum tersedia. Gunakan jalur Docker yang telah berhasil diverifikasi untuk lingkungan ini. Panduan npm berikut tetap tersedia sebagai alternatif pada lingkungan yang memenuhi dependensinya.

Gunakan instalasi n8n khusus proyek agar instalasi lain tetap terpisah. Contoh berikut mengikuti versi yang dipatok repo; cek README terbaru bila versinya berubah.

```powershell
npm install --prefix "$env:USERPROFILE/.cache/beautyclinic-n8n" n8n@2.49.8
python n8n/setup.py --runtime npm
powershell -NoProfile -File n8n/start-npm.ps1 -Action import-simulation
powershell -NoProfile -File n8n/start-npm.ps1 -Action publish-simulation
powershell -NoProfile -File n8n/start-npm.ps1 -Action start
```

Jalankan `python server.py` pada terminal kedua. Helper memakai instance `.runtime/n8n` dan salinan workflow pada `.runtime/workflows` dengan callback `127.0.0.1`. Untuk jalur npm, impor salinan tersebut, bukan JSON Docker yang memakai host layanan `clinic`.

Jika `.env` sudah dibuat oleh setup Docker, sesuaikan `N8N_WEBHOOK_URL` menjadi `http://127.0.0.1:5678/webhook/beautyclinic-simulation`; setup tidak menimpa berkas yang ada. Untuk AI gunakan `import-ai`, sambungkan credential melalui editor, lalu `publish-ai`; ubah mode dan akhiran URL ke `beautyclinic-ai`, kemudian jalankan ulang backend. Argumen `-PackageRoot` dan `-NodePath` dapat dipakai untuk instalasi khusus. Keberhasilan instalasi paket belum membuktikan n8n sudah berjalan.

## Demo yang direkam

1. Tunjukkan perbedaan Pages dan aplikasi lokal.
2. Isi kebutuhan, anggaran produk, kategori yang sudah dimiliki, dan batasan dengan data fiktif.
3. Jalankan chat melalui n8n. Tampilkan canvas workflow, respons, dan jejak alat pada aplikasi untuk menjelaskan webhook, verifikasi, alat, dan jawaban.
4. Tampilkan rekomendasi produk opsional beserta alasan dan harga. Uji menolak penawaran; konsultasi tetap dapat dilanjutkan.
5. Pilih slot, periksa total, dan konfirmasi reservasi. Coba jadwal ulang dan pembatalan.
6. Perlihatkan bahwa dua permintaan untuk slot yang sama tidak menghasilkan dua reservasi aktif pada backend lokal.
7. Jika model nyata tersedia, rekam workflow AI secara terpisah dari simulasi. Jika belum tersedia, nyatakan keterbatasannya.

## Pengujian dan catatan hasil

```powershell
python -m unittest test_server -v
```

Gunakan perintah tambahan yang terdapat pada README atau `docs/VERIFICATION.md` versi terbaru. Jangan mengutip jumlah tes historis sebagai hasil baru. Simpan hasil nyata untuk backend, antarmuka Pages, workflow n8n, dan API model secara terpisah.

Jika chat lokal gagal:

- Periksa container dan port dengan `docker compose ps`.
- Pastikan workflow sesuai mode telah dipublikasikan atau diaktifkan.
- Pastikan backend memakai URL webhook produksi yang benar.
- Periksa kesesuaian rahasia penghubung; jangan menyalin nilainya ke laporan.
- Periksa error backend dan n8n tanpa membagikan log sensitif. Jangan menonaktifkan validasi autentikasi atau konteks.

## GitHub dan rahasia

Yang dapat masuk repo: kode, data fiktif, workflow template tanpa rahasia, konfigurasi contoh, dokumentasi, dan pengujian. Jangan commit `.env`, API key, database pribadi, cookie, ekspor credential, log berisi data sensitif, atau volume n8n.

Ekspor JSON workflow dapat menyertakan nama atau ID credential. Periksa ekspor sebelum membagikannya dan hapus header autentikasi yang terisi literal. Penyimpanan credential n8n lokal tidak menjadi alasan memasukkan secret ke GitHub.

GitHub Pages menerbitkan demo statis melalui konfigurasi repo. Pembaruan ke repo belum membuktikan penerbitan berhasil; periksa status workflow GitHub Actions dan buka URL demo sesudah deploy. Workflow publishing Pages tidak menjalankan Docker atau n8n lokal.

Untuk menghentikan container tanpa menghapus volume data:

```powershell
docker compose stop
```

## Batas penggunaan

Semua produk, harga, petugas, dan layanan contoh adalah simulasi. Kandidat perawatan merupakan bahan konsultasi; keputusan klinis tetap pada tenaga medis. Tidak ada pembayaran nyata, sinkronisasi rekam medis, WhatsApp produksi, atau booking klinik bersama melalui Pages.

Materi terbaru pada `docs/artifacts` mencakup [Word v3](artifacts/Rancangan_BeautyClinic_Agentic_AI_v3.docx), [TXT v3](artifacts/Rancangan_BeautyClinic_Agentic_AI_v3.txt), [presentasi v3](artifacts/Presentasi_BeautyClinic_Agentic_AI_v3.pptx), [catatan pembicara](artifacts/Catatan_Pembicara_v3.txt), dan [naskah v3](artifacts/Naskah_Tutorial_v3.txt). [Video Azure v3](artifacts/Tutorial_Azure_n8n_v3.webm) berdurasi tiga menit, memakai caption tanpa audio, dan memiliki [versi interaktif](artifacts/Tutorial_Azure_n8n_Interaktif_v3.html). Video tersebut merupakan panduan langkah, bukan rekaman langsung eksekusi runtime. Kelompok perlu menambahkan rekaman konfigurasi, demo aktual, dan penjelasan kontribusi tiga anggota. Seluruh materi v2 tetap tersedia sebagai arsip 27 November 2026.
