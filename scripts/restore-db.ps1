param(
    [Parameter(Mandatory = $true)]
    [string]$BackupFile
)

$ErrorActionPreference = "Stop"
$resolved = Resolve-Path $BackupFile

Write-Warning "Prosedur restore akan mengganti data pada database aktif."
docker compose exec -T db pg_restore -U baso -d baso_jono --clean --if-exists < $resolved
Write-Host "Restore selesai. Jalankan pemeriksaan konsistensi tabel dan transaksi."
