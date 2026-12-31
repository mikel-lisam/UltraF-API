#!/usr/bin/env sh
set -eu
if [ "$#" -eq 0 ]; then
    set -- ultraf run --host 0.0.0.0 --port 8000
fi
exec "$@"
