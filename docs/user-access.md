# Akses user dan admin

Pembaruan 1 Desember 2026. Akun berikut adalah akun bersama untuk demonstrasi tugas besar, sesuai permintaan tim.

| Username | Password demo | Hak akses |
| --- | --- | --- |
| `beauty.user` | `admin123` | Konsultasi, rekomendasi produk, chat, dan reservasi milik akun |
| `beauty.admin` | `admin123` | Seluruh fitur user, Panel Klinik, daftar reservasi, statistik, serta blokir/buka slot |

## Cara memakai

1. Buka [demo GitHub Pages](https://arndyka.github.io/BeautyClinic-Agentic-AI/) atau aplikasi lokal di `http://127.0.0.1:8765`.
2. Masukkan username dan password pada halaman login.
3. Akun user masuk halaman Konsultasi. Akun admin langsung masuk Panel Klinik.
4. Gunakan tombol **Keluar** sebelum berganti akun. Login ulang ke akun yang sama untuk melihat kembali reservasinya.

Akun tersebut untuk aplikasi BeautyClinic, bukan untuk editor n8n pada port 5678. Akun pemilik editor n8n yang telah dibuat tetap terpisah.

## Aplikasi lokal

Server memverifikasi password dan peran pada setiap API yang dilindungi. Akses tanpa login menghasilkan HTTP 401; user yang mengakses API admin mendapat HTTP 403. `X-Admin-Key` lama tidak memberi akses admin. Halaman statis, healthcheck dan endpoint pemeriksaan/login tetap dapat diakses tanpa login; alat internal n8n tetap memakai autentikasi bridge tersendiri.

Password disimpan sebagai hash dengan salt acak; cookie hanya membawa token acak, memakai HttpOnly dan SameSite Strict. Sesi berlaku delapan jam dan dicabut ketika logout. Token tersimpan dalam bentuk hash di database. Pembatasan percobaan login berlaku sepuluh percobaan per alamat IP dalam satu menit. Konfigurasi HTTPS dapat mengaktifkan `COOKIE_SECURE=true`.

Pemilik reservasi diikat ke akun, sehingga beberapa browser yang login memakai akun yang sama melihat reservasi yang sama pada backend lokal. Kedua akun bersama ini belum merupakan registrasi pasien per orang. Reservasi anonim dari versi lama tetap tersimpan dan dapat dilihat admin; data lama tidak otomatis diklaim oleh akun baru.

Jika membuat database baru, password awal dapat disesuaikan melalui `APP_USER_PASSWORD` dan `APP_ADMIN_PASSWORD`. Nilai bawaan adalah `admin123`. Mengubah environment setelah akun tersimpan tidak mengganti password akun tersebut. Pembaruan ini belum menyediakan form reset password.

## GitHub Pages

Login Pages merupakan **simulasi di browser**, termasuk pemeriksaan peran pada adapter demo. Seluruh kode demo dapat dilihat dan dimodifikasi pengunjung; ini bukan batas keamanan untuk data nyata. Data tetap berada pada browser/perangkat masing-masing. Login tidak mengaktifkan n8n, Azure, atau sinkronisasi lintas perangkat.

Sesi demo berlaku delapan jam pada tab browser. User melihat menu konsultasi dan reservasi; admin melihat Panel Klinik. Halaman login memberi label mode demo secara jelas.

## Menjalankan versi terbaru

```powershell
git pull
docker compose up -d --build clinic
```

Volume database tidak dihapus. Workflow n8n dan konfigurasi Azure tetap memakai konfigurasi lokal yang sudah ada. Buka ulang aplikasi, lalu login dengan salah satu akun di atas.

## Pengujian

```powershell
python -m unittest test_server -v
python -m unittest discover -s tests -p "test_auth.py" -v
python -m unittest discover -s tests -p "test_configure_azure.py" -v
```

Smoke n8n kini login menggunakan akun `beauty.user`. Jika password akun demo lokal telah diubah saat setup awal, isi environment `BEAUTYCLINIC_TEST_PASSWORD` sebelum menjalankan tes. Smoke AI tetap memerlukan flag `--live` untuk mengizinkan panggilan model; login dan tes auth sendiri tidak memanggil Azure.

Hasil yang sudah dijalankan tersedia pada [laporan verifikasi akses](user-access-verification.md).

Referensi implementasi: [OWASP Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html) dan [OWASP Session Management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html). Panduan ini menjelaskan implementasi demo; bukan sertifikasi keamanan produksi.
