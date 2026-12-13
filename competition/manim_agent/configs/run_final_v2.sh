#!/usr/bin/env bash
set -euo pipefail

python - <<'PY'
import importlib.util

print({"halo_origin": importlib.util.find_spec("halo").origin}, flush=True)
PY

exec python scripts/training/sft.py /configs/final-e2b-lora-v2.yaml
