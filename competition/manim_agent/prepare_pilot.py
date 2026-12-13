"""Convert vetted public creations and original edits to Halo SFT messages."""

import argparse
import ast
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SEED_REVISION = "31231ff601a0352872a1c6519faba7b97034f2b3"
SEED_IDS = (
    "cs_linear_probing_collision",
    "physics_streamlines_divergence_demo",
    "linguistics_constituent_substitution",
    "mechanical_torque_lever_arm",
)
SYSTEM = (
    "Return only a complete Python program importing from manim and defining class Main(Scene). "
    "Use public Manim Community APIs, Cairo-compatible built-in shapes, ordinary Text, and no external "
    "assets, LaTeX, narration, network, or credentials. For edits, return the whole replacement scene "
    "and preserve every visible element not requested to change."
)
EDIT_TRANSFORMS = {
    "packet_flow_edit_01": ("packet_flow.py", "packet.set_color(GREEN)", "packet.set_color(YELLOW)"),
    "packet_flow_edit_03": ("packet_flow.py", "color=RED)", "color=BLUE)"),
    "timeline_edit_01": ("timeline.py", '"Build"', '"Review"'),
    "timeline_edit_02": ("timeline.py", "color=YELLOW)", "color=BLUE)"),
}


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def normalize_scene(code: str, old_name: str) -> str:
    tree = ast.parse(code)
    scenes = [node for node in tree.body if isinstance(node, ast.ClassDef) and any(isinstance(base, ast.Name) and base.id == "Scene" for base in node.bases)]
    if len(scenes) != 1 or scenes[0].name != old_name:
        raise ValueError(f"Expected one scene class named {old_name}")
    old = f"class {old_name}(Scene):"
    if code.count(old) != 1:
        raise ValueError(f"Cannot safely rename {old_name}")
    result = code.replace(old, "class Main(Scene):", 1)
    ast.parse(result)
    return result


def row_messages(brief: str, answer: str, previous: str | None = None) -> list[dict[str, str]]:
    user = brief if previous is None else f"Previous scene:\n```python\n{previous}\n```\n\nEdit request: {brief}"
    return [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": user},
        {"role": "assistant", "content": answer},
    ]


def build(seed_file: Path) -> tuple[list[dict], list[dict]]:
    seeds = {row["case_id"]: row for row in (json.loads(line) for line in seed_file.read_text().splitlines()) if row["case_id"] in SEED_IDS}
    if set(seeds) != set(SEED_IDS):
        raise ValueError("Pinned seed file is missing a selected case")
    rows = []
    metadata = []
    for case_id in SEED_IDS:
        seed = seeds[case_id]
        if seed.get("license") != "MIT" or seed.get("source_url"):
            raise ValueError(f"Unreviewed source rights for {case_id}")
        answer = normalize_scene(seed["messages"][-1]["content"], seed["entry_scene"])
        if any(s in answer for s in ("MathTex(", "Tex(", "NumberLine(", "ImageMobject(", "SVGMobject(")):
            raise ValueError(f"Unsupported asset in {case_id}")
        rows.append({"messages": row_messages(seed["prompt"], answer)})
        metadata.append({
            "case_id": case_id,
            "group_id": case_id,
            "mode": "create",
            "source_repo": "sebastianboehler/autoresearch-manim",
            "source_revision": SEED_REVISION,
            "source_repo_path": seed.get("source_repo_path"),
            "source_url": seed.get("source_url"),
            "license": seed["license"],
            "answer_sha256": sha256(answer),
            "render_status": "not checked by this conversion",
        })
    train = {row["case_id"]: row for row in (json.loads(line) for line in (ROOT / "data/train.jsonl").read_text().splitlines())}
    for case_id, (fixture, old, new) in EDIT_TRANSFORMS.items():
        previous = (ROOT / "fixtures" / fixture).read_text()
        if previous.count(old) != 1:
            raise ValueError(f"Edit target is ambiguous for {case_id}")
        answer = previous.replace(old, new, 1)
        ast.parse(answer)
        rows.append({"messages": row_messages(train[case_id]["brief"], answer, previous)})
        metadata.append({
            "case_id": case_id,
            "group_id": train[case_id]["group_id"],
            "mode": "edit",
            "source_repo": "original for this submission",
            "license": "original",
            "previous_sha256": sha256(previous),
            "answer_sha256": sha256(answer),
            "render_status": "not checked by this conversion",
        })
    return rows, metadata


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed-file", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=ROOT / "data/pilot/pilot_sft.jsonl")
    parser.add_argument("--metadata-out", type=Path, default=ROOT / "data/pilot/pilot_metadata.jsonl")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    rows, metadata = build(args.seed_file)
    if args.dry_run:
        sys.stdout.write(json.dumps({"rows": len(rows), "creation_example": rows[0], "edit_example": rows[4], "metadata": metadata}, indent=2) + "\n")
        return
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("".join(json.dumps(row) + "\n" for row in rows))
    args.metadata_out.write_text("".join(json.dumps(row) + "\n" for row in metadata))
    sys.stdout.write(f"Wrote {len(rows)} pilot rows to {args.out}\n")


if __name__ == "__main__":
    main()
