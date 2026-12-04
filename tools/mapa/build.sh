#!/usr/bin/env bash
# Builds only in the provided staging directory. Never publishes.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
export MAPA_ASSETS="$(realpath "$1")"
snapshot="$(realpath "$2")"
stage="$(realpath "$3")"
test -f "$stage/index.html"
tmp="$(mktemp -d)"
trap 'rm -rf -- "$tmp"' EXIT
python3 "$here/world.py" "$snapshot" "$tmp/world.html"
python3 "$here/states.py" --snapshot "$snapshot" --base "$tmp/world.html" --output "$tmp/map.html"
python3 "$here/stage.py" "$stage" "$tmp/map.html" "$snapshot"
