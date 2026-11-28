# Runbook Operasional

## Persiapan
1. Salin `.env.example` menjadi `.env`.
2. Isi `SECRET_KEY`, password PostgreSQL, dan password pemilik yang aman.
3. Jangan menyimpan `.env` pada source control atau Docker image.

## Docker Compose
```powershell
docker compose config
docker compose up --build
docker compose ps
curl.exe http://localhost:8000/health
```

## Migrasi
```powershell
docker compose exec backend alembic upgrade head
```

## Bootstrap Pemilik Pertama
```powershell
$env:BOOTSTRAP_OWNER_USERNAME="pemilik"
$env:BOOTSTRAP_OWNER_PASSWORD="<password-rahasia>"
py -m app.cli.bootstrap
```

Password tidak dicetak oleh perintah bootstrap.

Jika password tidak diberikan melalui environment, CLI meminta password
secara interaktif. Password minimum adalah 12 karakter.

## Development
Backend:
```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
alembic upgrade head
python -m app.cli.bootstrap
uvicorn app.main:app --reload --port 8000
```

`DATABASE_URL` wajib memakai `postgresql+psycopg://` dan `SECRET_KEY` minimal
32 karakter. Integration tests memakai hanya `TEST_DATABASE_URL` terpisah
dengan nama database berakhiran `_test`; test tersebut dilewati bila URL tidak
dikonfigurasi atau database tidak tersedia. Perintah pengujian: `pytest -q`.
Konfigurasi dan endpoint API dijelaskan juga pada `docs/API.md`.

Frontend:
```powershell
cd frontend
npm install
npm run dev -- --host 0.0.0.0 --port 3000
```

## Testing
Backend:
```powershell
cd backend
pytest -q
```

Frontend:
```powershell
cd frontend
npm test
npm run build
```

## Backup
Backup dibuat sebagai custom PostgreSQL dump:
```powershell
.\scripts\backup-db.ps1
```

## Restore
Pulihkan terlebih dahulu ke database uji sebelum produksi.
```powershell
.\scripts\restore-db.ps1 -BackupFile ".\backups\baso-jono-YYYYMMDD-HHMMSS.dump"
```

## FINAL VERIFICATION

Status di bawah mencatat eksekusi nyata pada Windows:

### PASS
- `py --list`: Python 3.13 tersedia; venv terisolasi `backend\.venv` memakai Python 3.13.12.
- `pip install -e '.[test]'`: dependensi backend berhasil dipasang dari `pyproject.toml`.
- PostgreSQL 17.4 lokal: `pg_isready -h localhost -p 5432` returned `accepting connections`.
- `python -m alembic upgrade head`: berhasil pada database khusus test yang baru.
- `python -m alembic check`: tidak ada perubahan model yang belum dimigrasikan.
- `python -m pytest -q`: 12 passed, exit code 0 (satu warning deprecation Starlette/httpx).
- `npm test`: 2/2 passed; `npm run check`: 0 error/warning; `npm run build`: berhasil.
- Live API/browser: login kasir, menu, checkout tunai, pengurangan stok, receipt, dan laporan owner terverifikasi. Ringkasan akhir: 2 transaksi, omzet Rp24.000, stok 2, 2 porsi.

### FAIL
- Tidak ada pengujian aplikasi final yang gagal. Uji awal mengungkap pemetaan properti jumlah/metode laporan yang keliru di UI; telah diperbaiki dan diuji ulang.

### NOT RUN
- Python 3.12 tidak tersedia (hanya 3.13.12 terdeteksi). Python 3.12 tidak dipasang atau diklaim PASS.
- Docker CLI/Compose tidak tersedia; semua tes image/container/backup/restore Compose tidak dijalankan.

### NOT VERIFIED
- Python 3.12 khusus, Docker deployment, dan backup/restore di lingkungan Compose.
- Deployment production pada mesin target.

## Verifikasi runtime Python di Windows
Saat runtime 3.12 tersedia, gunakan venv tanpa mengubah interpreter sistem:
```powershell
Set-Location backend
py -3.12 -m venv .venv312
.\.venv312\Scripts\Activate.ps1
python --version
pip install -e ".[test]"
```

Set `DATABASE_URL`, `TEST_DATABASE_URL` (database khusus dengan suffix `_test`), `SECRET_KEY`, dan `APP_ENV=test`, lalu jalankan:
```powershell
Set-Location backend
.\.venv312\Scripts\Activate.ps1
python -m alembic upgrade head
python -m alembic check
python -m pytest -q
```
Pada verifikasi ini hanya Python 3.13.12 digunakan; Python 3.12 belum diverifikasi.

## Menyiapkan Docker untuk verifikasi Windows
Docker tidak tersedia saat pemeriksaan akhir. Jika operator menyetujui pemasangan:
```powershell
winget install --exact --id Docker.DockerDesktop
```
Selesaikan restart/setup Docker Desktop sesuai petunjuk Windows, buka Docker Desktop dan tunggu daemon siap, lalu pastikan:
```powershell
docker --version
docker compose version
docker info
```
Jika `docker info` berhasil, siapkan `.env` dengan secret unik, kemudian jalankan dan verifikasi:
```powershell
docker compose config
docker compose build
docker compose up -d
docker compose ps
docker compose logs --no-color db backend frontend
docker compose exec -T db pg_isready -U baso -d baso_jono
curl.exe -i http://localhost:8000/health
curl.exe -i http://localhost:3000/login
```
Lakukan uji login kasir/pemilik, transaksi tunai atau QRIS manual, pembacaan stok dan laporan. Jalankan backup dari `scripts\backup-db.ps1`; uji restore ke database uji terpisah bernama dengan suffix `_test`, bukan database produksi. Catat exit code, log, dan hasil rekonsiliasi sebelum menyatakan Docker PASS.

Restore test terpisah (jangan memakai `scripts\restore-db.ps1` untuk langkah ini karena script tersebut menarget database aplikasi `baso_jono`):
```powershell
docker compose exec -T db createdb -U baso baso_jono_restore_test
docker compose cp .\backups\baso-jono-YYYYMMDD-HHMMSS.dump db:/tmp/baso-jono-restore-test.dump
docker compose exec -T db pg_restore -U baso -d baso_jono_restore_test /tmp/baso-jono-restore-test.dump
docker compose exec -T db psql -U baso -d baso_jono_restore_test -c "SELECT COUNT(*) FROM orders;"
```
Gunakan nama user/database yang sama dengan `.env` bila nilainya berbeda dari default. Verifikasi tabel, transaksi, dan menu hasil restore sebelum membersihkan database test.
