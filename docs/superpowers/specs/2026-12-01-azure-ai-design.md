# Azure AI untuk BeautyClinic

Permintaan: gunakan n8n pada proyek yang sudah ada dan aktifkan deployment Azure yang diberikan pengguna. Implementasi dilanjutkan dalam lingkup integrasi dan deployment yang telah diotorisasi.

## Pendekatan

ZIP lokal `n8n-master.zip` berisi source n8n 3.5.0. Runtime Docker proyek 2.49.8 sudah memiliki Microsoft Foundry Chat Model dengan Responses API. Pilihan implementasi: mempertahankan runtime dan menghubungkan node model native ke AI Agent serta tiga alat baca yang ada. Membangun source ZIP tidak dibutuhkan untuk fitur ini; HTTP loop buatan sendiri juga tidak diperlukan.

Endpoint preview yang diberikan dan `/openai/v1/responses` telah merespons HTTP 200 pada probe singkat. Node native memakai base URL `/openai/v1` dan nama deployment dari konfigurasi lokal. Key hanya berada pada `.env` lokal dan credential n8n terenkripsi, tidak pada template, log, bukti publik atau Git.

## Perilaku

- Pertahankan clinical gate, preferensi produk, batas anggaran, otorisasi sesi dan konfirmasi transaksi backend.
- AI Agent memilih alat katalog, rekomendasi atau slot; maksimum empat iterasi. Model tidak memiliki alat mutasi.
- Native Responses memakai `store:false`, reasoning rendah, maksimum 1200 output token per respons dan tanpa retry otomatis model. Sertakan encrypted reasoning untuk kelanjutan tool stateless.
- Mode AI baru diaktifkan setelah credential dan workflow berhasil diimpor; kegagalan provider tetap terlihat tanpa fallback tersembunyi.
- GitHub Pages tetap demo browser. Azure hanya diakses melalui runtime lokal n8n.

## Bukti selesai

Tes backend tetap lulus. Dua skenario sintetis melewati model Azure dan tools n8n hingga jawaban akhir: rekomendasi produk dan jadwal konsultasi. Penolakan produk dan clinical gate diuji tanpa memanggil provider. Snapshot ZIP sumber, versi runtime, deployment, hasil serta batas pengujian dicatat tanpa credential.
