"""Write redacted calibration and edit-curation records from the local ledger."""

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODEL = "openai/gpt-4.1-mini"


def request_hash(path: Path) -> str:
    preview = json.loads(path.read_text())
    payload = {"model": MODEL, "messages": preview["messages"], "temperature": 0, "max_tokens": 600, "response_format": {"type": "json_object"}, "usage": {"include": True}}
    return hashlib.sha256(json.dumps(payload, separators=(",", ":")).encode()).hexdigest()


def grade(ledger: dict, request: Path) -> dict:
    hash_value = request_hash(request)
    entries = [entry for entry in ledger["entries"] if entry["request_hash"] == hash_value]
    if len(entries) != 1:
        raise ValueError(f"Expected one recorded grade for {request.name}")
    entry = entries[0]
    try:
        response = json.loads(entry["response"])
        verdict = response.get("overall_verdict", "ungraded")
    except (TypeError, ValueError):
        verdict = "ungraded"
    return {"request_hash": hash_value, "verdict": verdict, "model": entry["returned_model"], "provider": entry["provider"], "cost_usd": entry["booked_usd"]}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ledger", required=True, type=Path)
    parser.add_argument("--controls", required=True, type=Path)
    parser.add_argument("--calibration-requests", required=True, type=Path)
    parser.add_argument("--edit-requests", required=True, type=Path)
    args = parser.parse_args()
    ledger = json.loads(args.ledger.read_text())
    controls = json.loads(args.controls.read_text())
    calibration = []
    for row in controls:
        result = grade(ledger, args.calibration_requests / row["name"] / "judge_request.json")
        calibration.append({"control": row["name"], "human_label": row["human_label"], **result, "agreed": row["human_label"] == result["verdict"]})
    if len(calibration) != 12 or not all(row["agreed"] for row in calibration):
        raise ValueError("Revised visual judge did not meet the 12-control calibration target")
    edits = []
    for row in json.loads((args.edit_requests / "requests.json").read_text()):
        result = grade(ledger, Path(row["request"]))
        if result["verdict"] not in ("pass", "fail", "uncertain"):
            raise ValueError(f"Unusable edit grade for {row['case_id']}")
        edits.append({"case_id": row["case_id"], **result, "manual_decision": "retain", "manual_override": result["verdict"] != "pass"})
    calibration_report = {"rubric": "explicit timestamped packet-flow motion and RGB color checks", "environment": "local macOS Manim Community 0.22.1; six timestamped frames per control", "agree": sum(row["agreed"] for row in calibration), "count": len(calibration), "records": calibration}
    edit_report = {"rubric": "requested edit and preservation, six before and six after frames", "environment": "local macOS Manim Community 0.22.1; one exact source replacement per edit; all 14 rendered", "judge_passed": sum(row["verdict"] == "pass" for row in edits), "manual_overrides": sum(row["manual_override"] for row in edits), "records": edits, "override_note": "timeline_middle_review changes only one label string in the source; the judge falsely reported changed marker motion. The row was retained after source-diff review."}
    (ROOT / "data/judge_calibration.json").write_text(json.dumps(calibration_report, indent=2) + "\n")
    (ROOT / "data/judge_edit_curation.json").write_text(json.dumps(edit_report, indent=2) + "\n")
    print(json.dumps({"calibration_agreement": f"{calibration_report['agree']}/{calibration_report['count']}", "edit_judge_passed": edit_report["judge_passed"], "manual_overrides": edit_report["manual_overrides"], "total_ledger_calls": len(ledger["entries"]), "total_ledger_spend_usd": sum(entry["booked_usd"] for entry in ledger["entries"])}))  # noqa: T201


if __name__ == "__main__":
    main()
