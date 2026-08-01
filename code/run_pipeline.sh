#!/bin/bash
# LDA -> NTR (chamber-aware) -> analysis for every preprocessed corpus.
# Concurrency-safe: atomic .claim dirs allow multiple runner instances;
# at most $MAXLDA temporal_lda processes run at once (default 2 x 14 threads).
cd ~/ALL_PARL
MAXLDA=${MAXLDA:-2}
THREADS=${THREADS:-14}
PRIORITY="RS UA HU PL TR GB AT GR SI HR CZ BG EE LV TR50 IL GRDEEP HK PSDE PSNZ"
ALL=$(ls corpora/*/documents.txt 2>/dev/null | sed "s|corpora/||;s|/documents.txt||")
ORDER=""
for c in $PRIORITY; do echo "$ALL" | grep -qx "$c" && ORDER="$ORDER $c"; done
for c in $ALL; do echo "$PRIORITY" | grep -qw "$c" || ORDER="$ORDER $c"; done
[ -n "$ORDER_REVERSE" ] && ORDER=$(echo $ORDER | tr " " "\n" | tac | tr "\n" " ")
for CC in $ORDER; do
  [ -s results/$CC/ntr.tsv.gz ] && continue
  mkdir -p results/$CC
  mkdir results/$CC/.claim 2>/dev/null || continue   # atomic claim
  if [ ! -s results/$CC/lda/theta.txt ]; then
    while [ "$(pgrep -fc temporal_lda_omp)" -ge "$MAXLDA" ]; do sleep 60; done
    echo "=== LDA $CC $(date)"
    mkdir -p results/$CC/lda
    OMP_NUM_THREADS=$THREADS ./code/temporal-lda/temporal_lda_omp \
      --docs corpora/$CC/documents.txt --vocab corpora/$CC/vocab.txt \
      --metadata corpora/$CC/metadata.txt --output results/$CC/lda \
      --K 100 --iterations 1000 --seed 42 --sigma 1.0 --optimize-interval 25 \
      --converge 1e-6 > logs/lda_$CC.log 2>&1 \
      || { echo "LDA FAIL $CC"; rmdir results/$CC/.claim; continue; }
  fi
  echo "=== NTR $CC $(date)"
  sed -E 's/\.u[0-9]+$//; s/^ParlaMint-[A-Z-]+_//; s/[0-9-]+//g' \
      corpora/$CC/speech_ids.txt > corpora/$CC/speech_groups.txt
  ./venv/bin/python code/ntr.py results/$CC/lda/theta.txt results/$CC/ntr.tsv.gz \
    --ids corpora/$CC/speech_ids.txt --groups corpora/$CC/speech_groups.txt \
    > logs/ntr_$CC.log 2>&1 || { echo "NTR FAIL $CC"; rmdir results/$CC/.claim; continue; }
  # day-window NTR (density-robust, multi-scale Gamma)
  [ -s corpora/$CC/speech_dates.txt ] || \
    grep -oE "[0-9]{4}-[0-9]{2}-[0-9]{2}" corpora/$CC/speech_ids.txt > corpora/$CC/speech_dates.txt
  ./venv/bin/python code/ntr_days.py results/$CC/lda/theta.txt \
    corpora/$CC/speech_ids.txt corpora/$CC/speech_dates.txt \
    results/$CC/ntr_days.tsv.gz --days 3,14,60 \
    --groups corpora/$CC/speech_groups.txt > logs/ntrdays_$CC.log 2>&1 \
    || echo "NTRDAYS FAIL $CC"
  echo "=== ANALYZE $CC $(date)"
  ./venv/bin/python code/analyze.py $CC > results/$CC/analysis_summary.txt 2>&1 \
    || echo "ANALYZE FAIL $CC"
  rmdir results/$CC/.claim
  echo "=== DONE $CC $(date)"
done
echo "PIPELINE SWEEP COMPLETE $(date)"
