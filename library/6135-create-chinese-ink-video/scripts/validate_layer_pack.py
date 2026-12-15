#!/usr/bin/env python3
"""Validate, rebuild, and visualize a Chinese-ink Layer Pack."""

from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw


def load_manifest(path: Path | None) -> dict[str, Any]:
    if path is None or not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("layer-pack manifest must be a JSON object")
    return data


def discover_layers(directory: Path, manifest: dict[str, Any]) -> list[Path]:
    declared = manifest.get("layers")
    names: list[str] = []
    if isinstance(declared, list):
        for item in declared:
            if isinstance(item, str):
                names.append(item)
            elif isinstance(item, dict) and isinstance(item.get("file"), str):
                names.append(item["file"])
    if names:
        return [directory / name for name in names]
    return sorted(
        path
        for path in directory.glob("[0-9][0-9]-*.png")
        if path.name not in {"composite.png", "rebuilt.png"}
    )


def contact_sheet(
    layers: list[tuple[str, Image.Image]], path: Path, *, labels: bool
) -> None:
    columns = 3
    cell_w, cell_h = 300, 534
    label_h = 34 if labels else 0
    rows = (len(layers) + columns - 1) // columns
    sheet = Image.new("RGB", (columns * cell_w, rows * (cell_h + label_h)), "#d8c9b3")
    draw = ImageDraw.Draw(sheet)
    for index, (name, layer) in enumerate(layers):
        backing = Image.new("RGBA", layer.size, (223, 209, 188, 255))
        backing.alpha_composite(layer)
        backing.thumbnail((cell_w - 16, cell_h - 16), Image.Resampling.LANCZOS)
        x0 = (index % columns) * cell_w
        y0 = (index // columns) * (cell_h + label_h)
        x = x0 + (cell_w - backing.width) // 2
        y = y0 + (cell_h - backing.height) // 2
        sheet.paste(backing.convert("RGB"), (x, y))
        if labels:
            draw.text((x0 + 8, y0 + cell_h + 8), name, fill="#24211d")
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path, quality=94)


