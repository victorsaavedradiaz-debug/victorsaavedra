#!/usr/bin/env bash
# Public assets pinned to immutable source revisions; credentials never pass here.
set -euo pipefail
out="$1"; mkdir -p "$out"
natural="https://raw.githubusercontent.com/nvkelso/natural-earth-vector/ca96624a56bd078437bca8184e78163e5039ad19/geojson"
countries="https://raw.githubusercontent.com/mledoze/countries/5d15c0ff8c87ef2f1f8e944093522d4b2de2dd5b/countries.json"
flags="https://codeload.github.com/lipis/flag-icons/zip/4612960fd030e9e37648ec0f0cd19a663e27831e"
license="https://raw.githubusercontent.com/lipis/flag-icons/4612960fd030e9e37648ec0f0cd19a663e27831e/LICENSE"
get() { curl --fail --silent --show-error --location --proto '=https' --proto-redir '=https' --max-time 60 --retry 2 -o "$out/$2" "$1"; }
get "$natural/ne_110m_admin_0_countries.geojson" earth.geojson
get "$natural/ne_50m_admin_1_states_provinces_lakes.geojson" states-world.geojson
get "$countries" countries-reference.json
get "$flags" flags-all.zip
get "$license" flag-license.txt
