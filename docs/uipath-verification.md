# Verifikasi BeautyClinic UiPath — 1 Desember 2026

**Dua skenario website lokal berhasil menjalankan Flow UiPath dan menghasilkan jawaban model; pengujian terakhir selesai pada 1 Desember 2026 pukul 22.28 WIB.** Permintaan produk dan pencarian slot berstatus `Completed`; output lolos validasi backend dan jumlah reservasi tidak berubah. Setelah pemetaan output End subflow dilengkapi, jejak tool juga membuktikan data hasilnya terisi dan sama dengan snapshot input. Pengujian memakai katalog dan profil fiktif.

Bukti terstruktur: [uji website terakhir](uipath-website-final-result.json), [uji website sebelumnya](uipath-website-runtime-result.json), [hasil Flow utama](uipath-flow-runtime-result.json), serta [konfigurasi Azure BYO](uipath-azure-config-result.json). Hasil n8n pada dokumen lama merupakan pengujian platform sebelumnya.

## Eksekusi nyata

| Pemeriksaan | Hasil teramati |
| --- | --- |
| Koneksi Azure melalui credential asset | Konfigurasi aktif; Test configuration lulus; model ditandai BYO |
| Native child Flow `Clinic_Read_Catalog` | Completed; output sama dengan input contoh |
| Main Flow dari CLI resmi | Completed dalam 34,453 detik; enam node jalur utama selesai; output valid |
| Chat produk dari website dengan login | Completed; ID `p-moisture` dan `p-sunscreen` sesuai kandidat yang lolos aturan |
| Aturan anggaran | Rp95.000 + Rp120.000 = Rp215.000, melebihi Rp200.000 sebesar Rp15.000; dijelaskan sebagai alternatif |
| Chat pencarian slot | Completed; enam ID pada uji awal dan 16 ID pada uji terakhir sesuai daftar tersedia 2 Desember 2026 |
| Transaksi selama kedua chat | Reservasi sebelum dan sesudah sama; agent tidak membuat booking |

Flow lokal memakai model katalog UiPath `gpt-5.4-mini-2026-03-17` yang dipasangkan melalui BYO dengan deployment Azure `gpt-5.4-mini-TaskForce`. Website memanggil CLI debug resmi dengan sesi UiPath yang sudah masuk. Ini bukan webhook publik atau layanan backend yang di-host GitHub Pages.

[Jejak model terakhir](uipath-agent-trace-final-result.json) mencatat nama model dan deployment tersebut pada empat model run. Skenario produk memanggil `get_catalog` serta `recommend_products`; skenario jadwal memanggil `get_available_slots`. Hasil ketiga tool terisi dan cocok dengan input yang terikat: 10 produk katalog, dua kandidat rekomendasi beserta ringkasan anggaran, dan 16 slot. Jumlah tool yang dipilih dapat berbeda untuk pertanyaan lain. [Jejak sebelum perbaikan pemetaan output](uipath-agent-trace-result.json) disimpan terpisah.

## Pengujian otomatis dan antarmuka

- **20 tes backend** dan **6 tes autentikasi** lulus pada regresi lokal.
- **15 tes integrasi UiPath tanpa inference** lulus pada suite final: batas input, filter profil, penolakan produk, output salah, ID palsu, timeout, larangan eksekusi bersamaan, pointer project, pembersihan input sementara, dan environment proses tanpa secret aplikasi.
- **7 pemeriksaan antarmuka backend lokal** lulus: mode lokal, endpoint nyata, rekomendasi, penolakan produk, membuat lalu membatalkan reservasi uji, akses berdasarkan peran, serta tidak ada error JavaScript.
- **23 pemeriksaan akun dan tampilan mobile** lulus: user tidak dapat mengakses admin, logout mencabut akses, perpindahan akun membersihkan data tampilan, respons admin terlambat tidak memunculkan kembali data, serta layar mobile tidak melebar.
- **20 pemeriksaan demo browser** lulus, termasuk reservasi, pindah jadwal, pembatalan, anggaran, stok/slot, clinical gate, dan tidak ada panggilan API eksternal. Pemeriksaan ini tidak menguji LLM.
- Empat Flow dan inline agent diperiksa menggunakan validator resmi. Pemeriksaan JSON pada CI hanya memeriksa berkas; validasi JSON bukan eksekusi cloud.

## Temuan yang diperbaiki

Uji awal menolak input yang melewati batas `InputArguments` 10.000 karakter. Backend sekarang memproyeksikan data yang diperlukan dan membatasi serialisasi maksimal 9.500 karakter sebelum upload. Input yang terlalu panjang ditolak dengan pesan yang dapat ditindaklanjuti.

Uji berikutnya berhenti pada pemeriksaan ID karena hanya satu resource tool tersimpan setelah editor menyimpan ulang project yang masih dibangun. Ketiga resource dipulihkan, input agent diubah menjadi enam field yang didukung binding native, dan output produk diuji ulang. Validator tidak dilonggarkan untuk meloloskan ID di luar rekomendasi.

Pemeriksaan span pertama menemukan output tool masih kosong meskipun subflow selesai. Pemetaan output `result` pada **End** ketiga subflow kemudian dibuat eksplisit, selain pengaturan Update Variable. Pengujian website diulang dan span setelah perbaikan membuktikan ketiga tool mengembalikan data. Hasil sebelum perbaikan dipertahankan sebagai riwayat, bukan dianggap bukti keluaran tool yang lengkap.

Project dibuka kembali pada editor visual: 11 node, 10 koneksi, tiga resource tools, dan panel **No issues** teramati. Editor menambahkan representasi konfigurasi agent/tool pada node tanpa mengubah alur atau pemetaan lama; ekspor publik dibersihkan kembali dari referensi koneksi akun.

Snapshot berlaku 180 detik. Jika alur gagal, output tidak lengkap, atau snapshot kedaluwarsa, backend menampilkan kegagalan. Tidak ada fallback diam-diam menjadi jawaban simulasi dan tidak ada retry cloud otomatis saat status belum pasti.

## Mengulang uji

Jalankan `uipath/start-uipath.bat`, lalu gunakan browser di `http://127.0.0.1:8766`. Pastikan project sudah terhubung ke tenant dan model. Uji live eksplisit:

```powershell
python tests/uipath_smoke.py --run-live --scenario both
```

Perintah itu menjalankan dua permintaan model memakai data demo; penggunaan mengikuti kuota akun UiPath dan Azure. Hasil disimpan pada `.runtime/uipath/website-live-result.json`. Tidak ada booking dibuat oleh skrip. Untuk tes tanpa provider, jalankan perintah unittest pada README.

## Batas bukti

Delapan halaman Word dan 18 slide PowerPoint telah dirender dan diperiksa. [Receipt QA artefak](uipath-artifacts-qa.json) mencatat pemeriksaan struktur dan tampilan. Panduan, narasi, dan checklist adalah bahan perekaman; belum ada rekaman layar UiPath baru yang dibuat oleh paket ini.

Hasil berlaku pada konfigurasi dan waktu pengujian di atas. Ini bukan validasi klinis, bukti pendapatan, uji beban produksi, atau jaminan model selalu menghasilkan jawaban benar. Katalog, identitas klinik, produk, dan transaksi adalah simulasi. Konfirmasi reservasi tetap diperiksa Python/SQLite.

GitHub Pages merupakan demo browser tanpa UiPath atau Azure. Template publik tidak menyertakan credential, runtime, database, trace mentah, atau binding koneksi akun pembuat. Pilih koneksi tenant sendiri ketika memindahkan project.
