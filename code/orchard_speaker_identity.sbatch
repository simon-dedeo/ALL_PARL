#!/bin/bash
#SBATCH --job-name=spkr-ident
#SBATCH --partition=preempt
#SBATCH --array=0-5
#SBATCH --cpus-per-task=2
#SBATCH --mem=24G
#SBATCH --time=12:00:00
#SBATCH --output=/project/community/sdedeo/ALL_PARL/logs/speaker_identity_%A_%a.log
#SBATCH --requeue

set -euo pipefail
ROOT=/project/community/sdedeo/ALL_PARL
CODES=(HR HU PL RS TR UA)
CC=${CODES[$SLURM_ARRAY_TASK_ID]}
export OPENBLAS_NUM_THREADS=2
export OMP_NUM_THREADS=2
export MKL_NUM_THREADS=2
mkdir -p "$ROOT/results/speaker_identity" "$ROOT/logs"
cd "$ROOT"
python3 code/speaker_identity.py "$CC" --base "$ROOT" --nperm 200 \
  --outdir results/speaker_identity --hash-inputs
