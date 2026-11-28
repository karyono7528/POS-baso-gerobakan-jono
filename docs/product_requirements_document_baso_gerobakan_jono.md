# Product Requirements Document (PRD)
## Aplikasi POS & Operasional: Baso Gerobakan Jono

| Informasi Dokumen | Detail |
| :--- | :--- |
| **Nama Produk** | Sistem Point of Sale (POS) & Operasional Baso Gerobakan Jono |
| **Versi Dokumen** | 1.0.0 |
| **Referensi Proyek** | Buku *Belajar Full-Stack Development: Membangun Aplikasi Baso Gerobakan Jono dengan Svelte 5, FastAPI, dan PostgreSQL* |
| **Status** | Siap Implementasi (Ready for Development) |
| **Zona Waktu Operasional** | `Asia/Jakarta` (WIB / UTC+7) |
| **Mata Uang** | Rupiah (IDR — disimpan sebagai bilangan bulat/integer tanpa desimal) |

---

## 1. Ringkasan Eksekutif & Latar Belakang

### 1.1. Latar Belakang Masalah
Usaha kuliner skala mikro/gerobakan seperti **Baso Gerobakan Jono** menghadapi tantangan operasional harian saat melayani pelanggan di jam sibuk:
1. Perhitungan total belanja dan uang kembalian secara manual rawan terjadi kesalahan hitung.
2. Pencatatan stok harian yang tidak terintegrasi dengan transaksi kasir menyebabkan risiko menerima pesanan padahal porsi menu sudah habis.
3. Rekapitulasi omzet harian dan pemisahan penerimaan antara pembayaran tunai dan non-tunai (QRIS) memakan waktu lama saat tutup gerobak.

### 1.2. Tujuan Produk
Membangun aplikasi web full-stack terpadu yang ringan, cepat, dan andal untuk:
1. **Mendigitalisasi Transaksi Kasir:** Mempercepat pencatatan pesanan, penghitungan subtotal, serta kalkulasi uang kembalian secara instan.
2. **Menjaga Akurasi Persediaan (Real-Time Inventory):** Mengurangi stok porsi menu secara otomatis dan atomik pada setiap transaksi yang sah serta menolak pesanan jika stok tidak mencukupi.
3. **Menyediakan Laporan Keuangan Harian:** Menyajikan ringkasan omzet, jumlah transaksi, perbandingan metode pembayaran (`TUNAI` vs `QRIS`), dan jumlah porsi terjual per menu berdasarkan tanggal operasional.
4. **Menjadi Proyek Referensi Pembelajaran:** Menerapkan praktik rekayasa perangkat lunak modern yang teruji, aman, dan siap diterapkan dalam lingkungan kontainer.

### 1.3. Ruang Lingkup (Scope)
* **Termasuk dalam Versi 1.0 (In-Scope):**
  * Autentikasi pengguna (Login/Logout) dan kontrol akses berbasis peran (`PEMILIK` dan `KASIR`).
  * Manajemen katalog menu (Tambah, Lihat, Ubah harga/detail, Nonaktifkan menu).
  * Pengelolaan stok pagi (penambahan/pengaturan ulang kuota porsi harian).
  * Antarmuka kasir interaktif dengan dukungan metode pembayaran `TUNAI` dan `QRIS`.
  * Pemrosesan transaksi atomik dengan penguncian baris basis data (*row-level locking*).
  * Pencetakan struk belanja pelanggan (dioptimalkan untuk tampilan cetak/kertas thermal).
  * Laporan ringkasan penjualan dan omzet harian.
  * Pengujian otomatis (*unit* & *integration test*) dan pengemasan kontainer Docker.
* **Di Luar Ruang Lingkup Versi 1.0 (Out-of-Scope):**
  * Integrasi *payment gateway* pihak ketiga secara *real-time* (pembayaran QRIS dicatat sebagai konfirmasi manual oleh kasir).
  * Manajemen multi-cabang gerobak.
  * Manajemen rantai pasok bahan baku mentah (tepung, daging, bumbu).

