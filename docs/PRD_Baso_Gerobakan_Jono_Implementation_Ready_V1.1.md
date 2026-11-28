# PRODUCT REQUIREMENTS DOCUMENT (PRD)
## Aplikasi POS & Operasional Baso Gerobakan Jono
### Versi 1.1.0 — Implementation Ready untuk Agen VS Code

| Informasi | Nilai |
|---|---|
| Nama produk | Sistem Point of Sale (POS) & Operasional Baso Gerobakan Jono |
| Versi PRD | 1.1.0 |
| Status | Siap dieksekusi bertahap oleh agen pengembangan, dengan verifikasi setiap tahap |
| Dokumen dasar | PRD Baso Gerobakan Jono v1.0.0 |
| Penulis/pemilik kebutuhan | Karjono |
| Zona waktu operasional | `Asia/Jakarta` (WIB / UTC+7) |
| Mata uang | Rupiah (IDR), disimpan sebagai integer |
| Arsitektur | SvelteKit + Svelte 5, FastAPI, PostgreSQL |
| Bahasa frontend | JavaScript ES6+; TypeScript bukan persyaratan v1.0 |
| Backend | Python 3.12+, FastAPI, Pydantic v2, SQLAlchemy 2.x |
| Database | PostgreSQL 16+, Alembic |
| Pengujian dan runtime | pytest, httpx, Docker, Docker Compose |

> **Aturan penggunaan dokumen:** PRD ini adalah sumber kebenaran kebutuhan produk. Agen VS Code harus memeriksa repository yang sudah ada sebelum membuat atau mengubah berkas. Jangan mengasumsikan proyek kosong. Jangan mengganti teknologi, struktur yang telah berfungsi, atau keputusan bisnis tanpa alasan dan persetujuan pemilik.

---

# 0. Instruksi Eksekusi untuk Agen VS Code

## 0.1 Tujuan agen

Bangun aplikasi POS dan operasional Baso Gerobakan Jono sesuai PRD ini. Hasil yang diharapkan adalah aplikasi yang benar-benar dapat dijalankan, diuji, dan dioperasikan pada lingkungan lokal melalui Docker Compose.

Agen harus bekerja secara bertahap, menghasilkan kode nyata, menjalankan pemeriksaan, memperbaiki kegagalan, dan melaporkan bukti hasil. Jangan berhenti pada rancangan, pseudocode, file placeholder, atau dokumentasi saja.

## 0.2 Urutan kerja wajib

1. **Inspeksi repository**
   - Periksa direktori kerja, struktur proyek, berkas konfigurasi, dependensi, implementasi yang sudah ada, dan status kelengkapan.
   - Identifikasi teknologi dan versi aktual dari `pyproject.toml`, `requirements.txt`, `package.json`, lockfile, Dockerfile, dan konfigurasi lain.
   - Jangan menghapus atau menimpa pekerjaan yang sudah ada sebelum memahami fungsinya.
   - Buat ringkasan kondisi awal dan daftar gap terhadap PRD.

2. **Rencana implementasi**
   - Pecah pekerjaan menjadi fase yang tercantum pada Bagian 12.
   - Identifikasi dependensi antarpekerjaan dan risiko.
   - Mulai implementasi setelah inspeksi; jangan meminta persetujuan berulang untuk pekerjaan yang sudah ditentukan PRD.

3. **Implementasi**
   - Implementasikan satu fase secara tuntas.
   - Gunakan struktur modular, validasi input, penanganan kesalahan, dan konfigurasi melalui environment.
   - Jangan membuat endpoint atau UI yang hanya tampak berfungsi tetapi tidak terhubung ke database/API sebenarnya.
   - Jangan menggunakan data hardcoded sebagai pengganti fitur produksi, kecuali secara eksplisit sebagai fixture pengujian atau seed development.

4. **Verifikasi**
   - Jalankan lint/format/type checks yang memang tersedia pada proyek.
   - Jalankan unit test dan integration test terkait.
   - Jalankan migrasi pada database uji.
   - Jalankan build frontend dan pemeriksaan Docker Compose.
   - Perbaiki kegagalan sebelum menyatakan fase selesai.

5. **Laporan**
   - Laporkan berkas utama yang dibuat/diubah.
   - Laporkan perintah yang dijalankan dan hasilnya.
   - Pisahkan status `PASS`, `FAIL`, `BLOCKED`, dan `NOT RUN`.
   - Jangan menyatakan fitur selesai jika hanya dibuat tetapi belum diuji.

## 0.3 Batasan dan larangan agen

- Jangan mengganti Svelte 5/SvelteKit, FastAPI, PostgreSQL, SQLAlchemy, atau Alembic tanpa persetujuan pemilik.
- Jangan memperkenalkan TypeScript sebagai persyaratan wajib v1.0. JavaScript ES6+ adalah pilihan frontend PRD ini.
- Jangan mengirim kredensial, token, secret, atau data pelanggan ke log.
- Jangan menaruh secret pada source code, file frontend, image Docker, atau konfigurasi yang dikomit.
- Jangan memakai SQLite atau database alternatif untuk menggantikan PostgreSQL.
- Jangan memakai penyimpanan transaksi dalam memori untuk fitur aplikasi.
- Jangan menganggap stok yang dikirim browser sebagai sumber kebenaran.
- Jangan mempercayai harga, subtotal, total, status pembayaran, atau peran yang dikirim browser.
- Jangan melakukan hard delete pada menu yang memiliki riwayat transaksi.
- Jangan membuat akun pemilik dengan password default yang diketahui umum.
- Jangan mengklaim aplikasi siap produksi sebelum seluruh kriteria DoD terpenuhi.
- Jangan mengubah data atau melakukan migrasi destruktif pada database yang berisi data penting tanpa backup dan persetujuan.

## 0.4 Cara menangani ketidakjelasan

