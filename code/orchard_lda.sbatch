#!/bin/bash
#SBATCH --job-name=allparl-lda
#SBATCH --partition=preempt
#SBATCH --cpus-per-task=24
#SBATCH --mem=64G
#SBATCH --time=12:00:00
#SBATCH --output=/project/community/sdedeo/ALL_PARL/logs/lda_%A_%a.log
# Array job: one corpus per task. Corpus codes read from corpora/QUEUE.txt (1 per line).
# Runs temporal LDA -> NTR (chamber-grouped) -> day-window NTR. Resumable/idempotent.
set -x
BASE=/project/community/sdedeo/ALL_PARL
CC=$(sed -n "$((SLURM_ARRAY_TASK_ID + 1))p" $BASE/corpora/QUEUE.txt)
[ -z "$CC" ] && exit 0
cd $BASE
mkdir -p results/$CC/lda

if [ ! -s results/$CC/lda/theta.txt ]; then
  OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK ./code/temporal-lda/temporal_lda_omp \
    --docs corpora/$CC/documents.txt --vocab corpora/$CC/vocab.txt \
    --metadata corpora/$CC/metadata.txt --output results/$CC/lda \
    --K 100 --iterations 1000 --seed 42 --sigma 1.0 --optimize-interval 25 \
    --converge 1e-6 || exit 1
fi

sed -E 's/\.u[0-9]+$//; s/^ParlaMint-[A-Z-]+_//; s/[0-9-]+//g' \
    corpora/$CC/speech_ids.txt > corpora/$CC/speech_groups.txt
python3 code/ntr.py results/$CC/lda/theta.txt results/$CC/ntr.tsv.gz \
  --ids corpora/$CC/speech_ids.txt --groups corpora/$CC/speech_groups.txt
[ -s corpora/$CC/speech_dates.txt ] && \
python3 code/ntr_days.py results/$CC/lda/theta.txt corpora/$CC/speech_ids.txt \
  corpora/$CC/speech_dates.txt results/$CC/ntr_days.tsv.gz --days 3,14,60 \
  --groups corpora/$CC/speech_groups.txt
# keep beta (topic-word) for interpretation; theta is huge, leave on /project
gzip -f results/$CC/lda/beta.txt
touch results/$CC/.orchard_done
echo "ORCHARD DONE $CC"
