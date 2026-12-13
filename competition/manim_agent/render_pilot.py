"""Render each local SFT answer and record first-pass render outcomes."""

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("output", nargs="?", type=Path, default=Path("/tmp/halo-manim-pilot-render"))
    parser.add_argument("--dataset", type=Path, default=ROOT / "data/pilot/pilot_sft.jsonl")
    parser.add_argument("--metadata", type=Path, default=ROOT / "data/pilot/pilot_metadata.jsonl")
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    rows = [json.loads(line) for line in args.dataset.read_text().splitlines()]
    metadata = [json.loads(line) for line in args.metadata.read_text().splitlines()]
    clean_env = {key: value for key, value in os.environ.items() if not any(secret in key.upper() for secret in ("TOKEN", "KEY", "SECRET", "PASSWORD"))}
    results = []
    for row, info in zip(rows, metadata, strict=True):
        case_id = info["case_id"]
        script = output / f"{case_id}.py"
        script.write_text(row["messages"][-1]["content"])
        start = time.monotonic()
        try:
            run = subprocess.run(
                ["manim", "-ql", "--renderer=cairo", "--media_dir", str(output / "media" / case_id), str(script), "Main"],
                env=clean_env,
                capture_output=True,
                text=True,
                timeout=120,
            )
            videos = list((output / "media" / case_id).rglob("Main.mp4"))
            result = {"case_id": case_id, "rendered": run.returncode == 0 and len(videos) == 1, "local_runtime_seconds": round(time.monotonic() - start, 2)}
            if result["rendered"]:
                result["video"] = str(videos[0])
            else:
                result["error_tail"] = run.stderr[-1200:]
        except subprocess.TimeoutExpired:
            result = {"case_id": case_id, "rendered": False, "timeout_seconds": 120}
        results.append(result)
        sys.stdout.write(json.dumps(result) + "\n")
        sys.stdout.flush()
    (output / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    return 0 if all(row["rendered"] for row in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
