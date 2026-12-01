# BeautyClinic Agentic AI — UiPath

Proyek tugas besar kelompok tiga orang untuk konsultasi, rekomendasi perawatan dan produk, serta manajemen slot klinik kecantikan. **Versi utama sekarang memakai UiPath Maestro**, Azure OpenAI, backend Python, SQLite, dan website dengan akses user/admin.

[Demo browser](https://arndyka.github.io/BeautyClinic-Agentic-AI/) · [Panduan UiPath](docs/uipath-guide.md) · [Tutorial pembuatan dan rekaman](docs/tutorial-uipath-v5.md) · [Lembar konfigurasi node](docs/uipath-node-worksheet.md) · [Bukti pengujian UiPath](docs/uipath-verification.md)

## Mulai di komputer ini

Klik dua kali **`uipath/start-uipath.bat`**, lalu buka **http://127.0.0.1:8766**. Launcher memakai database demo UiPath terpisah. Login `beauty.user` atau `beauty.admin`; password demo keduanya `admin123`. Admin dapat membuka Panel Klinik. Gunakan data fiktif.

Alur chat: website → backend menyiapkan snapshot → UiPath Cloud menjalankan Flow dan Autonomous Agent → Azure OpenAI dan tiga alat baca → hasil kembali ke website. Tombol rekomendasi menyaring katalog dengan aturan Python. Reservasi dibuat hanya setelah pengunjung mengonfirmasi dan backend memeriksa ulang slot, stok, dan anggaran.

**GitHub Pages adalah demo browser mandiri.** Halaman tersebut tidak memanggil UiPath, Azure, atau backend lokal. Rekam integrasi AI dari alamat lokal 8766 dan panel Executions UiPath. Mode pada header menyatakan konfigurasi; keberhasilan tiap panggilan dibuktikan oleh hasil dan identitas eksekusinya.

## Instalasi pada komputer lain

1. Siapkan Python 3.10+, Node.js, VS Code dengan extension UiPath Maestro, serta akun UiPath yang dapat menjalankan Maestro dan Agents.
2. Buka solusi **`uipath/Beauty_Clinic/Beauty_Clinic.uipx`** melalui extension, lalu masuk ke tenant sendiri.
3. Ikuti [konfigurasi Azure](docs/uipath-azure.md), pilih koneksi model pada Autonomous Agent, dan simpan. Template GitHub tidak berisi API key atau binding koneksi akun pembuat.
4. Jalankan `uipath/start-uipath.bat -Check` untuk memeriksa path. Perintah ini tidak membuktikan login atau akses cloud.
5. Jalankan `uipath/start-uipath.bat`. Jika memakai solusi di lokasi lain, tambahkan `-ProjectDirectory "C:\path\solusi\Beauty_Clinic"`, yaitu folder yang berisi `project.uiproj`.

Di komputer pengembangan, file privat `.runtime/uipath/project-path.txt` dapat menunjuk project yang sudah terhubung ke Azure. File ini tidak ikut Git maupun paket pengumpulan. Tanpa override atau pointer, launcher menggunakan template dalam repository. Detail penyiapan, batas eksekusi, dan pemicu tersedia pada [panduan UiPath](docs/uipath-guide.md).

## Materi tugas besar versi 5

- [Panduan dan naskah Word](docs/artifacts/Panduan_dan_Naskah_Video_BeautyClinic_UiPath_v5.docx) dan [TXT](docs/artifacts/Panduan_dan_Naskah_Video_BeautyClinic_UiPath_v5.txt).
- [Presentasi PowerPoint](docs/artifacts/Presentasi_BeautyClinic_UiPath_v5.pptx).
- [Narasi siap baca](docs/artifacts/Narasi_BeautyClinic_UiPath_v5.txt) dan [checklist rekaman](docs/artifacts/Checklist_Rekaman_BeautyClinic_UiPath_v5.txt).
- [Empat Flow sumber](uipath/Beauty_Clinic), [script node](uipath/scripts), dan [lembar perakitan](docs/uipath-node-worksheet.md).

Tutorial mengikuti **UiPath Maestro Flow di VS Code**: tambah node, seret posisi, sambungkan output ke input, pasang Flow tools, isi parameter dan variabel, lalu Run Debug. Ini berbeda dari activity XAML UiPath Studio Desktop. Panduan adalah bahan membuat rekaman layar baru; bukan klaim bahwa video penggunaan UiPath telah direkam.

Anggota yang diketahui: **Angel Lastriani Munthe — 101012580020**. Dua anggota lainnya masih berupa kolom isian. Aspek monetisasi berupa usulan jasa implementasi/pemeliharaan untuk klinik dan pengukuran cross-selling relevan. Produk tambahan opsional; nilai reservasi simulasi bukan pendapatan nyata. Pengumpulan video, presentasi, dan file proyek: **7 Desember 2026, 12.00 WIB**.

## Pengujian dan batas prototipe

```powershell
python -m unittest test_server -v
python -m unittest discover -s tests -p test_auth.py -v
python -m unittest discover -s tests -p test_uipath_adapter.py -v
```

Tes tersebut berjalan tanpa inference cloud. [Laporan UiPath](docs/uipath-verification.md) membedakan validasi struktur, tes otomatis, dan eksekusi cloud nyata. Kesalahan model atau Flow ditampilkan sebagai kegagalan; tidak diganti diam-diam dengan jawaban simulasi.

Nama klinik, tenaga konsultasi, produk, dan harga adalah data contoh. Sistem tidak mendiagnosis, memberikan resep, menyetujui tindakan medis, memproses pembayaran, atau mengirim produk nyata. Akun demo dipakai bersama, bukan identitas pasien individual. Snapshot slot bukan penguncian slot. File `.env`, `.uipath`, `.flow-debug`, runtime, dan database tidak boleh disertakan dalam materi publik.

## Arsip n8n dan materi sebelumnya

Workflow n8n, Docker Compose, serta materi versi 2–4 dipertahankan untuk referensi. Versi lama berjalan pada 8765; versi UiPath menggunakan 8766. Panduan lama tidak menggambarkan arsitektur UiPath saat ini.

<details>
<summary>Buka dokumentasi implementasi n8n sebelumnya</summary>

## BeautyClinic versi n8n

Prototipe tugas besar untuk kelompok tiga orang: penjadwalan konsultasi klinik kecantikan, informasi rekomendasi perawatan, manajemen slot, dan penawaran produk tambahan sesuai kebutuhan pengunjung.

[Buka demo GitHub Pages](https://arndyka.github.io/BeautyClinic-Agentic-AI/) · [Panduan deployment](docs/deployment-guide.md) · [Hasil verifikasi](docs/VERIFICATION.md)

Demo publik menyimpan data di browser masing-masing. Untuk menjalankan workflow n8n dan reservasi bersama pada satu backend, gunakan instalasi lokal di bawah. Dokumen Word, PowerPoint, dan bahan tutorial versi terbaru tersedia di [docs/artifacts](docs/artifacts).

**Akses akun:** login sebagai `beauty.user` atau `beauty.admin`, keduanya memakai password demo `admin123`. User mengakses konsultasi dan reservasinya; admin juga mengelola Panel Klinik. Aplikasi lokal memeriksa akun/peran di server. Pada GitHub Pages, login merupakan simulasi browser. Lihat [panduan akses akun](docs/user-access.md); akun ini terpisah dari login editor n8n.

**Pembaruan 1 Desember 2026: Azure LLM sudah aktif pada aplikasi lokal melalui n8n.** Delapan pemeriksaan integrasi setelah login lulus, termasuk rekomendasi dan pencarian slot yang memakai model serta alat backend nyata. Native Microsoft Foundry Chat Model memakai Responses API dan AI Agent versi 3.1 pada runtime n8n 2.49.8. Lihat [panduan Azure](docs/azure-setup.md) dan [bukti runtime setelah login](docs/n8n-ai-auth-runtime-result.json). GitHub Pages tetap demo browser tanpa panggilan Azure.

Materi proyek **versi 3** mencakup [rancangan Word](docs/artifacts/Rancangan_BeautyClinic_Agentic_AI_v3.docx), [versi TXT](docs/artifacts/Rancangan_BeautyClinic_Agentic_AI_v3.txt), [presentasi PowerPoint](docs/artifacts/Presentasi_BeautyClinic_Agentic_AI_v3.pptx), [catatan pembicara](docs/artifacts/Catatan_Pembicara_v3.txt), [naskah tutorial awal](docs/artifacts/Naskah_Tutorial_v3.txt), [video tutorial dengan caption](docs/artifacts/Tutorial_Azure_n8n_v3.webm), dan [tutorial interaktif](docs/artifacts/Tutorial_Azure_n8n_Interaktif_v3.html). Video berdurasi tiga menit tanpa audio menjelaskan langkah setup; video ini bukan rekaman langsung eksekusi. Bukti eksekusi nyata tersedia pada [laporan verifikasi Azure](docs/azure-verification.md).

**Panduan rekaman versi 4** mengikuti aplikasi dengan login user/admin: [panduan lengkap](docs/tutorial-video-v4.md), [Word](docs/artifacts/Panduan_dan_Naskah_Video_BeautyClinic_v4.docx), [TXT lengkap](docs/artifacts/Panduan_dan_Naskah_Video_BeautyClinic_v4.txt), [narasi siap baca](docs/artifacts/Naskah_Narasi_BeautyClinic_v4.txt), dan [checklist rekaman](docs/artifacts/Checklist_Pengambilan_Video_BeautyClinic_v4.txt). Terdapat 17 adegan dengan target 30 menit, langkah pembuatan HTML/CSS/JavaScript, backend, workflow n8n, konfigurasi Azure, demonstrasi dan petunjuk mengambil serta menyunting video. Durasi adalah usulan, bukan batas dari dosen. Panduan ini untuk membuat rekaman baru, bukan video baru yang sudah direkam.

Verifikasi awal 27 November menggunakan workflow tanpa LLM; [bukti simulasi tersebut](docs/n8n-runtime-result.json), Word, PPT, dan video v2 dipertahankan sebagai arsip kondisi tanggal itu.

Nama klinik **Luma Beauty Clinic Demo**, dokter, produk, harga, serta metadata persetujuan katalog seluruhnya simulasi. Data bukan katalog klinik nyata. Sistem tidak memberi diagnosis, resep, analisis foto, atau persetujuan tindakan medis. Semua pilihan tindakan dalam katalog memerlukan konsultasi. Produk tambahan boleh dilewati tanpa menghalangi reservasi.

## Menjalankan n8n lokal

Pilihan utama adalah **n8n untuk orchestration chat, Python untuk aturan dan transaksi reservasi, serta SQLite untuk data**. GitHub Pages menayangkan demo browser mandiri; n8n dan database bersama berjalan di komputer lokal melalui panduan ini. GitHub Pages tidak menjalankan Python atau n8n.

### Docker Compose

Dengan Docker Desktop aktif, jalankan dari folder repository:

```powershell
python n8n/setup.py
docker compose up -d --build
docker compose exec n8n n8n import:workflow --input=/workflows/workflow-simulation.json
docker compose exec n8n n8n publish:workflow --id=beautyclinic-simulation
docker compose restart n8n
```

Buka aplikasi pada **http://127.0.0.1:8765** dan editor n8n pada **http://localhost:5678**. Ikuti pembuatan akun lokal n8n bila diminta. Jika import/publish melalui CLI belum dapat dilakukan sebelum setup akun, selesaikan setup akun, lalu ulangi kedua perintah tersebut. Pada UI n8n, alternatifnya adalah import file JSON dan pilih **Publish**. Gunakan production webhook, bukan webhook-test. Publikasi dapat memerlukan beberapa detik; restart service n8n bila versi/konfigurasi instance tidak memuat perubahan otomatis.

Compose mematok image n8n `2.49.8`, mengekspos kedua port hanya pada loopback, serta memakai volume terpisah untuk klinik dan n8n. `python n8n/setup.py` membuat `.env` berisi secret baru **hanya jika file belum ada**; tidak mengganti secret yang sudah digunakan. Nilai ADMIN_KEY lama mungkin masih ada pada `.env`, tetapi akses admin kini memakai login akun dan peran server. Jangan commit `.env` atau volume/database.

### Alternatif npm lokal

Jika image Docker tidak dapat diunduh, instal versi n8n yang sama dalam folder khusus, tanpa mengganti instalasi n8n lain. Gunakan versi Node.js yang didukung n8n (lihat dokumentasi instalasi n8n). Contoh Windows dengan Node.js 24:

Pada Windows ARM64, gunakan Docker. Percobaan npm dengan Node ARM64 pada versi ini gagal karena dependensi `isolated-vm` tidak menyediakan binary Windows ARM64 dan host tidak memiliki compiler C++ yang dibutuhkan. Perintah npm di bawah tidak menjamin kompatibilitas semua arsitektur.

```powershell
npm install --prefix "$env:USERPROFILE/.cache/beautyclinic-n8n" n8n@2.49.8
python n8n/setup.py --runtime npm
powershell -NoProfile -File n8n/start-npm.ps1 -Action import-simulation
powershell -NoProfile -File n8n/start-npm.ps1 -Action publish-simulation
powershell -NoProfile -File n8n/start-npm.ps1 -Action start
```

Jalankan `python server.py` pada terminal kedua. Helper npm memakai data instance khusus `.runtime/n8n` dan salinan workflow `.runtime/workflows` dengan callback `http://127.0.0.1:8765/internal/tools`. Ia tidak mengubah JSON workflow Docker yang dilacak Git. Jika `.env` berasal dari setup Docker, ubah `N8N_WEBHOOK_URL` menjadi `http://127.0.0.1:5678/webhook/beautyclinic-simulation`; setup tidak menimpa file yang sudah ada. `-PackageRoot` dan `-NodePath` dapat digunakan untuk path instalasi khusus.

### Mengaktifkan AI Agent n8n

Workflow AI sekarang memakai **Microsoft Foundry Chat Model (Azure OpenAI)** dengan Responses API. Buka editor n8n dan selesaikan pembuatan akun pemilik untuk instance baru. Isi `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_DEPLOYMENT`, dan `AZURE_OPENAI_API_KEY` pada `.env` lokal sesuai `.env.example`, lalu jalankan:

```powershell
python n8n/configure_azure.py
python n8n/configure_azure.py --apply
```

Perintah pertama hanya memvalidasi konfigurasi dan menyiapkan workflow privat. `--apply` mengimpor credential terenkripsi serta workflow, memublikasikannya, merestart n8n, lalu mengaktifkan mode `n8n_ai` pada backend. Helper tidak melakukan inference. API key tidak masuk file workflow, perintah terminal, browser, atau Git. Model memakai nama deployment Azure, bukan nama model yang ditebak.

Native node menggunakan base URL `<resource>/openai/v1`. Pengujian 1 Desember menggunakan deployment `gpt-5.4-mini-TaskForce`. Lihat [panduan Azure](docs/azure-setup.md) untuk rotasi credential, batas penggunaan, dan uji live. Jalur otomatis ini khusus Docker; konfigurasi npm perlu memilih credential node Azure dan URL callback npm secara manual.

Mode **n8n_simulation** memanggil webhook n8n dan read-tools backend dengan jawaban aturan tanpa LLM. Mode **n8n_ai** menjalankan AI Agent, model Azure, dan tiga HTTP tools. Tidak ada fallback diam-diam jika n8n atau model gagal. [Hasil verifikasi](docs/VERIFICATION.md) membedakan pemeriksaan simulasi, model nyata, dan batas pengujian.

### Kontrak integrasi

Backend mengirim header `X-Clinic-Bridge` dan konteks opaque bertanda tangan, berlaku 180 detik. Identitas sesi tidak dikirim dalam token; konteks disimpan di memori backend. Langkah pertama workflow memverifikasi header dan konteks melalui `/internal/tools`, lalu hanya dapat membaca katalog, rekomendasi, atau slot. Tool tidak menerima identitas/profil pengganti dari model dan tidak memiliki operasi reservasi/admin. Setelah respons atau timeout, konteks dihapus. Maksimum 16 read-calls per konteks.

Clinical gate dan penolakan produk diproses sebelum dispatch n8n. Trace pada respons berasal dari tools yang benar-benar dipanggil backend, bukan klaim teks model. Semua perubahan slot, produk, dan booking tetap melalui endpoint deterministik dengan konfirmasi pengunjung. Workflow tidak menyimpan data execution secara default untuk mengurangi penyimpanan chat/token di n8n.

Untuk deployment HTTPS lanjutan, konfigurasi `APP_HOST`, `APP_ALLOWED_HOSTS`, `APP_ALLOWED_ORIGINS`, dan `COOKIE_SECURE=true` secara eksplisit. Allowlist origin harus persis; tidak ada wildcard/CORS atau autentikasi lintas situs yang otomatis diaktifkan. Default Python tetap loopback. Jangan membuka port demo secara publik tanpa rancangan produksi tersendiri.

Sumber teknis: [Webhook n8n](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.webhook/), [CLI publish/import](https://docs.n8n.io/deploy/host-n8n/configure-n8n/use-the-command-line.md), dan [Docker n8n](https://docs.n8n.io/deploy/host-n8n/install-options/install-with-docker.md).

## Menjalankan demo Python langsung

1. Gunakan Python 3.10 atau lebih baru. Tidak perlu `pip install`.
2. Klik dua kali `start.bat`, atau buka PowerShell di folder ini dan jalankan `python server.py`.
3. Buka **http://127.0.0.1:8765**. Server hanya menerima koneksi loopback pada komputer ini.
4. Untuk menghentikan, tekan `Ctrl+C` pada terminal server.

`start.ps1` memprioritaskan Python bundled Codex jika tersedia, kemudian `py -3`, lalu `python`. Di Mac/Linux, gunakan `python3 server.py`.

Port alternatif: `python server.py --port 8766`. Database alternatif untuk uji: `python server.py --db path/to/demo.sqlite3`. Jika port sudah dipakai, gunakan port lain; jangan menghentikan proses yang tidak dikenal.

Database dibuat otomatis pada `data/clinic.sqlite3`. Sesi login memakai cookie HttpOnly dan SameSite Strict dengan masa berlaku delapan jam. Reservasi terikat ke akun dan tetap dapat dilihat setelah login ulang; admin dapat melihat seluruh reservasi. Kedua akun demo merupakan akun bersama, belum identitas pasien per orang.

## Mode simulasi dan mode model AI

**Tanpa konfigurasi n8n: simulasi aturan Python.** Atur `AGENT_BACKEND=local` untuk memilih jalur langsung ini. Tidak ada model AI yang dipanggil ketika API key/model kosong. Chat mengikuti aturan terbatas dan membaca katalog serta slot lokal. UI menampilkan label simulasi; jangan menyatakan bahwa mode ini memakai LLM.

**Opsional: API model langsung dari Python.** Dengan `AGENT_BACKEND=local`, isi `AI_API_KEY` dan `AI_MODEL` pada `.env`, lalu restart server. `AI_BASE_URL` default `https://api.openai.com/v1`; endpoint harus kompatibel dengan `/chat/completions` dan function tools. URL provider harus HTTPS, kecuali model lokal pada localhost/127.0.0.1. Jalur ini terpisah dari kredensial model pada n8n.

Dalam mode API, agent dapat memilih `get_catalog`, `recommend_products`, dan `get_available_slots` lalu membaca hasil tools sebelum menjawab. Maksimum empat putaran model; timeout dan kegagalan ditampilkan sebagai error. Kegagalan tidak diam-diam disamarkan sebagai respons model. Pengujian otomatis memakai stub provider lokal untuk membuktikan loop HTTP dan pemanggilan tools; penggunaan provider eksternal memerlukan pengujian dengan akun sendiri.

Isi chat dan profil yang dikirim dapat diteruskan ke provider pada mode API. Gunakan data fiktif saat demo. API key hanya dibaca server dari environment atau `.env`, tidak dikirim ke browser. Jangan memasukkan `.env`, database pengguna, atau API key ke paket pengumpulan. Biaya API mengikuti akun dan model yang dipilih; tidak ada biaya aktual yang diasumsikan oleh proyek.

## Alur demonstrasi

1. Isi kebutuhan, jenis kulit, dan **anggaran produk tambahan**. Biaya konsultasi terpisah.
2. Tampilkan rekomendasi: maksimal tiga pilihan lintas kategori, alasan, harga, stok, dan informasi perawatan untuk dibahas saat konsultasi.
3. Pilih produk tambahan atau lanjut tanpa produk. Total seluruh produk harus berada dalam anggaran; satu kandidat memenuhi anggaran tidak berarti seluruh kandidat otomatis boleh dibeli bersama.
4. Pilih dokter, tanggal, dan slot konsultasi 30 menit. Jadwal demo tersedia 21 hari, Senin–Sabtu, 09.00–17.00 WIB, istirahat 12.00–13.00 WIB.
5. Periksa nama, waktu, layanan, produk, dan total. Konfirmasi eksplisit untuk membuat reservasi.
6. Coba pembatalan atau perubahan jadwal. Buka browser/incognito lain untuk menguji perebutan slot.
7. Keluar lalu login sebagai `beauty.admin` untuk melihat Panel Klinik, nilai reservasi simulasi dan pengelolaan slot. Admin hanya menerima data reservasi, bukan isi chat. Akun `beauty.user` tidak dapat membuka endpoint admin.

## Aturan bisnis yang diterapkan

- Harga dan total dihitung ulang pada server. Nominal dari browser tidak dipercaya.
- Katalog memiliki stok dan metadata bahan; produk habis, metadata tidak lengkap, kategori yang sudah dimiliki, atau harga di atas anggaran disaring.
- Informasi alergi, jenis kulit tidak diketahui/sensitif, atau profil perlu tinjauan menghentikan penawaran produk. Reservasi konsultasi tetap tersedia.
- Indikasi reaksi berat dalam chat mengarahkan pengunjung mencari bantuan medis segera dan menghentikan penawaran produk. Penyaringan berbasis kata dan data terstruktur ini belum validasi klinis; bukan alat triase produksi.
- Rekomendasi dan profil terakhir disimpan per sesi. Konfirmasi hanya menerima produk dari rekomendasi yang masih memenuhi aturan dan stok; API tidak dapat langsung menambahkan sembarang produk.
- Penolakan seperti “tidak mau produk” atau “tanpa produk” disimpan sepanjang sesi dan menghentikan penawaran pada chat berikutnya, termasuk ketika mode API aktif. Pilihan produk sebelumnya tidak lagi dapat dikonfirmasi. Menekan tombol rekomendasi produk kembali merupakan permintaan eksplisit untuk membuka pilihan produk lagi; reservasi konsultasi tetap tersedia sepanjang proses.
- Informasi tindakan perawatan tidak dapat langsung direservasi. Pengunjung memilih slot konsultasi; tenaga medis menentukan tindakan sebenarnya.
- `BEGIN IMMEDIATE` SQLite, unique index untuk slot aktif, dan idempotency key menjaga satu booking aktif per slot dan mencegah request ulang membuat duplikasi.
- Perubahan jadwal dilakukan dalam satu transaksi. Jika slot baru terisi, reservasi awal tetap ada.
- Pembatalan membebaskan slot dan mengembalikan stok yang dicadangkan secara simulasi tepat satu kali.
- Booking, pesanan produk, dan stok yang dicadangkan adalah simulasi lokal. Status pembayaran `simulated_unpaid`; tidak ada gateway, order nyata, pengiriman, WhatsApp, SMS, atau pengingat otomatis.
- Dashboard membedakan nilai reservasi simulasi dengan pendapatan. Pendapatan aktual selalu nol pada prototipe ini.

## Struktur file

```text
server.py           HTTP API, database, aturan, mode simulasi/live model
test_server.py      Uji transaksi, filter, session ownership, HTTP dan tools
static/             Tampilan pengunjung dan admin
.env.example        Contoh konfigurasi tanpa rahasia
start.ps1           Peluncur Windows
start.bat           Peluncur klik dua kali
data/               Database lokal, dibuat saat berjalan; jangan didistribusikan
```

Platform implementasi ini adalah **n8n + Python standard library + SQLite + web UI**, dengan pilihan simulasi tanpa model atau AI Agent menggunakan kredensial tim. Direktori `n8n/` berisi workflow JSON, generator yang dapat direproduksi, dan helper setup. `compose.yaml` serta `Dockerfile` menyiapkan stack lokal. Jalur Python langsung tetap tersedia sebagai mode eksplisit.

## API untuk integrasi

Semua POST aplikasi memerlukan `Content-Type: application/json` dan `Origin` sesuai `http://127.0.0.1:PORT` atau `http://localhost:PORT`. Login menerbitkan cookie autentikasi; API bisnis memerlukan login yang masih berlaku. Frontend mengirim cookie melalui browser. Tidak ada akses CORS lintas situs.

| Endpoint | Fungsi |
| --- | --- |
| `GET /api/auth/me` | Status login tanpa membocorkan password/token |
| `POST /api/auth/login` | Login username/password dan penerbitan cookie |
| `POST /api/auth/logout` | Cabut sesi dan hapus cookie |
| `GET /api/bootstrap` | Mode, klinik, katalog, dokter, rentang tanggal, disclaimer |
| `GET /api/slots?date=YYYY-MM-DD&doctor_id=dr-ayu` | Slot dan ketersediaan |
| `GET /api/bookings` | Reservasi milik sesi |
| `POST /api/recommend` | Profil → produk, layanan, alasan, status tinjauan |
| `POST /api/chat` | Pesan + profil → respons dan jejak tools |
| `POST /api/bookings` | Konfirmasi booking, menggunakan request_id unik |
| `POST /api/bookings/ID/cancel` | Pembatalan yang dikonfirmasi |
| `POST /api/bookings/ID/reschedule` | Perubahan slot atomik |
| `GET /api/admin` | Dashboard, login berperan admin wajib |
| `POST /api/admin/slots` | Blokir/buka slot, login berperan admin wajib |

Contoh profil:

```json
{"concern":"kulit terasa kering","skin_type":"dry","budget":200000,"allergies":[],"owned_categories":["cleanser"],"needs_review":false}
```

Contoh booking (gunakan slot_id dan product_ids dari API, bukan contoh tetap):

```json
{"slot_id":"ID_DARI_API","customer_name":"Pengunjung Demo","service_id":"consultation","product_ids":[],"confirmed":true,"request_id":"uuid-unik-per-konfirmasi"}
```

## Pengujian

Jalankan `python -m unittest test_server -v` dari folder ini. Test membuat database sementara dan tidak memakai database demo. Cakupan meliputi slot serentak, retry dan payload berbeda, ownership, konfirmasi, stok saat checkout, pengembalian stok, total anggaran, kategori dimiliki, alergi, metadata produk, perubahan jadwal, pembatasan tindakan klinis, respons reaksi berat, admin key, Origin, dan loop model dengan stub lokal.

Untuk penilaian proyek, rekam pula demo mode API dengan kredensial tim sendiri dan tampilkan jejak tool nyata. Pisahkan hasil mode simulasi, pengujian provider stub, dan hasil provider nyata dalam laporan.

Ulangi pemeriksaan runtime n8n setelah workflow simulasi aktif. Pastikan versi dari perintah pertama sesuai argumen perintah berikutnya:

```powershell
docker compose exec -T n8n n8n --version
python tests/n8n_smoke.py --runtime docker --n8n-version 2.49.8
```

Hasil lokal tersimpan di `.runtime/n8n-smoke-result.json`. Pengujian ini memakai profil fiktif dan tidak membuat booking atau memanggil model berbayar.

Untuk konfigurasi Azure jalankan tes offline dan, hanya bila hendak memakai model nyata, smoke test AI:

```powershell
python -m unittest discover -s tests -p "test_configure_azure.py" -v
python tests/n8n_ai_smoke.py --live --runtime docker --n8n-version 2.49.8
```

Flag `--live` mengizinkan dua percakapan sintetis yang dapat melibatkan beberapa panggilan model. Tiga percakapan lain memeriksa gate lokal; tidak ada booking atau pembayaran dibuat. Laporan berada di `.runtime/n8n-ai-smoke-result.json`. CI hanya menjalankan tes offline, bukan provider berbayar.

## Batas penerapan

Prototipe hanya untuk komputer lokal dan data fiktif. Login dua akun demo sudah tersedia; belum ada registrasi pasien per orang, reset password, persetujuan medis nyata, review katalog klinis, audit operasional lengkap, enkripsi basis data, retensi data, sinkronisasi kalender, multi-cabang, atau deploy produksi. Clinical gate berbasis teks dapat melewatkan ungkapan yang tidak dikenal. Peluncuran untuk klinik nyata memerlukan validasi klinis, arsitektur keamanan dan privasi yang sesuai, serta uji operasional terpisah.

## Keterkaitan tugas besar

- Kelompok tiga orang: proyek memiliki model monetisasi jasa implementasi dan pemeliharaan, serta manfaat cross-selling untuk klinik; harga bisnis dalam dokumen merupakan simulasi.
- Judul dan anggota: batas 25 November 2026 pukul 12.00 WIB.
- Pengumpulan video tutorial pembuatan, presentasi, dan file proyek: 7 Desember 2026 pukul 12.00 WIB; link mengikuti pemberitahuan dosen.
- Presentasi: 7–22 Desember 2026 sesuai hasil undian.
- Angel Lastriani Munthe (101012580020) sudah dicantumkan; nama/NIM dua anggota lain dan nama dosen/mata kuliah masih perlu dilengkapi. Bukti API nyata tersedia pada laporan 1 Desember. Validasi klinik dan pengumpulan tugas belum dilakukan; jangan mengklaim persetujuan atau pengujian di luar bukti yang tersedia.

</details>
