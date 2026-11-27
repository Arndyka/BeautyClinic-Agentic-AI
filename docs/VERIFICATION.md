# Verifikasi BeautyClinic versi GitHub dan n8n

Tanggal: 27 November 2026 (WIB). Status ini memisahkan hasil yang sudah dijalankan dari konfigurasi yang masih menunggu runtime.

| Pemeriksaan | Hasil |
| --- | --- |
| Backend Python | 19 tes lulus; pemeriksaan ulang terakhir 5,016 detik |
| Demo browser statis | 19 pemeriksaan lulus |
| Kompatibilitas UI dengan backend lokal | 7 pemeriksaan lulus |
| GitHub Actions pada commit awal `82ca7f6` | Verifikasi dan deployment berhasil |
| Situs GitHub Pages | HTTP 200; mode otomatis, rekomendasi, reservasi, pembatalan, dan lebar 390 piksel lulus; tanpa error JavaScript |
| Dokumen v2 | Word 11 halaman dan PPTX 14 slide dirender serta diperiksa |
| Integrasi n8n dalam tes | Adapter webhook dan alat baca diuji dengan stub HTTP lokal |
| Runtime n8n sebenarnya | Instalasi lokal sedang diproses; belum diklaim berhasil |
| Model AI eksternal | Belum diuji; memerlukan credential milik tim |

Demo publik: [BeautyClinic di GitHub Pages](https://arndyka.github.io/BeautyClinic-Agentic-AI/).

## Cakupan pengujian

Backend mencakup konflik slot serentak, pengulangan request, harga dan stok, anggaran gabungan produk, pembatalan, perubahan jadwal atomik, kepemilikan sesi, autentikasi admin, Origin, healthcheck tanpa sesi, pembatasan klinis, penolakan produk, serta konteks alat n8n yang berumur pendek. Token palsu, perubahan identitas, alat mutasi, URL keluar yang tidak diizinkan, dan kegagalan webhook ditolak.

Pengujian browser mencakup pilihan produk opsional, kategori yang telah dimiliki, anggaran, slot, reservasi, perubahan jadwal, pembatalan, penolakan produk, panel simulasi, isolasi antarprofil browser, dan tampilan ponsel. Jalur Pages tidak mengirim permintaan API ke backend atau n8n.

## Menjalankan ulang

```text
python -m unittest test_server -v
node --check static/app.js
node --check static/browser-demo.js
node --check static/config.js
```

Harness browser tersedia di `tests/browser_demo.cjs` dan `tests/local_frontend.cjs`. Instal Playwright pada lingkungan pengujian terpisah dan arahkan `PLAYWRIGHT_MODULE` serta `CHROMIUM_PATH` bila diperlukan. Runtime aplikasi tidak membutuhkan paket tersebut.

## Batas hasil

GitHub Pages menyimpan data simulasi pada browser/perangkat. Hal ini bukan reservasi bersama antarperangkat dan bukan n8n yang berjalan di GitHub. Data klinik, produk, formula, biaya, serta transaksi tetap fiktif. Tidak ada pembayaran, pengingat, atau hasil klinis nyata.

Unduhan image Docker n8n terputus pada jaringan host; alternatif instalasi npm khusus proyek sedang dijalankan. Docker Compose disertakan sebagai konfigurasi yang dapat direproduksi, tetapi keberadaan file Compose tidak membuktikan container telah berjalan. Hasil runtime nyata akan ditambahkan setelah uji chat melewati workflow n8n.

Secret lokal hanya berada di `.env` dan state runtime yang diabaikan Git. Tidak ada key model, database pengguna, atau kredensial GitHub dalam repo.
