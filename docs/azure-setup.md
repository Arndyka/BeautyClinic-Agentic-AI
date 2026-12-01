# Azure Responses melalui n8n lokal

Panduan pembaruan 1 Desember 2026 untuk BeautyClinic Agentic AI. Materi versi 3 pada `docs/artifacts` mengikuti aktivasi Azure lokal, sedangkan versi 2 tetap menjadi arsip kondisi 27 November 2026. Panduan ini melengkapi bagian model AI pada [deployment guide](deployment-guide.md); hasil pemeriksaan terbaru dicatat di [VERIFICATION.md](VERIFICATION.md).

**Pembaruan akses akun:** sebelum memakai chat aplikasi, login sebagai `beauty.user` atau `beauty.admin` dengan password demo `admin123`. Akun aplikasi terpisah dari pemilik editor n8n. Smoke test terbaru juga melakukan login; rincian tersedia pada [panduan akun](user-access.md). Materi Word/PPT/video v3 mendahului penambahan layar login ini.

**Status terverifikasi 1 Desember 2026 pukul 20.21 WIB:** tujuh dari tujuh pemeriksaan alur Azure–n8n lulus setelah perbaikan penjelasan anggaran. Dua percakapan fiktif melewati model Azure dan alat backend hingga menghasilkan jawaban akhir; tiga pemeriksaan penolakan produk dan batas klinis selesai di backend tanpa memanggil model. Bukti tercatat pada [hasil runtime AI](n8n-ai-runtime-result.json). Dua probe endpoint yang lebih awal hanya menjadi bukti konektivitas, terpisah dari pengujian alur lengkap ini.

## Runtime dan alur yang dipakai

ZIP lokal `n8n-master.zip` yang diperiksa berisi source n8n **3.5.0**. Proyek tetap memakai **n8n 2.49.8 melalui Docker**, karena versi tersebut sudah menyediakan node native Microsoft Foundry Chat Model dengan Responses API. ZIP menjadi referensi source; proyek tidak membangun atau mengganti runtime dari ZIP itu.

Workflow menggunakan **Microsoft Foundry Chat Model 1.1** dan **AI Agent 3.1**. Node Agent 2.2 menolak model Responses sebelum inferensi; node agent diperbarui ke 3.1 yang tersedia pada runtime yang sama. Versi container tetap 2.49.8, dengan tiga alat baca dan batas empat iterasi.

Alur aplikasi lokal:

```text
Pengunjung → backend Python → webhook n8n → verifikasi konteks
          → AI Agent + model Azure Responses
          → alat baca katalog / rekomendasi / slot → jawaban
```

Azure diakses dari runtime lokal n8n. Nama deployment berasal dari konfigurasi lokal dan harus sesuai deployment yang tersedia pada resource Azure milik tim. Node native menggunakan base URL `/openai/v1` pada resource yang sama; permintaan Responses menuju `/openai/v1/responses`. Endpoint preview yang pernah dipakai untuk probe tidak berarti workflow harus mempertahankan URL preview tersebut.

GitHub Pages tetap merupakan demo browser dengan data per perangkat. Situs publik tidak menjalankan Docker, n8n, atau panggilan Azure dan tidak menjadi layanan reservasi bersama. Model Azure aktif hanya dapat dinyatakan untuk aplikasi lokal yang telah melewati pengujian alur AI.

## Siapkan konfigurasi lokal

