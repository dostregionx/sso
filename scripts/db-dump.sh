#!/usr/bin/env bash
# Dumps the sso (Authentik) database to /srv/sso/backups/ for the nightly restic job.
# Keeps the last 14 dumps. Run as root (cron or the backup preparation script).
set -euo pipefail

cd "$(dirname "$0")/.."
DIR=backups
KEEP=14
mkdir -p "$DIR"
chmod 700 "$DIR"

STAMP=$(date +%Y%m%d-%H%M)
OUT="$DIR/sso-db-$STAMP.sql.gz"
TMP="$OUT.part"

# pg_dump runs inside the database container; nothing leaves the Compose network.
docker compose exec -T postgresql sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" --clean --if-exists' \
  | gzip -9 > "$TMP"

# A dump smaller than 1 KB means pg_dump failed.
if [ "$(stat -c %s "$TMP")" -lt 1024 ]; then
  rm -f "$TMP"
  echo "sso db-dump: dump too small, keeping previous dumps" >&2
  exit 1
fi
mv "$TMP" "$OUT"
chmod 600 "$OUT"

ls -1t "$DIR"/sso-db-*.sql.gz | tail -n +$((KEEP + 1)) | xargs -r rm -f
echo "Saved $OUT ($(du -h "$OUT" | cut -f1))"