Jika ada detail yang belum ditetapkan:
1. Periksa bagian lain PRD dan implementasi repository.
2. Pilih keputusan paling aman yang konsisten dengan tujuan produk.
3. Dokumentasikan keputusan pada `docs/DECISIONS.md`.
4. Jangan mengubah ruang lingkup bisnis.
5. Tanyakan kepada pemilik hanya jika keputusan berdampak pada uang, status pembayaran, kehilangan data, keamanan, atau perubahan ruang lingkup.

---

# 1. Ringkasan Eksekutif dan Latar Belakang

## 1.1 Masalah

Baso Gerobakan Jono memerlukan sistem untuk mengurangi kesalahan hitung transaksi, mencegah penjualan melebihi stok, dan mempercepat rekapitulasi omzet harian. Sistem harus ringan, mudah digunakan pada perangkat kasir, dan memiliki data transaksi yang dapat ditelusuri.

## 1.2 Tujuan produk

1. Mendigitalisasi transaksi kasir dan perhitungan total/kembalian.
2. Menjaga akurasi stok melalui validasi server dan transaksi database atomik.
3. Menyediakan laporan harian berdasarkan zona waktu operasional.
4. Memisahkan hak akses pemilik dan kasir.
5. Menyediakan bukti transaksi yang dapat dicetak.
6. Menjadi proyek referensi pembelajaran rekayasa perangkat lunak modern.

## 1.3 Ruang lingkup v1.0

**Termasuk:**
- Login dan logout.
- Peran `PEMILIK` dan `KASIR`.
- CRUD terbatas katalog menu: tambah, lihat, ubah, nonaktifkan.
- Penyesuaian stok awal harian oleh pemilik.
- POS dengan keranjang belanja.
- Pembayaran `TUNAI` dan `QRIS` dengan konfirmasi manual.
- Transaksi atomik dan row-level locking.
- Struk cetak.
- Laporan harian.
- Pengujian otomatis.
- Docker Compose, volume persisten, backup dan restore.

**Tidak termasuk:**
- Integrasi payment gateway real-time.
- Multi-cabang.
- Pengelolaan bahan baku mentah dan resep/BOM.
- Akuntansi umum, buku besar, pajak, dan rekonsiliasi bank.
- Sinkronisasi offline.
- Aplikasi mobile native.

---

# 2. Peran Pengguna dan Hak Akses

## 2.1 PEMILIK

Pemilik dapat:
- Login dan logout.
- Melihat menu dan stok.
- Membuat menu.
- Mengubah nama, kategori, harga, dan status aktif menu.
- Mengatur stok awal/kuota harian.
- Melakukan transaksi kasir.
- Melihat laporan harian.
- Melihat riwayat transaksi.
- Mengakses endpoint kesehatan yang tidak membocorkan informasi rahasia.

## 2.2 KASIR

Kasir dapat:
- Login dan logout.
- Melihat menu aktif dan stok.
- Membuat transaksi.
- Mencetak struk.
- Melihat hasil transaksi yang dibuatnya sesuai kebijakan aplikasi.

Kasir tidak dapat:
- Membuat atau mengubah menu.
- Mengubah harga atau stok awal.
- Melihat laporan omzet pemilik.
- Mengubah peran pengguna.

Backend wajib menegakkan RBAC. Menyembunyikan tombol di frontend bukan kontrol keamanan.

---

# 3. Aturan Bisnis yang Mengikat

## 3.1 Mata uang

- Semua nominal disimpan sebagai integer Rupiah.
- Jangan memakai floating point untuk nilai uang.
- Format tampilan menggunakan format lokal Indonesia, misalnya `Rp20.000`.
- Harga, subtotal, total, uang diterima, dan kembalian harus divalidasi sebagai bilangan bulat nonnegatif.

## 3.2 Stok dan hari operasional

Untuk v1.0, stok pada `menus.stok` adalah **stok tersedia saat ini**, bukan angka historis stok harian.

Penyesuaian stok pagi oleh pemilik menggunakan operasi **set stok tersedia** (bukan penambahan otomatis yang ambigu). UI harus membedakan:
- `Set stok menjadi N`: menetapkan jumlah stok tersedia ke N.
- `Tambah stok sebanyak N`: bukan alur utama v1.0 dan tidak boleh disamakan dengan set stok.

Setiap perubahan stok wajib dicatat pada tabel `stock_movements` dengan:
- menu,
- jenis perubahan (`OPENING_SET`, `SALE`, `ADJUSTMENT`),
- jumlah perubahan bertanda positif/negatif,
- stok sebelum dan sesudah,
- pengguna,
- waktu,
- catatan opsional,
- referensi transaksi bila berasal dari penjualan.

Untuk pengaturan stok pagi, pemilik memasukkan nilai stok akhir yang diinginkan. Sistem menghitung selisih terhadap stok saat ini dan mencatat pergerakan `OPENING_SET`. Jangan menghapus histori sebelumnya.

**Catatan operasional:** PRD v1.0 belum menetapkan pergantian hari otomatis yang mengembalikan stok ke nol. Karena itu, sistem tidak boleh otomatis mereset stok pada tengah malam. Pemilik menetapkan stok tersedia saat persiapan operasional.

## 3.3 Transaksi penjualan

- Pesanan harus memiliki minimal satu item.
- Jumlah tiap item harus integer lebih besar dari nol.
- Item dengan `menu_id` sama dalam satu request harus digabungkan atau ditolak secara konsisten. Keputusan implementasi v1.1: **backend menormalisasi item dengan `menu_id` sama menjadi satu baris jumlah total sebelum validasi stok**.
- Menu harus ada dan aktif.
- Harga diambil dari database pada saat transaksi.
- Harga snapshot disimpan di `order_items.harga_satuan`.
- Total dihitung backend.
- Browser tidak boleh mengirim nilai harga yang menjadi sumber kebenaran.
- Jika satu item gagal, seluruh transaksi rollback.
- Stok tidak boleh negatif.
- Urutan penguncian menu harus konsisten berdasarkan `menu_id` untuk mengurangi risiko deadlock.
- Transaksi yang sama tidak boleh tercatat dua kali akibat retry jaringan.

