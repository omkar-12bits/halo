#!/usr/bin/env bash
set -euo pipefail

# Matched 12-case development comparison, seed 42. GPU execution untested.
test -f /outputs/codex-e2b-lora-v3/checkpoint-122/adapter_config.json

python /eval/evaluate.py \
  --model base \
  --base-revision 4adf15748de9e1a0097b6274cee9c15836c41c37 \
  --split dev --seed 42 --max-new-tokens 3072 \
  --out /outputs/dev-v3-base-42

python /eval/evaluate.py \
  --model /outputs/codex-e2b-lora-v3/checkpoint-122 \
  --base-revision 4adf15748de9e1a0097b6274cee9c15836c41c37 \
  --split dev --seed 42 --max-new-tokens 3072 \
  --out /outputs/dev-v3-checkpoint-122-42
