#!/bin/bash
#SBATCH --job-name=allparl-cognition
#SBATCH --partition=preempt
#SBATCH --cpus-per-task=1
#SBATCH --mem=48G
#SBATCH --time=12:00:00
#SBATCH --requeue

set -euo pipefail

ALLPARL_ROOT=/project/community/sdedeo/ALL_PARL
OUTDIR="${ALLPARL_OUTDIR:-$ALLPARL_ROOT/results_comparative_cognition}"
mkdir -p "$OUTDIR/logs"

if [[ -z "${ALLPARL_CODES:-}" ]]; then
    echo "ALLPARL_CODES is required" >&2
    exit 2
fi
read -r -a codes <<< "$ALLPARL_CODES"
if (( SLURM_ARRAY_TASK_ID >= ${#codes[@]} )); then
    echo "array index exceeds corpus list" >&2
    exit 2
fi
cc=${codes[$SLURM_ARRAY_TASK_ID]}

exec python3 "$ALLPARL_ROOT/code/comparative_cognition.py" "$cc" \
    --base "$ALLPARL_ROOT" \
    --window 36 \
    --minlen 50 \
    --nperm 500 \
    --nperm-dayblocks 250 \
    --seed 20260801 \
    --outdir "$OUTDIR" \
    --hash-inputs
