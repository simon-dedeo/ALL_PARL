#!/bin/bash
D=~/ALL_PARL/corpora/secondary; mkdir -p $D; cd $D
zget() { # zget <zenodo_record> <destdir> [filter]
  mkdir -p $2
  curl -s "https://zenodo.org/api/records/$1" | python3 -c "
import json,sys
d=json.load(sys.stdin)
for f in d.get(\"files\",[]): print(f[\"links\"][\"self\"], f[\"key\"])" > $2/files.txt
  while read url fn; do
    case "$fn" in *$3*) ;; *) [ -n "$3" ] && continue;; esac
    [ -s "$2/$fn" ] && continue
    echo "=== $2/$fn"; wget -q -c -O "$2/$fn" "$url" && echo OK $2/$fn
  done < $2/files.txt
}
zget 21529855 turkey_tbmm          # Demirtas TBMM 1950-2023 parquet
zget 6521795 serbia_srbcorp        # SRBCorp 1997-2020 RDS
zget 8121950 australia_hor         # Katz & Alexander AUS HoR 1998-2022
zget 14012169 russia_duma          # Comai Duma 1994-2023 csv.gz
# LiPaD Canada (may be Cloudflare-blocked)
mkdir -p canada_lipad
[ -s canada_lipad/lipadcsv-1.1.0.tar.bz2 ] || wget -q -c --user-agent="Mozilla/5.0" -O canada_lipad/lipadcsv-1.1.0.tar.bz2 "https://www.lipad.ca/media/lipadcsv-1.1.0.tar.bz2" && echo OK lipad || echo FAIL lipad
# Ukraine official stenograms registry (convocations I-IX)
mkdir -p ukraine_rada
wget -q -O ukraine_rada/stenogram_registry.json "https://data.rada.gov.ua/ogd/zal/stenogram/list.json" 2>/dev/null || \
wget -q -O ukraine_rada/stenogram_index.html "https://data.rada.gov.ua/ogd/zal/stenogram/" && echo OK rada-index
echo "GLOBAL DONE $(date)"
