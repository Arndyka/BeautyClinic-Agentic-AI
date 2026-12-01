# BeautyClinic dengan UiPath Maestro

Versi UiPath menggantikan peran n8n sebagai pengatur percakapan agent. Website tetap menyediakan login, profil kebutuhan, rekomendasi produk, reservasi, dan panel admin. Python dan SQLite memeriksa aturan bisnis. Flow UiPath menjalankan percabangan serta agent yang menggunakan model Azure dan alat baca.

Project yang dibuka di VS Code adalah **UiPath Maestro Flow**, bukan project XAML UiPath Studio Desktop. File utamanya `Beauty_Clinic.flow`. Editor menyediakan kanvas node, Parameters, Variables, Add node, dan Run Debug. Gunakan panduan yang sesuai dengan editor ini saat merekam video.

## Pembagian pekerjaan sistem

- **Website** menerima profil dan pesan, menampilkan hasil, serta meminta konfirmasi reservasi.
- **Backend lokal** memeriksa akun, persetujuan produk, anggaran, stok, dan slot. Backend menyiapkan salinan data yang diperlukan untuk satu permintaan.
- **UiPath Maestro Cloud** menjalankan Flow dan agent. Alat baca agent memakai data permintaan tersebut, sehingga cloud tidak perlu mengakses `localhost` komputer pengguna.
- **Azure OpenAI** menghasilkan jawaban dan menentukan alat yang diperlukan melalui agent. Credential ditempatkan pada koneksi UiPath, bukan pada file Flow atau JavaScript browser.
- **SQLite** menyimpan akun dan transaksi simulasi di komputer lokal. Konfirmasi reservasi memeriksa ulang stok dan slot karena informasi yang dibaca agent bukan penguncian slot.

```mermaid
flowchart LR
  W[Website dengan login] --> B[Backend Python]
  B -->|Data kebutuhan dan snapshot| F[UiPath Maestro Flow]
  F --> A[Autonomous agent]
  A <--> L[Azure OpenAI]
  A <--> T[Alat baca katalog rekomendasi dan slot]
  F -->|Hasil dan identitas eksekusi| B
  B --> W
  W -->|Konfirmasi reservasi| B
  B <--> D[(SQLite)]
```

## Alur penggunaan

Klik dua kali `uipath/start-uipath.bat`, atau jalankan dari terminal repository. Untuk menunjuk project yang telah dikonfigurasi, gunakan `uipath/start-uipath.bat -ProjectDirectory "C:\path\solusi\Beauty_Clinic"`. Path tersebut adalah folder `project.uiproj`, bukan file `.flow`. Launcher memeriksa argumen eksplisit, pointer privat `.runtime/uipath/project-path.txt`, kemudian template dalam repository. Pada komputer lain, pilih koneksi Azure milik tenant sendiri terlebih dahulu; binding akun tidak disertakan dalam template publik.

1. Jalankan launcher UiPath lokal dan buka alamat yang ditampilkan launcher. Versi ini menggunakan port **8766** agar terpisah dari versi n8n sebelumnya pada 8765.
2. Masuk sebagai `beauty.user`, password demo `admin123`. Akun `beauty.admin` memakai password demo yang sama dan memiliki akses Panel Klinik.
3. Isi kebutuhan, jenis kulit, anggaran produk, alergi yang diketahui, dan produk yang sudah dimiliki menggunakan data contoh.
4. Klik **Lihat rekomendasi saya** untuk menjalankan penyaringan aturan dan menyimpan persetujuan rekomendasi. Tombol ini tidak memanggil model.
5. Kirim pertanyaan melalui chat untuk menjalankan Flow UiPath dan agent. Permintaan yang memerlukan peninjauan medis atau penolakan produk ditangani terlebih dahulu oleh backend.
6. Pilih layanan konsultasi, produk tambahan bila diinginkan, dokter, tanggal, dan slot. Periksa ringkasan, lalu konfirmasi reservasi.
7. Lihat hasil di **Reservasi Saya**. Admin dapat memeriksa reservasi dan mengelola slot melalui Panel Klinik.

## Menjalankan Flow dari editor

Buka solusi melalui extension UiPath Maestro di VS Code. Pilih `Beauty_Clinic.flow`, lalu tekan **Run Debug** berbentuk segitiga di toolbar bawah kanvas. Masukkan objek `request` dari contoh input yang disiapkan proyek. Gunakan contoh yang tanggal slotnya masih berlaku; jalankan generator contoh kembali bila tanggal berubah.