Prasyarat: jalur Docker pada [deployment guide](deployment-guide.md#siapkan-proyek-lokal) telah berjalan, resource Azure memiliki deployment yang dapat diakses, dan tim memiliki credential yang sah. Gunakan data pengunjung fiktif ketika menguji atau merekam tutorial.

1. Buka folder proyek pada terminal. Pastikan layanan `clinic` dan `n8n` berjalan dengan `docker compose ps`. Pada instalasi baru hasil clone, buka `http://127.0.0.1:5678` dan selesaikan pembuatan akun pemilik n8n sebelum mengimpor credential. Akun pemilik lokal pada komputer demo proyek sudah disiapkan; helper tidak membuat akun baru.
2. Masukkan `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_DEPLOYMENT`, dan `AZURE_OPENAI_API_KEY` pada `.env` lokal menggunakan editor. Endpoint harus memakai HTTPS dan domain resource Azure yang didukung helper. Deployment adalah nama deployment milik tim, bukan nama model yang ditebak. Jangan menaruh key dalam file contoh atau perintah yang tersimpan pada riwayat terminal.
3. Pertahankan rahasia penghubung backend serta `N8N_ENCRYPTION_KEY` yang sudah digunakan. Penggantian kunci enkripsi tidak diperlukan untuk sekadar mengganti API key Azure.
4. Jalankan pemeriksaan awal dari root repo:

```powershell
python n8n/configure_azure.py
```

Tanpa `--apply`, helper memvalidasi `.env` dan membuat salinan workflow lokal `.runtime/workflows/workflow-ai-azure.json` tanpa key. Langkah ini tidak memanggil Docker atau model, serta tidak mengubah mode backend. Helper menormalkan URL Responses preview maupun v1 menjadi base URL `/openai/v1`.

5. Terapkan konfigurasi yang lolos validasi:

```powershell
python n8n/configure_azure.py --apply
```

Dengan `--apply`, helper mengimpor credential `beautyclinic-azure-openai` dan workflow `beautyclinic-ai`, memublikasikan workflow, serta memulai ulang n8n. Setelah langkah tersebut berhasil, helper mengubah mode backend pada `.env` menjadi AI dan membuat ulang layanan `clinic`. Langkah ini memperbarui objek proyek dengan ID yang sama. Periksa hasil helper sebelum mencoba chat. Jangan menyatakan aktivasi selesai hanya karena perintah telah dijalankan.

API key disimpan pada `.env` lokal dan credential terenkripsi milik n8n. Helper mengirim payload credential melalui stdin ke berkas sementara container dengan izin `0600`, lalu menghapusnya setelah impor. Template workflow publik tidak memuat ID credential atau key. Referensi credential hanya ditambahkan pada salinan workflow runtime lokal. Jangan commit `.env`, ekspor credential, volume n8n, atau log yang memuat rahasia.

Untuk alur Docker, konfigurasi backend AI mengarah ke webhook produksi berikut:

```dotenv
AGENT_BACKEND=n8n
N8N_WORKFLOW_MODE=ai
N8N_WEBHOOK_URL=http://n8n:5678/webhook/beautyclinic-ai
```

Jika memublikasikan workflow secara manual melalui CLI, lakukan `docker compose restart n8n` setelah publish agar webhook terdaftar pada proses yang berjalan. Bila `.env` backend diubah manual, buat ulang layanan `clinic` sesuai deployment guide. Tunggu layanan siap sebelum memeriksa aplikasi.

## Perilaku model dan alat

AI Agent memilih dari tiga alat baca yang disediakan proyek untuk katalog, rekomendasi produk, dan ketersediaan slot. Agent dibatasi maksimum empat iterasi. Model tidak memperoleh alat untuk membuat, membatalkan, atau memindahkan reservasi. Transaksi tersebut tetap dilakukan endpoint backend setelah konfirmasi pengunjung dan pemeriksaan sesi, harga, stok, serta slot.

Konfigurasi model native menggunakan Responses API dengan `store:false`, reasoning rendah, maksimum 1.200 output token per respons, dan tanpa retry otomatis model. Encrypted reasoning disertakan untuk melanjutkan pemanggilan alat secara stateless. `store:false` adalah pengaturan penyimpanan objek respons API; pengaturan ini bukan pernyataan bahwa seluruh layanan Azure, jaringan, atau proses lokal tidak memiliki kebijakan log dan retensi tersendiri.

Clinical gate, penolakan tawaran produk, batas anggaran, kategori yang sudah dimiliki, dan batasan profil tetap diproses backend. Rekomendasi produk bersifat opsional. Kandidat perawatan merupakan bahan konsultasi, bukan diagnosis atau resep. Kegagalan provider harus terlihat sebagai kegagalan; workflow tidak boleh diam-diam mengganti mode AI dengan simulasi lalu menampilkan label AI berhasil.

Alat `recommend_products` mengembalikan `budget_summary`: anggaran produk, total harga seluruh kandidat, apakah seluruhnya muat dalam anggaran, serta selisihnya. Backend menghitung nilai tersebut secara otomatis; model menggunakan hasil alat ketika menjelaskan keterjangkauan. Daftar kandidat merupakan pilihan alternatif, bukan paket yang otomatis dapat dibeli bersama. Biaya konsultasi terpisah dari anggaran produk. Contohnya, kandidat Rp95.000 dan Rp120.000 berjumlah Rp215.000, sehingga keduanya melampaui anggaran Rp200.000 dan pengunjung perlu memilih salah satu jika mempertahankan anggaran itu.

## Uji menggunakan data fiktif

Panggilan model menggunakan layanan Azure dan dapat menimbulkan biaya sesuai resource, model, dan penggunaan token. Satu percakapan yang memanggil alat dapat melibatkan lebih dari satu respons model. Batas output dan iterasi membantu membatasi penggunaan, tetapi bukan batas biaya total. Tidak ada angka biaya yang diasumsikan sudah terukur pada proyek ini.

Mulai dari dua skenario kecil setelah konfigurasi berhasil:

1. **Produk:** buat profil fiktif dengan kebutuhan kulit, anggaran, serta kategori produk yang sudah dimiliki. Minta rekomendasi dan pastikan agent memanggil alat rekomendasi. Cocokkan produk, harga, stok, dan total dengan hasil backend.
2. **Jadwal:** minta slot konsultasi pada tanggal contoh. Pastikan alat slot dipanggil dan jawaban memakai slot yang benar-benar tersedia. Reservasi baru dibuat melalui langkah konfirmasi aplikasi.
3. **Gate lokal:** uji penolakan produk dan profil yang memerlukan penilaian klinis. Pastikan batasan dihormati dan jalur yang dihentikan backend tidak mengirim panggilan model yang tidak diperlukan.

Pada aplikasi lokal `http://127.0.0.1:8765`, periksa label `n8n_ai`, respons akhir, dan jejak alat. Periksa kesehatan layanan, keberhasilan workflow, respons provider, pemanggilan alat, dan jawaban akhir sebagai bukti yang berbeda. Test dengan stub dan HTTP 200 endpoint tidak menggantikan bukti alur model nyata. Konfigurasi proyek tidak menyimpan execution data n8n secara default; jangan menjanjikan riwayat eksekusi tersimpan ketika merekam tutorial.

Uji integrasi model nyata memerlukan flag `--live` secara eksplisit. Setelah memeriksa versi dengan `docker compose exec n8n n8n --version`, jalankan dari root repo:

```powershell
python tests/n8n_ai_smoke.py --live --n8n-version 2.49.8
```

Perintah tersebut melakukan panggilan model dan dapat menimbulkan biaya. Ubah argumen versi jika hasil pemeriksaan CLI berbeda. Jangan menjalankannya berulang kali hanya untuk memperbarui angka waktu.

Hasil pengujian terakhir pada 1 Desember 2026, selesai pukul 20.21.41 WIB:

| Pemeriksaan | Hasil |
| --- | --- |
| Kesehatan backend dan mode | Lulus; mode `n8n_ai` |
| Percakapan produk | Lulus, 9,235 detik; alat `recommend_products` terverifikasi |
| Percakapan slot | Lulus, 6,219 detik; alat `get_available_slots` terverifikasi |
| Penolakan produk, penolakan berlanjut, dan batas klinis | Tiga pemeriksaan lulus sebelum n8n/model dipanggil |

Waktu tersebut adalah satu pengukuran lokal, bukan jaminan kecepatan atau tolok ukur umum. Uji ini tidak menulis transaksi reservasi dan tidak melakukan retry client. Jumlah request HTTP ke provider serta biaya/token tidak teramati oleh skrip; dua percakapan tidak boleh dilaporkan sebagai tepat dua panggilan model. Pengujian ini membuktikan integrasi lokal dengan data fiktif, bukan validasi medis atau kesiapan produksi.

Pemeriksaan antarmuka terpisah menghasilkan chat nyata dalam 8,698 detik. Peninjauan visual memastikan respons menyatakan Rp95.000 + Rp120.000 = Rp215.000, melampaui anggaran Rp200.000, dan menyarankan satu pilihan. Setelah perbaikan ini, 20 tes backend lulus dalam 4,893 detik dan tujuh tes helper konfigurasi lulus. Pengujian anggaran tersebut menambah bukti ketepatan isi di luar keberhasilan koneksi dan pemanggilan alat; hasil pada skenario yang diperiksa tidak menjamin semua jawaban model akan selalu benar.

Catat tanggal, versi runtime, nama deployment tanpa key, skenario, nama alat yang dipanggil, hasil, serta batas pengujian pada laporan verifikasi. Gunakan statistik token atau biaya hanya jika tersedia dari bukti aktual. Jangan menggunakan data pasien, foto wajah, atau informasi kesehatan nyata untuk demo tugas besar.

## Rotasi credential dan penanganan kendala

Untuk mengganti API key, buat atau gunakan key baru dari resource yang sama, perbarui `.env` lokal, lalu jalankan kembali:

```powershell
python n8n/configure_azure.py --apply
```

Setelah konfigurasi berhasil, lakukan satu pemeriksaan singkat dengan profil fiktif dan hentikan penggunaan key lama sesuai pengelolaan resource tim. Pengubahan `.env` saja belum memperbarui credential yang telah tersimpan di n8n. Jangan menampilkan key lama maupun baru pada tangkapan layar, commit, atau laporan.

Jika alur gagal, periksa status container, kesiapan webhook produksi setelah restart, nama deployment, resource endpoint, credential yang dipilih node model, serta detail error yang telah dibersihkan dari rahasia. Error autentikasi, deployment tidak ditemukan, batas pemakaian, dan kegagalan alat perlu dibedakan. Jangan melewati pemeriksaan `X-Clinic-Bridge`, token konteks, atau batas klinis untuk membuat pengujian tampak berhasil.

## Rujukan

- [Rancangan integrasi Azure proyek](superpowers/specs/2026-12-01-azure-ai-design.md) dan [rencana implementasi](superpowers/plans/2026-12-01-azure-ai.md) menjelaskan keputusan versi serta batas integrasi.
- [Dokumentasi Microsoft Foundry Chat Model n8n](https://docs.n8n.io/integrations/builtin/cluster-nodes/sub-nodes/n8n-nodes-langchain.lmchatazureopenai) menjelaskan node native yang dipakai workflow. Slug dokumentasinya masih memuat nama Azure OpenAI; runtime proyek menggunakan node versi 1.1 di n8n 2.49.8.
- [Dokumentasi Responses API Microsoft](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/responses) menjelaskan penggunaan Responses pada layanan Azure. Periksa dukungan deployment dan kebijakan resource melalui akun tim.

Materi terbaru tersedia sebagai [Word v3](artifacts/Rancangan_BeautyClinic_Agentic_AI_v3.docx), [TXT v3](artifacts/Rancangan_BeautyClinic_Agentic_AI_v3.txt), [presentasi v3](artifacts/Presentasi_BeautyClinic_Agentic_AI_v3.pptx), [catatan pembicara](artifacts/Catatan_Pembicara_v3.txt), dan [naskah tutorial](artifacts/Naskah_Tutorial_v3.txt). [Video v3](artifacts/Tutorial_Azure_n8n_v3.webm) berdurasi tiga menit dengan caption tanpa audio, disertai [tutorial interaktif](artifacts/Tutorial_Azure_n8n_Interaktif_v3.html). Video tersebut menjelaskan langkah dan bukti yang sudah dicatat; video bukan rekaman langsung eksekusi runtime. Kelompok tetap perlu menambahkan demo aktual serta narasi kontribusi.

Versi 2 dipertahankan sebagai arsip. Pernyataan "API eksternal belum diuji" pada materi v2 berlaku pada 27 November 2026; materi v3 mengikuti bukti integrasi Azure lokal tanggal 1 Desember 2026.
