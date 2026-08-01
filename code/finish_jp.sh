#!/bin/bash
cd ~/ALL_PARL
until ! pgrep -f harvest_kokkai.py > /dev/null; do sleep 300; done
grep -q "Traceback" logs/harvest_kokkai.log && echo "JP harvest had errors, continuing anyway"
./venv/bin/python code/parse_secondary.py JP >> logs/parse_JP.log 2>&1 && \
./venv/bin/python code/preprocess.py JP >> logs/parse_JP.log 2>&1 && echo "JP READY $(date)"
