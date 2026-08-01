#!/bin/bash
#SBATCH --job-name=allparl-robust-v31
#SBATCH --partition=preempt
#SBATCH --cpus-per-task=1
#SBATCH --mem=48G
#SBATCH --time=12:00:00
#SBATCH --requeue

set -euo pipefail

ALLPARL_ROOT=/project/community/sdedeo/ALL_PARL
ROBUST_OUT="${ALLPARL_OUTDIR:-$ALLPARL_ROOT/results_robust_v31}"
mkdir -p "$ROBUST_OUT/logs"

if [[ -z "${ALLPARL_CODES:-}" ]]; then
    echo "ALLPARL_CODES is required (space-separated corpus codes)" >&2
    exit 2
fi
read -r -a codes <<< "$ALLPARL_CODES"
if (( SLURM_ARRAY_TASK_ID >= ${#codes[@]} )); then
    echo "array index $SLURM_ARRAY_TASK_ID exceeds ${#codes[@]} codes" >&2
    exit 2
fi
cc=${codes[$SLURM_ARRAY_TASK_ID]}

extra=()
if [[ -n "${ALLPARL_CHAMBER:-}" ]]; then
    extra+=(--chamber "$ALLPARL_CHAMBER")
fi

exec python3 "$ALLPARL_ROOT/code/research_robust_v31.py" "$cc" \
    --base "$ALLPARL_ROOT" \
    --w "${ALLPARL_W:-36}" \
    --minlen "${ALLPARL_MINLEN:-50}" \
    --blocklen "${ALLPARL_BLOCKLEN:-720}" \
    --nperm "${ALLPARL_NPERM:-1000}" \
    --nperm-dayblocks "${ALLPARL_NPERM_DAYBLOCKS:-500}" \
    --nboot "${ALLPARL_NBOOT:-500}" \
    --seed "${ALLPARL_SEED:-20260801}" \
    --outdir "$ROBUST_OUT" \
    --hash-inputs "${extra[@]}"
