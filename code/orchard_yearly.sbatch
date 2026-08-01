#!/bin/bash
#SBATCH --job-name=allparl-yearly
#SBATCH --partition=preempt
#SBATCH --cpus-per-task=1
#SBATCH --mem=48G
#SBATCH --time=08:00:00
#SBATCH --requeue

set -euo pipefail
ALLPARL_ROOT=/project/community/sdedeo/ALL_PARL
OUT="$ALLPARL_ROOT/results_yearly_v3"
mkdir -p "$OUT"
read -r -a codes <<< "${ALLPARL_CODES:?ALLPARL_CODES is required}"
cc=${codes[$SLURM_ARRAY_TASK_ID]}
exec python3 "$ALLPARL_ROOT/code/yearly_robust.py" "$cc" \
    --base "$ALLPARL_ROOT" --w 36 --minlen 50 --nperm 250 \
    --seed 20260801 --outdir "$OUT"
