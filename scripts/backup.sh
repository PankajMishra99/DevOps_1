#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd -- "$SCRIPT_DIR/.." && pwd)"
BACKUP_DIR="${BACKUP_DIR:-$PROJECT_ROOT/backup}"
TIMESTAMP="$(date -u +%Y-%m-%d_%H-%M-%S)"
BACKUP_FILE="$BACKUP_DIR/pulse_$TIMESTAMP.dump"

mkdir -p "$BACKUP_DIR"
if [[ -e "$BACKUP_FILE" ]]; then
    printf 'Backup already exists: %s\n' "$BACKUP_FILE" >&2
    exit 1
fi

TEMP_FILE="$(mktemp "$BACKUP_DIR/.pulse_$TIMESTAMP.XXXXXX")"
trap 'rm -f "$TEMP_FILE"' EXIT

if ! docker compose -f "$PROJECT_ROOT/docker-compose.yml" exec -T postgres \
    pg_dump -U pulseuser -d pulse_db -Fc > "$TEMP_FILE"; then
    printf 'PostgreSQL backup failed.\n' >&2
    exit 1
fi

mv -- "$TEMP_FILE" "$BACKUP_FILE"
trap - EXIT
printf 'Backup created: %s\n' "$BACKUP_FILE"