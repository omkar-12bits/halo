"""Generate fresh Gemma scenes and report a credential-free source contract score."""

import argparse
import json
import time
from pathlib import Path

import torch
from case_selection import select_cases
from model_resolution import BASE_MODEL, resolve_model
from peft import PeftModel
from prepare_pilot import SYSTEM
from source_checks import source_contract
from transformers import AutoConfig, AutoModelForImageTextToText, AutoProcessor

from halo.model_loading.finalization import finalize_loaded_model
from halo.models.attention.selection import resolve_build_attn_implementation

ROOT = Path(__file__).resolve().parent
def prompt_for(row: dict) -> list[dict[str, str]]:
    user = row["brief"]
    if row["mode"] == "edit":
        previous = (ROOT / row["previous_source"]).read_text()
        user = f"Previous scene:\n```python\n{previous}\n```\n\nEdit request: {user}"
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True, help="base, auto, or a local/Hub PEFT adapter")
    parser.add_argument("--base-revision", required=True)
    parser.add_argument("--split", choices=("dev", "test"), required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--max-new-tokens", type=int, default=2048)
    parser.add_argument("--mode", choices=("create", "edit"), help="Optional mode filter for a pilot")
    parser.add_argument("--creation-repetition-penalty", type=float, default=1.0)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--case-list", type=Path, help="Frozen test subset with original indices and manifest hash")
    args = parser.parse_args()
    if args.creation_repetition_penalty < 1.0:
        parser.error("--creation-repetition-penalty must be at least 1.0")
    if args.case_list and (args.split != "test" or args.mode or args.limit is not None):
        parser.error("--case-list requires --split test and cannot combine with --mode or --limit")
    selected_model = resolve_model(args.model, Path.cwd() / "competition/submission.yaml")
    args.out.mkdir(parents=True, exist_ok=False)
    manifest_path = ROOT / "data" / f"{args.split}.jsonl"
    rows = select_cases(manifest_path, args.case_list) if args.case_list else list(enumerate(json.loads(line) for line in manifest_path.read_text().splitlines()))
    if args.mode:
        rows = [(index, row) for index, row in rows if row["mode"] == args.mode]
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
    if selected_model not in ("base", BASE_MODEL):
        model = PeftModel.from_pretrained(model, selected_model)
    model.eval()
    records = []
    for index, row in rows:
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
                repetition_penalty=args.creation_repetition_penalty if row["mode"] == "create" else 1.0,
            )
        generated = output[0][inputs["input_ids"].shape[-1] :]
        source = processor.tokenizer.decode(generated, skip_special_tokens=True)
        verdict = source_contract(source)
        record = {
            "case_id": row["case_id"],
            "group_id": row["group_id"],
            "mode": row["mode"],
            "seed": args.seed + index,
            "source": source,
            "source_contract": verdict,
            "generation_seconds": round(time.monotonic() - start, 3),
            "generated_tokens": len(generated),
            "hit_token_limit": len(generated) >= args.max_new_tokens,
        }
        records.append(record)
        (args.out / "generations.jsonl").open("a").write(json.dumps(record) + "\n")
    passed = sum(record["source_contract"]["pass"] for record in records)
    summary = {
        "metric": "source_contract_pass_rate; not a visual score",
        "model": selected_model,
        "base_model": BASE_MODEL,
        "base_revision": args.base_revision,
        "split": args.split,
        "seed": args.seed,
        "mode_filter": args.mode,
        "case_list": str(args.case_list) if args.case_list else None,
        "creation_repetition_penalty": args.creation_repetition_penalty,
        "passed": passed,
        "attempted": len(records),
        "rate": passed / len(records) if records else None,
    }
    (args.out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
