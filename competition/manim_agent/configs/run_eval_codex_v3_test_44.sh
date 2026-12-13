#!/usr/bin/env bash
set -euo pipefail

# Frozen 36-case final test, matched base and v3 adapter. GPU execution untested.
test -f /outputs/codex-e2b-lora-v3/checkpoint-122/adapter_config.json

python /eval/evaluate.py \
  --model base \
  --base-revision 4adf15748de9e1a0097b6274cee9c15836c41c37 \
  --split test --seed 44 --max-new-tokens 3072 \
  --out /outputs/test-v3-base-44

python /eval/evaluate.py \
  --model /outputs/codex-e2b-lora-v3/checkpoint-122 \
  --base-revision 4adf15748de9e1a0097b6274cee9c15836c41c37 \
  --split test --seed 44 --max-new-tokens 3072 \
  --out /outputs/test-v3-checkpoint-122-44
