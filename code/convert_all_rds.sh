#!/bin/bash
cd ~/ALL_PARL/corpora/secondary/parlspeech
for F in Corp_*.rds; do
  OUT="${F%.rds}.csv.gz"
  [ -s "$OUT" ] && continue
  echo "=== $F $(date +%T)"
  Rscript ~/ALL_PARL/code/convert_rds.R "$F" "$OUT" || echo "RDS FAIL $F"
done
echo "RDS CONVERT DONE $(date)"
