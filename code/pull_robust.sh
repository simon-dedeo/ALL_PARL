#!/bin/bash
export PATH=$PATH:~/google-cloud-sdk/bin
RB=/project/community/sdedeo/ALL_PARL
SSH="gcloud compute ssh orchard-login-001 --zone us-central1-c --tunnel-through-iap --command"
until $SSH "squeue -u \$USER -n allparl-krobust -h | wc -l" 2>/dev/null | tr -d "\r" | grep -q "^0"; do sleep 300; done
mkdir -p ~/ALL_PARL/results_robust
for TAG in $($SSH "ls -d $RB/results_robust/*/ 2>/dev/null | xargs -n1 basename" 2>/dev/null | tr -d "\r" | grep -E "^[A-Z]"); do
  mkdir -p ~/ALL_PARL/results_robust/$TAG
  gcloud compute scp --zone us-central1-c --tunnel-through-iap \
    orchard-login-001:$RB/results_robust/$TAG/ntr_h50.tsv.gz ~/ALL_PARL/results_robust/$TAG/ 2>/dev/null && echo "pulled $TAG"
done
~/ALL_PARL/venv/bin/python ~/ALL_PARL/code/check_krobust.py > ~/ALL_PARL/results/cross_country/krobust.txt 2>&1
echo "ROBUST PULL DONE"
