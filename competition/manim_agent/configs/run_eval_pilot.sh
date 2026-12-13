#!/usr/bin/env bash
set -euo pipefail

python /eval/evaluate.py \
  --model base \
  --base-revision 4adf15748de9e1a0097b6274cee9c15836c41c37 \
  --split dev --seed 42 --limit 2 --max-new-tokens 1536 \
  --out /outputs/base-dev-pilot-42

python /eval/evaluate.py \
  --model /outputs/pilot-e2b-lora/checkpoint-2 \
  --base-revision 4adf15748de9e1a0097b6274cee9c15836c41c37 \
  --split dev --seed 42 --limit 2 --max-new-tokens 1536 \
  --out /outputs/adapter-dev-pilot-42
