"""Remove source topics that overlap the frozen final-test scene families."""

import argparse
import json
from pathlib import Path

from prepare_full import build

ROOT = Path(__file__).resolve().parent
EXCLUDED_CASES = {
    "electrical_rc_time_constant": "electrical circuit family in final test",
    "astronomy_exoplanet_transit_curve": "planet-and-star family in final test",
    "candidate_merge_sort_split_merge_story": "sorting family in final test",
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed-file", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=ROOT / "data/final_sft/final_sft.jsonl")
    parser.add_argument("--metadata-out", type=Path, default=ROOT / "data/final_sft/final_metadata.jsonl")
    args = parser.parse_args()
    rows, metadata = build(args.seed_file)
    pairs = [(row, info) for row, info in zip(rows, metadata, strict=True) if info["case_id"] not in EXCLUDED_CASES]
    for _, info in pairs:
        info["local_render_screen"] = "see data/final_sft/local_render_results.json"
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("".join(json.dumps(row) + "\n" for row, _ in pairs))
    args.metadata_out.write_text("".join(json.dumps(info) + "\n" for _, info in pairs))
    full_results = json.loads((ROOT / "data/full/local_render_results.json").read_text())
    selected = {info["case_id"] for _, info in pairs}
    evidence = {"environment": full_results["environment"], "records": [record for record in full_results["records"] if record["case_id"] in selected]}
    if len(evidence["records"]) != len(pairs) or not all(record["rendered"] for record in evidence["records"]):
        raise ValueError("Missing local render evidence for retained rows")
    (args.out.parent / "local_render_results.json").write_text(json.dumps(evidence, indent=2) + "\n")
    print(json.dumps({"rows": len(pairs), "excluded_for_test_overlap": EXCLUDED_CASES}))  # noqa: T201


if __name__ == "__main__":
    main()
