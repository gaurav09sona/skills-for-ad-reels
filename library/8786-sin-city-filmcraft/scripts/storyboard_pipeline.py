#!/usr/bin/env python3
"""Validate reference shot data and build original storyboard/video batches."""

from __future__ import annotations

import argparse
import csv
import json
import statistics
from collections import Counter
from pathlib import Path
from typing import Any, Iterable


REFERENCE_REQUIRED = {
    "shot_id",
    "scene_id",
    "start_tc",
    "end_tc",
    "duration_seconds",
    "representative_frame",
    "evidence_note",
}

PRODUCTION_REQUIRED = {
    "project_id",
    "scene_id",
    "shot_id",
    "version",
    "status",
    "duration_seconds",
    "narrative_job",
    "start_state",
    "visible_action",
    "end_state",
    "characters",
    "performance",
    "shot_scale",
    "camera_angle",
    "lens",
    "capture",
    "camera_support",
    "camera_move",
    "move_stop",
    "staging",
    "source_light",
    "tonal_masses",
    "accent_color",
    "environment",
    "sound_environment",
    "sound_signature",
    "edit_in",
    "edit_out",
    "identity_refs",
    "location_refs",
    "continuity_in",
    "continuity_out",
    "originality_lock",
    "prohibitions",
    "safety_vfx",
}


def read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    if not path.is_file():
        raise SystemExit(f"Input CSV not found: {path}")
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise SystemExit(f"CSV has no header: {path}")
        return list(reader.fieldnames), list(reader)


def require_columns(header: Iterable[str], required: set[str], label: str) -> None:
    missing = sorted(required.difference(header))
    if missing:
        raise SystemExit(f"{label} is missing required columns: {', '.join(missing)}")