## 3.4 Pembayaran tunai

Untuk `TUNAI`:
- `uang_diterima` wajib ada.
- `uang_diterima >= total_harga`.
- `kembalian = uang_diterima - total_harga`.
- Backend menghitung kembalian; frontend hanya menampilkan pratinjau.
- Simpan `uang_diterima` dan `kembalian` pada transaksi untuk jejak audit.

## 3.5 Pembayaran QRIS

Untuk `QRIS`:
- v1.0 tidak terhubung ke payment gateway.
- Kasir melakukan verifikasi manual bahwa pelanggan telah menyelesaikan pembayaran pada kanal QRIS yang digunakan usaha.
- Setelah kasir mengonfirmasi pembayaran, transaksi dapat disimpan dengan status `LUNAS`.
- UI wajib menampilkan penegasan bahwa konfirmasi QRIS dilakukan manual.
- Sistem tidak boleh mengklaim pembayaran telah diverifikasi oleh penyedia QRIS.
- `uang_diterima` dan `kembalian` bernilai null atau 0 sesuai skema yang dipilih; gunakan satu konvensi secara konsisten. Rekomendasi: `uang_diterima = NULL`, `kembalian = 0`.

## 3.6 Status transaksi

Status yang diizinkan:
- `LUNAS`: pembayaran telah dikonfirmasi sesuai metode.
- `BATAL`: transaksi dibatalkan melalui prosedur yang diotorisasi.
- `DIBUAT`: hanya jika aplikasi memang memerlukan draft. Untuk alur v1.0 normal, transaksi yang berhasil diproses langsung menjadi `LUNAS`.

Transaksi yang gagal sebelum commit tidak boleh meninggalkan baris `orders` atau perubahan stok. Jangan menyimpan status `DIBUAT` sebagai efek samping kegagalan.

## 3.7 Waktu

- Simpan timestamp sebagai `TIMESTAMPTZ`.
- Backend dan database bekerja dengan timestamp berzona waktu.
- Hari laporan ditafsirkan dalam `Asia/Jakarta`.
- Untuk tanggal `YYYY-MM-DD`, backend menghitung waktu mulai pukul 00:00 WIB dan waktu akhir eksklusif pukul 00:00 WIB hari berikutnya.
- Query menggunakan rentang `[awal, akhir)` agar transaksi tepat di tengah malam tidak terhitung dua kali.
- Jangan mengandalkan zona waktu mesin host tanpa konfigurasi eksplisit.

---

# 4. Kebutuhan Fungsional

## FR-01 Autentikasi dan Sesi

1. `POST /api/v1/auth/login` menerima username dan password.
2. Password disimpan sebagai hash Argon2id atau bcrypt melalui pustaka terpelihara. Pilih satu implementasi dan dokumentasikan parameternya.
3. Akun nonaktif tidak dapat login.
4. Login sukses menerbitkan JWT dengan `sub`, `peran`, `exp`, dan klaim minimum yang diperlukan.
5. Token memiliki masa berlaku terbatas yang dikonfigurasi melalui environment.
6. Endpoint terlindungi menolak token hilang/tidak valid/kedaluwarsa dengan 401.
7. Pengguna yang terautentikasi tetapi tidak berhak mendapat 403.
8. Logout v1.0:
   - Frontend menghapus token/sesi lokal.
   - Backend dapat menyediakan endpoint logout untuk konsistensi API.
   - Karena JWT stateless tidak otomatis dapat dicabut, dokumentasikan bahwa token yang sudah diterbitkan tetap berlaku sampai kedaluwarsa kecuali mekanisme denylist/session store diterapkan.
   - Untuk v1.0, gunakan masa berlaku access token yang relatif singkat dan jangan mengklaim server-side revocation bila belum diimplementasikan.
9. Jangan menyediakan endpoint registrasi publik.
10. Pembuatan akun pemilik pertama dilakukan melalui perintah bootstrap/seed yang aman dan meminta password melalui environment atau prompt interaktif; jangan hardcode password.

## FR-02 Manajemen Menu

Atribut:
- `id`
- `nama`
- `kategori` (`Makanan`, `Minuman`)
- `harga` integer >= 0
- `stok` integer >= 0
- `aktif` boolean
- `dibuat_pada`
- `diperbarui_pada`

Aturan:
- Nama unik setelah normalisasi whitespace dan perbandingan yang konsisten.
- Menu bertransaksi tidak boleh dihapus secara fisik.
- Menu nonaktif tidak muncul untuk transaksi baru.
- Menu dengan stok nol tetap dapat terlihat oleh pemilik, tetapi tidak dapat ditambahkan ke keranjang.
- Perubahan harga hanya oleh pemilik.
- Perubahan stok melalui alur stok dan dicatat ke `stock_movements`.

## FR-03 POS dan Keranjang

- Tampilkan menu aktif, harga, dan stok.
- Tambah, kurangi, dan hapus item dari keranjang.
- Cegah jumlah pada UI melampaui stok terakhir yang diketahui.
- Hitung subtotal dan total secara reaktif.
- Hitung kembalian tunai secara reaktif.
- Tampilkan ringkasan pesanan sebelum dikirim.
- UI harus menangani kondisi loading, kosong, error, dan konflik stok.
- Setelah transaksi sukses, kosongkan keranjang dan perbarui stok dari respons server.
- Jika server menolak karena stok berubah, pertahankan keranjang dan beri pesan yang jelas agar kasir dapat menyesuaikan.

## FR-04 Transaksi Atomik

