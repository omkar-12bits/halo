"""Render fresh GPU generations locally after the source contract check."""

import argparse
import json
import os
import re
import subprocess
import time
from pathlib import Path

from source_checks import source_contract


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--generations", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    rows = [json.loads(line) for line in args.generations.read_text().splitlines()]
    clean_env = {key: value for key, value in os.environ.items() if not any(secret in key.upper() for secret in ("TOKEN", "KEY", "SECRET", "PASSWORD"))}
    results = []
    for index, row in enumerate(rows):
        case_id = row["case_id"]
        if re.fullmatch(r"[a-z0-9_]+", case_id) is None:
            raise ValueError(f"Unsafe case ID at row {index}")
        source = row["source"]
        check = source_contract(source)
        result = {"case_id": case_id, "seed": row["seed"], "source_contract": check, "rendered": False}
        if not check["pass"]:
            result["reason"] = "Source contract failed; no render attempted"
        else:
            script = args.out / f"{index:03d}_{case_id}.py"
            script.write_text(source)
            start = time.monotonic()
            try:
                run = subprocess.run(
                    ["manim", "-ql", "--renderer=cairo", "--media_dir", str(args.out / "media" / case_id), str(script), "Main"],
                    env=clean_env,
                    capture_output=True,
                    text=True,
                    timeout=120,
                )
                videos = list((args.out / "media" / case_id).rglob("Main.mp4"))
                result["rendered"] = run.returncode == 0 and len(videos) == 1
                result["local_render_seconds"] = round(time.monotonic() - start, 3)
                if result["rendered"]:
                    result["video"] = str(videos[0])
                else:
                    result["reason"] = run.stderr[-800:]
            except subprocess.TimeoutExpired:
                result["reason"] = "Local render timed out at 120 seconds"
        results.append(result)
        print(json.dumps(result))  # noqa: T201
    summary = {"environment": "local macOS Manim Community 0.22.1; not the official Halo image", "attempted": len(results), "source_contract_passed": sum(r["source_contract"]["pass"] for r in results), "rendered": sum(r["rendered"] for r in results), "records": results}
    (args.out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