---

## 2. Peran Pengguna & Hak Akses (User Personas & RBAC)

Sistem membagi hak akses pengguna menjadi dua peran utama menggunakan mekanisme *Role-Based Access Control* (RBAC) yang ditegakkan pada lapisan Backend (API) maupun Frontend (UI).

| Peran | Deskripsi Persona | Hak Akses & Wewenang Sistem |
| :--- | :--- | :--- |
| **Pemilik (`PEMILIK`)** | Pemilik usaha (Pak Jono) yang bertanggung jawab atas strategi harga, persiapan stok pagi hari, dan evaluasi pendapatan harian. | • Masuk & keluar sistem.<br>• Mengakses layar kasir & membuat transaksi.<br>• Menambah menu baru, mengubah harga, dan menonaktifkan menu.<br>• Melakukan input/pembaruan stok awal pagi hari.<br>• Mengakses halaman laporan harian dan melihat omzet. |
| **Kasir (`KASIR`)** | Staf operasional yang bertugas melayani pembeli langsung di gerobak pada jam operasional. | • Masuk & keluar sistem.<br>• Melihat daftar menu aktif beserta sisa stok.<br>• Membuat transaksi penjualan pelanggan & mencetak struk.<br>• **Ditolak (HTTP 403)** jika mengakses perubahan harga menu atau laporan omzet rahasia. |

---

## 3. Alur Kerja Operasional (User Flows)

### 3.1. Alur Persiapan Pagi (Pemilik)
1. Pemilik masuk ke sistem menggunakan kredensial berstatus `PEMILIK`.
2. Pemilik membuka halaman **Manajemen Menu & Stok**.
3. Pemilik memperbarui jumlah stok awal harian untuk setiap varian menu (misalnya: *Baso Urat Komplit* = 50 porsi, *Es Teh Manis* = 100 porsi).

### 3.2. Alur Transaksi Kasir (Kasir / Pemilik)
1. Kasir membuka halaman utama **Kasir POS**.
2. Sistem memuat daftar menu beserta sisa stok terkini dari server. Menu dengan `stok == 0` tampil dalam keadaan nonaktif (*disabled*).
3. Kasir memilih menu sesuai pesanan pelanggan; keranjang belanja otomatis menghitung total tagihan secara reaktif.
4. Kasir memilih metode pembayaran (`TUNAI` atau `QRIS`). Jika `TUNAI`, kasir menginput nominal uang diterima dan sistem menampilkan nominal kembalian.
5. Kasir menekan tombol **Proses & Bayar**.
6. Backend memvalidasi ulang harga dan stok di basis data, memotong stok, dan menyimpan data pesanan.
7. Sistem menampilkan tampilan **Struk Transaksi** siap cetak dan memperbarui tampilan sisa stok menu di layar.

### 3.3. Alur Tutup Buku & Laporan (Pemilik)
1. Pemilik membuka halaman **Laporan Harian** dan memilih tanggal operasional.
2. Sistem menampilkan jumlah transaksi berstatus `LUNAS`, total omzet keseluruhan, rincian omzet per metode pembayaran (`TUNAI` dan `QRIS`), serta daftar menu terjual beserta total porsinya.

---

## 4. Kebutuhan Fungsional (Functional Requirements)

### FR-01: Autentikasi & Manajemen Sesi
* **FR-01.1:** Pengguna wajib melakukan autentikasi melalui endpoint `POST /api/v1/auth/login` dengan mengirimkan `username` dan `password`.
* **FR-01.2:** Kata sandi wajib disimpan dalam basis data sebagai nilai *hash* kriptografis yang aman (menggunakan algoritma modern seperti `bcrypt`/`argon2`) dan tidak pernah disimpan atau dicatat dalam bentuk teks biasa.
* **FR-01.3:** Jika kredensial valid dan akun berstatus `aktif = TRUE`, server menerbitkan token **JWT** bertanda tangan dengan klaim identitas pengguna (`sub`), peran (`peran`), dan waktu kedaluwarsa (`exp`).
* **FR-01.4:** Setiap permintaan ke endpoint terlindungi wajib menyertakan header `Authorization: Bearer <token>`. Permintaan tanpa token atau dengan token kedaluwarsa ditolak dengan status `401 Unauthorized`.