Endpoint `POST /api/v1/orders`:
- Wajib terautentikasi.
- Menerima `Idempotency-Key` unik untuk setiap upaya transaksi.
- Validasi request.
- Normalisasi item duplikat berdasarkan `menu_id`.
- Kunci baris menu menggunakan `SELECT FOR UPDATE` dalam urutan `menu_id` menaik.
- Validasi menu ada, aktif, dan stok cukup.
- Ambil harga resmi dari database.
- Hitung subtotal dan total pada backend.
- Validasi pembayaran sesuai metode.
- Buat `orders`, `order_items`, dan `stock_movements`.
- Kurangi stok.
- Commit seluruh perubahan sebagai satu transaksi.
- Jika gagal, rollback seluruh perubahan.
- Untuk stok tidak cukup, respons `409 Conflict`.
- Untuk menu tidak ditemukan, respons `404 Not Found`.
- Untuk data tidak valid, respons `422 Unprocessable Entity`.
- Untuk idempotency key yang sama dengan payload sama, kembalikan hasil transaksi awal.
- Untuk idempotency key sama dengan payload berbeda, kembalikan `409 Conflict`.

## FR-05 Laporan Harian

Khusus `PEMILIK`:
- `GET /api/v1/reports/daily?tanggal=YYYY-MM-DD`
- Jumlah transaksi `LUNAS`.
- Total omzet.
- Rincian jumlah transaksi dan omzet per metode pembayaran.
- Total porsi terjual per menu.
- Waktu laporan mengacu pada `Asia/Jakarta`.
- Laporan tidak boleh memasukkan transaksi `BATAL`.
- Nilai laporan harus dapat direkonsiliasi dengan baris `orders` dan `order_items`.

## FR-06 Struk

Struk memuat:
- Nama usaha: Baso Gerobakan Jono.
- Nomor transaksi.
- Waktu transaksi.
- Nama pelanggan (default Pelanggan Umum).
- Rincian item.
- Jumlah, harga satuan, subtotal.
- Total.
- Metode pembayaran.
- Uang diterima dan kembalian untuk tunai.
- Keterangan pembayaran manual untuk QRIS bila diperlukan.

CSS cetak:
- `@media print` menyembunyikan navigasi, tombol, dan elemen non-struk.
- Lebar struk dapat disesuaikan untuk printer thermal umum.
- Sediakan tampilan fallback A4/browser print.
- Jangan menganggap printer telah terhubung; pencetakan menggunakan dialog cetak browser.

## FR-07 Health Check

- `GET /health` memeriksa kesiapan aplikasi dan koneksi database.
- Respons sukses `200`.
- Jika database tidak tersedia, respons `503`.
- Jangan mengembalikan kredensial, connection string, stack trace, atau detail rahasia.
- Pisahkan liveness dan readiness jika dibutuhkan oleh Docker/orchestrator.

---

# 5. Arsitektur dan Tumpukan Teknologi

## 5.1 Stack yang ditetapkan

| Lapisan | Teknologi | Tanggung jawab |
|---|---|---|
| Frontend | Svelte 5, SvelteKit, JavaScript ES6+ | UI, state reaktif, routing, form, API client |
| Backend | Python 3.12+, FastAPI, Pydantic v2 | REST API, validasi, business rules, auth, RBAC |
| ORM | SQLAlchemy 2.x | Akses dan transaksi database |
| Database | PostgreSQL 16+ | Penyimpanan permanen dan integritas |
| Migrasi | Alembic | Evolusi skema |
| Test | pytest, httpx | Unit dan integration test |
| Runtime | Docker, Docker Compose | Lingkungan konsisten |

Versi patch dependency dikunci melalui lockfile atau file dependency yang dikelola. Agen tidak boleh menaikkan major version secara otomatis tanpa memeriksa kompatibilitas.

## 5.2 Struktur proyek target

```text
baso-jono-fullstack/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── security.py
│   │   │   └── errors.py
│   │   ├── db/
│   │   │   ├── database.py
│   │   │   └── base.py
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── routers/
│   │   └── dependencies/
│   ├── alembic/
│   ├── tests/
│   ├── Dockerfile
│   └── requirements.txt atau pyproject.toml
├── frontend/
│   ├── src/
│   │   ├── lib/
│   │   │   ├── api.js
│   │   │   ├── stores/
│   │   │   └── components/
│   │   └── routes/
│   ├── Dockerfile
│   └── package.json
├── docs/
│   ├── api-contract.json
│   ├── DECISIONS.md
│   └── RUNBOOK.md
├── .env.example
├── .gitignore
└── docker-compose.yml
```

Struktur ini adalah target logis. Jika repository yang ada telah memiliki struktur modular yang setara, pertahankan struktur tersebut dan dokumentasikan pemetaan, bukan melakukan refactor besar tanpa kebutuhan.

---

# 6. Desain Basis Data

## 6.1 Tabel users

| Kolom | Tipe | Aturan |
|---|---|---|
| id | BIGINT identity | PK |
| username | VARCHAR(50) | NOT NULL, UNIQUE |
| password_hash | TEXT | NOT NULL |
| peran | VARCHAR(20) | CHECK `PEMILIK`, `KASIR` |
| aktif | BOOLEAN | NOT NULL DEFAULT TRUE |
| dibuat_pada | TIMESTAMPTZ | NOT NULL DEFAULT CURRENT_TIMESTAMP |

## 6.2 Tabel menus

| Kolom | Tipe | Aturan |
|---|---|---|
| id | BIGINT identity | PK |
| nama | VARCHAR(100) | NOT NULL, UNIQUE |
| kategori | VARCHAR(30) | CHECK `Makanan`, `Minuman` |
| harga | INTEGER | CHECK >= 0 |
| stok | INTEGER | NOT NULL DEFAULT 0, CHECK >= 0 |
| aktif | BOOLEAN | NOT NULL DEFAULT TRUE |
| dibuat_pada | TIMESTAMPTZ | NOT NULL |
| diperbarui_pada | TIMESTAMPTZ | NOT NULL |

## 6.3 Tabel orders

Tambahkan atribut pembayaran dan idempotensi.

