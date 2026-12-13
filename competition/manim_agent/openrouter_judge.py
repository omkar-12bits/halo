"""Send one bounded, cached visual-judge request after explicit spend approval."""

import argparse
import hashlib
import json
import os
import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

MODEL = "openai/gpt-4.1-mini"
ENDPOINT = "https://openrouter.ai/api/v1/chat/completions"
TOTAL_CAP_USD = 10.0
RESERVATION_USD = 0.25


def key_from_env_file(path: Path) -> str:
    key = os.environ.get("OPENROUTER_API_KEY")
    if key:
        return key
    if path.exists():
        for line in path.read_text().splitlines():
            if line.startswith("OPENROUTER_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise RuntimeError("Configure OPENROUTER_API_KEY in the git-ignored repo-root .env")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument("--ledger", type=Path, required=True)
    parser.add_argument("--env-file", type=Path, default=Path(".env"))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    preview = json.loads(args.request.read_text())
    payload = {
        "model": MODEL,
        "messages": preview["messages"],
        "temperature": 0,
        "max_tokens": 600,
        "response_format": {"type": "json_object"},
        "usage": {"include": True},
    }
    raw = json.dumps(payload, separators=(",", ":")).encode()
    request_hash = hashlib.sha256(raw).hexdigest()
    ledger = json.loads(args.ledger.read_text()) if args.ledger.exists() else {"cap_usd": TOTAL_CAP_USD, "entries": []}
    if ledger["cap_usd"] != TOTAL_CAP_USD:
        raise ValueError("Ledger cap differs from the approved OpenRouter cap")
    if any(entry["request_hash"] == request_hash for entry in ledger["entries"]):
        raise RuntimeError("Request already recorded; inspect its cached result instead of paying twice")
    booked = sum(entry["booked_usd"] for entry in ledger["entries"])
    if booked + RESERVATION_USD > TOTAL_CAP_USD:
        raise RuntimeError("OpenRouter cap would be exceeded by the next reserved call")
    if args.dry_run:
        print(json.dumps({"model": MODEL, "request_hash": request_hash, "max_tokens": 600, "reserved_usd": RESERVATION_USD, "booked_usd": booked, "api_calls": 0}))  # noqa: T201
        return
    key = key_from_env_file(args.env_file)
    request = urllib.request.Request(
        ENDPOINT,
        data=raw,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            result = json.loads(response.read())
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"OpenRouter returned HTTP {exc.code}; no grade recorded") from exc
    cost = result.get("usage", {}).get("cost")
    booked_cost = RESERVATION_USD if cost is None else float(cost)
    if booked_cost > RESERVATION_USD:
        raise RuntimeError("Observed request cost exceeded reservation; stop further calls")
    entry = {
        "timestamp_utc": datetime.now(UTC).isoformat(),
        "request_hash": request_hash,
        "requested_model": MODEL,
        "returned_model": result.get("model"),
        "provider": result.get("provider"),
        "response_id": result.get("id"),
        "finish_reason": result.get("choices", [{}])[0].get("finish_reason"),
        "usage": result.get("usage"),
        "booked_usd": booked_cost,
        "response": result.get("choices", [{}])[0].get("message", {}).get("content"),
    }
    try:
        parsed = json.loads(entry["response"])
        entry["grade_status"] = "graded" if isinstance(parsed, dict) else "ungraded_non_object"
    except (TypeError, json.JSONDecodeError):
        entry["grade_status"] = "ungraded_invalid_json"
    ledger["entries"].append(entry)
    args.ledger.parent.mkdir(parents=True, exist_ok=True)
    args.ledger.write_text(json.dumps(ledger, indent=2) + "\n")
    print(json.dumps({"request_hash": request_hash, "returned_model": entry["returned_model"], "provider": entry["provider"], "usage": entry["usage"], "booked_usd": booked_cost, "ledger": str(args.ledger)}))  # noqa: T201


if __name__ == "__main__":
    main()