### FR-02: Manajemen Menu & Stok Pagi
* **FR-02.1:** Sistem menyediakan daftar menu yang memuat atribut: `id`, `nama`, `kategori` (`Makanan` atau `Minuman`), `harga` (integer $\ge 0$), `stok` (integer $\ge 0$), dan status `aktif` (boolean).
* **FR-02.2:** Nama menu bersifat unik (`UNIQUE`). Penambahan menu dengan nama yang sama wajib ditolak.
* **FR-02.3:** Hanya pengguna dengan peran `PEMILIK` yang dapat membuat menu baru (`POST /api/v1/menus`) atau memperbarui data/harga/stok menu (`PATCH /api/v1/menus/{id}`).
* **FR-02.4:** Menu yang sudah memiliki riwayat transaksi di tabel `order_items` tidak boleh dihapus secara fisik (*hard delete*) untuk menjaga integritas laporan historis; penonaktifan dilakukan dengan mengubah flag `aktif = FALSE`.

### FR-03: Antarmuka Kasir & Keranjang Belanja
* **FR-03.1:** Antarmuka kasir wajib menampilkan daftar menu aktif secara responsif beserta indikator sisa stok saat ini.
* **FR-03.2:** Kasir dapat menambah porsi item, mengurangi porsi item, atau mengosongkan keranjang belanja sebelum transaksi dikirim.
* **FR-03.3:** Sistem mencegah penambahan jumlah item di keranjang melebihi angka `stok` yang ditampilkan di layar.
* **FR-03.4:** Perhitungan total tagihan dan kembalian (`max(0, uang_diterima - total_tagihan)`) harus diperbarui secara otomatis dan instan tanpa memuat ulang halaman (*page reload*).

### FR-04: Pemrosesan Transaksi & Pengendalian Stok Atomik
* **FR-04.1:** Pengiriman transaksi melalui `POST /api/v1/orders` wajib memuat minimal satu item pesanan (`items.length >= 1`), nama pelanggan (default: `"Pelanggan Umum"`), dan metode pembayaran (`"TUNAI"` atau `"QRIS"`).
* **FR-04.2:** Server wajib menghitung `total_harga` berdasarkan harga resmi menu di basis data pada saat transaksi berlangsung, bukan mempercayai harga yang dikirim dari browser klien.
* **FR-04.3:** Pembuatan catatan `orders`, penyimpanan `order_items`, dan pengurangan `stok` pada tabel `menus` wajib dijalankan dalam **satu transaksi basis data atomik** (*ACID transaction*).
* **FR-04.4:** Server wajib menerapkan penguncian baris pesimistis (`SELECT ... FOR UPDATE`) saat membaca dan mengurangi stok setiap item menu untuk mencegah *race condition* apabila dua kasir memproses pesanan bersamaan pada stok terakhir.
* **FR-04.5:** Apabila salah satu item dalam pesanan memiliki stok kurang dari jumlah yang diminta, seluruh transaksi wajib dibatalkan (*rollback*) dan mengembalikan kode status HTTP `409 Conflict` dengan pesan informatif.
* **FR-04.6:** Setiap baris pada `order_items` wajib menyimpan `harga_satuan` historis saat transaksi dibuat agar perubahan harga menu di hari berikutnya tidak mengubah angka omzet masa lalu.

