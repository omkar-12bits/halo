"""Prepare paired local renders and frame sheets for manual split review."""

import argparse
import io
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw
from source_checks import source_contract

ROOT = Path(__file__).resolve().parent
FRAME_FRACTIONS = (0.1, 0.35, 0.65, 0.9)


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def prepare_rows(path: Path, manifest: list[dict], split: str) -> list[dict]:
    rows = read_jsonl(path)
    expected = [row["case_id"] for row in manifest]
    actual = [row.get("case_id") for row in rows]
    if actual != expected:
        raise ValueError(f"Generation case order differs from frozen {split} manifest: {actual}")
    for row in rows:
        if not isinstance(row.get("source"), str) or not isinstance(row.get("seed"), int):
            raise ValueError(f"Missing source or integer seed: {row['case_id']}")
    return rows


def render(path: Path, out: Path) -> dict[str, dict]:
    command = [sys.executable, str(ROOT / "render_generated.py"), "--generations", str(path), "--out", str(out)]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode:
        raise RuntimeError(f"Local renderer failed: {result.stderr[-800:]}")
    return {row["case_id"]: row for row in json.loads((out / "summary.json").read_text())["records"]}


def video_duration(video: Path) -> float:
    result = subprocess.check_output(["ffprobe", "-v", "quiet", "-show_format", "-of", "json", str(video)])
    return float(json.loads(result)["format"]["duration"])


def sample_frame(video: Path, seconds: float) -> Image.Image:
    result = subprocess.check_output([
        "ffmpeg", "-loglevel", "error", "-ss", str(seconds), "-i", str(video),
        "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-",
    ])
    return Image.open(io.BytesIO(result)).convert("RGB")


def contact_sheet(case_id: str, records: dict[str, dict], out: Path) -> str:
    width, height = 320, 205
    sheet = Image.new("RGB", (width * len(FRAME_FRACTIONS), height * 2), (25, 25, 25))
    draw = ImageDraw.Draw(sheet)
    for line, model in enumerate(("base", "tuned")):
        video_name = records[model].get("video")
        if not video_name:
            draw.text((8, line * height + 20), f"{model}: no rendered video", fill="white")
            continue
        video = Path(video_name)
        duration = video_duration(video)
        records[model]["duration_seconds"] = round(duration, 3)
        for col, fraction in enumerate(FRAME_FRACTIONS):
            frame = sample_frame(video, duration * fraction)
            frame.thumbnail((width, height - 30))
            sheet.paste(frame, (col * width + (width - frame.width) // 2, line * height + 30))
            draw.text((col * width + 5, line * height + 5), f"{model} {duration * fraction:.1f}s", fill="white")
    path = out / f"{case_id}.png"
    sheet.save(path)
    return str(path)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", required=True, type=Path, help="Base generations.jsonl")
    parser.add_argument("--tuned", required=True, type=Path, help="Tuned generations.jsonl")
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    parser.add_argument("--seed", type=int, help="Expected first seed; following cases must increment by one")
    parser.add_argument("--out", required=True, type=Path, help="New output directory under /tmp")
    args = parser.parse_args()
    out = args.out.resolve()
    if not out.is_relative_to(Path("/tmp").resolve()) and not out.is_relative_to(Path("/private/tmp")):
        parser.error("--out must be under /tmp")
    manifest = read_jsonl(ROOT / "data" / f"{args.split}.jsonl")
    base = prepare_rows(args.base, manifest, args.split)
    tuned = prepare_rows(args.tuned, manifest, args.split)
    if [row["seed"] for row in base] != [row["seed"] for row in tuned]:
        parser.error("Base and tuned generation seeds differ")
    if args.seed is not None and [row["seed"] for row in base] != list(range(args.seed, args.seed + len(manifest))):
        parser.error("Generation seeds do not match --seed plus case index")
    out.mkdir(parents=True, exist_ok=False)
    rendered = {"base": render(args.base, out / "base-renders"), "tuned": render(args.tuned, out / "tuned-renders")}
    sheets = out / "contact-sheets"
    sheets.mkdir()
    records = []
    for brief, base_row, tuned_row in zip(manifest, base, tuned, strict=True):
        case_id = brief["case_id"]
        pair = {}
        for model, generation in (("base", base_row), ("tuned", tuned_row)):
            render_row = rendered[model][case_id]
            pair[model] = {
                "source_contract": source_contract(generation["source"]),
                "rendered": render_row["rendered"],
                "video": render_row.get("video"),
                "render_failure": render_row.get("reason"),
                "generated_tokens": generation.get("generated_tokens"),
                "hit_token_limit": generation.get("hit_token_limit"),
            }
        sheet = contact_sheet(case_id, pair, sheets)
        for result in pair.values():
            duration = result.get("duration_seconds")
            result["duration_in_range"] = duration is not None and brief["duration_range_seconds"][0] <= duration <= brief["duration_range_seconds"][1]
        records.append({
            "case_id": case_id,
            "seed": base_row["seed"],
            "group_id": brief["group_id"],
            "mode": brief["mode"],
            "brief": brief["brief"],
            "required_checks": brief["required_checks"],
            "duration_range_seconds": brief["duration_range_seconds"],
            "previous_source": brief["previous_source"],
            "contact_sheet": sheet,
            "base": pair["base"],
            "tuned": pair["tuned"],
            "base_manual_motion_review": "pending",
            "tuned_manual_motion_review": "pending",
            "base_preservation_review": "pending" if brief["mode"] == "edit" else "not_applicable",
            "tuned_preservation_review": "pending" if brief["mode"] == "edit" else "not_applicable",
            "reviewer_notes": "",
        })
    summary = {
        "scope": f"Frozen {len(manifest)}-case {args.split}; local source/render evidence, not official image or visual score",
        "split": args.split,
        "seed": args.seed if args.seed is not None else base[0]["seed"],
        "base_generations": str(args.base.resolve()),
        "tuned_generations": str(args.tuned.resolve()),
        "base_source_passed": sum(row["base"]["source_contract"]["pass"] for row in records),
        "tuned_source_passed": sum(row["tuned"]["source_contract"]["pass"] for row in records),
        "base_rendered": sum(row["base"]["rendered"] for row in records),
        "tuned_rendered": sum(row["tuned"]["rendered"] for row in records),
        "manual_review": "pending",
        "manual_review_instructions": "For each case, inspect generated source and the full videos plus sampled frames. Check each required behavior and duration. For edits, compare the fixed starting scene and preserve every unaffected object, color, position, and motion. Record pass/fail for each side; do not infer visual success from source or render alone.",
        "records": records,
    }
    (out / "review.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps({"review": str(out / "review.json"), "cases": len(records), "manual_review": "pending"}))  # noqa: T201


if __name__ == "__main__":
    main()
