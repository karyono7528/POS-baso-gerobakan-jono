# Aplikasi POS Baso Gerobakan Jono

Aplikasi point of sale untuk membantu kasir mencatat pesanan dan pemilik
mengelola menu, stok, pengguna, serta laporan penjualan. Repository ini berisi
source code backend dan frontend beserta migration, pengujian, dan dokumentasi
teknis.

## Teknologi

- Backend: Python 3.12+, FastAPI, SQLAlchemy, Alembic, PostgreSQL, JWT.
- Frontend: JavaScript, Svelte 5, SvelteKit, Vite.
- Pengujian: pytest, Vitest, svelte-check.
- Docker Compose tersedia sebagai opsi; deployment Docker belum diverifikasi
  dalam hasil pengujian lokal yang tercatat.

## Fitur

- Login dengan peran pemilik dan kasir serta pengelolaan pengguna.
- Pengelolaan menu, harga, stok, dan riwayat perubahan stok.
- Pencatatan pesanan, perhitungan total, dan pengurangan stok.
- Idempotensi pesanan untuk mencegah transaksi ganda saat permintaan diulang.
- Struk transaksi dan laporan penjualan harian.
- Antarmuka kasir dan halaman administrasi untuk menu, stok, dan laporan.

Konfirmasi QRIS pada aplikasi adalah konfirmasi manual oleh kasir, bukan
verifikasi dari payment gateway. Endpoint dan skema request/response dapat
dilihat pada `backend/app/routers/` dan `backend/app/schemas/`.

## Persyaratan

- Python 3.12 atau lebih baru (pengujian lokal tercatat menggunakan Python
  3.13.12).
- PostgreSQL 16 atau lebih baru.
- Node.js 20.19+ atau 22.12+, dan npm.
- PowerShell untuk contoh perintah Windows di bawah ini.

## Konfigurasi PostgreSQL dan backend

1. Buat database PostgreSQL dan pengguna aplikasi. Contoh nama database:
   `baso_jono`, dan database terpisah untuk integration test:
   `baso_jono_test`.
2. Dari root repository, salin contoh konfigurasi:

   ```powershell
   Copy-Item .env.example .env
   ```

3. Edit `.env` untuk PostgreSQL lokal. Sesuaikan nama pengguna dan password
   dengan konfigurasi PostgreSQL Anda:

   ```dotenv
   DATABASE_URL=postgresql+psycopg://baso:password-anda@localhost:5432/baso_jono
   TEST_DATABASE_URL=postgresql+psycopg://baso_test:password-anda@localhost:5432/baso_jono_test
   SECRET_KEY=ganti-dengan-random-secret-minimal-32-karakter
   CORS_ORIGINS=http://localhost:5173,http://localhost:3000
   ```

   `SECRET_KEY` wajib berisi sedikitnya 32 karakter. Jangan gunakan nilai
   contoh untuk deployment atau mengunggah `.env` ke Git.

4. Buat virtual environment dan pasang backend:

   ```powershell
   Set-Location backend
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -e ".[test]"
   ```

5. Jalankan database migration dan buat akun pemilik pertama:

   ```powershell
   python -m alembic upgrade head
   python -m app.cli.bootstrap
   ```

   Bootstrap meminta password secara interaktif jika
   `BOOTSTRAP_OWNER_PASSWORD` tidak diatur. Tidak ada akun/password demo yang
   dibagikan di repository.

6. Jalankan API:

   ```powershell
   python -m uvicorn app.main:app --reload --port 8000
   ```

   API tersedia di `http://localhost:8000`; health check di `/health` dan
   dokumentasi OpenAPI di `/docs`.

## Instalasi dan menjalankan frontend

Buka terminal PowerShell kedua di root repository:

```powershell
Copy-Item frontend\.env.example frontend\.env
Set-Location frontend
npm ci
npm run dev
```

Frontend berjalan di `http://localhost:5173`. Pastikan
`PUBLIC_API_BASE_URL` di `frontend\.env` menunjuk ke backend (default
`http://localhost:8000`) dan origin frontend tercantum pada `CORS_ORIGINS` di
root `.env`.

## Menjalankan pengujian

Jalankan backend tests dari `backend` dengan virtual environment aktif:

```powershell
python -m pytest -q
```

Integration test database menggunakan `TEST_DATABASE_URL` terpisah dengan nama
database berakhiran `_test`; test tersebut dilewati jika database uji tidak
tersedia. Jangan arahkan `TEST_DATABASE_URL` ke database produksi.

Jalankan pemeriksaan frontend dari `frontend`:

```powershell
npm test
npm run check
npm run build
```

Skrip backup dan restore PostgreSQL tersedia di
[`scripts/backup-db.ps1`](scripts/backup-db.ps1) dan
[`scripts/restore-db.ps1`](scripts/restore-db.ps1). Backup/restore dan
deployment Docker tidak dinyatakan berhasil diuji.