| Kolom | Tipe | Aturan |
|---|---|---|
| id | BIGINT identity | PK |
| nomor_transaksi | VARCHAR(40) | UNIQUE, NOT NULL |
| kasir_id | BIGINT | FK users |
| nama_pelanggan | VARCHAR(100) | NOT NULL |
| metode_bayar | VARCHAR(20) | CHECK `TUNAI`, `QRIS` |
| status | VARCHAR(20) | CHECK `LUNAS`, `BATAL` |
| total_harga | INTEGER | CHECK >= 0 |
| uang_diterima | INTEGER | nullable untuk QRIS, >= 0 bila ada |
| kembalian | INTEGER | NOT NULL DEFAULT 0, CHECK >= 0 |
| idempotency_key | VARCHAR(100) | UNIQUE, NOT NULL |
| waktu_transaksi | TIMESTAMPTZ | NOT NULL |

Tambahkan constraint logis:
- Untuk `TUNAI`, `uang_diterima` tidak null dan >= `total_harga`.
- Untuk `QRIS`, `uang_diterima` null dan `kembalian = 0`.
- Total harus sama dengan agregasi rincian transaksi. Karena constraint lintas tabel tidak sederhana, validasi dilakukan di service dan integration test.

## 6.4 Tabel order_items

| Kolom | Tipe | Aturan |
|---|---|---|
| id | BIGINT identity | PK |
| order_id | BIGINT | FK orders, NOT NULL |
| menu_id | BIGINT | FK menus, NOT NULL |
| nama_menu_snapshot | VARCHAR(100) | NOT NULL |
| jumlah | INTEGER | CHECK > 0 |
| harga_satuan | INTEGER | CHECK >= 0 |
| subtotal | INTEGER | CHECK >= 0 |

Simpan `nama_menu_snapshot` agar nama menu pada struk dan laporan historis tidak berubah ketika nama menu diperbarui.

## 6.5 Tabel stock_movements

| Kolom | Tipe | Aturan |
|---|---|---|
| id | BIGINT identity | PK |
| menu_id | BIGINT | FK menus, NOT NULL |
| user_id | BIGINT | FK users, NOT NULL |
| order_id | BIGINT | FK orders, nullable |
| jenis | VARCHAR(20) | `OPENING_SET`, `SALE`, `ADJUSTMENT` |
| perubahan | INTEGER | NOT NULL; dapat positif/negatif |
| stok_sebelum | INTEGER | NOT NULL, >= 0 |
| stok_sesudah | INTEGER | NOT NULL, >= 0 |
| catatan | TEXT | nullable |
| dibuat_pada | TIMESTAMPTZ | NOT NULL |

Aturan:
- `SALE` memiliki perubahan negatif dan referensi transaksi.
- `OPENING_SET` menyimpan selisih nilai stok yang ditetapkan pemilik.
- Setiap update stok harus membuat catatan movement pada transaksi database yang sama.
- Movement tidak boleh dihapus melalui UI.
- Koreksi dilakukan dengan movement baru, bukan mengubah histori.

## 6.6 Indeks minimum

- Unique index `users.username`.
- Unique index `menus.nama`.
- Unique index `orders.nomor_transaksi`.
- Unique index `orders.idempotency_key`.
- Index `orders.waktu_transaksi`.
- Index `order_items.order_id`.
- Index `order_items.menu_id`.
- Index `stock_movements.menu_id, dibuat_pada`.
- Index `stock_movements.order_id` bila query audit membutuhkannya.

Nama constraint dan index harus eksplisit dan konsisten agar migrasi dapat dikelola.

---

# 7. Kontrak API

Semua endpoint menggunakan prefix `/api/v1`. JSON request dan response menggunakan `snake_case`.

## 7.1 Format kesalahan

Gunakan format konsisten:

```json
{
  "detail": "Stok menu tidak mencukupi",
  "code": "INSUFFICIENT_STOCK"
}
```

Jangan mengirim stack trace ke klien. Validasi Pydantic dapat menggunakan format standar FastAPI, tetapi dokumentasikan bentuk respons error agar frontend dapat menanganinya.

## 7.2 Endpoint

| Method | Endpoint | Akses | Hasil |
|---|---|---|---|
| POST | `/api/v1/auth/login` | Publik | Login dan access token |
| GET | `/api/v1/auth/me` | Auth | Profil pengguna aktif |
| POST | `/api/v1/auth/logout` | Auth | Logout sisi klien/API sesuai strategi sesi |
| GET | `/api/v1/menus` | Auth | Daftar menu |
| GET | `/api/v1/menus/{id}` | Auth | Detail menu |
| POST | `/api/v1/menus` | PEMILIK | Buat menu |
| PATCH | `/api/v1/menus/{id}` | PEMILIK | Ubah detail/harga/status |
| PATCH | `/api/v1/menus/{id}/stock` | PEMILIK | Set stok tersedia |
| POST | `/api/v1/orders` | Auth | Buat transaksi atomik |
| GET | `/api/v1/orders/{id}` | Auth | Detail transaksi sesuai kebijakan akses |
| GET | `/api/v1/reports/daily` | PEMILIK | Laporan harian |
| GET | `/health` | Publik | Readiness aplikasi dan database |

## 7.3 Login

Request:

```json
{
  "username": "pemilik",
  "password": "password-dari-pemilik"
}
```

Response konseptual:

```json
{
  "access_token": "<jwt>",
  "token_type": "bearer",
  "expires_in": 1800,
  "user": {
    "id": 1,
    "username": "pemilik",
    "peran": "PEMILIK"
  }
}
```

Nilai `expires_in` mengikuti konfigurasi server.

## 7.4 Membuat transaksi

Header:
- `Authorization: Bearer <token>`
- `Idempotency-Key: <nilai-unik-per-upaya-transaksi>`

Request tunai:

