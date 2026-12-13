#!/usr/bin/env bash
set -euo pipefail

python /eval/evaluate.py \
  --model base \
  --base-revision 4adf15748de9e1a0097b6274cee9c15836c41c37 \
  --split dev --seed 42 --max-new-tokens 3072 \
  --out /outputs/dev-v2-base-42

python /eval/evaluate.py \
  --model /outputs/final-e2b-lora-v2/checkpoint-74 \
  --base-revision 4adf15748de9e1a0097b6274cee9c15836c41c37 \
  --split dev --seed 42 --max-new-tokens 3072 \
  --out /outputs/dev-v2-final-42
