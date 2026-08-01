#!/bin/bash
cd ~/ALL_PARL
for CODE in TR50 IL HK GRDEEP PSDE PSNZ PSSE PSDK PSNL PSES PSCZ PSAT PSGB; do
  [ -s corpora/$CODE/documents.txt ] && continue
  if [ ! -s corpora/$CODE/speeches.tsv.gz ]; then
    echo "=== parse $CODE $(date +%T)"
    ./venv/bin/python code/parse_secondary.py $CODE > logs/parse_$CODE.log 2>&1 || { echo "PARSE FAIL $CODE"; tail -2 logs/parse_$CODE.log; continue; }
  fi
  echo "=== preprocess $CODE $(date +%T)"
  ./venv/bin/python code/preprocess.py $CODE >> logs/parse_$CODE.log 2>&1 || echo "PREPROC FAIL $CODE"
done
echo "SECONDARY PARSE DONE $(date)"