```json
{
  "nama_pelanggan": "Budi Santoso",
  "metode_bayar": "TUNAI",
  "uang_diterima": 50000,
  "items": [
    { "menu_id": 1, "jumlah": 2 },
    { "menu_id": 4, "jumlah": 2 }
  ]
}
```

Request QRIS:

```json
{
  "nama_pelanggan": "Pelanggan Umum",
  "metode_bayar": "QRIS",
  "konfirmasi_qris_manual": true,
  "items": [
    { "menu_id": 1, "jumlah": 1 }
  ]
}
```

`konfirmasi_qris_manual` adalah pernyataan kasir bahwa pembayaran telah diperiksa secara manual. Backend tetap tidak dapat memverifikasi transaksi pada penyedia QRIS.

Response `201 Created` konseptual:

```json
{
  "order_id": 101,
  "nomor_transaksi": "BJ-20261128-000101",
  "nama_pelanggan": "Budi Santoso",
  "metode_bayar": "TUNAI",
  "status": "LUNAS",
  "total_harga": 50000,
  "uang_diterima": 50000,
  "kembalian": 0,
  "waktu_transaksi": "2026-11-28T10:30:00+07:00",
  "items": [
    {
      "menu_id": 1,
      "nama_menu": "Baso Urat Komplit",
      "jumlah": 2,
      "harga_satuan": 20000,
      "subtotal": 40000
    },
    {
      "menu_id": 4,
      "nama_menu": "Es Teh Manis",
      "jumlah": 2,
      "harga_satuan": 5000,
      "subtotal": 10000
    }
  ]
}
```

Nilai pada response adalah contoh kontrak, bukan data yang boleh di-hardcode.

## 7.5 Laporan harian

`GET /api/v1/reports/daily?tanggal=2026-11-28`

Response minimal:
- tanggal laporan,
- zona waktu,
- jumlah transaksi lunas,
- total omzet,
- rincian per metode pembayaran,
- daftar menu terjual, jumlah porsi, dan omzet.

---

# 8. Keamanan dan Kualitas Non-Fungsional

## 8.1 Keamanan

- Hash password dengan algoritme yang tepat.
- JWT memiliki expiry.
- Validasi token dan status akun pada setiap request terlindungi.
- RBAC ditegakkan di backend.
- CORS hanya mengizinkan origin yang ditetapkan.
- Secret berasal dari environment.
- `.env` tidak disertakan dalam image.
- `.env.example` hanya berisi nama variabel dan nilai placeholder.
- Batasi ukuran request dan validasi seluruh input.
- Gunakan parameterized query/ORM.
- Jangan mencatat password, token, atau secret.
- Error 500 tidak membocorkan detail internal.
- Terapkan rate limit login bila sesuai infrastruktur yang dipakai.
- Gunakan HTTPS pada lingkungan yang dapat diakses melalui jaringan publik.

## 8.2 Konfigurasi environment minimum

Backend:
- `APP_ENV`
- `APP_DEBUG`
- `DATABASE_URL`
- `SECRET_KEY`
- `ACCESS_TOKEN_EXPIRE_MINUTES`
- `CORS_ORIGINS`
- `TIMEZONE`

Frontend:
- `PUBLIC_API_BASE_URL` atau variabel publik yang sesuai dengan konvensi SvelteKit.
- Jangan pernah menaruh secret backend pada variabel frontend.

Database:
- `POSTGRES_DB`
- `POSTGRES_USER`
- `POSTGRES_PASSWORD`

Nama variabel final harus konsisten pada kode, Docker Compose, `.env.example`, dan dokumentasi.

## 8.3 Keandalan

- Transaksi penjualan bersifat atomik.
- Stok tidak boleh negatif.
- Idempotency mencegah transaksi ganda akibat retry.
- Named volume menyimpan data PostgreSQL.
- Backup harian menggunakan `pg_dump`.
- Prosedur restore diuji.
- Healthcheck backend dan database tersedia.

## 8.4 Kinerja

Target awal untuk lingkungan lokal:
- Daftar menu dapat dimuat dengan ukuran katalog usaha kecil tanpa pagination kompleks.
- Query laporan memakai indeks yang sesuai.
- Tidak ada query N+1 yang tidak perlu.
- Penguncian transaksi dilakukan hanya selama unit kerja database berlangsung.
- Target waktu respons produksi ditetapkan setelah pengukuran pada perangkat dan server aktual; jangan mengklaim angka performa tanpa pengujian.

---

# 9. Antarmuka dan Halaman

Halaman minimum:
1. `/login` — login.
2. `/kasir` — daftar menu, keranjang, pembayaran, hasil transaksi.
3. `/admin/menu` — daftar, tambah, ubah, nonaktifkan menu (PEMILIK).
4. `/admin/stok` — penetapan stok tersedia (PEMILIK).
5. `/admin/laporan` — laporan harian (PEMILIK).
6. `/orders/[id]` — detail dan cetak struk.
7. `/403` — akses ditolak.
8. Halaman fallback 404 dan error.

Kebutuhan UI:
- Responsif untuk desktop/tablet dan layar kasir.
- Tombol aksi utama jelas.
- Status stok habis terlihat.
- Konfirmasi sebelum menyimpan transaksi.
- Loading, empty state, error state, dan success state tersedia.
- Harga menggunakan format Rupiah.
- Form memiliki label dan pesan validasi.
- Laporan hanya dapat diakses pemilik.
- Jangan menampilkan data sensitif di browser.

---

# 10. Pengujian dan Matriks Penerimaan

## 10.1 Backend unit test

- Hash dan verifikasi password.
- Pembuatan dan validasi JWT.
- Perhitungan subtotal, total, uang diterima, dan kembalian.
- Normalisasi item duplikat.
- Validasi kategori dan harga.
- Perhitungan rentang waktu Asia/Jakarta.

## 10.2 Backend integration test

