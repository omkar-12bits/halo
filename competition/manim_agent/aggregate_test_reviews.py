"""Aggregate three fully annotated, paired local final-test reviews."""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SEEDS = (42, 43, 44)


def counts(review: dict) -> dict:
    rows = review["records"]
    result = {}
    for model in ("base", "tuned"):
        result[model] = {}
        for mode in ("create", "edit", "all"):
            selected = [row for row in rows if mode == "all" or row["mode"] == mode]
            source_pass = sum(row[model]["source_contract"]["pass"] for row in selected)
            rendered = sum(row[model]["rendered"] for row in selected)
            visual_pass = 0
            for row in selected:
                motion = row[f"{model}_manual_motion_review"]
                preservation = row[f"{model}_preservation_review"]
                if motion not in ("pass", "fail"):
                    raise ValueError(f"Pending motion review: seed {review['seed']} {row['case_id']} {model}")
                if row["mode"] == "edit" and preservation not in ("pass", "fail"):
                    raise ValueError(f"Pending preservation review: seed {review['seed']} {row['case_id']} {model}")
                passed = motion == "pass" and (row["mode"] != "edit" or preservation == "pass")
                if passed and not (row[model]["source_contract"]["pass"] and row[model]["rendered"] and row[model]["duration_in_range"]):
                    raise ValueError(f"Visual pass lacks source/render/duration prerequisite: {row['case_id']} {model}")
                visual_pass += passed
            result[model][mode] = {"attempted": len(selected), "source_pass": source_pass, "local_render": rendered, "manual_visual_pass": visual_pass}
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--review", type=Path, action="append", required=True, help="Annotated local review JSON; repeat for seeds 42, 43, 44")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if len(args.review) != len(SEEDS):
        parser.error("Exactly three annotated reviews are required")
    manifest = [json.loads(line) for line in (ROOT / "data/test.jsonl").read_text().splitlines()]
    expected_ids = [row["case_id"] for row in manifest]
    reviews = [json.loads(path.read_text()) for path in args.review]
    if tuple(sorted(review.get("seed") for review in reviews)) != SEEDS:
        parser.error("Reviews must have unique seeds 42, 43, 44")
    for review in reviews:
        if review.get("split") != "test" or [row["case_id"] for row in review["records"]] != expected_ids:
            raise ValueError(f"Review differs from frozen 36-case test: seed {review.get('seed')}")
        if [row["seed"] for row in review["records"]] != list(range(review["seed"], review["seed"] + len(manifest))):
            raise ValueError(f"Case seeds differ from test job seed {review['seed']}")
    per_seed = {str(review["seed"]): counts(review) for review in reviews}
    aggregate = {}
    for model in ("base", "tuned"):
        aggregate[model] = {}
        for mode in ("create", "edit", "all"):
            aggregate[model][mode] = {
                key: sum(per_seed[str(seed)][model][mode][key] for seed in SEEDS)
                for key in ("attempted", "source_pass", "local_render", "manual_visual_pass")
            }
    report = {"scope": "Three matched local reviews on frozen final test; local renders/manual review, not an official-image visual score", "seeds": list(SEEDS), "pairs": len(manifest) * len(SEEDS), "per_seed": per_seed, "aggregate": aggregate, "review_paths": [str(path.resolve()) for path in args.review]}
    args.out.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"report": str(args.out), "pairs": report["pairs"], "aggregate": aggregate}))  # noqa: T201


if __name__ == "__main__":
    main()
