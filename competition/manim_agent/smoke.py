"""Render packet-flow controls and score visible direction in decoded frames."""

import io
import json
import os
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
TIMES = {"red": (0.5, 1.25, 2.0), "green": (2.5, 3.25, 4.0)}


def centroid_x(frame: Image.Image, color: str) -> float | None:
    pixels = frame.convert("RGB")
    xs = []
    for y in range(pixels.height):
        for x in range(pixels.width):
            r, g, b = pixels.getpixel((x, y))
            if color == "red" and r > 140 and r > g * 1.6 and r > b * 1.6:
                xs.append(x)
            if color == "green" and g > 100 and g > r * 1.5 and g > b * 1.3:
                xs.append(x)
    return sum(xs) / len(xs) if xs else None


def frame_at(video: Path, seconds: float) -> Image.Image:
    result = subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", str(seconds), "-i", str(video), "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"],
        check=True,
        capture_output=True,
        timeout=30,
    )
    return Image.open(io.BytesIO(result.stdout)).copy()


def score(video: Path) -> dict:
    positions = {color: [centroid_x(frame_at(video, t), color) for t in times] for color, times in TIMES.items()}
    red, green = positions["red"], positions["green"]
    forward = all(x is not None for x in red) and red[-1] - red[0] > 100
    return_flow = all(x is not None for x in green) and green[0] - green[-1] > 100
    return {"positions": positions, "red_moves_right": forward, "green_moves_left": return_flow, "pass": forward and return_flow}


def main() -> int:
    output = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/halo-manim-smoke").resolve()
    output.mkdir(parents=True, exist_ok=True)
    clean_env = {key: value for key, value in os.environ.items() if not any(secret in key.upper() for secret in ("TOKEN", "KEY", "SECRET", "PASSWORD"))}
    results = {}
    for name in ("packet_good", "packet_reverse", "packet_still"):
        start = time.monotonic()
        result = subprocess.run(
            ["manim", "-ql", "--renderer=cairo", "--media_dir", str(output / name), str(ROOT / "smoke_scenes" / f"{name}.py"), "Main"],
            env=clean_env,
            capture_output=True,
            text=True,
            timeout=180,
        )
        videos = list((output / name).rglob("Main.mp4"))
        entry = {"rendered": result.returncode == 0 and len(videos) == 1, "local_runtime_seconds": round(time.monotonic() - start, 2)}
        if entry["rendered"]:
            entry.update(score(videos[0]))
            entry["video"] = str(videos[0])
        else:
            entry["error_tail"] = result.stderr[-1200:]
        results[name] = entry
    sys.stdout.write(json.dumps(results, indent=2) + "\n")
    (output / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    return 0 if results["packet_good"].get("pass") and not results["packet_reverse"].get("pass") and not results["packet_still"].get("pass") else 1


if __name__ == "__main__":
    raise SystemExit(main())
