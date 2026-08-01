#!/bin/bash
# HK LegCo, Ukraine Rada_Trees 1990-2024, Kosovo, UN General Debate + UNSC
D=$HOME/ALL_PARL/corpora/secondary
mkdir -p $D; cd $D
hfget() {
  mkdir -p "$2"
  $HOME/ALL_PARL/venv/bin/python - "$1" "$2" << "PYEOF"
import sys
from huggingface_hub import snapshot_download
snapshot_download(repo_id=sys.argv[1], repo_type="dataset", local_dir=sys.argv[2],
                  allow_patterns=["*.parquet","*.csv*","*.json*","*.txt*","*.md","*.gz","*.zip"])
PYEOF
  [ $? -eq 0 ] && echo "OK $2"
}
hfget Swithord/hong-kong-legco-hansard hongkong_legco
hfget uacorpus/Rada_Trees ukraine_rada_trees
hfget Kushtrim/Kosovo-Parliament-Transcriptions kosovo
for PID in 0TJX8Y KGVSYH; do
  DIR=un_$PID
  mkdir -p $DIR
  curl -s "https://dataverse.harvard.edu/api/datasets/:persistentId/?persistentId=doi:10.7910/DVN/$PID" \
   | python3 -c 'import json,sys; d=json.load(sys.stdin); [print(f["dataFile"]["id"], f["dataFile"]["filename"]) for f in d["data"]["latestVersion"]["files"]]' > $DIR/files.txt
  while read id fn; do
    [ -s "$DIR/$fn" ] || { wget -q -c -O "$DIR/$fn" "https://dataverse.harvard.edu/api/access/datafile/$id" && echo "OK $DIR/$fn"; }
  done < $DIR/files.txt
done
echo "GLOBAL3 DONE $(date)"
