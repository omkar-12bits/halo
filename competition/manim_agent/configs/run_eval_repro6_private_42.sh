#!/usr/bin/env bash
set -euo pipefail

# Private selector and source-score smoke test; six frozen cases, one matched seed.
test -f /outputs/final-e2b-lora-v2/checkpoint-74/adapter_config.json
test -f /eval/data/repro6_case_list.json

python /eval/evaluate.py \
  --model base \
  --base-revision 4adf15748de9e1a0097b6274cee9c15836c41c37 \
  --split test --case-list /eval/data/repro6_case_list.json \
  --seed 42 --max-new-tokens 3072 \
  --out /outputs/repro6-private-base-42

python /eval/evaluate.py \
  --model /outputs/final-e2b-lora-v2/checkpoint-74 \
  --base-revision 4adf15748de9e1a0097b6274cee9c15836c41c37 \
  --split test --case-list /eval/data/repro6_case_list.json \
  --seed 42 --max-new-tokens 3072 \
  --out /outputs/repro6-private-checkpoint-74-42
