#!/bin/bash
#SBATCH --job-name=allparl-composition
#SBATCH --partition=preempt
#SBATCH --cpus-per-task=1
#SBATCH --mem=48G
#SBATCH --time=02:00:00
#SBATCH --requeue

set -euo pipefail

ALLPARL_ROOT=/project/community/sdedeo/ALL_PARL
COMPOSITION_OUT="$ALLPARL_ROOT/results_composition"
mkdir -p "$COMPOSITION_OUT/logs"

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

exec python3 "$ALLPARL_ROOT/code/composition_analysis.py" "$cc" \
    --base "$ALLPARL_ROOT" \
    --w "${ALLPARL_W:-36}" \
    --minlen "${ALLPARL_MINLEN:-50}" \
    --min-group "${ALLPARL_MIN_GROUP:-5}" \
    --outdir "$COMPOSITION_OUT"