Run Debug menjalankan proses melalui UiPath Cloud. Komputer memerlukan internet dan sesi UiPath yang masih aktif. Panel Executions menampilkan hasil debug. Periksa status akhir, urutan node, dan output `result`; keberadaan node di kanvas belum membuktikan eksekusi berhasil.

Buat input demo sesaat sebelum menjalankan debug:

```powershell
python uipath/make-demo-input.py --scenario products
# Untuk contoh pencarian jadwal:
python uipath/make-demo-input.py --scenario slots
```

Generator hanya membuat database sementara dan data fiktif; tidak memanggil model. Salin isi file `products-request.json` atau `slots-request.json` yang dilaporkan ke field input `request` di dialog Run Debug. File berakhiran `-inputs.json` adalah pembungkus untuk CLI. Data berlaku 180 detik; setelah kedaluwarsa jalankan generator lagi. Jangan memperpanjang timestamp secara manual. Pembuatan Flow dapat memakan waktu lama, sehingga buat input setelah semua node siap.

Untuk rekaman pembuatan, bangun ulang pada salinan proyek latihan. Tambahkan node melalui **Add node** atau tombol tambah pada output node, atur Parameters, tarik sambungan antarnode, dan jalankan setiap bagian. Jangan hanya menampilkan proses impor file final. Panduan video menyediakan urutan adegan dan lembar konfigurasi untuk menyalin ekspresi secara tepat.

## Koneksi model

Pada Automation Cloud, koneksi model sendiri diatur melalui **Admin → AI Trust Layer → LLM configurations**. Pilih tenant, product **Agents**, feature **Design, Evaluate & Deploy**, koneksi Azure yang sesuai, dan deployment `gpt-5.4-mini-TaskForce`. Gunakan konfigurasi yang lolos pengujian, kemudian pilih model tersebut pada node agent.

Credential bukan input percakapan. Jangan menaruh API key dalam `request`, script node, file `.flow`, rekaman layar, atau GitHub. Ekspor paket juga harus mengecualikan `.flow-debug`, `.uipath`, `.env`, dan folder runtime karena hasil debug dapat memuat data permintaan.

## Batas demonstrasi

Klinik, tenaga konsultasi, produk, harga, dan transaksi adalah simulasi tugas besar. Agent memberikan informasi, tidak mendiagnosis atau menyetujui tindakan medis. Produk tambahan opsional. Tidak tersedia pembayaran atau pengiriman produk nyata.

GitHub Pages tetap merupakan demo browser yang menyimpan data pada perangkat masing-masing. Halaman tersebut tidak menjalankan UiPath, Azure, Python, atau database bersama. Demonstrasi integrasi menggunakan website lokal dan Flow pada tenant UiPath.

## Ketentuan tugas besar

Kelompok terdiri dari tiga orang. Anggota yang sudah diberikan adalah **Angel Lastriani Munthe — 101012580020**; dua nama dan NIM lainnya dapat dilengkapi. Aspek menghasilkan uang dijelaskan sebagai rencana layanan implementasi dan pemeliharaan otomasi untuk klinik, serta pengukuran penawaran produk yang relevan. Nilai transaksi demo bukan pendapatan nyata.

Ketentuan dosen mencakup video tutorial pembuatan, presentasi proyek, dan file proyek. Pengumpulan **7 Desember 2026 pukul 12.00 WIB**, dengan presentasi **7–22 Desember 2026**. Batas pengajuan judul dan anggota yang diberikan adalah **25 November 2026 pukul 12.00 WIB**; konfirmasi administrasi perubahan platform kepada dosen bila diperlukan.

## Referensi resmi

- [Membangun Maestro Flow di VS Code](https://docs.uipath.com/maestro-automate/automation-cloud/latest/user-guide/build-in-vs-code)
- [Manual trigger](https://docs.uipath.com/maestro-automate/automation-cloud/latest/user-guide/node-manual-trigger)
- [Autonomous Agent](https://docs.uipath.com/maestro-automate/automation-cloud/latest/user-guide/node-agent)
- [Konfigurasi LLM](https://docs.uipath.com/automation-cloud/automation-cloud/latest/admin-guide/configuring-llms)
- [Autentikasi Microsoft Azure OpenAI](https://docs.uipath.com/integration-service/automation-cloud/latest/user-guide/uipath-microsoft-azureopenai-authentication)
