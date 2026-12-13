"""Build the screened creation and original edit SFT set from pinned inputs."""

import argparse
import ast
import hashlib
import json
from pathlib import Path

from prepare_pilot import SEED_REVISION, normalize_scene, row_messages

ROOT = Path(__file__).resolve().parent
SEED_IDS = (
    "electrical_rc_time_constant",
    "neuroscience_action_potential_story",
    "quantum_energy_gap_absorption",
    "cs_dijkstra_frontier",
    "astronomy_exoplanet_transit_curve",
    "math_parametric_curve_probe",
    "candidate_consumer_surplus_story",
    "candidate_diminishing_marginal_utility_story",
    "physics_streamlines_divergence_demo",
    "cs_linear_probing_collision",
    "candidate_bayes_prior_posterior_story",
    "candidate_osmosis_membrane_story",
    "candidate_population_tuning_curve_story",
    "candidate_equilibrium_shift_story",
    "candidate_lorenz_curve_inequality_story",
    "networking_tcp_aimd",
    "materials_stress_strain_yield",
    "physiology_oxygen_binding_curve",
    "linguistics_constituent_substitution",
    "climate_energy_imbalance",
    "candidate_merge_sort_split_merge_story",
    "control_step_response_story",
    "mechanical_torque_lever_arm",
    "cybersecurity_hash_avalanche",
    "biology_membrane_net_diffusion",
    "epidemiology_reproduction_threshold",
)

# Each replacement is exact, unambiguous, and changes only the requested feature.
EDIT_SPECS = (
    ("packet_ack_yellow", "packet_flow.py", "Change only the returning acknowledgement from green to yellow; preserve the nodes, labels, red forward packet, and timing.", "packet.set_color(GREEN)", "packet.set_color(YELLOW)"),
    ("packet_forward_blue", "packet_flow.py", "Change only the forward packet from red to blue; preserve its route, the green return, and all nodes.", "color=RED)", "color=BLUE)"),
    ("packet_labels_xyz", "packet_flow.py", "Change the three node labels from A/B/C to X/Y/Z; preserve positions, packet colors, and motion.", 'zip("ABC", nodes, strict=True)', 'zip("XYZ", nodes, strict=True)'),
    ("packet_nodes_orange", "packet_flow.py", "Make the three node outlines orange; preserve labels, positions, packet colors, and travel direction.", "Circle(radius=0.5, color=BLUE)", "Circle(radius=0.5, color=ORANGE)"),
    ("packet_forward_purple", "packet_flow.py", "Make the forward packet purple; preserve the nodes and the green return path.", "color=RED)", "color=PURPLE)"),
    ("packet_nodes_closer", "packet_flow.py", "Move the outer nodes closer to the center at x=-2.5 and x=2.5; keep the labels and packet traversal order.", "(-3, 0, 3)", "(-2.5, 0, 2.5)"),
    ("packet_large_dot", "packet_flow.py", "Make the moving packet dot visibly larger; preserve its color sequence and travel route.", "color=RED)", "color=RED, radius=0.14)"),
    ("timeline_middle_review", "timeline.py", "Change only the middle milestone label to Review; preserve all positions and marker motion.", '"Build"', '"Review"'),
    ("timeline_marker_blue", "timeline.py", "Make only the moving marker blue; preserve the milestone labels and its route.", "Triangle(color=YELLOW)", "Triangle(color=BLUE)"),
    ("timeline_line_orange", "timeline.py", "Make the horizontal timeline line orange; preserve the dots, labels, and marker motion.", "Line(LEFT * 4, RIGHT * 4)", "Line(LEFT * 4, RIGHT * 4, color=ORANGE)"),
    ("timeline_first_plan", "timeline.py", "Rename only the first milestone from Start to Plan; preserve the remaining labels and marker motion.", '"Start"', '"Plan"'),
    ("timeline_square_marker", "timeline.py", "Use a square instead of a triangle for the moving marker; preserve its yellow color and route.", "Triangle(color=YELLOW)", "Square(color=YELLOW)"),
    ("timeline_faster_marker", "timeline.py", "Make the moving marker travel each segment in one second; preserve the labels and route.", "run_time=1.5", "run_time=1"),
    ("timeline_last_done", "timeline.py", "Rename only the last milestone from Finish to Done; preserve the other labels and marker motion.", '"Finish"', '"Done"'),
)


def digest(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def build(seed_file: Path) -> tuple[list[dict], list[dict]]:
    seed_rows = {row["case_id"]: row for row in (json.loads(line) for line in seed_file.read_text().splitlines())}
    rows, metadata = [], []
    for case_id in SEED_IDS:
        seed = seed_rows[case_id]
        if seed.get("license") != "MIT" or seed.get("source_url"):
            raise ValueError(f"Unreviewed source rights: {case_id}")
        answer = normalize_scene(seed["messages"][-1]["content"], seed["entry_scene"])
        tree = ast.parse(answer)
        imports = [node for node in tree.body if isinstance(node, (ast.Import, ast.ImportFrom))]
        if not imports or any(not isinstance(node, ast.ImportFrom) or node.module != "manim" for node in imports):
            raise ValueError(f"Non-Manim import: {case_id}")
        if any(token in answer for token in ("MathTex(", "Tex(", "NumberLine(", "ImageMobject(", "SVGMobject(")):
            raise ValueError(f"Unsupported dependency: {case_id}")
        rows.append({"messages": row_messages(seed["prompt"], answer)})
        metadata.append({"case_id": case_id, "group_id": case_id, "mode": "create", "source_repo": "sebastianboehler/autoresearch-manim", "source_revision": SEED_REVISION, "source_repo_path": seed.get("source_repo_path"), "license": "MIT", "answer_sha256": digest(answer), "local_render_screen": "see data/full/local_render_results.json"})
    for case_id, fixture, brief, old, new in EDIT_SPECS:
        previous = (ROOT / "fixtures" / fixture).read_text()
        if previous.count(old) != 1:
            raise ValueError(f"Ambiguous edit: {case_id}")
        answer = previous.replace(old, new, 1)
        ast.parse(answer)
        rows.append({"messages": row_messages(brief, answer, previous)})
        metadata.append({"case_id": case_id, "group_id": fixture.removesuffix(".py"), "mode": "edit", "source_repo": "original for this submission", "license": "original", "previous_sha256": digest(previous), "answer_sha256": digest(answer), "local_render_screen": "see data/full/local_render_results.json"})
    return rows, metadata


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed-file", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=ROOT / "data/full/full_sft.jsonl")
    parser.add_argument("--metadata-out", type=Path, default=ROOT / "data/full/full_metadata.jsonl")
    args = parser.parse_args()
    rows, metadata = build(args.seed_file)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("".join(json.dumps(row) + "\n" for row in rows))
    args.metadata_out.write_text("".join(json.dumps(row) + "\n" for row in metadata))
    print(json.dumps({"creation_rows": len(SEED_IDS), "edit_rows": len(EDIT_SPECS), "output": str(args.out)}))  # noqa: T201


if __name__ == "__main__":
    main()
