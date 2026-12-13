"""Build credential-free teacher and vision-judge request previews; send nothing."""

import argparse
import base64
import hashlib
import json
import subprocess
import sys
from pathlib import Path

TIMESTAMPS = (0.5, 1.25, 2.0, 2.5, 3.25, 4.0)


def frame_png(video: Path, seconds: float) -> bytes:
    result = subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", str(seconds), "-i", str(video), "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"],
        check=True,
        capture_output=True,
        timeout=30,
    )
    return result.stdout


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    brief = "Show a red packet crossing fixed nodes A, B, C left to right, then a green acknowledgement returning C to A."
    teacher = {
        "mode": "dry-run; no network request",
        "provider": "unselected; Nebius and OpenRouter generation remain unapproved",
        "model": "UNSELECTED",
        "messages": [
            {"role": "system", "content": "Produce only a complete Manim Community Python program defining class Main(Scene), with Cairo-compatible built-in shapes and no external assets."},
            {"role": "user", "content": brief},
        ],
        "temperature": 0.6,
        "max_tokens": 2500,
        "candidate_count": 1,
    }
    frames = []
    content = [{"type": "text", "text": (
        "Judge only the visible frames for this brief: " + brief + "\nFrames are ordered by timestamp. "
        "Return JSON with each requirement's verdict (pass, fail, uncertain), frame-based evidence, "
        "and an overall verdict. Requirements: three fixed labeled nodes A/B/C; red packet travels "
        "left-to-right; only afterward green acknowledgement travels right-to-left. "
        "A still or reversed packet fails. Judge the observed pixels, not the expected colors in the brief. "
        "Record the observed moving-dot color name and approximate RGB at each phase. Red must be red-dominant "
        "(R > 1.5*G and R > 1.5*B); yellow is not red. Green must be green-dominant "
        "(G > 1.5*R and G > 1.5*B); blue is not green. A correct route with a wrong color fails. "
        "The overall verdict must be fail if any requirement fails. Mark timing uncertain if sampled frames cannot establish it."
    )}]
    for index, seconds in enumerate(TIMESTAMPS):
        png = frame_png(args.video, seconds)
        path = args.out / f"frame_{index:02d}_{seconds:.2f}s.png"
        path.write_bytes(png)
        frames.append({"index": index, "seconds": seconds, "path": str(path), "sha256": hashlib.sha256(png).hexdigest()})
        content.extend([
            {"type": "text", "text": f"Frame {index}, t={seconds:.2f}s"},
            {"type": "image_url", "image_url": {"url": "data:image/png;base64," + base64.b64encode(png).decode()}},
        ])
    judge = {
        "mode": "dry-run; no network request",
        "endpoint": "https://openrouter.ai/api/v1/chat/completions",
        "model": "VISION_MODEL_UNSELECTED",
        "messages": [{"role": "user", "content": content}],
        "temperature": 0,
        "response_format": {"type": "json_object"},
        "metadata": {"brief_sha256": hashlib.sha256(brief.encode()).hexdigest(), "frames": frames, "candidate_identity_sent": False},
    }
    (args.out / "teacher_request.json").write_text(json.dumps(teacher, indent=2) + "\n")
    (args.out / "judge_request.json").write_text(json.dumps(judge) + "\n")
    sys.stdout.write(json.dumps({"teacher": str(args.out / "teacher_request.json"), "judge": str(args.out / "judge_request.json"), "frames": frames, "api_calls": 0}, indent=2) + "\n")


if __name__ == "__main__":
    main()
