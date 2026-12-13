"""Build timestamped before-and-after OpenRouter requests without sending them."""

import argparse
import base64
import hashlib
import json
import os
import subprocess
from pathlib import Path

from dry_run_requests import frame_png
from prepare_full import EDIT_SPECS

ROOT = Path(__file__).resolve().parent
FRACTIONS = (0.10, 0.25, 0.40, 0.60, 0.75, 0.90)


def duration(video: Path) -> float:
    run = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(video)],
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
    )
    return float(run.stdout.strip())


def fixture_video(name: str, output: Path) -> Path:
    media = output / "fixture_media" / name
    videos = list(media.rglob("Main.mp4"))
    if videos:
        return videos[0]
    env = {key: value for key, value in os.environ.items() if not any(secret in key.upper() for secret in ("TOKEN", "KEY", "SECRET", "PASSWORD"))}
    run = subprocess.run(
        ["manim", "-ql", "--renderer=cairo", "--media_dir", str(media), str(ROOT / "fixtures" / f"{name}.py"), "Main"],
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )
    videos = list(media.rglob("Main.mp4"))
    if run.returncode or len(videos) != 1:
        raise RuntimeError(f"Starting fixture did not render: {name}: {run.stderr[-400:]}")
    return videos[0]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--render-root", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    records = []
    for case_id, fixture, brief, _, _ in EDIT_SPECS:
        family = fixture.removesuffix(".py")
        before = fixture_video(family, args.out)
        candidates = list((args.render_root / "media" / case_id).rglob("Main.mp4"))
        if len(candidates) != 1:
            raise ValueError(f"Expected one candidate video for {case_id}")
        after = candidates[0]
        content = [{"type": "text", "text": (
            "Judge the visible edit. Edit request: " + brief + "\nCompare the BEFORE and AFTER frames at labeled times. "
            "Return JSON with requirements named requested_change and preservation, each with verdict pass/fail/uncertain "
            "and specific frame-based evidence, plus overall_verdict. Pass only when the requested change is visible "
            "and visible objects, labels, positions, colors, timing and motion not requested to change remain preserved. "
            "If sampled frames cannot establish a requirement, say uncertain. Judge actual pixels, not the expected "
            "text: yellow is not red, blue is not green. Overall must fail if either requirement fails."
        )}]
        frames = []
        for phase, video in (("BEFORE", before), ("AFTER", after)):
            length = duration(video)
            for index, fraction in enumerate(FRACTIONS):
                seconds = round(length * fraction, 3)
                png = frame_png(video, seconds)
                path = args.out / f"{case_id}_{phase.lower()}_{index:02d}_{seconds:.3f}s.png"
                path.write_bytes(png)
                frames.append({"phase": phase, "index": index, "seconds": seconds, "sha256": hashlib.sha256(png).hexdigest()})
                content.extend([
                    {"type": "text", "text": f"{phase} frame {index}, t={seconds:.3f}s of {length:.3f}s"},
                    {"type": "image_url", "image_url": {"url": "data:image/png;base64," + base64.b64encode(png).decode()}},
                ])
        request = {"mode": "dry-run; no network request", "messages": [{"role": "user", "content": content}], "metadata": {"case_id": case_id, "frames": frames, "candidate_identity_sent": False}}
        path = args.out / f"{case_id}_request.json"
        path.write_text(json.dumps(request) + "\n")
        records.append({"case_id": case_id, "request": str(path), "frame_count": len(frames)})
        print(json.dumps(records[-1]))  # noqa: T201
    (args.out / "requests.json").write_text(json.dumps(records, indent=2) + "\n")


if __name__ == "__main__":
    main()
