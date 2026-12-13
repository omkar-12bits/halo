"""Append only verified original creations to a new, immutable SFT snapshot."""

import argparse
import ast
import hashlib
import io
import json
import math
import re
import tokenize
from difflib import SequenceMatcher
from pathlib import Path

from prepare_pilot import row_messages
from source_checks import source_contract

ROOT = Path(__file__).resolve().parent
BASE = ROOT / "data/final_sft"
DEFAULT_OUT = ROOT / "data/codex_sft_v3"
EVAL_SPLITS = ("dev", "test")
AUTHOR_MODEL = "gpt-6.2-sol"
PROVENANCE = "Codex-authored for this submission"
SKIP_TOKENS = {tokenize.ENCODING, tokenize.NEWLINE, tokenize.NL, tokenize.INDENT, tokenize.DEDENT, tokenize.COMMENT, tokenize.ENDMARKER}


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def digest(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def normalized(value: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", value.casefold()))


def code_tokens(source: str) -> list[str]:
    return [token.string for token in tokenize.generate_tokens(io.StringIO(source).readline) if token.type not in SKIP_TOKENS]


def candidate_rows(paths: list[Path], screens: list[Path]) -> list[tuple[dict, dict, Path]]:
    if len(paths) != len(screens):
        raise ValueError("Each candidate JSONL needs its matching screening JSON")
    collected = []
    seen_ids = set()
    for path, screening in zip(paths, screens, strict=True):
        content = json.loads(screening.read_text())
        records = content["records"] if isinstance(content, dict) else content
        if not isinstance(records, list):
            raise ValueError(f"Screening records must be a list: {screening}")
        evidence = {record["case_id"]: record for record in records}
        if len(evidence) != len(records):
            raise ValueError(f"Duplicate case IDs in screening: {screening}")
        for row in read_jsonl(path):
            case_id = row["case_id"]
            if case_id in seen_ids:
                raise ValueError(f"Duplicate candidate case ID: {case_id}")
            seen_ids.add(case_id)
            collected.append((row, evidence.get(case_id, {}), screening))
    return collected


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidates", type=Path, action="append", required=True)
    parser.add_argument("--screening", type=Path, action="append", required=True)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--verify-local-video", action="store_true")
    args = parser.parse_args()
    args.candidates = [path.resolve() for path in args.candidates]
    args.screening = [path.resolve() for path in args.screening]
    args.out = args.out.resolve()
    if args.out.exists():
        raise FileExistsError(f"Output snapshot already exists: {args.out}")
    base_rows = read_jsonl(BASE / "final_sft.jsonl")
    base_meta = read_jsonl(BASE / "final_metadata.jsonl")
    if len(base_rows) != len(base_meta) or not base_rows:
        raise ValueError("Base final SFT rows and metadata do not align")
    base_hashes = set()
    train_groups = set()
    train_briefs = set()
    train_tokens = []
    for row, info in zip(base_rows, base_meta, strict=True):
        answer = row["messages"][-1]["content"]
        if digest(answer) != info["answer_sha256"]:
            raise ValueError(f"Base answer hash mismatch: {info['case_id']}")
        base_hashes.add(info["answer_sha256"])
        train_groups.add(info["group_id"])
        user_text = row["messages"][-2]["content"]
        brief = user_text.split("Edit request: ", 1)[-1]
        train_briefs.add(normalized(brief))
        train_tokens.append((info["case_id"], code_tokens(answer)))
    eval_rows = [row for split in EVAL_SPLITS for row in read_jsonl(ROOT / "data" / f"{split}.jsonl")]
    eval_groups = {row["group_id"] for row in eval_rows}
    eval_briefs = [(row["case_id"], normalized(row["brief"])) for row in eval_rows]
    eval_tokens = []
    for group in eval_groups:
        fixture = ROOT / "fixtures" / f"{group}.py"
        if not fixture.exists():
            raise FileNotFoundError(f"Missing held-out fixture: {fixture}")
        eval_tokens.append((group, code_tokens(fixture.read_text())))
    used_ids = {info["case_id"] for info in base_meta} | {row["case_id"] for row in eval_rows}
    used_briefs = train_briefs | {brief for _, brief in eval_briefs}
    used_hashes = base_hashes.copy()
    accepted_rows, accepted_meta, rejected = [], [], []
    for row, evidence, screening in candidate_rows(args.candidates, args.screening):
        case_id = row["case_id"]
        reasons = []
        if not re.fullmatch(r"[a-z0-9_]+", case_id):
            reasons.append("invalid_case_id")
        if row.get("mode") != "create":
            reasons.append("not_creation")
        if row.get("provenance") != PROVENANCE or row.get("author_model") != AUTHOR_MODEL:
            reasons.append("provenance_mismatch")
        group = row.get("group_id")
        if not isinstance(group, str) or not re.fullmatch(r"[a-z0-9_]+", group):
            reasons.append("invalid_group_id")
        elif group in eval_groups or group in train_groups:
            reasons.append("group_overlap")
        brief, source = row.get("brief"), row.get("source")
        if not isinstance(brief, str) or not brief.strip() or not isinstance(source, str) or not source.strip():
            reasons.append("missing_brief_or_source")
        if reasons:
            rejected.append({"case_id": case_id, "reasons": reasons})
            continue
        brief_norm = normalized(brief)
        source_sha = digest(source)
        checks = source_contract(source)
        if case_id in used_ids or brief_norm in used_briefs or source_sha in used_hashes:
            reasons.append("exact_duplicate")
        if not checks["pass"]:
            reasons.append("source_contract_failed")
        tree = ast.parse(source) if checks["pass"] else None
        if tree is not None and any(
            isinstance(node, ast.Import) and any(alias.name != "manim" for alias in node.names)
            or isinstance(node, ast.ImportFrom) and node.module != "manim"
            for node in ast.walk(tree)
        ):
            reasons.append("nested_non_manim_import")
        if evidence.get("source_sha256") != source_sha or evidence.get("brief_sha256") != digest(brief):
            reasons.append("unbound_screening_evidence")
        if evidence.get("source_contract", {}).get("pass") is not True or evidence.get("rendered") is not True:
            reasons.append("not_render_approved")
        if evidence.get("manual_motion_review") != "pass":
            reasons.append("not_motion_approved")
        duration = evidence.get("duration_seconds")
        if not isinstance(duration, (int, float)) or not math.isfinite(duration) or not 5 <= duration <= 15:
            reasons.append("duration_out_of_contract")
        video = evidence.get("local_video")
        if not isinstance(video, str) or Path(video).suffix.lower() != ".mp4":
            reasons.append("missing_video_evidence")
        elif args.verify_local_video and not Path(video).is_file():
            reasons.append("local_video_not_found")
        if any(SequenceMatcher(None, brief_norm, other).ratio() >= 0.82 for _, other in eval_briefs):
            reasons.append("near_duplicate_eval_brief")
        tokens = code_tokens(source) if checks["pass"] else []
        if tokens and any(SequenceMatcher(None, tokens, other).ratio() >= 0.90 for _, other in eval_tokens):
            reasons.append("near_duplicate_eval_source")
        if tokens and any(SequenceMatcher(None, tokens, other).ratio() >= 0.97 for _, other in train_tokens):
            reasons.append("near_duplicate_train_source")
        if reasons:
            rejected.append({"case_id": case_id, "reasons": sorted(set(reasons))})
            continue
        accepted_rows.append({"messages": row_messages(brief, source)})
        accepted_meta.append({
            "case_id": case_id,
            "group_id": group,
            "mode": "create",
            "source_repo": "original for this submission",
            "license": "original; Apache-2.0 for separable code under competition terms",
            "provenance": PROVENANCE,
            "author_model": AUTHOR_MODEL,
            "brief_sha256": digest(brief),
            "answer_sha256": source_sha,
            "local_render_duration_seconds": duration,
            "approval_evidence": str(screening.relative_to(ROOT)),
        })
        used_ids.add(case_id)
        used_briefs.add(brief_norm)
        used_hashes.add(source_sha)
        train_tokens.append((case_id, tokens))
    if not accepted_rows:
        raise ValueError(f"No verified new creation rows; rejections: {rejected}")
    args.out.mkdir(parents=True)
    (args.out / "sft.jsonl").write_text("".join(json.dumps(row) + "\n" for row in base_rows + accepted_rows))
    (args.out / "metadata.jsonl").write_text("".join(json.dumps(row) + "\n" for row in base_meta + accepted_meta))
    summary = {
        "base_rows": len(base_rows),
        "added_creations": len(accepted_rows),
        "total_rows": len(base_rows) + len(accepted_rows),
        "accepted_case_ids": [row["case_id"] for row in accepted_meta],
        "rejected": rejected,
        "split_groups_disjoint": True,
        "retained_rows_render_and_motion_approved": True,
        "source_inputs": [str(path.relative_to(ROOT)) for path in args.candidates],
        "screening_inputs": [str(path.relative_to(ROOT)) for path in args.screening],
    }
    (args.out / "screening_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary))  # noqa: T201


if __name__ == "__main__":
    main()
