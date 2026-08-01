#!/bin/bash
#SBATCH --job-name=allparl-selection
#SBATCH --partition=preempt
#SBATCH --cpus-per-task=1
#SBATCH --mem=8G
#SBATCH --time=02:00:00
#SBATCH --requeue

set -euo pipefail
ROOT=/project/community/sdedeo/ALL_PARL
exec python3 "$ROOT/code/selection_audit.py" \
  --base "$ROOT" --outdir "$ROOT/results_selection_audit"
