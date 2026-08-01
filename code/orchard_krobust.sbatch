#!/bin/bash
#SBATCH --job-name=allparl-krobust
#SBATCH --partition=preempt
#SBATCH --nodes=1
#SBATCH --cpus-per-task=150
#SBATCH --mem=300G
#SBATCH --time=24:00:00
#SBATCH --output=/project/community/sdedeo/ALL_PARL/logs/krobust_%j.log
# Robustness: does the era ordering of Gamma survive different topic counts and seeds?
# Runs GRDEEP (flagship declining case) and HR at K=50/200 and a second seed at K=100.
set -x
BASE=/project/community/sdedeo/ALL_PARL
cd $BASE

run_variant() {
  CC=$1; K=$2; SEED=$3
  TAG="${CC}_K${K}_s${SEED}"
  OUT=results_robust/$TAG
  [ -s $OUT/ntr_h50.tsv.gz ] && return 0
  mkdir -p $OUT/lda
  if [ ! -s $OUT/lda/theta.txt ]; then
    OMP_NUM_THREADS=24 ./code/temporal-lda/temporal_lda_omp \
      --docs corpora/$CC/documents.txt --vocab corpora/$CC/vocab.txt \
      --metadata corpora/$CC/metadata.txt --output $OUT/lda \
      --K $K --iterations 1000 --seed $SEED --sigma 1.0 --optimize-interval 25 \
      --converge 1e-6 > logs/lda_$TAG.log 2>&1 || { echo "FAIL $TAG"; return 1; }
  fi
  # harmonized NTR: keep speeches with >=50 in-vocab tokens
  python3 - "$CC" "$OUT" << 'PYEOF'
import sys, gzip, numpy as np
sys.path.insert(0, "/project/community/sdedeo/ALL_PARL/code")
from ntr import load_theta, ntr
cc, out = sys.argv[1], sys.argv[2]
B = "/project/community/sdedeo/ALL_PARL"
lens = np.array([int(l.split(" ", 2)[1]) for l in open(f"{B}/corpora/{cc}/documents.txt")])
ids = np.array([l.strip() for l in open(f"{B}/corpora/{cc}/speech_ids.txt")])
th = load_theta(f"{out}/lda/theta.txt")
keep = lens >= 50
th, ids = th[keep], ids[keep]
res = ntr(th, [36])
N, T = res[36]
with gzip.open(f"{out}/ntr_h50.tsv.gz", "wt") as f:
    f.write("ID\tN36\tT36\tR36\n")
    for i in range(len(ids)):
        f.write(f"{ids[i]}\t{N[i]:.6f}\t{T[i]:.6f}\t{N[i]-T[i]:.6f}\n")
print("wrote", out)
PYEOF
  echo "ROBUST DONE $TAG"
}

for V in "GRDEEP 50 42" "GRDEEP 200 42" "GRDEEP 100 777" "HR 50 42" "HR 200 42"; do
  set -- $V
  run_variant $1 $2 $3 &
done
wait
echo "KROBUST COMPLETE $(date)"
