from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import configure_runtime_environment, runtime_root, venv_python  # noqa: E402

COMMANDS = {
    "index": "library_index.py",
    "catalog": "library_catalog.py",
    "compile": "timeline_compiler.py",
    "render": "renderer.py",
}
RUNTIME_COMMANDS = {
    "analyze": "analyze_music.py",
}
REMOVED_COMMANDS = {
    "plan": "Local algorithmic planning was removed. Author director_timeline.json, then run compile.",
    "generate": "One-command algorithmic generation was removed. Use index -> catalog -> analyze -> direct -> compile -> render.",
}


def usage() -> None:
    print(
        "Usage: python3 scripts/mvc.py <command> [args]\n"
        "       py -3 scripts\\mvc.py <command> [args]   (Windows)\n\n"
        "Commands:\n"
        "  doctor      Check FFmpeg, isolated runtime, and All-In-One-Infer\n"
        "  bootstrap   Create/rebuild isolated Python runtime after an explicit CPU/GPU/MPS choice\n"
        "  selftest    Test indexing, director timeline compilation, and FFmpeg rendering\n"
        "  show-paths   Show persisted and resolved runtime/dependency paths\n"
        "  configure-paths  Persist non-default runtime/dependency paths for future runs\n"
        "  index       Scan a filename-labeled media library into SQLite (no ML runtime needed)\n"
        "  catalog     Export indexed clip facts for the LLM director (no ML runtime needed)\n"
        "  analyze     Trim leading silence and analyze music facts with All-In-One-Infer (needs runtime)\n"
        "  compile     Validate an LLM-authored director timeline and compile trusted render data (no ML runtime needed)\n"
        "  render      Render a compiled director timeline with FFmpeg (no ML runtime needed)\n"
    )


def run_current(script: str, args: list[str]) -> int:
    return subprocess.call([sys.executable, str(HERE / script), *args])


def run_runtime(script: str, args: list[str]) -> int:
    py = venv_python(runtime_root())
    if not py.exists():
        print(
            "Isolated analysis runtime not found. Run: python3 scripts/mvc.py bootstrap --accelerator <gpu|mps|cpu>\n"
            "Only 'analyze' needs the ML runtime; index/catalog/compile/render run with the current Python.",
            file=sys.stderr,
        )
        return 4
    return subprocess.call([str(py), str(HERE / script), *args])


def main() -> int:
    configure_runtime_environment()
    if len(sys.argv) < 2 or sys.argv[1] in {"-h", "--help", "help"}:
        usage()
        return 0
    command = sys.argv[1]
    args = sys.argv[2:]
    if command in REMOVED_COMMANDS:
        print(REMOVED_COMMANDS[command], file=sys.stderr)
        return 2
    if command == "doctor":
        return run_current("doctor.py", args)
    if command == "bootstrap":
        return run_current("bootstrap.py", args)
    if command == "selftest":
        return run_current("selftest.py", args)
    if command == "show-paths":
        return run_current("path_config.py", ["show", *args])
    if command == "configure-paths":
        return run_current("path_config.py", ["configure", *args])
    runtime_script = RUNTIME_COMMANDS.get(command)
    if runtime_script:
        return run_runtime(runtime_script, args)
    script = COMMANDS.get(command)
    if not script:
        print(f"Unknown command: {command}", file=sys.stderr)
        usage()
        return 2
    return run_current(script, args)


if __name__ == "__main__":
    raise SystemExit(main())
