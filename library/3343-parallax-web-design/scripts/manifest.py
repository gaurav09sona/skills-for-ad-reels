"""Sequence-manifest generation and validation. Stdlib-only.

The manifest contract lives in references/sequence-manifest.schema.json.
This module builds manifests from extracted frame directories, validates them
against the schema with a small built-in validator (no third-party runtime
dependency), and writes them atomically so a failed build can never leave a
manifest that claims success.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from media_probe import image_size

GENERATOR_NAME = "parallax-web-design"
GENERATOR_VERSION = "0.2.0"
SCHEMA_PATH = Path(__file__).resolve().parents[1] / "references" / "sequence-manifest.schema.json"

MANIFEST_FILENAME = "sequence-manifest.json"


class ManifestError(ValueError):
    pass


def sha256_file(path: Path, chunk: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            block = fh.read(chunk)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def generation_timestamp() -> str:
    """ISO-8601 UTC; honors SOURCE_DATE_EPOCH for reproducible builds."""
    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    if epoch and epoch.isdigit():
        dt = datetime.fromtimestamp(int(epoch), tz=timezone.utc)
    else:
        dt = datetime.now(tz=timezone.utc)
    return dt.replace(microsecond=0).isoformat().replace("+00:00", "Z")


def aspect_ratio(width: int, height: int) -> str:
    g = math.gcd(width, height) or 1
    return f"{width // g}:{height // g}"


def collect_profile_frames(
    frames_dir: Path,
    expected_count: int,
    fmt: str,
    expected_width: int | None = None,
    expected_height: int | None = None,
    start_index: int = 1,
    pad: int = 4,
    hash_frames: bool = True,
) -> list[dict]:
    """Enumerate, verify, and hash a frame directory.

    Raises ManifestError on missing frames, numbering gaps, or inconsistent
    dimensions. Dimensions are header-sniffed (PNG/JPEG/WebP); formats we
    cannot sniff (AVIF) skip the dimension check.
    """
    if not frames_dir.is_dir():
        raise ManifestError(f"frame directory missing: {frames_dir}")

    name_re = re.compile(rf"^frame_(\d{{{pad}}})\.{re.escape(fmt)}$")
    found: dict[int, Path] = {}
    for p in frames_dir.iterdir():
        m = name_re.match(p.name)
        if m:
            found[int(m.group(1))] = p

    expected = list(range(start_index, start_index + expected_count))
    missing = [i for i in expected if i not in found]
    if missing:
        raise ManifestError(
            f"{frames_dir}: missing {len(missing)} frame(s), e.g. frame_{missing[0]:0{pad}d}.{fmt}"
        )
    extra = sorted(set(found) - set(expected))
    if extra:
        raise ManifestError(
            f"{frames_dir}: unexpected frame numbering — found frame_{extra[0]:0{pad}d}.{fmt} "
            f"outside expected range {start_index}..{start_index + expected_count - 1}"
        )

    frames: list[dict] = []
    dims_seen: tuple[int, int] | None = None
    for i in expected:
        p = found[i]
        size = p.stat().st_size
        if size == 0:
            raise ManifestError(f"{p.name} is empty")
        dims = image_size(p)
        if dims is not None:
            if dims_seen is None:
                dims_seen = dims
            elif dims != dims_seen:
                raise ManifestError(
                    f"{p.name} is {dims[0]}x{dims[1]}, but earlier frames are "
                    f"{dims_seen[0]}x{dims_seen[1]} — inconsistent frame dimensions"
                )
            if expected_width and dims[0] != expected_width:
                raise ManifestError(
                    f"{p.name} width {dims[0]} != expected {expected_width}"
                )
            if expected_height and dims[1] != expected_height:
                raise ManifestError(
                    f"{p.name} height {dims[1]} != expected {expected_height}"
                )
        entry = {"file": p.name, "bytes": size}
        if hash_frames:
            entry["sha256"] = sha256_file(p)
        frames.append(entry)
    return frames


def build_profile_entry(
    name: str,
    frames_dir: Path,
    rel_dir: str,
    *,
    viewport_class: str,
    width: int,
    height: int | None,
    fmt: str,
    quality: int,
    frame_count: int,
    fallback_profile: str | None,
    start_index: int = 1,
    pad: int = 4,
    hash_frames: bool = True,
) -> dict:
    frames = collect_profile_frames(
        frames_dir, frame_count, fmt,
        expected_width=width, expected_height=height,
        start_index=start_index, pad=pad, hash_frames=hash_frames,
    )
    total = sum(f["bytes"] for f in frames)
    # Use sniffed height when the profile has no fixed height (aspect preserved).
    eff_height = height
    if eff_height is None:
        dims = image_size(frames_dir / frames[0]["file"])
        eff_height = dims[1] if dims else max(1, round(width * 9 / 16))
    decoded = frame_count * width * eff_height * 4
    return {
        "viewportClass": viewport_class,
        "width": width,
        "height": height,
        "format": fmt,
        "quality": quality,
        "frameCount": frame_count,
        "filenamePattern": f"{rel_dir}/frame_{{index}}.{fmt}",
        "aspectRatio": aspect_ratio(width, eff_height),
        "totalBytes": total,
        "decodedBytesApprox": decoded,
        "fallbackProfile": fallback_profile,
        "frames": frames,
    }


def build_manifest(
    *,
    source_path: Path,
    source_info: dict,
    source_sha256: str | None = None,
    polish: str,
    frame_count: int,
    poster_rel: str,
    poster_bytes: int,
    poster_source_frame: int,
    extraction: dict,
    profiles: dict[str, dict],
    contact_sheet: dict | None = None,
    warnings: list[str] | None = None,
    start_index: int = 1,
    pad: int = 4,
    hash_frames: bool = True,
) -> dict:
    total = sum(p["totalBytes"] for p in profiles.values()) + poster_bytes
    if contact_sheet:
        total += contact_sheet["bytes"]
    manifest = {
        "schemaVersion": 1,
        "generator": {"name": GENERATOR_NAME, "version": GENERATOR_VERSION},
        "generatedAt": generation_timestamp(),
        "source": {
            "filename": source_path.name,
            "sha256": source_sha256 if source_sha256 is not None else sha256_file(source_path),
            "durationSeconds": source_info["durationSeconds"],
            "width": source_info["width"],
            "height": source_info["height"],
        },
        "polish": polish,
        "frameCount": frame_count,
        "framePad": pad,
        "startIndex": start_index,
        "poster": {"path": poster_rel, "sourceFrame": poster_source_frame, "bytes": poster_bytes},
        "extraction": extraction,
        "profiles": profiles,
        "integrity": {"algorithm": "sha256", "framesHashed": hash_frames},
        "totalBytes": total,
    }
    if contact_sheet:
        manifest["contactSheet"] = contact_sheet
    if warnings:
        manifest["warnings"] = warnings
    return manifest


def enforce_byte_budget(total_bytes: int, max_bytes: int | None) -> None:
    """Raise ManifestError when the generated output exceeds the byte budget."""
    if max_bytes is not None and total_bytes > max_bytes:
        raise ManifestError(
            f"generated frames total {total_bytes / 1024 / 1024:.1f} MiB, over the "
            f"budget of {max_bytes / 1024 / 1024:.1f} MiB — no manifest written"
        )


def write_manifest_atomic(manifest: dict, dest: Path) -> Path:
    """Validate then write atomically (temp file + os.replace)."""
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    errors = validate_against_schema(manifest, schema)
    if errors:
        raise ManifestError("manifest failed schema validation:\n  " + "\n  ".join(errors))
    dest.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    fd, tmp_name = tempfile.mkstemp(dir=str(dest.parent), prefix=".manifest-", suffix=".tmp")
    tmp = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(payload)
        os.replace(tmp, dest)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise
    return dest


# --- Minimal JSON-Schema validator (subset used by our schema) ---------------

def validate_against_schema(value, schema: dict, path: str = "$") -> list[str]:
    errors: list[str] = []
    t = schema.get("type")
    if t is not None:
        types = t if isinstance(t, list) else [t]
        if not any(_type_ok(value, one) for one in types):
            errors.append(f"{path}: expected {t}, got {type(value).__name__}")
            return errors
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: {value!r} not in {schema['enum']}")
    if isinstance(value, str) and "pattern" in schema:
        if not re.search(schema["pattern"], value):
            errors.append(f"{path}: {value!r} does not match {schema['pattern']}")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errors.append(f"{path}: {value} < minimum {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            errors.append(f"{path}: {value} > maximum {schema['maximum']}")
    if isinstance(value, dict):
        for req in schema.get("required", []):
            if req not in value:
                errors.append(f"{path}: missing required key '{req}'")
        if "minProperties" in schema and len(value) < schema["minProperties"]:
            errors.append(f"{path}: fewer than {schema['minProperties']} properties")
        props = schema.get("properties", {})
        for key, sub in props.items():
            if key in value:
                errors.extend(validate_against_schema(value[key], sub, f"{path}.{key}"))
        addl = schema.get("additionalProperties")
        if isinstance(addl, dict):
            for key, item in value.items():
                if key not in props:
                    errors.extend(validate_against_schema(item, addl, f"{path}.{key}"))
    if isinstance(value, list) and "items" in schema:
        for i, item in enumerate(value):
            errors.extend(validate_against_schema(item, schema["items"], f"{path}[{i}]"))
    return errors


def _type_ok(value, t: str) -> bool:
    if t == "object":
        return isinstance(value, dict)
    if t == "array":
        return isinstance(value, list)
    if t == "string":
        return isinstance(value, str)
    if t == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if t == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if t == "boolean":
        return isinstance(value, bool)
    if t == "null":
        return value is None
    return False


def load_and_validate(manifest_path: Path) -> dict:
    """Load an existing manifest and validate it. CLI helper."""
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    errors = validate_against_schema(manifest, schema)
    if errors:
        raise ManifestError("invalid manifest:\n  " + "\n  ".join(errors))
    return manifest


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Validate a sequence-manifest.json against the schema.")
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    try:
        load_and_validate(args.manifest)
        print(f"OK: {args.manifest} is a valid v1 sequence manifest")
    except ManifestError as exc:
        raise SystemExit(str(exc))