- Login sukses dan gagal.
- Akun nonaktif ditolak.
- Endpoint menu oleh pemilik dan kasir.
- Kasir mendapat 403 saat mengubah menu/stok.
- Transaksi tunai berhasil.
- Transaksi QRIS dengan konfirmasi manual berhasil.
- Uang tunai kurang ditolak.
- Menu nonaktif ditolak.
- Menu tidak ditemukan menghasilkan 404.
- Stok tidak cukup menghasilkan 409.
- Jika satu item gagal, seluruh transaksi rollback.
- Dua request bersamaan pada stok terakhir tidak menghasilkan stok negatif.
- Idempotency key sama tidak membuat transaksi ganda.
- Laporan mengecualikan transaksi batal.
- Laporan tepat pada batas pergantian tanggal Asia/Jakarta.
- Healthcheck memberi 503 jika database tidak tersedia.

## 10.3 Frontend verification

- Login dan logout.
- Menu ditampilkan dari API.
- Keranjang tambah/kurang/hapus.
- Total dihitung benar.
- Kembalian dihitung benar.
- Uang tunai kurang tidak dapat diproses.
- QRIS menampilkan konfirmasi manual.
- Error 401 dan 403 ditangani.
- Konflik stok memberi informasi dan mempertahankan keranjang.
- Struk dapat dicetak tanpa navigasi/tombol.

## 10.4 Database dan Docker

- Migrasi Alembic dari database kosong.
- Seed/bootstrap pemilik aman.
- Constraint dan foreign key bekerja.
- Volume mempertahankan data setelah container restart.
- Backup dapat dibuat.
- Restore menghasilkan data yang dapat dibaca.
- `docker compose config` valid.
- `docker compose up --build` berhasil.
- Healthcheck semua layanan sehat.

## 10.5 Definition of Done

Sebuah fase dinyatakan selesai hanya jika:
- Implementasi nyata tersedia.
- Tidak ada placeholder pada alur utama.
- Pemeriksaan statis/lint yang tersedia lulus.
- Test relevan lulus.
- Build relevan lulus.
- Dokumentasi penggunaan diperbarui.
- Tidak ada secret dalam source code.
- Hasil diverifikasi dan dilaporkan.

Rilis v1.0 dinyatakan selesai jika seluruh acceptance criteria di atas terpenuhi atau setiap pengecualian disetujui secara eksplisit oleh pemilik.

---

# 11. Operasional, Bootstrap, Backup, dan Pemulihan

## 11.1 Bootstrap pengguna

Sediakan perintah CLI untuk membuat pengguna pemilik pertama:
- Tidak ada endpoint registrasi publik.
- Username harus unik.
- Password dimasukkan secara aman melalui prompt atau secret environment.
- Password langsung di-hash.
- Perintah tidak boleh mencetak password atau hash.
- Seed data menu hanya untuk development/demo dan tidak boleh menimpa data produksi.

## 11.2 Backup

Sediakan skrip terdokumentasi untuk:
- Menjalankan `pg_dump` dari container/database yang benar.
- Memberi nama file dengan tanggal dan waktu.
- Menyimpan backup di direktori host yang persisten dan terpisah dari volume database.
- Memeriksa keberadaan dan ukuran file hasil backup.
- Tidak menaruh password pada command line/log.

## 11.3 Restore

Dokumentasikan:
- Cara memilih backup.
- Cara memulihkan ke database uji terlebih dahulu.
- Cara memverifikasi tabel, jumlah transaksi, dan data menu.
- Prosedur pemulihan produksi yang memerlukan persetujuan pemilik.
- Backup sebelum migrasi yang berisiko.

---

# 12. Rencana Implementasi Bertahap untuk Agen

## Fase 0 — Repository Discovery

Hasil:
- Peta struktur repository.
- Daftar dependency dan versi.
- Status fitur yang sudah ada.
- Gap analysis terhadap PRD.
- `docs/DECISIONS.md`.

Gate:
- Agen memahami struktur aktual dan tidak menghapus pekerjaan yang ada.

## Fase 1 — Backend Foundation dan Database

Pekerjaan:
- Konfigurasi environment.
- SQLAlchemy session.
- Model users, menus, orders, order_items, stock_movements.
- Alembic migration.
- Constraint dan index.
- Bootstrap pemilik.
- Health endpoint.

Gate:
- Migrasi database kosong berhasil.
- Constraint teruji.
- Test database terpisah.

## Fase 2 — Authentication dan RBAC

Pekerjaan:
- Hash password.
- Login JWT.
- `/auth/me`.
- Logout sesuai strategi sesi.
- Dependency current user dan role.
- Tes 401/403.

Gate:
- Kasir tidak dapat mengakses operasi pemilik.

## Fase 3 — Menu dan Stok

Pekerjaan:
- Endpoint menu.
- Create/update/deactivate.
- Endpoint set stok.
- Stock movement audit.
- Tes constraint dan histori.

Gate:
- Semua perubahan stok memiliki audit movement.

## Fase 4 — Order Transaction Engine

Pekerjaan:
- Schema order.
- Normalisasi item.
- Idempotency.
- Row locking dan urutan lock konsisten.
- Hitung harga/total server-side.
- Pembayaran tunai dan QRIS manual.
- Simpan order, items, movements dalam satu transaksi.
- Rollback dan concurrency tests.

Gate:
- Tidak ada overselling, transaksi parsial, atau transaksi ganda dalam skenario uji.

## Fase 5 — Frontend Foundation dan Authentication

Pekerjaan:
- SvelteKit layout dan routing.
- API client.
- Login/logout.
- Route guard UI sebagai kenyamanan, bukan pengganti RBAC backend.
- State loading/error.

Gate:
- Frontend berhasil login dan mengambil `/auth/me`.

## Fase 6 — POS, Pembayaran, dan Struk

Pekerjaan:
- Menu dari API.
- Keranjang.
- Total dan kembalian.
- Konfirmasi QRIS manual.
- Kirim idempotency key.
- Hasil transaksi.
- Cetak struk.

