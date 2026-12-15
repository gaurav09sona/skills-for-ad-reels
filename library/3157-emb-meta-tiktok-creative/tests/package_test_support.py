"""Test-only helpers for resealing synthetic packages after unrelated mutations."""

from __future__ import annotations

from validate_payload import sha256_text


def sync_prompt_instruction_audit(payload: dict) -> None:
    """Keep the exact-block audit aligned when a test changes prompt material.

    Tests that exercise the audit bypass itself intentionally do not call this helper.
    """
    audit = payload.get("prompt_instruction_audit")
    if not isinstance(audit, dict):
        return
    existing = {
        row.get("block_ref"): row
        for row in audit.get("blocks") or []
        if isinstance(row, dict) and row.get("block_ref")
    }
    line_rows: list[dict] = []
    line_rows.extend(((payload.get("audio") or {}).get("spoken") or {}).get("lines") or [])
    sound_off = payload.get("sound_off") or {}
    line_rows.extend((sound_off.get("on_screen_text") or {}).get("lines") or [])
    line_rows.extend((sound_off.get("post_production_overlay_plan") or {}).get("lines") or [])
    approved = {
        str(row.get("line_id")): str(row.get("text"))
        for row in line_rows
        if isinstance(row, dict) and row.get("line_id") and row.get("text")
    }
    rows = []
    for block in (payload.get("generation_prompt") or {}).get("prompt_blocks") or []:
        if not isinstance(block, dict):
            continue
        previous = existing.get(block.get("block_id")) or {}
        text = str(block.get("text") or "")
        rows.append({
            "block_ref": block.get("block_id"),
            "text_sha256": sha256_text(text),
            "purpose": block.get("block"),
            "untrusted_content_status": previous.get("untrusted_content_status", "none"),
            "copy_line_refs": [line_id for line_id, line in approved.items() if line in text],
            "note": previous.get("note"),
        })
    audit["blocks"] = rows
