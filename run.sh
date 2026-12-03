#!/usr/bin/env bash
cd "$(dirname "$0")"
set -a
[ -f .env ] && . ./.env
set +a
exec python3 -m uvicorn app.main:app --host "${HOST:-127.0.0.1}" --port "${PORT:-18854}"
