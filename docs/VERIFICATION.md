# Verifikasi BeautyClinic versi GitHub dan n8n

**Pembaruan akses akun — 1 Desember 2026:** login `beauty.user` dan `beauty.admin` ditambahkan pada aplikasi lokal serta simulasi Pages. Server membatasi peran dan mempertahankan pemilik reservasi saat login ulang. Sebanyak 20 tes backend, 6 tes auth, 7 tes konfigurasi, 23 pemeriksaan UI akses Docker, dan 8 pemeriksaan Azure setelah login lulus. Lihat [laporan akses](user-access-verification.md), [panduan akun](user-access.md) dan [bukti Azure setelah login](n8n-ai-auth-runtime-result.json).

**Aktivasi Azure sebelumnya — 1 Desember 2026:** Azure Responses sudah aktif melalui n8n lokal. Hasil sebelum penambahan login: 20 tes backend, 7 tes konfigurasi, 7 pemeriksaan AI nyata, dan satu percakapan UI nyata lulus. Lihat [laporan Azure](azure-verification.md), [JSON runtime AI](n8n-ai-runtime-result.json), dan [panduan Azure](azure-setup.md).

## Riwayat verifikasi 27 November 2026

Bagian berikut merupakan catatan versi sebelumnya, ketika model eksternal belum diaktifkan. Status tersebut tidak menggantikan laporan Azure tanggal 1 Desember di atas.

Tanggal: 27 November 2026 (WIB). Hasil berikut berasal dari pemeriksaan yang dijalankan; model AI eksternal masih menunggu credential tim.

| Pemeriksaan | Hasil |
| --- | --- |
| Backend Python | 19 tes lulus; pemeriksaan ulang terakhir 3,761 detik |
| Demo browser statis | 19 pemeriksaan lulus |
| Kompatibilitas UI dengan backend lokal | 7 pemeriksaan lulus |
| GitHub Actions pada commit awal `82ca7f6` | Verifikasi dan deployment berhasil |
| Situs GitHub Pages | HTTP 200; mode otomatis, rekomendasi, reservasi, pembatalan, dan lebar 390 piksel lulus; tanpa error JavaScript |
| Dokumen v2 | Word 11 halaman dan PPTX 14 slide dirender serta diperiksa |
| Integrasi n8n dalam tes | Adapter webhook dan alat baca diuji dengan stub HTTP lokal |
| Runtime n8n sebenarnya | n8n 2.49.8 melalui Docker linux/arm64; 7/7 pemeriksaan lulus pukul 20.40 WIB |
| Chat pada UI melalui n8n | Respons berhasil; trace `n8n_workflow` dan `recommend_products` tampil; tanpa error JavaScript |
| Template workflow | Kedua workflow diimpor; 16 ekspresi diperiksa dengan evaluator n8n; workflow simulasi dipublikasikan |
| Video v2 | Tutorial teks 3 menit, 1280×720; bukan rekaman model AI eksternal |
| Model AI eksternal | Belum diuji; memerlukan credential milik tim |

Demo publik: [BeautyClinic di GitHub Pages](https://arndyka.github.io/BeautyClinic-Agentic-AI/).

Hasil runtime: [JSON tujuh pemeriksaan](n8n-runtime-result.json) dan [tampilan jejak alat pada aplikasi lokal](screenshots/n8n-local-tool-trace.png). Kedua container berjalan, backend berstatus healthy, dan endpoint health n8n mengembalikan status `ok`.

### Cakupan pengujian sebelumnya

Backend mencakup konflik slot serentak, pengulangan request, harga dan stok, anggaran gabungan produk, pembatalan, perubahan jadwal atomik, kepemilikan sesi, autentikasi admin, Origin, healthcheck tanpa sesi, pembatasan klinis, penolakan produk, serta konteks alat n8n yang berumur pendek. Token palsu, perubahan identitas, alat mutasi, URL keluar yang tidak diizinkan, dan kegagalan webhook ditolak.

Pengujian browser mencakup pilihan produk opsional, kategori yang telah dimiliki, anggaran, slot, reservasi, perubahan jadwal, pembatalan, penolakan produk, panel simulasi, isolasi antarprofil browser, dan tampilan ponsel. Jalur Pages tidak mengirim permintaan API ke backend atau n8n.

Uji n8n nyata mencakup health tanpa cookie sesi, mode, rekomendasi produk, pencarian slot, penolakan produk sebelum dispatch, penolakan berkelanjutan, dan batas klinis sebelum dispatch. Roundtrip produk tercatat 0,609 detik dan slot 0,156 detik pada satu pengujian lokal; angka ini bukan benchmark kapasitas. Workflow menggunakan aturan, bukan LLM. Pembuatan booking tetap ditangani backend dengan konfirmasi.

### Menjalankan ulang pengujian simulasi

```text
python -m unittest test_server -v
node --check static/app.js
node --check static/browser-demo.js
node --check static/config.js
docker compose exec -T n8n n8n --version
python tests/n8n_smoke.py --runtime docker --n8n-version 2.49.8
```

Harness browser tersedia di `tests/browser_demo.cjs` dan `tests/local_frontend.cjs`. Instal Playwright pada lingkungan pengujian terpisah dan arahkan `PLAYWRIGHT_MODULE` serta `CHROMIUM_PATH` bila diperlukan. Runtime aplikasi tidak membutuhkan paket tersebut.

### Batas hasil pada 27 November

GitHub Pages menyimpan data simulasi pada browser/perangkat. Hal ini bukan reservasi bersama antarperangkat dan bukan n8n yang berjalan di GitHub. Data klinik, produk, formula, biaya, serta transaksi tetap fiktif. Tidak ada pembayaran, pengingat, atau hasil klinis nyata.

Unduhan melalui daemon Docker sempat terputus. Image resmi akhirnya diunduh melalui host, seluruh digest blob dan `diff_id` diperiksa, lalu dimuat dengan `docker load`. Konfigurasi dan urutan layer hasil impor cocok dengan sumber. Stack kemudian dibangun dan dijalankan memakai Compose. Percobaan npm native ARM64 gagal pada dependensi `isolated-vm`; runtime yang lulus menggunakan Docker.

Uji pertama menemukan ekspresi JSON nested yang ditolak parser n8n. Pemisah spasi diperbaiki pada generator dan kedua template; seluruh 16 ekspresi lalu lolos evaluator runtime. Workflow diimpor ulang, dipublikasikan, dan n8n direstart sebelum tujuh pemeriksaan berhasil. Tidak ada pelonggaran autentikasi atau fallback simulasi tersembunyi.

Editor lokal masih menampilkan setup akun pemilik saat pertama kali dibuka. Tim dapat membuat akun lokal sendiri. Workflow simulasi telah berjalan melalui webhook; workflow AI belum dipublikasikan dan belum memanggil model eksternal.

Secret lokal hanya berada di `.env` dan state runtime yang diabaikan Git. Tidak ada key model, database pengguna, atau kredensial GitHub dalam repo.