### FR-05: Laporan Harian & Cetak Struk
* **FR-05.1:** Endpoint laporan `GET /api/v1/reports/daily?tanggal=YYYY-MM-DD` (khusus peran `PEMILIK`) mengembalikan agregasi transaksi berstatus `LUNAS` pada rentang waktu `[00:00:00, 24:00:00)` berdasarkan zona waktu `Asia/Jakarta`.
* **FR-05.2:** Data laporan mencakup: total jumlah transaksi, total omzet, rincian transaksi dan omzet berdasarkan metode pembayaran (`TUNAI` dan `QRIS`), serta rekapitulasi porsi terjual per nama menu.
* **FR-05.3:** Setelah transaksi berhasil dibuat, sistem menyediakan tampilan komponen struk yang memuat nama usaha (*Baso Gerobakan Jono*), nomor transaksi, waktu transaksi, rincian item, jumlah, harga satuan, subtotal, total bayar, dan metode pembayaran.
* **FR-05.4:** Halaman cetak struk dilengkapi aturan gaya `@media print` untuk menyembunyikan elemen navigasi dan tombol antarmuka saat dicetak ke printer struk/thermal.

---

## 5. Spesifikasi Teknis & Arsitektur Sistem

### 5.1. Tumpukan Teknologi (Technology Stack)

| Lapisan | Teknologi & Versi | Peran & Tanggung Jawab |
| :--- | :--- | :--- |
| **Frontend** | Svelte 5 (Runes), SvelteKit, JavaScript ES6+ | Antarmuka pengguna reaktif (`$state`, `$derived`, `$props`, `$effect`), routing halaman, validasi form klien, dan klien HTTP terpusat. |
| **Backend** | Python 3.12+, FastAPI, Pydantic v2, SQLAlchemy 2.x | Penyedia RESTful API (`/api/v1`), validasi skema request/response, aturan bisnis transaksi, autentikasi JWT, dan otorisasi peran. |
| **Database** | PostgreSQL 16+, Alembic | Penyimpanan data relasional permanen, penegakan integritas data melalui constraint (`PK`, `FK`, `UNIQUE`, `CHECK`), indeksasi, dan migrasi skema terkontrol. |
| **Pengujian & DevOps** | `pytest`, `httpx`, Docker, Docker Compose | Pengujian unit dan integrasi otomatis dengan basis data terisolasi serta orkestrasi kontainer lingkungan produksi. |

### 5.2. Struktur Direktori Proyek
```text
baso-jono-fullstack/
├── backend/
│   ├── app/
│   │   ├── main.py          # Inisialisasi FastAPI, CORSMiddleware, & router
│   │   ├── database.py      # Koneksi SQLAlchemy & dependency session
│   │   ├── models.py        # Model ORM tabel PostgreSQL
│   │   ├── schemas.py       # Skema validasi Pydantic
│   │   ├── security.py      # Hashing password & utilitas token JWT
│   │   └── routers/         # Endpoint auth, menus, orders, & reports
│   ├── alembic/             # Skrip migrasi struktur database
│   ├── tests/               # Suite pengujian otomatis pytest
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── lib/
│   │   │   ├── api.js       # Klien HTTP terpusat dengan injeksi JWT
│   │   │   └── components/  # Komponen reusable (MenuCard, StrukPrint, dll.)
│   │   └── routes/          # Halaman SvelteKit (+page.svelte, login, admin, laporan)
│   ├── Dockerfile
│   └── package.json
├── docs/
│   └── api-contract.json    # Dokumentasi kontrak API
└── docker-compose.yml       # Orkestrasi layanan db, backend, & frontend
```

---

## 6. Desain Skema Basis Data (`baso_jono_db`)

### 6.1. Definisi Tabel & Constraint

1. **Tabel `users`**
   * `id`: `BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY`
   * `username`: `VARCHAR(50) NOT NULL UNIQUE`
   * `password_hash`: `TEXT NOT NULL`
   * `peran`: `VARCHAR(20) NOT NULL CHECK (peran IN ('PEMILIK', 'KASIR'))`
   * `aktif`: `BOOLEAN NOT NULL DEFAULT TRUE`

