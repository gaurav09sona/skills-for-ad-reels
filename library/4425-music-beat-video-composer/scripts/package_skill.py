"""Validate and package the skill for manual SkillHub upload.

The zip root contains SKILL.md directly (no enclosing folder). Only the files
that belong in the published skill are included; tests and local artifacts are
excluded.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DIST = SKILL_ROOT.parent / "dist"

REQUIRED_FIELDS = ("name", "slug", "displayName", "version", "summary", "description", "license")
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,127}$")
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?$")

EXCLUDED_DIRS = {".git", "__pycache__", ".venv", "dist", "tests", ".pytest_cache"}
EXCLUDED_SUFFIXES = {".pyc", ".pyo", ".sqlite3", ".wav", ".mp4", ".db"}
EXCLUDED_NAMES = {".DS_Store"}

SECRET_PATTERNS = (
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"skh_[A-Za-z0-9]{16,}"),
    re.compile(r"(?i)aws_secret_access_key\s*[:=]\s*['\"][^'\"]{8,}"),
)


def parse_frontmatter(text: str) -> dict[str, str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("SKILL.md must start with --- frontmatter")
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        raise ValueError("SKILL.md frontmatter is not closed with ---") from None
    fields: dict[str, str] = {}
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("-"):
            continue
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip().strip('"').strip("'")
    return fields


def validate_metadata(fields: dict[str, str]) -> None:
    missing = [key for key in REQUIRED_FIELDS if not fields.get(key)]
    if missing:
        raise ValueError("Missing required SKILL.md frontmatter fields: " + ", ".join(missing))
    if not SLUG_RE.match(fields["slug"]):
        raise ValueError(f"Invalid slug (kebab-case, 2-128 chars): {fields['slug']!r}")
    if not SEMVER_RE.match(fields["version"]):
        raise ValueError(f"Invalid version (SemVer): {fields['version']!r}")
    if fields["license"].upper() != "MIT":
        print(f"WARNING: license is {fields['license']!r}, not MIT", file=sys.stderr)


def iter_payload_files() -> list[Path]:
    files: list[Path] = []
    for path in sorted(SKILL_ROOT.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(SKILL_ROOT)
        if any(part in EXCLUDED_DIRS for part in rel.parts):
            continue
        if path.suffix.lower() in EXCLUDED_SUFFIXES:
            continue
        if path.name in EXCLUDED_NAMES:
            continue
        if any(part.startswith(".") and part not in {".gitignore"} for part in rel.parts):
            continue
        files.append(path)
    return files


def scan_secrets(files: list[Path]) -> None:
    hits: list[str] = []
    for path in files:
        if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".ico"}:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for pattern in SECRET_PATTERNS:
            if pattern.search(text):
                hits.append(str(path.relative_to(SKILL_ROOT)))
                break
    if hits:
        raise ValueError("Potential secret(s) found in: " + ", ".join(hits))


def build_zip(files: list[Path], fields: dict[str, str], dist_dir: Path) -> Path:
    dist_dir.mkdir(parents=True, exist_ok=True)
    zip_path = dist_dir / f"{fields['slug']}-{fields['version']}.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for path in files:
            arcname = path.relative_to(SKILL_ROOT).as_posix()
            zf.write(path, arcname)
    return zip_path


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate and zip this skill for manual SkillHub upload")
    ap.add_argument("--out-dir", default=str(DEFAULT_DIST), help="Directory for the generated zip")
    args = ap.parse_args()

    skill_md = SKILL_ROOT / "SKILL.md"
    if not skill_md.is_file():
        raise SystemExit(f"SKILL.md not found at {skill_md}")
    fields = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
    validate_metadata(fields)

    files = iter_payload_files()
    if skill_md not in files:
        raise SystemExit("SKILL.md was unexpectedly excluded from the package")
    scan_secrets(files)

    total_bytes = sum(path.stat().st_size for path in files)
    if total_bytes > 10 * 1024 * 1024:
        raise SystemExit(f"Uncompressed payload is {total_bytes} bytes, over the 10 MB limit")
    if len(files) > 200:
        raise SystemExit(f"Payload has {len(files)} files, over the 200-file limit")

    zip_path = build_zip(files, fields, Path(args.out_dir).expanduser().resolve())
    zip_bytes = zip_path.stat().st_size
    if zip_bytes > 10 * 1024 * 1024:
        raise SystemExit(f"Zip is {zip_bytes} bytes, over the 10 MB limit")

    with zipfile.ZipFile(zip_path) as zf:
        names = zf.namelist()
    if "SKILL.md" not in names:
        raise SystemExit("Generated zip does not contain SKILL.md at its root")

    summary = {
        "zip": str(zip_path),
        "files": len(files),
        "uncompressed_bytes": total_bytes,
        "zip_bytes": zip_bytes,
        "sha256": sha256_file(zip_path),
        "slug": fields["slug"],
        "version": fields["version"],
        "displayName": fields["displayName"],
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print("\nManual upload checklist:")
    print("  1. Sign in to SkillHub and open the publish page.")
    print("  2. Upload the zip above (SKILL.md is at the zip root).")
    print("  3. Confirm slug/displayName/version/summary/license match SKILL.md.")
    print("  4. Optionally upload a 256x256 or larger icon.")
    print("  5. Submit for review (usually 1-2 business days).")
    print("  The package contains no keys, tokens, or user-specific absolute paths.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
