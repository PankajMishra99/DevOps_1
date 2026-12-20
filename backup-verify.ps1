param(
    [string]$BackupFolder = ".\backup",
    [string]$ContainerName = "pulse-postgres"
)

Write-Host "`n===== PULSE BACKUP VERIFICATION =====" -ForegroundColor Cyan

# 1. Find the latest backup file
$BackupFile = Get-ChildItem -Path $BackupFolder -Filter "*.dump" -File |
    Sort-Object LastWriteTime -Descending |
    Select-Object -First 1

if (-not $BackupFile) {
    Write-Host "FAILED: No backup file found." -ForegroundColor Red
    exit 1
}

Write-Host "`nBackup file: $($BackupFile.Name)"
Write-Host "Last modified: $($BackupFile.LastWriteTime)"
Write-Host "Size: $($BackupFile.Length) bytes"

# 2. Check file size
if ($BackupFile.Length -le 0) {
    Write-Host "FAILED: Backup file is empty." -ForegroundColor Red
    exit 1
}

Write-Host "PASS: Backup file exists and is not empty." -ForegroundColor Green

# 3. Check Docker container
docker inspect $ContainerName *> $null

if ($LASTEXITCODE -ne 0) {
    Write-Host "FAILED: PostgreSQL container not found." -ForegroundColor Red
    exit 1
}

# 4. Copy backup into PostgreSQL container
$ContainerBackupPath = "/tmp/pulse_backup_verify.dump"

docker cp $BackupFile.FullName "${ContainerName}:$ContainerBackupPath"

if ($LASTEXITCODE -ne 0) {
    Write-Host "FAILED: Could not copy backup into container." -ForegroundColor Red
    exit 1
}

# 5. Validate PostgreSQL archive
$ArchiveOutput = docker exec $ContainerName pg_restore --list $ContainerBackupPath 2>&1
$RestoreExitCode = $LASTEXITCODE

if ($RestoreExitCode -ne 0) {
    Write-Host "FAILED: PostgreSQL archive validation failed." -ForegroundColor Red
    $ArchiveOutput
    exit 1
}

Write-Host "PASS: PostgreSQL backup archive is readable." -ForegroundColor Green

# 6. Display archive summary
$ArchiveOutput | Select-String "TOC Entries|dbname:|Dumped from database version"

Write-Host "`n===== VERIFICATION COMPLETED =====" -ForegroundColor Cyan