2. **Tabel `menus`**
   * `id`: `BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY`
   * `nama`: `VARCHAR(100) NOT NULL UNIQUE`
   * `kategori`: `VARCHAR(30) NOT NULL CHECK (kategori IN ('Makanan', 'Minuman'))`
   * `harga`: `INTEGER NOT NULL CHECK (harga >= 0)`
   * `stok`: `INTEGER NOT NULL DEFAULT 0 CHECK (stok >= 0)`
   * `aktif`: `BOOLEAN NOT NULL DEFAULT TRUE`
   * `dibuat_pada`: `TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP`

3. **Tabel `orders`**
   * `id`: `BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY`
   * `kasir_id`: `BIGINT REFERENCES users(id)`
   * `nama_pelanggan`: `VARCHAR(100) NOT NULL DEFAULT 'Pelanggan Umum'`
   * `metode_bayar`: `VARCHAR(20) NOT NULL CHECK (metode_bayar IN ('TUNAI', 'QRIS'))`
   * `status`: `VARCHAR(20) NOT NULL DEFAULT 'LUNAS' CHECK (status IN ('DIBUAT', 'LUNAS', 'BATAL'))`
   * `total_harga`: `INTEGER NOT NULL CHECK (total_harga >= 0)`
   * `waktu_transaksi`: `TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP`

4. **Tabel `order_items`**
   * `id`: `BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY`
   * `order_id`: `BIGINT NOT NULL REFERENCES orders(id) ON DELETE CASCADE`
   * `menu_id`: `BIGINT NOT NULL REFERENCES menus(id)`
   * `jumlah`: `INTEGER NOT NULL CHECK (jumlah > 0)`
   * `harga_satuan`: `INTEGER NOT NULL CHECK (harga_satuan >= 0)`

### 6.2. Indeks Performa
* `idx_orders_waktu_transaksi` pada kolom `orders(waktu_transaksi)` untuk mempercepat pemfilteran laporan harian dan bulanan.
* `idx_order_items_order_id` pada kolom `order_items(order_id)` untuk mempercepat operasi `JOIN` saat memuat rincian transaksi dan agregasi produk terlaris.

---

## 7. Kontrak Antarmuka API (`/api/v1`)

