"""Choose the pinned base or the published adapter from a checkout manifest."""

from pathlib import Path

import yaml

BASE_MODEL = "google/gemma-4-E2B-it"


def resolve_model(requested: str, manifest_path: Path) -> str:
    """Keep explicit choices unchanged; auto selects a filled manifest checkpoint."""
    if requested != "auto":
        return requested
    data = yaml.safe_load(manifest_path.read_text())
    if not isinstance(data, dict) or not isinstance(data.get("finetune"), dict):
        raise ValueError(f"Invalid competition manifest at {manifest_path}")
    checkpoint = data["finetune"].get("checkpoint")
    if checkpoint in (None, ""):
        return BASE_MODEL
    if not isinstance(checkpoint, str) or not checkpoint.strip():
        raise ValueError("finetune.checkpoint must be a nonempty string when set")
    return checkpoint.strip()
