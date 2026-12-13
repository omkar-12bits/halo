"""Render labeled packet-flow controls for visual-judge calibration."""

import argparse
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = (ROOT / "smoke_scenes/packet_good.py").read_text()
CONTROLS = (
    ("good", "pass", None, None),
    ("reverse", "fail", None, None),
    ("still", "fail", None, None),
    ("closer_nodes", "pass", "(-3, 0, 3)", "(-2.5, 0, 2.5)"),
    ("larger_packet", "pass", "radius=0.17, color=RED", "radius=0.25, color=RED"),
    ("wrong_labels", "fail", 'zip("ABC", nodes, strict=True)', 'zip("XYZ", nodes, strict=True)'),
    ("wrong_red", "fail", "radius=0.17, color=RED", "radius=0.17, color=YELLOW"),
    ("wrong_green", "fail", 'packet.set_color("#00FF00")', 'packet.set_color("#0000FF")'),
    ("forward_still", "fail", "for node in nodes[1:]:\n            self.play(packet.animate.move_to(node.get_center() + UP * 0.9), run_time=1)", "self.wait(2)"),
    ("return_still", "fail", "for node in reversed(nodes[:-1]):\n            self.play(packet.animate.move_to(node.get_center() + UP * 0.9), run_time=1)", "self.wait(2)"),
    ("backwards_labels", "fail", 'zip("ABC", nodes, strict=True)', 'zip("CBA", nodes, strict=True)'),
    ("swapped_colors", "fail", None, None),
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    env = {key: value for key, value in os.environ.items() if not any(secret in key.upper() for secret in ("TOKEN", "KEY", "SECRET", "PASSWORD"))}
    records = []
    for name, expected, old, new in CONTROLS:
        if name in ("good", "reverse", "still"):
            code = (ROOT / "smoke_scenes" / f"packet_{name}.py").read_text()
        elif name == "swapped_colors":
            code = BASE.replace("radius=0.17, color=RED", "radius=0.17, color=GREEN").replace('packet.set_color("#00FF00")', "packet.set_color(RED)")
        else:
            if BASE.count(old) != 1:
                raise ValueError(f"Ambiguous replacement: {name}")
            code = BASE.replace(old, new, 1)
        path = args.out / f"{name}.py"
        path.write_text(code)
        media = args.out / "media" / name
        run = subprocess.run(["manim", "-ql", "--renderer=cairo", "--media_dir", str(media), str(path), "Main"], env=env, capture_output=True, text=True, timeout=120)
        videos = list(media.rglob("Main.mp4"))
        record = {"name": name, "human_label": expected, "rendered": run.returncode == 0 and len(videos) == 1}
        if record["rendered"]:
            record["video"] = str(videos[0])
        else:
            record["error"] = run.stderr[-600:]
        records.append(record)
        print(json.dumps(record))  # noqa: T201
    (args.out / "labels.json").write_text(json.dumps(records, indent=2) + "\n")
    if not all(record["rendered"] for record in records):
        raise RuntimeError("A calibration control failed to render")


if __name__ == "__main__":
    main()
