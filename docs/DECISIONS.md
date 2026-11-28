# DECISION LOG

- **Repository kosong:** implementasi baru dibuat pada struktur target PRD; tidak ada kode lama yang harus dipertahankan.
- **QRIS:** konfirmasi QRIS adalah pernyataan manual kasir dan tidak menyatakan verifikasi payment gateway.
- **QRIS on disk:** `uang_diterima` disimpan sebagai NULL dan `kembalian` disimpan sebagai 0.
- **Password:** Argon2 melalui `pwdlib[argon2]` dengan hash yang aman; password bootstrap diterima dari environment atau prompt.
- **JWT:** access token stateless dengan masa berlaku singkat dan dapat dikonfigurasi.
- **Frontend:** JavaScript ES6+ digunakan sesuai PRD v1.1.
- **Database:** PostgreSQL tetap digunakan untuk aplikasi dan pengujian terpisah.
- **Transaction:** setiap penjualan memakai satu transaksi database dengan lock baris menu yang terurut.
- **Timezone:** laporan menggunakan rentang `[00:00, 00:00 hari berikutnya)` Asia/Jakarta.
- **Idempotency:** hash payload tersimpan bersama key untuk membedakan retry identik dari pemakaian ulang key dengan payload berbeda; lock advisory transaksi PostgreSQL menyerialkan request dengan key sama.
- **Pengguna:** CRUD pengguna hanya tersedia untuk pemilik; akun pemilik aktif terakhir tidak dapat dinonaktifkan atau diturunkan perannya.
- **Menu:** nama dinormalisasi dengan memangkas serta merapatkan whitespace dan dijaga unik tanpa membedakan kapitalisasi; penghapusan fisik tidak tersedia, menu dinonaktifkan.
- **Pengujian:** integrasi hanya memakai `TEST_DATABASE_URL` PostgreSQL terpisah bernama dengan akhiran `_test`; SQLite tidak digunakan.
- **Lingkup implementasi:** backend ini tidak membuat atau mengubah frontend maupun konfigurasi Docker Compose.
