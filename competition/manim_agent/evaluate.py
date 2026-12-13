"""Generate fresh Gemma scenes and report a credential-free source contract score."""

import argparse
import ast
import json
import time
from pathlib import Path

import torch
from peft import PeftModel
from prepare_pilot import SYSTEM
from transformers import AutoConfig, AutoModelForImageTextToText, AutoProcessor

from halo.model_loading.finalization import finalize_loaded_model
from halo.models.attention.selection import resolve_build_attn_implementation

ROOT = Path(__file__).resolve().parent
BASE_MODEL = "google/gemma-4-E2B-it"
FORBIDDEN_CALLS = {"ImageMobject", "SVGMobject", "MathTex", "Tex"}


def source_contract(source: str) -> dict:
    """Check syntax and declared Manim entry point, not visible animation quality."""
    if source.lstrip().startswith("```"):
        return {"pass": False, "reason": "Markdown fence"}
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return {"pass": False, "reason": f"SyntaxError: {exc.msg}"}
    imports = [node for node in tree.body if isinstance(node, (ast.Import, ast.ImportFrom))]
    if not imports or any(
        (isinstance(node, ast.ImportFrom) and node.module != "manim")
        or (isinstance(node, ast.Import) and any(alias.name != "manim" for alias in node.names))
        for node in imports
    ):
        return {"pass": False, "reason": "Import outside manim or no manim import"}
    scenes = [
        node for node in tree.body
        if isinstance(node, ast.ClassDef)
        and any(isinstance(base, ast.Name) and base.id == "Scene" for base in node.bases)
    ]
    if len(scenes) != 1 or scenes[0].name != "Main":
        return {"pass": False, "reason": "Expected exactly class Main(Scene)"}
    construct = [node for node in scenes[0].body if isinstance(node, ast.FunctionDef) and node.name == "construct"]
    if len(construct) != 1:
        return {"pass": False, "reason": "No construct method"}
    calls = [node.func.id for node in ast.walk(tree) if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)]
    if FORBIDDEN_CALLS.intersection(calls):
        return {"pass": False, "reason": "External asset or LaTeX call"}
    if not any(isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "play" for node in ast.walk(construct[0])):
        return {"pass": False, "reason": "No animation play call"}
    return {"pass": True, "reason": "Source contract only; visible behavior unverified"}


def prompt_for(row: dict) -> list[dict[str, str]]:
    user = row["brief"]
    if row["mode"] == "edit":
        previous = (ROOT / row["previous_source"]).read_text()
        user = f"Previous scene:\n```python\n{previous}\n```\n\nEdit request: {user}"
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True, help="base or a local PEFT adapter directory")
    parser.add_argument("--base-revision", required=True)
    parser.add_argument("--split", choices=("dev", "test"), required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--max-new-tokens", type=int, default=2048)
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    rows = [json.loads(line) for line in (ROOT / "data" / f"{args.split}.jsonl").read_text().splitlines()]
    if args.limit is not None:
        rows = rows[: args.limit]
    processor = AutoProcessor.from_pretrained(BASE_MODEL, revision=args.base_revision)
    config = AutoConfig.from_pretrained(BASE_MODEL, revision=args.base_revision)
    attention = resolve_build_attn_implementation(config, "sdpa")
    model = AutoModelForImageTextToText.from_pretrained(
        BASE_MODEL,
        revision=args.base_revision,
        dtype=torch.bfloat16,
        device_map={"": 0},
        attn_implementation=attention,
    )
    finalize_loaded_model(model)
    if args.model != "base":
        model = PeftModel.from_pretrained(model, args.model)
    model.eval()
    records = []
    for index, row in enumerate(rows):
        torch.manual_seed(args.seed + index)
        inputs = processor.apply_chat_template(
            prompt_for(row), add_generation_prompt=True, tokenize=True, return_dict=True, return_tensors="pt"
        ).to("cuda")
        start = time.monotonic()
        with torch.inference_mode():
            output = model.generate(
                **inputs,
                do_sample=True,
                temperature=0.2,
                top_p=0.9,
                max_new_tokens=args.max_new_tokens,
            )
        source = processor.tokenizer.decode(output[0][inputs["input_ids"].shape[-1] :], skip_special_tokens=True)
        verdict = source_contract(source)
        record = {
            "case_id": row["case_id"],
            "group_id": row["group_id"],
            "mode": row["mode"],
            "seed": args.seed + index,
            "source": source,
            "source_contract": verdict,
            "generation_seconds": round(time.monotonic() - start, 3),
        }
        records.append(record)
        (args.out / "generations.jsonl").open("a").write(json.dumps(record) + "\n")
    passed = sum(record["source_contract"]["pass"] for record in records)
    summary = {
        "metric": "source_contract_pass_rate; not a visual score",
        "model": args.model,
        "base_model": BASE_MODEL,
        "base_revision": args.base_revision,
        "split": args.split,
        "seed": args.seed,
        "passed": passed,
        "attempted": len(records),
        "rate": passed / len(records) if records else None,
    }
    (args.out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
