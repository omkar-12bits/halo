"""Render fresh GPU generations locally after the source contract check."""

import argparse
import json
import os
import re
import resource
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from source_checks import source_contract

WALL_TIMEOUT_SECONDS = 120
CPU_TIMEOUT_SECONDS = 90
MAX_OUTPUT_FILE_BYTES = 100 * 1024 * 1024


def sandbox_profile(worker: Path, manim: Path) -> str:
    """Deny network and common private files while retaining Python/Manim runtime reads."""
    home = Path.home().resolve()
    runtime_names = set()
    for runtime in (manim.resolve(), Path(sys.executable).resolve()):
        if runtime.is_relative_to(home):
            runtime_names.add(runtime.relative_to(home).parts[0])
    denied = [child.resolve() for child in home.iterdir() if child.name not in runtime_names]
    # The Manim tool lives under .local; its data and caches are not needed from the real home.
    denied.extend((home / ".local" / "share" / name).resolve() for name in ("huggingface", "keyrings", "gh", "aws", "codex"))
    def quote(path: Path) -> str:
        return json.dumps(str(path))
    read_rules = "\n".join(f"(deny file-read* (subpath {quote(path)}))" for path in denied)
    return (
        "(version 1)\n(allow default)\n(deny network*)\n"
        + read_rules
        + f"\n(deny file-write* (subpath {quote(home)}))\n"
        + f"(allow file-write* (subpath {quote(worker)}))\n"
    )


def resource_limits() -> None:
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_TIMEOUT_SECONDS, CPU_TIMEOUT_SECONDS))
    resource.setrlimit(resource.RLIMIT_FSIZE, (MAX_OUTPUT_FILE_BYTES, MAX_OUTPUT_FILE_BYTES))
    resource.setrlimit(resource.RLIMIT_NOFILE, (256, 256))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--generations", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    if sys.platform != "darwin" or not Path("/usr/bin/sandbox-exec").exists():
        raise RuntimeError("Generated-code rendering requires macOS sandbox-exec on this runner")
    manim_name = shutil.which("manim")
    ffmpeg_name = shutil.which("ffmpeg")
    if manim_name is None or ffmpeg_name is None:
        raise RuntimeError("Manim and FFmpeg must be installed before local rendering")
    manim = Path(manim_name).resolve()
    ffmpeg = Path(ffmpeg_name).resolve()
    temp_root = Path(tempfile.gettempdir()).resolve()
    if not any(args.out.resolve().is_relative_to(root) for root in (temp_root, Path("/private/tmp"))):
        raise ValueError(f"Render output must be under {temp_root} or /private/tmp")
    args.out.mkdir(parents=True, exist_ok=False)
    rows = [json.loads(line) for line in args.generations.read_text().splitlines()]
    results = []
    for index, row in enumerate(rows):
        case_id = row["case_id"]
        if re.fullmatch(r"[a-z0-9_]+", case_id) is None:
            raise ValueError(f"Unsafe case ID at row {index}")
        source = row["source"]
        check = source_contract(source)
        result = {"case_id": case_id, "seed": row["seed"], "source_contract": check, "rendered": False}
        if not check["pass"]:
            result["reason"] = "Source contract failed; no render attempted"
        else:
            worker = args.out / f"{index:03d}_{case_id}"
            worker.mkdir()
            (worker / "temp").mkdir()
            (worker / "cache").mkdir()
            (worker / "matplotlib").mkdir()
            script = worker / "scene.py"
            script.write_text(source)
            profile = worker / "sandbox.sb"
            profile.write_text(sandbox_profile(worker, manim))
            clean_env = {
                "PATH": os.pathsep.join((str(manim.parent), str(ffmpeg.parent), "/usr/bin", "/bin")),
                "HOME": str(worker),
                "TMPDIR": str(worker / "temp"),
                "XDG_CACHE_HOME": str(worker / "cache"),
                "MPLCONFIGDIR": str(worker / "matplotlib"),
                "PYTHONDONTWRITEBYTECODE": "1",
                "LANG": os.environ.get("LANG", "C.UTF-8"),
            }
            start = time.monotonic()
            try:
                process = subprocess.Popen(
                    ["/usr/bin/sandbox-exec", "-f", str(profile), str(manim), "-ql", "--renderer=cairo", "--media_dir", str(worker / "media"), str(script), "Main"],
                    env=clean_env,
                    cwd=worker,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    start_new_session=True,
                    preexec_fn=resource_limits,
                )
                _, stderr = process.communicate(timeout=WALL_TIMEOUT_SECONDS)
                videos = list((worker / "media").rglob("Main.mp4"))
                result["rendered"] = process.returncode == 0 and len(videos) == 1
                result["local_render_seconds"] = round(time.monotonic() - start, 3)
                if result["rendered"]:
                    result["video"] = str(videos[0])
                else:
                    result["reason"] = stderr[-800:]
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                process.communicate()
                result["reason"] = f"Local render timed out at {WALL_TIMEOUT_SECONDS} seconds"
        results.append(result)
        print(json.dumps(result))  # noqa: T201
    summary = {
        "environment": "local macOS Manim Community 0.22.1, macOS sandbox-exec, no inherited credentials, network denied, selected home paths denied; not the official Halo image",
        "isolation_limitations": "Other temporary files may be readable. macOS refused a finite RLIMIT_AS, so there is no hard memory limit.",
        "attempted": len(results),
        "source_contract_passed": sum(r["source_contract"]["pass"] for r in results),
        "rendered": sum(r["rendered"] for r in results),
        "records": results,
    }
    (args.out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
