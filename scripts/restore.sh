#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 2 || "$2" != "--yes" ]]; then
    printf 'Usage: %s <backup-file> --yes\n' "$0" >&2
    printf 'Restore replaces matching objects in the configured PostgreSQL database.\n' >&2
    exit 2
fi

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd -- "$SCRIPT_DIR/.." && pwd)"
BACKUP_FILE="$1"

if [[ ! -f "$BACKUP_FILE" ]]; then
    printf 'Backup file not found: %s\n' "$BACKUP_FILE" >&2
    exit 1
fi

COMPOSE_FILE="$PROJECT_ROOT/docker-compose.yml"
if ! docker compose -f "$COMPOSE_FILE" exec -T postgres pg_restore --list \
    < "$BACKUP_FILE" > /dev/null; then
    printf 'Backup file is not a readable PostgreSQL custom-format dump.\n' >&2
    exit 1
fi

docker compose -f "$COMPOSE_FILE" exec -T postgres pg_restore \
    --clean --if-exists --no-owner --no-acl --exit-on-error --single-transaction \
    -U pulseuser -d pulse_db < "$BACKUP_FILE"

printf 'Database restore completed from: %s\n' "$BACKUP_FILE"