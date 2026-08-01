#!/bin/bash
# Re-run idempotent process+pipeline sweeps until stopfile or 24h
cd ~/ALL_PARL
END=$((SECONDS + 86400))
while [ $SECONDS -lt $END ] && [ ! -f STOP ]; do
  ~/ALL_PARL/code/process_all_parlamint.sh >> logs/process_all.log 2>&1
  ~/ALL_PARL/code/run_pipeline.sh >> logs/pipeline.log 2>&1
  # done when every downloaded corpus has ntr + no wget still running
  NTGZ=$(ls corpora/parlamint50/ParlaMint-*.tgz 2>/dev/null | grep -v "5.0" | wc -l)
  NNTR=$(ls results/*/ntr.tsv.gz 2>/dev/null | wc -l)
  if [ "$NTGZ" -ge 29 ] && [ "$NNTR" -ge 29 ] && ! pgrep -f download_parlamint > /dev/null; then
    echo "MASTER LOOP: all complete $(date)"; break
  fi
  sleep 300
done
echo "MASTER LOOP EXIT $(date)"
