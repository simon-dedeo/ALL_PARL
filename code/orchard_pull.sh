#!/bin/bash
# Pull finished ORCHARD results (small files only) back to constantinople.
export PATH=$PATH:~/google-cloud-sdk/bin
RB=/project/community/sdedeo/ALL_PARL
SSH="gcloud compute ssh orchard-login-001 --zone us-central1-c --tunnel-through-iap --command"
while true; do
  DONE=$($SSH "ls -d $RB/results/*/.orchard_done 2>/dev/null | sed \"s|$RB/results/||;s|/.orchard_done||\"" 2>/dev/null | tr -d "\r" | grep -E "^[A-Z]" )
  for CC in $DONE; do
    [ -s ~/ALL_PARL/results/$CC/ntr.tsv.gz ] && continue
    mkdir -p ~/ALL_PARL/results/$CC/lda
    echo "=== pulling $CC $(date +%T)"
    gcloud compute scp --zone us-central1-c --tunnel-through-iap \
      orchard-login-001:$RB/results/$CC/ntr.tsv.gz ~/ALL_PARL/results/$CC/ 2>/dev/null
    gcloud compute scp --zone us-central1-c --tunnel-through-iap \
      orchard-login-001:$RB/results/$CC/ntr_days.tsv.gz ~/ALL_PARL/results/$CC/ 2>/dev/null
    gcloud compute scp --zone us-central1-c --tunnel-through-iap \
      orchard-login-001:$RB/results/$CC/lda/beta.txt.gz ~/ALL_PARL/results/$CC/lda/ 2>/dev/null
    [ -s ~/ALL_PARL/results/$CC/ntr.tsv.gz ] && \
      ~/ALL_PARL/venv/bin/python ~/ALL_PARL/code/analyze.py $CC \
        > ~/ALL_PARL/results/$CC/analysis_summary.txt 2>&1 && echo "ANALYZED $CC"
  done
  $SSH "squeue -u \$USER -n allparl-packed -h 2>/dev/null | wc -l" 2>/dev/null | grep -q "^0" && \
    { echo "ORCHARD JOB FINISHED $(date)"; break; }
  sleep 600
done