def as_float(value: str, field: str, row_id: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise SystemExit(f"{row_id}: {field} must be numeric, got {value!r}") from None
    if number < 0:
        raise SystemExit(f"{row_id}: {field} must be non-negative")
    return number


def percentile(values: list[float], fraction: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    index = (len(ordered) - 1) * fraction
    low = int(index)
    high = min(low + 1, len(ordered) - 1)
    weight = index - low
    return ordered[low] * (1 - weight) + ordered[high] * weight


def mean_numeric(rows: list[dict[str, str]], field: str) -> float | None:
    values: list[float] = []
    for row in rows:
        raw = row.get(field, "").strip()
        if not raw:
            continue
        try:
            values.append(float(raw))
        except ValueError:
            continue
    return statistics.fmean(values) if values else None


def audit_reference(args: argparse.Namespace) -> int:
    source = Path(args.input).resolve()
    output = Path(args.output).resolve()
    header, rows = read_csv(source)
    require_columns(header, REFERENCE_REQUIRED, "Reference database")
    if args.scene:
        rows = [row for row in rows if row.get("scene_id") == args.scene]
    if not rows:
        raise SystemExit("No reference rows matched the requested selection")

    durations = [as_float(row["duration_seconds"], "duration_seconds", row["shot_id"]) for row in rows]
    accent_counts = Counter((row.get("accent_color") or "unlabeled").strip() for row in rows)
    ocr_rows = sum(bool((row.get("dialogue_ocr_zh") or "").strip() or (row.get("dialogue_ocr_en") or "").strip()) for row in rows)
    frames_present = sum(Path(row["representative_frame"]).is_file() for row in rows)
    evidence_counts = Counter((row.get("evidence_note") or "missing").strip() for row in rows)
    metrics = {
        field: mean_numeric(rows, field)
        for field in ("mean_luma", "black_ratio", "white_ratio", "chroma_ratio", "camera_movement_confidence")
        if field in header
    }
    summary: dict[str, Any] = {
        "source": str(source),
        "selection": {"scene": args.scene or "all"},
        "row_count": len(rows),
        "duration": {
            "total_seconds": sum(durations),
            "mean_seconds": statistics.fmean(durations),
            "median_seconds": statistics.median(durations),
            "p25_seconds": percentile(durations, 0.25),
            "p75_seconds": percentile(durations, 0.75),
        },
        "mean_metrics": metrics,
        "accent_counts": accent_counts.most_common(),
        "ocr_rows": ocr_rows,
        "representative_frames_present": frames_present,
        "evidence_boundaries": evidence_counts.most_common(),
    }

    output.parent.mkdir(parents=True, exist_ok=True)
    json_path = output.with_suffix(".json")
    json_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        "# Reference storyboard database audit",
        "",
        f"- Source: `{source}`",
        f"- Selection: `{args.scene or 'all scenes'}`",
        f"- Rows: {len(rows)}",
        f"- Representative frames found: {frames_present}/{len(rows)}",
        f"- Rows with assisted OCR text: {ocr_rows}/{len(rows)}",
        "",
        "## Duration evidence",
        "",
        "| Total | Mean | Median | P25 | P75 |",
        "|---:|---:|---:|---:|---:|",
        f"| {sum(durations):.3f} s | {statistics.fmean(durations):.3f} s | {statistics.median(durations):.3f} s | {percentile(durations, 0.25):.3f} s | {percentile(durations, 0.75):.3f} s |",
        "",
        "## Image and inference metrics",
        "",
        "| Metric | Mean | Authority |",
        "|---|---:|---|",
    ]
    authority = {
        "mean_luma": "MEASURED pixel statistic",
        "black_ratio": "MEASURED pixel statistic",
        "white_ratio": "MEASURED pixel statistic",
        "chroma_ratio": "MEASURED pixel statistic",
        "camera_movement_confidence": "ASSISTED/INFERRED confidence; not camera metadata",
    }
    for field, value in metrics.items():
        shown = "n/a" if value is None else f"{value:.6f}"
        lines.append(f"| {field} | {shown} | {authority[field]} |")

    lines.extend(["", "## Accent labels", "", "| Label | Rows |", "|---|---:|"])
    for label, count in accent_counts.most_common(12):
        lines.append(f"| {label.replace('|', '/')} | {count} |")

    lines.extend([
        "",
        "## Evidence boundaries carried by source rows",
        "",
    ])
    for note, count in evidence_counts.most_common():
        lines.append(f"- {count} rows — {note}")

    lines.extend([
        "",
        "## Contiguous rows for human verification",
        "",
        "| Shot | Scene | Timecode | Duration | Frame | Narrative job |",
        "|---|---|---|---:|---|---|",
    ])
    for row in rows[: args.limit]:
        frame = row["representative_frame"]
        frame_cell = f"[frame]({Path(frame).as_posix()})" if Path(frame).is_file() else "missing"
        job = (row.get("narrative_job") or "").replace("|", "/").replace("\n", " ")
        lines.append(
            f"| {row['shot_id']} | {row['scene_id']} | {row['start_tc']}–{row['end_tc']} | {float(row['duration_seconds']):.3f} | {frame_cell} | {job} |"
        )

    lines.extend([
        "",
        "## Transfer rule",
        "",
        "Use these aggregates and contiguous observations to derive an original rhythm/contrast grammar. Do not copy character identity, dialogue, plot events, production design, representative frames, or shot order into a new film.",
        "",
        f"Structured summary: `{json_path}`",
    ])
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(output)
    print(json_path)
    return 0


def nonempty(row: dict[str, str], field: str) -> str:
    return (row.get(field) or "").strip()


def validate_production_rows(rows: list[dict[str, str]]) -> None:
    seen: set[tuple[str, str]] = set()
    previous_by_scene: dict[str, dict[str, str]] = {}
    errors: list[str] = []
    for index, row in enumerate(rows, start=2):
        shot_id = nonempty(row, "shot_id") or f"CSV row {index}"
        missing = sorted(field for field in PRODUCTION_REQUIRED if not nonempty(row, field))
        if missing:
            errors.append(f"{shot_id}: empty required fields: {', '.join(missing)}")
        try:
            duration = as_float(nonempty(row, "duration_seconds"), "duration_seconds", shot_id)
            if duration == 0:
                errors.append(f"{shot_id}: duration_seconds must be greater than zero")
        except SystemExit as exc:
            errors.append(str(exc))
        key = (nonempty(row, "scene_id"), shot_id)
        if key in seen:
            errors.append(f"{shot_id}: duplicate shot ID inside scene {key[0]}")
        seen.add(key)
        if nonempty(row, "start_state") == nonempty(row, "end_state"):
            errors.append(f"{shot_id}: start_state and end_state are identical; make the observable change explicit")
        scene_id = nonempty(row, "scene_id")
        previous = previous_by_scene.get(scene_id)
        if previous and nonempty(previous, "continuity_out") != nonempty(row, "continuity_in"):
            errors.append(
                f"{shot_id}: continuity_in does not exactly inherit {previous['shot_id']} continuity_out; "
                "use one canonical state string or split the batch at the discontinuity"
            )
        previous_by_scene[scene_id] = row
    if errors:
        raise SystemExit("Production database validation failed:\n- " + "\n- ".join(errors))


def shot_record(row: dict[str, str]) -> dict[str, Any]:
    storyboard_prompt = (
        f"Original production only. {row['characters']} in {row['environment']}. "
        f"Exact decisive beat: {row['visible_action']}; end state: {row['end_state']}. "
        f"{row['shot_scale']}, {row['camera_angle']}, {row['lens']}; staging: {row['staging']}. "
        f"Lighting: {row['source_light']}; tonal design: {row['tonal_masses']}; "
        f"selective accent: {row['accent_color']}. Identity authority: {row['identity_refs']}. "
        f"Location authority: {row['location_refs']}. Preserve continuity: {row['continuity_in']}. "
        f"Originality lock: {row['originality_lock']}. Exclude: {row['prohibitions']}."
    )
    video_prompt = (
        f"Duration {row['duration_seconds']} seconds. Begin: {row['start_state']}. "
        f"Trigger: {row.get('trigger', '')}. Primary action: {row['visible_action']}. "
        f"Performance: {row['performance']}. End: {row['end_state']}. "
        f"Camera: {row['shot_scale']}, {row['camera_angle']}, {row['lens']}, {row['capture']}, "
        f"on {row['camera_support']}; move: {row['camera_move']}; stop: {row['move_stop']}. "
        f"Light/graphic design: {row['source_light']}; {row['tonal_masses']}; {row['accent_color']}. "
        f"Environmental motion: {row['environment']}. Sound bed: {row['sound_environment']}; "
        f"signature sound: {row['sound_signature']}; score: {row.get('score', '')}; "
        f"designed absence: {row.get('designed_absence', '')}. Dialogue/VO: {row.get('dialogue', '') or 'none'}. "
        f"Maintain {row['continuity_in']}. Do not introduce future beats or violate: {row['prohibitions']}."
    )
    acceptance = [
        f"First frame matches: {row['start_state']}",
        f"Primary action remains singular and readable: {row['visible_action']}",
        f"Camera completes and stops at: {row['move_stop']}",
        f"Final frame matches: {row['end_state']}",
        f"Identity/location authority matches: {row['identity_refs']} / {row['location_refs']}",
        f"Continuity out is observable: {row['continuity_out']}",
        f"No prohibited elements: {row['prohibitions']}",
    ]
    return {
        "shot_id": row["shot_id"],
        "scene_id": row["scene_id"],
        "version": row["version"],
        "status": row["status"],
        "duration_seconds": float(row["duration_seconds"]),
        "narrative_job": row["narrative_job"],
        "storyboard_prompt": storyboard_prompt,
        "video_or_take_brief": video_prompt,
        "acceptance": acceptance,
        "source_row": row,
    }


def build_batch(args: argparse.Namespace) -> int:
    source = Path(args.input).resolve()
    output_dir = Path(args.output_dir).resolve()
    header, rows = read_csv(source)
    require_columns(header, PRODUCTION_REQUIRED, "Production database")
    if args.scene:
        rows = [row for row in rows if row.get("scene_id") == args.scene]
    if args.shot:
        selected = set(args.shot)
        rows = [row for row in rows if row.get("shot_id") in selected]
    if not rows:
        raise SystemExit("No production rows matched the requested selection")
    validate_production_rows(rows)
    records = [shot_record(row) for row in rows]
    output_dir.mkdir(parents=True, exist_ok=True)

    json_path = output_dir / "batch.json"
    json_path.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")

    md: list[str] = [
        "# Original storyboard and video production batch",
        "",
        f"- Source: `{source}`",
        f"- Project: `{rows[0]['project_id']}`",
        f"- Selection: scene `{args.scene or 'all'}`; shots `{', '.join(args.shot) if args.shot else 'all'}`",
        f"- Planned runtime: {sum(float(row['duration_seconds']) for row in rows):.3f} seconds",
        "- Authority: all creative and technical instructions below are `ORIGINAL DESIGN` until reviewed and recorded as `ACCEPTED ACTUAL`.",
        "",
    ]
    for record in records:
        row = record["source_row"]
        md.extend([
            f"## {row['scene_id']} / {row['shot_id']} / {row['version']}",
            "",
            f"**Narrative job:** {row['narrative_job']}",
            "",
            f"**State chain:** {row['start_state']} → {row.get('trigger', '')} → {row['visible_action']} → {row['end_state']}",
            "",
            f"**Performance/dialogue:** {row['performance']} / {row.get('dialogue', '') or 'No dialogue'}",
            "",
            f"**Camera/capture:** {row['shot_scale']}; {row['camera_angle']}; {row['lens']}; {row['capture']}; {row['camera_support']}; {row['camera_move']}; stop at {row['move_stop']}",
            "",
            f"**Lighting/environment:** {row['source_light']}; {row['tonal_masses']}; {row['accent_color']}; {row['environment']}",
            "",
            f"**Sound/edit:** {row['sound_environment']}; {row['sound_signature']}; score {row.get('score', '')}; absence {row.get('designed_absence', '')}; {row['edit_in']} → {row['edit_out']}",
            "",
            "### Storyboard keyframe prompt",
            "",
            record["storyboard_prompt"],
            "",
            "### Video generation / live-action take brief",
            "",
            record["video_or_take_brief"],
            "",
            "### Acceptance checks",
            "",
        ])
        md.extend(f"- [ ] {item}" for item in record["acceptance"])
        md.extend([
            "",
            f"**Safety/VFX:** {row['safety_vfx']}",
            "",
            f"**Current assets/status:** storyboard `{row.get('storyboard_path', '')}` / `{row.get('storyboard_status', '')}`; video `{row.get('video_path', '')}` / `{row.get('video_status', '')}`",
            "",
            f"**Review / accepted actual:** {row.get('review_notes', '') or 'not reviewed'} / {row.get('accepted_actual', '') or 'not recorded'}",
            "",
        ])
    md_path = output_dir / "batch.md"
    md_path.write_text("\n".join(md) + "\n", encoding="utf-8")

    ledger_fields = [
        "project_id",
        "scene_id",
        "shot_id",
        "version",
        "status",
        "duration_seconds",
        "continuity_in",
        "planned_end_state",
        "continuity_out",
        "storyboard_path",
        "storyboard_status",
        "video_path",
        "video_status",
        "review_notes",
        "accepted_actual",
    ]
    ledger_path = output_dir / "continuity-ledger.csv"
    with ledger_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=ledger_fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({
                "project_id": row["project_id"],
                "scene_id": row["scene_id"],
                "shot_id": row["shot_id"],
                "version": row["version"],
                "status": row["status"],
                "duration_seconds": row["duration_seconds"],
                "continuity_in": row["continuity_in"],
                "planned_end_state": row["end_state"],
                "continuity_out": row["continuity_out"],
                "storyboard_path": row.get("storyboard_path", ""),
                "storyboard_status": row.get("storyboard_status", ""),
                "video_path": row.get("video_path", ""),
                "video_status": row.get("video_status", ""),
                "review_notes": row.get("review_notes", ""),
                "accepted_actual": row.get("accepted_actual", ""),
            })

    print(md_path)
    print(json_path)
    print(ledger_path)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    audit = subparsers.add_parser("audit-reference", help="Validate and summarize a reference shot-detail.csv")
    audit.add_argument("input")
    audit.add_argument("--output", required=True)
    audit.add_argument("--scene")
    audit.add_argument("--limit", type=int, default=12)
    audit.set_defaults(func=audit_reference)

    batch = subparsers.add_parser("build-batch", help="Build original storyboard/video production artifacts")
    batch.add_argument("input")
    batch.add_argument("--output-dir", required=True)
    batch.add_argument("--scene")
    batch.add_argument("--shot", action="append")
    batch.set_defaults(func=build_batch)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
