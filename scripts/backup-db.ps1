$ErrorActionPreference = "Stop"

if (-not (Test-Path ".env")) {
    throw "File .env tidak ditemukan."
}

New-Item -ItemType Directory -Force -Path "backups" | Out-Null
$timestamp = Get-Date -Format "yyyyMMdd-HHmmss"
$output = Join-Path "backups" "baso-jono-$timestamp.dump"

docker compose exec -T db pg_dump -Fc -U baso -d baso_jono > $output
if (-not (Test-Path $output) -or (Get-Item $output).Length -eq 0) {
    throw "Backup gagal atau berukuran nol."
}

Write-Host "Backup berhasil: $output"