| Metode | Endpoint | Akses Peran | Deskripsi | Kode Status Sukses & Error |
| :--- | :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/auth/login` | Publik | Autentikasi pengguna dan penerbitan token JWT. | `200 OK`, `401 Unauthorized`, `422 Unprocessable Entity` |
| `GET` | `/api/v1/menus` | Terautentikasi | Mengambil daftar menu beserta harga dan sisa stok. | `200 OK`, `401 Unauthorized` |
| `GET` | `/api/v1/menus/{id}` | Terautentikasi | Mengambil detail satu menu berdasarkan ID. | `200 OK`, `404 Not Found` |
| `POST` | `/api/v1/menus` | `PEMILIK` | Menambahkan item menu baru ke katalog. | `201 Created`, `403 Forbidden`, `409 Conflict`, `422` |
| `PATCH` | `/api/v1/menus/{id}` | `PEMILIK` | Memperbarui harga, status aktif, atau stok pagi menu. | `200 OK`, `403 Forbidden`, `404 Not Found`, `422` |
| `POST` | `/api/v1/orders` | Terautentikasi | Membuat transaksi pesanan baru dan memotong stok secara atomik. | `201 Created`, `404 Not Found`, `409 Conflict`, `422` |
| `GET` | `/api/v1/reports/daily` | `PEMILIK` | Mengambil ringkasan omzet dan penjualan harian (`?tanggal=YYYY-MM-DD`). | `200 OK`, `403 Forbidden`, `422` |
| `GET` | `/health` | Publik | Memeriksa status kesiapan layanan backend dan koneksi basis data. | `200 OK`, `503 Service Unavailable` |

### Contoh Payload Transaksi (`POST /api/v1/orders`)
* **Request Body:**
```json
{
  "nama_pelanggan": "Budi Santoso",
  "metode_bayar": "TUNAI",
  "items": [
    { "menu_id": 1, "jumlah": 2 },
    { "menu_id": 4, "jumlah": 2 }
  ]
}
```
* **Response Body (`201 Created`):**
```json
{
  "order_id": 101,
  "nama_pelanggan": "Budi Santoso",
  "metode_bayar": "TUNAI",
  "status": "LUNAS",
  "total_harga": 50000,
  "waktu_transaksi": "2026-11-28T10:30:00+07:00",
  "items": [
    { "menu_id": 1, "nama_menu": "Baso Urat Komplit", "jumlah": 2, "harga_satuan": 20000, "subtotal": 40000 },
    { "menu_id": 4, "nama_menu": "Es Teh Manis", "jumlah": 2, "harga_satuan": 5000, "subtotal": 10000 }
  ]
}
```

---

## 8. Kebutuhan Non-Fungsional (Non-Functional Requirements)

1. **Integritas & Keandalan Data:**
   * Nilai uang disimpan dalam bilangan bulat (`INTEGER` Rupiah) untuk menghindari kesalahan pembulatan *floating-point*.
   * Basis data wajib mempertahankan constraint `CHECK (stok >= 0)` sehingga tidak mungkin terjadi stok negatif dalam kondisi konkurensi apa pun.
2. **Keamanan Aplikasi:**
   * Kebijakan `CORS` dikonfigurasi secara eksplisit hanya untuk origin frontend yang diizinkan (menghindari penggunaan wildcard `*` bersama kredensial).
   * Rahasia konfigurasi (`DATABASE_URL`, `SECRET_KEY`, kredensial database) wajib dimuat melalui *environment variables* dan tidak boleh masuk ke dalam sistem kontrol versi (Git) atau *image* Docker.
   * Respons kesalahan server tidak boleh membocorkan *stack trace* internal atau detail konfigurasi kepada pengguna akhir.
3. **Kualitas & Keterujian (Testability):**
   * Pengujian otomatis (`pytest`) wajib berjalan menggunakan basis data uji terisolasi (`baso_jono_test`) yang dibersihkan pada setiap siklus pengujian.
4. **Operasional & Pemulihan Bencana (Disaster Recovery):**
   * Data PostgreSQL wajib disimpan pada *named volume* Docker yang persisten agar data tidak hilang saat kontainer dimulai ulang.
   * Tersedia prosedur pencadangan basis data harian menggunakan utilitas `pg_dump` yang telah diuji proses pemulihannya (*restore*).

---

## 9. Kriteria Penerimaan & Definisi Selesai (Definition of Done)

Aplikasi dinyatakan siap rilis apabila seluruh kriteria verifikasi berikut terpenuhi:
- [ ] Seluruh skema tabel termigrasi dengan bersih menggunakan Alembic tanpa error.
- [ ] Pemilik berhasil login, menambah/mengubah menu, dan mengisi stok pagi, sementara akun Kasir ditolak (`403 Forbidden`) saat mencoba mengakses endpoint khusus Pemilik.
- [ ] Transaksi multi-item dengan pembayaran `TUNAI` dan `QRIS` berhasil tersimpan dengan nominal total yang akurat dan stok menu berkurang sesuai jumlah pembelian.
- [ ] Simulasi transaksi melebihi sisa stok ditolak dengan status `409 Conflict` dan tidak meninggalkan perubahan parsial pada basis data.
- [ ] Laporan harian menampilkan angka transaksi dan omzet yang tepat sesuai zona waktu `Asia/Jakarta`.
- [ ] Seluruh *test suite* otomatis (`pytest`) berstatus `PASSED` pada lingkungan pengujian terisolasi.
- [ ] Aplikasi berjalan stabil menggunakan `docker compose up -d` dengan pemeriksaan kesehatan (`/health` dan `pg_isready`) berstatus sehat.
```

Dokumen PRD lengkap untuk implementasi **Baso Gerobakan Jono** telah tersusun di editor sebelah kanan dalam format Markdown (`PRD_Baso_Gerobakan_Jono.md`). Anda dapat langsung menyunting atau mengunduh berkas tersebut untuk digunakan sebagai acuan pengembangan proyek.