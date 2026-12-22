#!/usr/bin/env bash
# Read-only Instamart catalogue pull for the Bulk Buy stress test.
# Calls search_products (readOnlyHint=true) once per query, sequentially, 2 s apart.
# Usage: bash pull_instamart.sh <addressId> <outdir>
set -u
ADDR="$1"; OUT="$2"; ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
QUERIES=(maggi "yippee noodles" "cup noodles" "parle g" "good day biscuit" oreo "dark fantasy" "lays chips" kurkure "haldiram bhujia" "coca cola" "real fruit juice" "red bull" "nescafe coffee" "tata tea" "kelloggs cornflakes" oats "peanut butter" "bread" eggs "amul butter" "dettol soap" "dove soap" "colgate toothpaste" "head and shoulders shampoo" "surf excel" "tissue paper" "good knight" "maggi masala" "instant poha" "mtr ready to eat" "britannia cake" "bisleri water" "pringles" "hide and seek")
for q in "${QUERIES[@]}"; do
  f="$OUT/$(echo "$q" | tr ' ' '-').json"
  python3 "$ROOT/swiggy-mcp/swiggy.py" call instamart search_products "{\"addressId\":\"$ADDR\",\"query\":\"$q\"}" > "$f" 2>"$f.err" || echo "FAIL $q"
  [ -s "$f.err" ] || rm -f "$f.err"
  sleep 2
done
date -u +"%Y-%m-%dT%H:%M:%SZ" > "$OUT/_pulled_at.txt"
