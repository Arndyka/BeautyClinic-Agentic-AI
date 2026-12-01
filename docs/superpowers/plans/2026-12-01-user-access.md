# User Access Implementation Plan

**Goal:** Tambahkan dua akun dan pembatasan peran pada aplikasi lokal serta demo Pages.

**Architecture:** Backend menyimpan akun dan sesi autentikasi dalam tabel baru SQLite; pemilik data bisnis tetap stabil. Frontend memakai endpoint auth yang sama dengan adapter browser simulasi.

**Tech Stack:** Python standard library, SQLite, JavaScript, Docker dan GitHub Pages yang sudah ada.

**Spec:** `docs/superpowers/specs/2026-12-01-user-access.md`.

## Global Constraints

Pertahankan data dan konfigurasi Azure/n8n. Jangan menyertakan credential provider di Git. Password kedua akun demo mengikuti permintaan pengguna. Pages harus tetap dilabeli simulasi.

## Review Focus

401 untuk akses anonim; 403 untuk user mengakses admin; sesi logout tidak dapat dipakai kembali; reservasi bertahan saat login ulang; respons terlambat tidak membuka kembali data akun setelah logout.

## Tasks

- [x] Backend: tambah akun hash, sesi kedaluwarsa, login/logout/me, pembatasan peran serta tes migrasi, login, logout, cookie, Origin dan akses admin.
- [x] Frontend: layar login, identitas akun, logout, navigasi sesuai peran, pembersihan state dan adapter Pages.
- [x] Sesuaikan smoke n8n agar login sebelum memanggil API; tambah pemeriksaan auth offline ke CI.
- [x] Verifikasi backend, browser desktop/mobile, penyimpanan data lama, dan stack Docker. Inference setelah login lulus pada pengulangan terkontrol setelah satu timeout provider.
- [ ] Perbarui panduan akun, audit file, commit, push dan pastikan Pages menerbitkan versi baru; buat ZIP tambahan tanpa menghapus versi sebelumnya.
