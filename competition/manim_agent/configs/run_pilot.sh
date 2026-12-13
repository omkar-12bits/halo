#!/usr/bin/env bash
set -euo pipefail

python - <<'PY'
import importlib.util
import shutil

print({"halo_origin": importlib.util.find_spec("halo").origin,
       "manim_importable": importlib.util.find_spec("manim") is not None,
       "ffmpeg": shutil.which("ffmpeg"),
       "cairo_importable": importlib.util.find_spec("cairo") is not None}, flush=True)
PY

exec python scripts/training/sft.py /configs/pilot-e2b-lora.yaml
