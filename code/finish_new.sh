#!/bin/bash
cd ~/ALL_PARL
# wait for harmonized files for the new long-span corpora, then era analysis + CIs
for CC in HK IL TR50; do
  for i in $(seq 1 120); do
    [ -s results/$CC/ntr_h50.tsv.gz ] && break
    [ -s results/$CC/lda/theta.txt ] || { sleep 120; continue; }
    pgrep -f "ntr_harmonized.py $CC" > /dev/null || \
      nice -n 15 ./venv/bin/python code/ntr_harmonized.py $CC --minlen 50 >> logs/harm_$CC.log 2>&1
    sleep 20
  done
done
nice -n 15 ./venv/bin/python code/era_harmonized.py > results/cross_country/era_harmonized_all.txt 2>&1
nice -n 15 ./venv/bin/python code/era_ci.py --boot 300 HK IL TR50 > results/cross_country/era_ci3.txt 2>&1
echo "NEW CORPORA DONE $(date)"
