#!/usr/bin/env bash
# The initial CMake configure downloads cards.dat and MENUS.TXT.
set -euo pipefail
assets=${1:?Expected asset directory}
work=${2:?Expected build directory}
python_bin=${PYTHON:-python3}
mkdir -p "$work/printing-data"
bulk="$work/printing-data/default-cards.jsonl.gz"
if [[ ! -s "$bulk" ]]; then
  url=$(curl -fsS --retry 3 -A ShandalarSDL/1.0 -H "Accept: application/json" \
    https://api.scryfall.com/bulk-data/default-cards |
    "$python_bin" -c 'import json,sys; print(json.load(sys.stdin)["jsonl_download_uri"])')
  [[ "$url" == https://data.scryfall.io/default-cards/*.jsonl.gz ]]
  curl -fsS --retry 3 -A ShandalarSDL/1.0 "$url" -o "$bulk.part"
  mv "$bulk.part" "$bulk"
fi
"$python_bin" tools/import_printings.py "$assets/cards.dat" "$bulk" tools/printing_ids.json \
  "$work/printing-data" --frozen --require-complete
cp "$work/printing-data/printing-art.tsv" "$work/printing-data/printing-order.tsv" "$assets/"
