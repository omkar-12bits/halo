"""Select a frozen evaluation subset while retaining original case indices."""

import hashlib
import json
from pathlib import Path


def select_cases(manifest_path: Path, case_list_path: Path) -> list[tuple[int, dict]]:
    manifest_bytes = manifest_path.read_bytes()
    rows = [json.loads(line) for line in manifest_bytes.splitlines() if line.strip()]
    case_list = json.loads(case_list_path.read_text())
    if case_list.get("split") != "test":
        raise ValueError("Case list must name the frozen test split")
    if case_list.get("test_manifest_sha256") != hashlib.sha256(manifest_bytes).hexdigest():
        raise ValueError("Case list does not match the frozen test manifest")
    wanted = case_list.get("cases")
    if not isinstance(wanted, list) or not wanted:
        raise ValueError("Case list has no cases")
    indices = [item["original_index"] for item in wanted]
    if indices != sorted(set(indices)):
        raise ValueError("Case list indices must be unique and in manifest order")
    selected = []
    for item in wanted:
        index = item["original_index"]
        if not isinstance(index, int) or not 0 <= index < len(rows):
            raise ValueError(f"Invalid original index: {index}")
        row = rows[index]
        if any(row[key] != item[key] for key in ("case_id", "group_id", "mode")):
            raise ValueError(f"Case list entry differs from frozen manifest at {index}")
        selected.append((index, row))
    return selected
