# Akses akun BeautyClinic

Permintaan: akun `beauty.user` dan `beauty.admin`, keduanya memakai password demo `admin123`.

## Perilaku

- Pengunjung harus login sebelum membuka aplikasi. User mengakses konsultasi, rekomendasi, chat, serta reservasinya. Admin juga mengakses statistik, seluruh reservasi dan pengelolaan slot.
- Aplikasi lokal memverifikasi password dan peran di server. Cookie autentikasi acak berlaku delapan jam, dapat dicabut saat logout, dan terpisah dari pemilik data reservasi agar data akun bertahan saat login ulang.
- Password lokal disimpan sebagai hash PBKDF2-HMAC-SHA256 dengan salt acak. Data lama tidak dihapus. ADMIN_KEY lama tidak memberi jalan melewati login.
- GitHub Pages memakai dua akun simulasi dengan pemeriksaan peran pada adapter demo. Penjelasan di layar menyatakan bahwa akses ini merupakan simulasi browser, tanpa autentikasi server atau LLM.
- User tidak melihat navigasi admin. Admin langsung masuk Panel Klinik. Logout, sesi kedaluwarsa, dan pergantian akun membersihkan tampilan privat.
- Login aplikasi ini tidak mengganti akun pemilik editor n8n. Integrasi n8n/Azure tetap menggunakan bridge dan credential lokal yang sudah ada.

## Batas dan keputusan implementasi

Akun bersama ini untuk tugas besar; belum registrasi pasien, reset password, atau identitas per orang. Kedua password demo merupakan nilai yang diminta pengguna. Pilihan penyimpanan hash dan sesi merupakan keputusan implementasi. Referensi: [OWASP password storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html) dan [session management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html).
