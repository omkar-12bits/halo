#!/usr/bin/env bash
set -euo pipefail

# Untested GPU pilot: same dev creations, seed, decoding and pinned base revision on both sides.
python /eval/evaluate.py \
  --model base \
  --base-revision 4adf15748de9e1a0097b6274cee9c15836c41c37 \
  --split dev --mode create --seed 42 --max-new-tokens 3072 \
  --creation-repetition-penalty 1.15 \
  --out /outputs/dev-creation-penalty-base-42

python /eval/evaluate.py \
  --model /outputs/final-e2b-lora-v2/checkpoint-74 \
  --base-revision 4adf15748de9e1a0097b6274cee9c15836c41c37 \
  --split dev --mode create --seed 42 --max-new-tokens 3072 \
  --creation-repetition-penalty 1.15 \
  --out /outputs/dev-creation-penalty-final-42
