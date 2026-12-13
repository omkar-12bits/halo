#!/usr/bin/env bash
set -euo pipefail

python /eval/evaluate.py \
  --model base \
  --base-revision 4adf15748de9e1a0097b6274cee9c15836c41c37 \
  --split dev --seed 42 --max-new-tokens 1536 \
  --out /outputs/dev-v1-base-42

python /eval/evaluate.py \
  --model /outputs/full-e2b-lora-v1/checkpoint-80 \
  --base-revision 4adf15748de9e1a0097b6274cee9c15836c41c37 \
  --split dev --seed 42 --max-new-tokens 1536 \
  --out /outputs/dev-v1-full-42
