
# Pulse PostgreSQL Automated Backup

$BackupFolder = "E:\cluster\backup"
$Container = "pulse-postgres"
$Database = "pulse_db"
$DBUser = "pulseuser"

# Create backup folder if missing
New-Item -ItemType Directory -Force -Path $BackupFolder | Out-Null

# Generate timestamp
$Timestamp = Get-Date -Format "yyyy-MM-dd_HH-mm-ss"

$BackupFile = "pulse_$Timestamp.dump"
$ContainerBackup = "/tmp/pulse_backup.dump"

Write-Host "Starting PostgreSQL backup....."

# Check PostgreSQL container
docker inspect -f "{{.State.Running}}" $Container

if ($LASTEXITCODE -ne 0) {
    throw "PostgreSQL container not found."
}

# Create backup inside container
docker exec $Container pg_dump -U $DBUser -d $Database -Fc -f $ContainerBackup

if ($LASTEXITCODE -ne 0) {
    throw "Database backup failed."
}

# Copy backup to Windows
docker cp "${Container}:${ContainerBackup}" "$BackupFolder\$BackupFile"

if ($LASTEXITCODE -ne 0) {
    throw "Backup copy failed."
}

# Remove temporary backup
docker exec $Container rm -f $ContainerBackup

# Retain only latest 7 days
Get-ChildItem $BackupFolder -Filter "pulse_*.dump" |
    Where-Object { $_.LastWriteTime -lt (Get-Date).AddDays(-7) } |
    Remove-Item -Force

Write-Host "Backup completed successfully!"
Write-Host "Backup location: $BackupFolder\$BackupFile"
