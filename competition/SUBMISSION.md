# Submission

## Track

- Track: ft-gemma
- Model: google/gemma-4-E2B-it
- Best-use tracks: none claimed
- Team lead: @omkar-12bits
- Branch of the public fork that holds the final code: `ft-gemma`
- Public writeup: https://huggingface.co/spaces/bitsTobyte/halo-manim-gemma4
- X post: https://x.com/Cursor0P/status/2132380808774324662

## What changed and why

Halo SFT trained a LoRA adapter for the pinned Gemma 4 E2B instruction model on 37 Manim creation and edit conversations. The selected recipe is `competition/manim_agent/configs/final-e2b-lora-v2.yaml`, and the [public adapter](https://huggingface.co/bitsTobyte/halo-manim-gemma4-e2b-lora/tree/fa30a7d5425035efca05b144fc03c4887843fe9c) is checkpoint-74. [Public data and evaluation code](https://huggingface.co/datasets/bitsTobyte/halo-manim-gemma4-data/tree/ba6e628bab8ed93177ab1cd64f6b7d44c8a54e0f) are pinned. The output contract asks for a complete `class Main(Scene)` program; source-contract gains are concentrated in targeted edits.

## Result

On a score-independent six-case rerun subset, the base passed 0/18 first-response source checks and v2 passed 12/18 (66.6666666666%, truncated down) across matched seeds 42, 43 and 44. V2 passed 5/6, 4/6 and 3/6 by seed; creation was 3/9 and edits 9/9, against zero base passes. The separate full 36-case test gave base 0/108 and v2 70/108 source passes. All runs used one RTX 6000 PRO, temperature 0.2, top-p 0.9 and a 3,072-token output limit. Source passes do not establish visible animation quality. Local macOS review found 30/108 v2 manual visual passes on the full test, all edits; creation had 0/54, and the six-case subset had 0/18.

## How to reproduce

A private selector check in the Halo image reproduced the seed-42 source counts, base 0/6 and v2 5/6, in 444 GPU running seconds. `run.command` and `finetune.eval_command` download the pinned public dataset, select the base or published adapter from this checkout's manifest, and score the frozen six-case subset. Set `HALO_REPRO_SEED` to 42, 43 or 44 for a matched run. A credential-free run from clean base and submitted checkouts, and its cold-cache runtime, remain untested.

## What it builds on

The pinned `sebastianboehler/autoresearch-manim` dataset revision `31231ff601a0352872a1c6519faba7b97034f2b3` supplies adapted creation examples. Row-level MIT tags and source paths are retained in the dataset metadata.

## Limits

The official Halo image lacks Manim and FFmpeg. Its source score is distinct from local renders and manual video review. Creation from scratch remains unreliable; no general coding improvement is claimed.

## Acknowledgment

- Rules read and accepted by: @omkar-12bits, 2026-12-13
