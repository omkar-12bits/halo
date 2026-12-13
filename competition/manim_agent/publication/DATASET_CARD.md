---
license: other
language:
- en
task_categories:
- text-generation
tags:
- white-circle-halo-competition
- manim
- gemma4
---

# Manim scene instructions and edits

This dataset supports the White Circle Halo Competition `ft-gemma` submission. A model receives a creation brief or a previous Manim scene with an edit request. It returns one complete Python program containing `class Main(Scene)`.

The final SFT set has 37 rows: 23 creation answers adapted from the pinned `sebastianboehler/autoresearch-manim` dataset and 14 edit answers written for this submission. The creation rows retain their row-level MIT tags and upstream paths in `final_metadata.jsonl`. The edits and starting scenes are original work. The upstream dataset has mixed provenance; its repository-level metadata does not license every row. `SOURCE_NOTICES.md` records the source review. Three otherwise renderable seed rows were excluded because their topics overlap final-test scene families.

The evaluation files have 12 development cases and 36 final-test cases. Related templates and edits share a family, and the train, development and final-test families are disjoint. The evaluation cases contain briefs and fixed previous scenes, not target code from the SFT set.

All 37 SFT answers rendered in one local macOS run with Manim Community 0.22.1, Cairo and FFmpeg. The per-row results are in `local_render_results.json`. This does not establish that the official Halo image can render them; that image lacks Manim and FFmpeg. The rows were screened for the 5–15 second contract and the source restrictions before training. Rendering alone does not establish that an animation follows its brief.

`prepare_final.py` reconstructs the training rows from the pinned upstream revision `31231ff601a0352872a1c6519faba7b97034f2b3` and the original fixtures. `build_manifests.py` generates the family-separated development and final-test manifests. The `messages` field contains system, user and assistant turns for Halo SFT. For edits, the user turn includes the complete starting scene.

Do not treat the final-test cases as training data. The base and tuned models use the same frozen prompts, seeds and generation settings during evaluation.
