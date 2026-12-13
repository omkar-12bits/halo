#!/usr/bin/env bash
set -euo pipefail

# Frozen 36-case final test, matched base and selected v2 adapter.
test -f /outputs/final-e2b-lora-v2/checkpoint-74/adapter_config.json

python /eval/evaluate.py \
  --model base \
  --base-revision 4adf15748de9e1a0097b6274cee9c15836c41c37 \
  --split test --seed 43 --max-new-tokens 3072 \
  --out /outputs/test-v2-base-43

python /eval/evaluate.py \
  --model /outputs/final-e2b-lora-v2/checkpoint-74 \
  --base-revision 4adf15748de9e1a0097b6274cee9c15836c41c37 \
  --split test --seed 43 --max-new-tokens 3072 \
  --out /outputs/test-v2-checkpoint-74-43
