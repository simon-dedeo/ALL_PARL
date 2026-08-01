#!/bin/bash
#SBATCH --job-name=spkr-robust
#SBATCH --partition=preempt
#SBATCH --array=0-19
#SBATCH --cpus-per-task=2
#SBATCH --mem=24G
#SBATCH --time=12:00:00
#SBATCH --output=/project/community/sdedeo/ALL_PARL/logs/speaker_identity_robust_%A_%a.log
#SBATCH --requeue

set -euo pipefail
ROOT=/project/community/sdedeo/ALL_PARL
CODES=(HU PL RS TR UA)
TASK=${SLURM_ARRAY_TASK_ID}
CC=${CODES[$((TASK % 5))]}
DESIGN=$((TASK / 5))
case "$DESIGN" in
  0) WINDOW=12; TARGET=3; OUT=results/speaker_identity_robust ;;
  1) WINDOW=72; TARGET=3; OUT=results/speaker_identity_robust ;;
  2) WINDOW=36; TARGET=2; OUT=results/speaker_identity_robust_m2 ;;
  3) WINDOW=36; TARGET=5; OUT=results/speaker_identity_robust_m5 ;;
esac
export OPENBLAS_NUM_THREADS=2
export OMP_NUM_THREADS=2
export MKL_NUM_THREADS=2
mkdir -p "$ROOT/$OUT" "$ROOT/logs"
cd "$ROOT"
python3 code/speaker_identity.py "$CC" --base "$ROOT" --nperm 100 \
  --window "$WINDOW" --minimum-target "$TARGET" --outdir "$OUT" --hash-inputs