def validate(
    layer_dir: Path,
    *,
    master_path: Path | None,
    manifest_path: Path | None,
    output_dir: Path,
    max_mae: float | None,
    max_error: int | None,
) -> dict[str, Any]:
    manifest = load_manifest(manifest_path)
    paths = discover_layers(layer_dir, manifest)
    errors: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    if not paths:
        errors.append({"code": "no_layers", "message": "no numbered PNG layers found"})
        return {"ok": False, "errors": errors, "warnings": warnings, "layers": []}

    missing = [str(path) for path in paths if not path.exists()]
    if missing:
        errors.append({"code": "missing_layers", "files": missing})
        return {"ok": False, "errors": errors, "warnings": warnings, "layers": []}

    loaded: list[tuple[str, Image.Image]] = []
    size: tuple[int, int] | None = None
    alpha_arrays: list[np.ndarray] = []
    for path in paths:
        image = Image.open(path).convert("RGBA")
        if size is None:
            size = image.size
        elif image.size != size:
            errors.append(
                {
                    "code": "size_mismatch",
                    "file": path.name,
                    "actual": list(image.size),
                    "expected": list(size),
                }
            )
        alpha = np.asarray(image.getchannel("A"), dtype=np.uint8)
        alpha_arrays.append(alpha)
        loaded.append((path.name, image))

    assert size is not None
    first_alpha = alpha_arrays[0]
    if np.any(first_alpha < 255):
        warnings.append(
            {
                "code": "base_not_opaque",
                "transparent_pixels": int(np.count_nonzero(first_alpha < 255)),
            }
        )

    composite = loaded[0][1].copy()
    for _, layer in loaded[1:]:
        composite.alpha_composite(layer)
    output_dir.mkdir(parents=True, exist_ok=True)
    rebuilt_path = output_dir / "rebuilt.png"
    composite.save(rebuilt_path)
    contact_sheet(loaded, output_dir / "contact-sheet-labeled.jpg", labels=True)
    contact_sheet(loaded, output_dir / "contact-sheet-textless.jpg", labels=False)

    foreground_alpha = [(array > 0).astype(np.uint8) for array in alpha_arrays[1:]]
    overlap_pixels = (
        int(np.count_nonzero(np.stack(foreground_alpha).sum(axis=0) > 1))
        if foreground_alpha
        else 0
    )
    uncovered_pixels = int(np.count_nonzero(np.asarray(composite.getchannel("A")) == 0))
    metrics: dict[str, Any] = {
        "uncovered_pixels": uncovered_pixels,
        "overlap_pixels_excluding_base": overlap_pixels,
    }

    if master_path is not None:
        master = Image.open(master_path).convert("RGBA")
        if master.size != size:
            errors.append(
                {
                    "code": "master_size_mismatch",
                    "actual": list(master.size),
                    "expected": list(size),
                }
            )
        else:
            master_array = np.asarray(master, dtype=np.int16)
            rebuilt_array = np.asarray(composite, dtype=np.int16)
            difference = np.abs(master_array - rebuilt_array)
            mae = float(difference.mean())
            peak = int(difference.max())
            different_pixels = int(np.count_nonzero(np.any(difference > 0, axis=2)))
            metrics.update(
                {
                    "mae": round(mae, 6),
                    "max_error": peak,
                    "different_pixels": different_pixels,
                }
            )
            if max_mae is not None and mae > max_mae:
                errors.append(
                    {"code": "mae_exceeded", "actual": round(mae, 6), "limit": max_mae}
                )
            if max_error is not None and peak > max_error:
                errors.append(
                    {"code": "max_error_exceeded", "actual": peak, "limit": max_error}
                )

    report = {
        "ok": not errors,
        "layer_dir": str(layer_dir.resolve()),
        "size": list(size),
        "layer_count": len(loaded),
        "layers": [name for name, _ in loaded],
        "metrics": metrics,
        "artifacts": {
            "rebuilt": str(rebuilt_path.resolve()),
            "labeled_contact_sheet": str((output_dir / "contact-sheet-labeled.jpg").resolve()),
            "textless_contact_sheet": str((output_dir / "contact-sheet-textless.jpg").resolve()),
        },
        "errors": errors,
        "warnings": warnings,
    }
    (output_dir / "layer-pack-qa.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return report


def self_test() -> int:
    with tempfile.TemporaryDirectory(prefix="ink-layer-pack-", ignore_cleanup_errors=True) as temp:
        root = Path(temp)
        layers = root / "layers"
        qa = root / "qa"
        layers.mkdir()
        base = Image.new("RGBA", (24, 32), (220, 207, 188, 255))
        subject = Image.new("RGBA", base.size, (0, 0, 0, 0))
        ImageDraw.Draw(subject).rectangle((7, 8, 16, 25), fill=(30, 28, 24, 255))
        accent = Image.new("RGBA", base.size, (0, 0, 0, 0))
        ImageDraw.Draw(accent).rectangle((10, 12, 13, 17), fill=(112, 44, 35, 255))
        base.save(layers / "00-paper-base.png")
        subject.save(layers / "01-subject.png")
        accent.save(layers / "02-accent.png")
        master = base.copy()
        master.alpha_composite(subject)
        master.alpha_composite(accent)
        master_path = root / "master.png"
        master.save(master_path)
        report = validate(
            layers,
            master_path=master_path,
            manifest_path=None,
            output_dir=qa,
            max_mae=0.0,
            max_error=0,
        )
        if not report["ok"] or report["metrics"].get("mae") != 0.0:
            raise RuntimeError(json.dumps(report, ensure_ascii=False))
    print("OK: validate_layer_pack self-test")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("layer_dir", nargs="?", type=Path)
    parser.add_argument("--master", type=Path)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--max-mae", type=float)
    parser.add_argument("--max-error", type=int)
    parser.add_argument("--require-exact", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    if args.layer_dir is None:
        parser.error("layer_dir is required unless --self-test is used")
    manifest = args.manifest
    if manifest is None and (args.layer_dir / "layer-pack.json").exists():
        manifest = args.layer_dir / "layer-pack.json"
    output_dir = args.output_dir or args.layer_dir / "qa"
    report = validate(
        args.layer_dir,
        master_path=args.master,
        manifest_path=manifest,
        output_dir=output_dir,
        max_mae=0.0 if args.require_exact else args.max_mae,
        max_error=0 if args.require_exact else args.max_error,
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
