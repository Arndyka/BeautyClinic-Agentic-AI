# Verifikasi Azure dan n8n — 1 Desember 2026

Integrasi lokal menggunakan n8n 2.49.8 di Docker, Microsoft Foundry Chat Model node 1.1, AI Agent node 3.1, dan Azure Responses v1. Deployment yang diuji: `gpt-5.4-mini-TaskForce`. Key dan endpoint resource pribadi tidak disertakan pada template.

| Pemeriksaan akhir | Hasil |
| --- | --- |
| Backend Python | 20 tes lulus, 4,893 detik |
| Helper konfigurasi Azure | 7 tes offline lulus, 0,247 detik |
| Ekspresi workflow AI | 11 ekspresi lolos evaluator runtime |
| Smoke AI nyata | 7/7 lulus; selesai 20.21 WIB |
| Rekomendasi produk | Azure menjawab setelah `recommend_products`; roundtrip 9,235 detik |
| Pencarian jadwal | Azure menjawab setelah `get_available_slots`; roundtrip 6,219 detik |
| Gate lokal | Penolakan, penolakan berkelanjutan dan contoh reaksi berat berhenti sebelum n8n/model |
| Browser aplikasi | Satu chat nyata, HTTP 200, tanpa replay atau error JavaScript; 8,698 detik |
| Credential | Tersedia sebagai `azureOpenAiApi`; data tersimpan bukan JSON plaintext; kedua file impor sementara telah dihapus |
| Editor n8n | Akun pemilik lokal sudah dibuat; canvas workflow dapat dibuka setelah login |
| Materi tugas besar v3 | Word 11 halaman dan PowerPoint 14 slide dirender serta diperiksa visual; TXT, catatan pembicara dan naskah tersedia |
| Tutorial v3 | Video caption 180 detik, 1280×720, tanpa audio; HTML interaktif diperiksa pada desktop dan layar 390 piksel |

Waktu di atas adalah observasi pengujian lokal, bukan benchmark kapasitas. [Laporan smoke lengkap](n8n-ai-runtime-result.json) mencatat dua chat yang dapat memanggil model dan tiga chat gate lokal. Jumlah HTTP request atau biaya total provider tidak diukur: satu chat dengan tools dapat memakai beberapa putaran model. Dua probe endpoint awal juga berhasil; keduanya memakai total 66 token yang dilaporkan provider, bukan total token seluruh pengujian.

Materi v3 berada di [direktori artefak](artifacts). Video menjelaskan langkah pembuatan dan konfigurasi dengan caption; video ini bukan rekaman langsung eksekusi. Materi v2 dipertahankan sebagai arsip. Dua nama/NIM anggota lain masih berupa kolom isian.

## Bukti antarmuka

- [Jawaban Azure dan jejak alat pada aplikasi](screenshots/n8n-azure-tool-trace.png).
- [Canvas n8n dengan model Foundry dan tiga alat baca](screenshots/n8n-azure-workflow.png).
- [Hasil browser tanpa isi credential](n8n-azure-browser-result.json).

## Perbaikan yang dibuktikan

Agent node 2.2 menolak model Responses API. Workflow dinaikkan ke node Agent 3.1 yang tersedia pada runtime n8n yang sama; instalasi n8n tidak diganti. Regresi konfigurasi memeriksa versi kompatibel dan tiga alat baca.

Pada pemeriksaan jawaban, model sempat menyebut dua kandidat Rp95.000 dan Rp120.000 masih sesuai anggaran Rp200.000. Tool kini menyediakan `budget_summary` yang dihitung backend: total Rp215.000, selisih Rp15.000, dan `all_candidates_fit=false`. Prompt mengharuskan model membedakan alternatif dari paket. Uji ulang UI menyebut total tersebut melebihi anggaran dan menyarankan satu pilihan. Pengujian angka juga memeriksa batas tepat Rp215.000 serta memastikan tool tidak mengubah profil atau reservasi. Validasi total checkout tetap dijalankan server.

## ZIP n8n yang diperiksa

`n8n-master.zip` yang diberikan pengguna berukuran 89.355.541 byte dan memuat source n8n 3.5.0 menurut `packages/cli/package.json`.

SHA-256 berkas: `c09c442fd1c18ae303ccd4e1260ac41fe825bd49234466de287360d1417f5ce9`.

ZIP dipakai sebagai referensi source. Runtime tetap menggunakan image 2.49.8 yang sudah mendukung node native Azure, sehingga tidak perlu membangun master atau memasukkan seluruh source vendor ke repo proyek.

## Mengulangi pengujian

```powershell
python -m unittest test_server -v
python -m unittest discover -s tests -p "test_configure_azure.py" -v
docker compose exec -T n8n n8n --version
python tests/n8n_ai_smoke.py --live --runtime docker --n8n-version 2.49.8
```

Perintah terakhir mengizinkan panggilan provider. Tanpa `--live`, smoke berhenti sebelum melakukan request. CI menjalankan tes offline saja. Laporan privat di `.runtime` tidak otomatis menjadi bukti publik; salinan pada direktori ini telah diperiksa agar tidak berisi key, cookie, atau token konteks.

## Batas hasil

Pengujian membuktikan jalur inference dan tool untuk skenario yang dicatat, bukan kebenaran semua kemungkinan jawaban model atau validasi klinis. Semua profil, katalog, harga dan transaksi contoh tetap fiktif. Tidak ada booking atau pembayaran dibuat oleh pengujian AI ini. Model hanya memiliki alat baca; transaksi tetap membutuhkan konfirmasi melalui aplikasi.

GitHub Pages tetap demo browser per perangkat dan tidak memanggil Azure. Aplikasi AI nyata berjalan lokal pada port 8765, dengan editor n8n pada port 5678. Konfigurasi `store:false` tidak menggantikan kebijakan retensi layanan Azure; lihat [panduan Azure](azure-setup.md) untuk konfigurasi dan referensi resmi.
