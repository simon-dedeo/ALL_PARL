#!/bin/bash
#SBATCH --job-name=allparl-packed
#SBATCH --partition=preempt
#SBATCH --nodes=1
#SBATCH --cpus-per-task=168
#SBATCH --mem=320G
#SBATCH --time=24:00:00
#SBATCH --output=/project/community/sdedeo/ALL_PARL/logs/packed_%j.log
# All queued corpora run CONCURRENTLY inside ONE node (208 CPUs available),
# 24 threads each. Uses 1 of the 4-node QOS allowance, leaving room for other jobs.
set -x
BASE=/project/community/sdedeo/ALL_PARL
cd $BASE
THREADS=24

run_one() {
  CC=$1
  [ -s results/$CC/ntr.tsv.gz ] && return 0
  mkdir -p results/$CC/lda
  if [ ! -s results/$CC/lda/theta.txt ]; then
    OMP_NUM_THREADS=$THREADS ./code/temporal-lda/temporal_lda_omp \
      --docs corpora/$CC/documents.txt --vocab corpora/$CC/vocab.txt \
      --metadata corpora/$CC/metadata.txt --output results/$CC/lda \
      --K 100 --iterations 1000 --seed 42 --sigma 1.0 --optimize-interval 25 \
      --converge 1e-6 > logs/lda_$CC.log 2>&1 || { echo "LDA FAIL $CC"; return 1; }
  fi
  sed -E 's/\.u[0-9]+$//; s/^ParlaMint-[A-Z-]+_//; s/[0-9-]+//g' \
      corpora/$CC/speech_ids.txt > corpora/$CC/speech_groups.txt
  python3 code/ntr.py results/$CC/lda/theta.txt results/$CC/ntr.tsv.gz \
    --ids corpora/$CC/speech_ids.txt --groups corpora/$CC/speech_groups.txt \
    > logs/ntr_$CC.log 2>&1 || { echo "NTR FAIL $CC"; return 1; }
  if [ -s corpora/$CC/speech_dates.txt ]; then
    python3 code/ntr_days.py results/$CC/lda/theta.txt corpora/$CC/speech_ids.txt \
      corpora/$CC/speech_dates.txt results/$CC/ntr_days.tsv.gz --days 3,14,60 \
      --groups corpora/$CC/speech_groups.txt \
      > logs/ntrdays_$CC.log 2>&1 || echo "NTRDAYS FAIL $CC"
  fi
  gzip -f results/$CC/lda/beta.txt
  touch results/$CC/.orchard_done
  echo "ORCHARD DONE $CC $(date)"
}

while read CC; do
  [ -z "$CC" ] && continue
  run_one "$CC" &
done < corpora/QUEUE.txt
wait
echo "PACKED JOB COMPLETE $(date)"