Gate:
- Alur transaksi nyata berfungsi end-to-end.

## Fase 7 — Admin dan Laporan

Pekerjaan:
- Manajemen menu.
- Penetapan stok pagi.
- Laporan harian.
- Filter tanggal.
- Format Rupiah dan zona waktu.

Gate:
- Angka laporan cocok dengan query verifikasi database.

## Fase 8 — Hardening dan Docker

Pekerjaan:
- Security review.
- Test suite penuh.
- Dockerfile frontend/backend.
- Compose db/backend/frontend.
- Volume, healthcheck, environment.
- Backup dan restore.
- Runbook.

Gate:
- Build dan startup Docker berhasil; backup/restore telah diuji.

## Fase 9 — Final Acceptance

Pekerjaan:
- Jalankan semua acceptance test.
- Periksa log dan secret.
- Periksa dokumentasi.
- Buat laporan akhir berisi status setiap kriteria.

Gate:
- Semua kriteria DoD lulus atau pengecualian dicatat dan disetujui.

---

# 13. Perintah dan Artefak yang Harus Disiapkan Agen

Agen harus menyediakan dokumentasi perintah aktual berdasarkan struktur repository. Target minimal:
- Instalasi dependency backend.
- Instalasi dependency frontend.
- Menyalin `.env.example` menjadi `.env` secara manual oleh operator.
- Menjalankan migrasi.
- Membuat pemilik pertama.
- Menjalankan backend development.
- Menjalankan frontend development.
- Menjalankan unit/integration tests.
- Menjalankan build frontend.
- Menjalankan Docker Compose.
- Menjalankan backup dan restore.

Artefak akhir:
- Source code backend dan frontend.
- Alembic migrations.
- Test suite.
- `.env.example`.
- Dockerfile dan `docker-compose.yml`.
- `README.md` untuk setup.
- `docs/API.md` atau OpenAPI yang terverifikasi.
- `docs/DECISIONS.md`.
- `docs/RUNBOOK.md`.
- Laporan hasil verifikasi.

---

# 14. Risiko dan Mitigasi

| Risiko | Dampak | Mitigasi |
|---|---|---|
| Dua kasir menjual stok terakhir | Stok negatif/overselling | Row lock, urutan lock konsisten, transaksi atomik, concurrency test |
| Request transaksi terkirim ulang | Transaksi ganda | Idempotency key |
| Harga browser dimanipulasi | Nilai transaksi salah | Harga dihitung backend |
| QRIS belum dibayar tetapi ditandai lunas | Kerugian usaha | Konfirmasi manual eksplisit dan catatan bahwa tidak ada verifikasi gateway |
| Penyesuaian stok tidak terlacak | Selisih stok | Stock movement audit |
| Zona waktu salah | Laporan harian tidak akurat | Asia/Jakarta dan rentang waktu eksplisit |
| Secret masuk ke source/image | Kebocoran akses | Environment/secret, pemeriksaan image dan source |
| Backup tidak dapat dipulihkan | Kehilangan data | Uji restore berkala |
| Agen mengubah arsitektur tanpa izin | Rework dan regresi | Inspeksi repository, decision log, batasan teknologi |

---

# 15. Keputusan Produk yang Ditetapkan pada PRD v1.1

1. Frontend menggunakan JavaScript ES6+; TypeScript tidak wajib untuk v1.0.
2. QRIS adalah konfirmasi manual; tidak ada payment gateway real-time.
3. Stok pagi menggunakan operasi set stok tersedia, bukan penambahan ambigu.
4. Setiap perubahan stok dicatat dalam `stock_movements`.
5. Backend menghitung harga, subtotal, total, dan kembalian.
6. Transaksi memakai idempotency key.
7. Baris menu dikunci dengan urutan ID menaik untuk mengurangi deadlock.
8. Nama menu snapshot disimpan pada detail transaksi.
9. Timestamp disimpan sebagai `TIMESTAMPTZ`; laporan menggunakan `Asia/Jakarta`.
10. Tidak ada reset stok otomatis tengah malam pada v1.0.
11. Tidak ada registrasi publik; pemilik pertama dibuat melalui bootstrap aman.
12. JWT stateless tidak boleh diklaim dapat dicabut server-side tanpa mekanisme revocation.
13. Tidak ada hard delete menu yang memiliki histori transaksi.

---

# 16. Checklist Eksekusi Agen

Agen harus memperbarui checklist ini berdasarkan hasil nyata:

- [ ] Fase 0 — Repository discovery selesai.
- [ ] Fase 1 — Database dan migrasi lulus.
- [ ] Fase 2 — Authentication/RBAC lulus.
- [ ] Fase 3 — Menu dan stock movement lulus.
- [ ] Fase 4 — Transaksi atomik, idempotency, concurrency lulus.
- [ ] Fase 5 — Frontend foundation lulus.
- [ ] Fase 6 — POS, pembayaran, struk lulus.
- [ ] Fase 7 — Admin dan laporan lulus.
- [ ] Fase 8 — Docker, backup, restore lulus.
- [ ] Fase 9 — Final acceptance lulus.

**Format laporan setiap fase:**

```text
PHASE:
STATUS: PASS | FAIL | BLOCKED | NOT RUN

IMPLEMENTED:
- ...

FILES CREATED/CHANGED:
- ...

COMMANDS EXECUTED:
- ...

TEST RESULTS:
- ...

KNOWN ISSUES:
- ...

NEXT ACTION:
- ...
```

---

## Penutup

PRD ini menjadi acuan implementasi v1.0 Aplikasi POS & Operasional Baso Gerobakan Jono. Agen VS Code harus mengutamakan integritas transaksi, konsistensi stok, keamanan akses, dan ketepatan laporan. Keberhasilan bukan diukur dari banyaknya file yang dibuat, tetapi dari alur bisnis yang berjalan dan dapat dibuktikan melalui pengujian.
