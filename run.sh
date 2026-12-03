#!/usr/bin/env bash
cd "$(dirname "$0")"
# Load .env so HOST / PORT (and the rest) can be configured in one place.
set -a
[ -f .env ] && . ./.env
set +a
# Binds localhost by default; put a reverse proxy / tunnel in front for public access.
# In a container (or when the proxy is on another host), set HOST=0.0.0.0.
exec python3 -m uvicorn app.main:app --host "${HOST:-127.0.0.1}" --port "${PORT:-18854}"
