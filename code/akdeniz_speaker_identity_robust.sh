#!/bin/bash
# Run alongside the single-core GB robustness sequence: 3 + 1 = 4 cores max.
set -euo pipefail
ROOT=/home/simon/ALL_PARL
cd "$ROOT"
mkdir -p tmp/speaker_identity_robust_logs \
  results/speaker_identity_robust \
  results/speaker_identity_robust_m2 \
  results/speaker_identity_robust_m5
{
  for cc in HU PL RS TR UA; do
    printf '%s 12 3 results/speaker_identity_robust\n' "$cc"
    printf '%s 72 3 results/speaker_identity_robust\n' "$cc"
    printf '%s 36 2 results/speaker_identity_robust_m2\n' "$cc"
    printf '%s 36 5 results/speaker_identity_robust_m5\n' "$cc"
  done
} | xargs -P 3 -n 4 bash -c '
  cc="$1"; window="$2"; target="$3"; out="$4"
  tag="${cc}_w${window}_m${target}"
  nice -n 10 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    python code/speaker_identity.py "$cc" --base . --nperm 100 \
      --window "$window" --minimum-target "$target" --outdir "$out" \
      --hash-inputs > "tmp/speaker_identity_robust_logs/${tag}.log" 2>&1
' bash
