# Verifikasi akses akun — 1 Desember 2026

Perubahan menambahkan akun user/admin dan login pada backend lokal serta simulasi browser. Workflow Azure/n8n tidak diubah. Pengujian backend menggunakan database sementara; pemeriksaan stack Docker tidak membuat booking atau pembayaran.

## Hasil

- 20 tes backend yang sudah ada lulus (49,881 detik).
- 6 tes autentikasi lulus (34,140 detik): API anonim, batas peran, header/cookie lama, password salah, Origin, token baru, logout, kedaluwarsa, penyimpanan hash, pemilik reservasi stabil, startup ulang dan pembatasan login.
- 7 tes konfigurasi Azure offline lulus (1,495 detik).
- 23 pemeriksaan akses browser lulus pada stack Docker nyata, termasuk penolakan user pada API admin, login ulang, logout, pergantian akun, layout 390 piksel dan respons admin terlambat yang tidak boleh memunculkan kembali data setelah logout. [Laporan runtime](user-access-runtime-result.json).
- Pemeriksaan akses pada adapter demo browser juga lulus 23 skenario; UI backend dengan database sementara lulus 7 pemeriksaan rekomendasi, penolakan produk, booking, pembatalan dan akses admin.
- Regresi browser simulasi: 20 pemeriksaan alur rekomendasi, booking, perubahan jadwal, pembatalan, anggaran, kepemilikan akun, klinis dan pengelolaan slot lulus.
- Azure setelah login: 8/8 pemeriksaan lulus pada 20.50 WIB. Rekomendasi produk memakai alat `recommend_products` (8,313 detik); pencarian slot memakai `get_available_slots` (5,141 detik). Penolakan produk dan batas klinis tetap berhenti sebelum provider. [Laporan lengkap](n8n-ai-auth-runtime-result.json).

## Pengamatan dan batas bukti

Percobaan Azure pertama mendapat respons 502 saat pencarian slot. Log n8n pada waktu yang sama menunjukkan `TimeoutError: Request timed out` dari klien model. Login dan rekomendasi produk berhasil pada percobaan itu. Pengulangan terkontrol tanpa perubahan konfigurasi lulus seluruh pemeriksaan. [Laporan percobaan awal](n8n-ai-auth-initial-attempt.json) dipertahankan; hasil lulus tidak menjamin provider selalu tersedia.

Kedua percobaan mencakup empat chat yang dapat memakai model; jumlah request provider dan biaya tidak diukur. Respons gagal tidak diganti dengan jawaban simulasi. Tidak ada booking atau pembayaran dibuat.

Pemeriksaan awal browser Docker menemukan dua race pada harness: tombol login masih menunggu pemeriksaan sesi, dan layar login sudah tampak ketika request logout masih berlangsung. Harness diperbaiki agar menunggu keadaan siap serta konfirmasi logout sebelum menguji hasil. Ini tidak memerlukan perubahan alur autentikasi aplikasi.

Salinan database sebelum migrasi disimpan secara privat. Tabel booking, item, dan idempotency request tetap berisi nol baris sebelum/sesudah pembaruan; digest data bisnis tetap sama. Dua akun dibuat di tabel tambahan, tanpa menghapus tabel sebelumnya. Tes database sementara yang memiliki reservasi memverifikasi data serta password tetap ada setelah startup ulang.

GitHub Pages tetap tidak memiliki autentikasi server atau AI aktif. Login Pages memperagakan peran pada penyimpanan browser. Password kedua akun demo sesuai permintaan tim; credential Azure dan n8n tidak disertakan pada bukti publik.

## Tampilan

[Layar login demo](screenshots/user-access-login.png). Tampilan login serta panel admin diperiksa pada desktop dan lebar 390 piksel.
