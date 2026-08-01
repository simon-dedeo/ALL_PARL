#!/bin/bash
D=~/ALL_PARL/corpora/secondary; mkdir -p $D; cd $D
# Israel: IsraParlTweet (Knesset speeches 1992-2023, CC BY 4.0)
mkdir -p israel_knesset
~/ALL_PARL/venv/bin/python -c "
from huggingface_hub import snapshot_download
snapshot_download(repo_id=\"guymorlan/IsraParlTweet\", repo_type=\"dataset\",
                  local_dir=\"israel_knesset/IsraParlTweet\",
                  allow_patterns=[\"*.csv*\",\"*.parquet\",\"*.json*\",\"*.md\",\"*.zip\",\"*.gz\"])
" && echo OK israel
# Turkey: TLR term 27 (unrestricted) + TBMM Watch 2023-2026
mkdir -p turkey_tlr
[ -s turkey_tlr/tbmm_term27.jsonl.gz ] || wget -q -O turkey_tlr/tbmm_term27.jsonl.gz "https://dataverse.harvard.edu/api/access/datafile/13731228" && echo OK tlr27
mkdir -p turkey_tbmmwatch
curl -s "https://zenodo.org/api/records/21505402" | python3 -c "import json,sys; d=json.load(sys.stdin); [print(f[\"links\"][\"self\"], f[\"key\"]) for f in d[\"files\"]]" > turkey_tbmmwatch/files.txt
while read url fn; do [ -s "turkey_tbmmwatch/$fn" ] || { wget -q -c -O "turkey_tbmmwatch/$fn" "$url" && echo OK $fn; }; done < turkey_tbmmwatch/files.txt
echo "GLOBAL2 DONE $(date)"
