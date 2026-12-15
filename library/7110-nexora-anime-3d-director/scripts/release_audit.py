#!/usr/bin/env python3
"""Audit the NEXORA source tree before packaging or uploading the Claude Skill."""
from __future__ import annotations
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "SKILL.md", "README.md", "LICENSE", "package.json", "requirements.txt",
    "scripts/doctor.py", "scripts/create_project.py", "scripts/create_and_produce.py",
    "scripts/produce.py", "scripts/audio_director.py", "scripts/emotional_voice_direction.py",
    "scripts/transcribe_whisper.py", "scripts/lipsync_from_audio.py", "scripts/generate_visemes.py",
    "scripts/analyze_audio_motion.py", "scripts/validate_motion_plan.py", "scripts/render_3d.mjs",
    "scripts/render_args.mjs", "scripts/quality_check.py", "scripts/automatic_quality_control.py",
    "scripts/davinci_fcpxml.py", "scripts/mocap_extract.py", "scripts/mocap_retarget.py",
    "scripts/providers/runway_client.py", "scripts/providers/openai_image.py",
    "web/main.js", "web/motion.js", "web/cinematic-camera.js", "web/phoneme-viseme.js",
    "skills/nexora-animation-director/SKILL.md", "skills/nexora-audio-director/SKILL.md",
    "skills/nexora-motion-controller/SKILL.md", "docs/COMPLETE_CAPABILITY_MATRIX.md",
    "docs/DEPENDENCIES_VERIFIED_2026-11-29.md", "examples/motion_plan.anime-fight.sample.json",
]


def run(cmd: list[str], label: str, checks: list[dict], cwd: Path = ROOT) -> bool:
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    checks.append({"name": label, "status": "passed" if p.returncode == 0 else "failed",
                   "returncode": p.returncode,
                   "detail": (p.stdout + p.stderr)[-2500:].strip()})
    return p.returncode == 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--quick", action="store_true", help="Check files and metadata only; skip language syntax checks.")
    args = ap.parse_args()
    checks: list[dict] = []
    missing = [rel for rel in REQUIRED if not (ROOT / rel).is_file()]
    checks.append({"name": "required-source-files", "status": "passed" if not missing else "failed", "missing": missing})

    try:
        package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
        exact = {
            "three": "0.187.0",
            "@pixiv/three-vrm": "3.6.0",
            "@pixiv/three-vrm-animation": "3.6.0",
            "playwright": "1.65.1",
        }
        mismatches = {k: {"expected": v, "actual": package.get("dependencies", {}).get(k)}
                      for k, v in exact.items() if package.get("dependencies", {}).get(k) != v}
        okay = package.get("version") == "1.9.0" and not mismatches
        checks.append({"name": "package-version-and-pinned-dependencies", "status": "passed" if okay else "failed",
                       "version": package.get("version"), "mismatches": mismatches})
    except Exception as exc:
        checks.append({"name": "package-version-and-pinned-dependencies", "status": "failed", "detail": str(exc)})

    root_skill = (ROOT / "SKILL.md").read_bytes() if (ROOT / "SKILL.md").exists() else b""
    nested_skill_path = ROOT / "skills" / "nexora-animation-director" / "SKILL.md"
    nested_skill = nested_skill_path.read_bytes() if nested_skill_path.exists() else b""
    checks.append({"name": "root-and-nested-director-skill-match", "status": "passed" if root_skill and root_skill == nested_skill else "failed"})

    bad = []
    for p in ROOT.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT)
        if p.name == ".env" or p.name == ".env.example": bad.append(str(rel))
        if "node_modules" in rel.parts or ".venv" in rel.parts: bad.append(str(rel))
        if p.suffix.lower() == ".pyc": continue
        if p.suffix.lower() in {".onnx", ".task", ".pt", ".pth", ".safetensors"}: bad.append(str(rel))
    bad = sorted(set(bad))
    checks.append({"name": "no-secrets-model-weights-or-runtime-vendor-folders", "status": "passed" if not bad else "failed", "unexpected": bad})

    if not args.quick:
        py_files = [str(p.relative_to(ROOT)) for p in (ROOT / "scripts").rglob("*.py")]
        checks.append({"name": "python-source-count", "status": "passed" if py_files else "failed", "count": len(py_files)})
        ok = run([sys.executable, "-m", "compileall", "-q", "scripts"], "python-compileall", checks)
        node = subprocess.run(["node", "--version"], capture_output=True, text=True)
        if node.returncode == 0:
            for p in sorted((ROOT / "web").glob("*.js")) + sorted((ROOT / "scripts").glob("*.mjs")):
                ok = run(["node", "--check", str(p.relative_to(ROOT))], f"node-check:{p.relative_to(ROOT)}", checks) and ok
        else:
            checks.append({"name": "node-runtime", "status": "skipped", "detail": "Node is not installed."})
        for sh in [ROOT / "scripts" / "setup_runtime.sh", ROOT / "scripts" / "install_optional_tools.sh", ROOT / "RUN_NEXORA.sh"]:
            if sh.exists(): ok = run(["bash", "-n", str(sh.relative_to(ROOT))], f"bash-check:{sh.relative_to(ROOT)}", checks) and ok

    failed = sum(1 for item in checks if item.get("status") == "failed")
    result = {"release": "NEXORA 1.9.0", "status": "passed" if failed == 0 else "failed",
              "checks": checks, "checkCount": len(checks), "failedCount": failed}
    out = ROOT / "docs" / "RELEASE_AUDIT_v1.9.0.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if failed == 0 else 1

if __name__ == "__main__":
    raise SystemExit(main())
