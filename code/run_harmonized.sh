#!/bin/bash
cd ~/ALL_PARL
for CC in $(ls results/*/ntr.tsv.gz | sed "s|results/||;s|/ntr.tsv.gz||" | grep -v "\.v1"); do
  [ -s results/$CC/ntr_h50.tsv.gz ] && continue
  [ -s results/$CC/lda/theta.txt ] || continue
  echo "=== harmonized $CC $(date +%T)"
  nice -n 15 ./venv/bin/python code/ntr_harmonized.py $CC --minlen 50 2>&1 | tail -2
done
echo "HARMONIZED DONE $(date)"
