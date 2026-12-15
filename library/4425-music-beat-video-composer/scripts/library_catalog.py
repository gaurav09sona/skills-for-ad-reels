from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from common import json_dump
from library_index import load_clips


def export_catalog(library_db_path: str | Path, out_path: str | Path) -> dict[str, Any]:
    db = Path(library_db_path).expanduser().resolve()
    clips = load_clips(db)
    items = []
    for clip in clips:
        quality = clip.get("quality") if isinstance(clip.get("quality"), dict) else {}
        items.append({
            "clip_id": int(clip["id"]),
            "path": str(Path(clip["path"]).expanduser().resolve()),
            "filename": str(clip.get("filename") or ""),
            "description": str(clip.get("raw_description") or ""),
            "tags": list(clip.get("tags") or []),
            "folder_tags": list(clip.get("folder_tags") or []),
            "duration": round(float(clip.get("duration") or 0.0), 6),
            "width": int(clip.get("width") or 0),
            "height": int(clip.get("height") or 0),
            "presentation_profile": str(clip.get("presentation_profile") or "standard"),
            "fullscreen_ok": bool(clip.get("fullscreen_vertical_ok", True)),
            "centered_widescreen_ok": bool(clip.get("widescreen_center_ok", True)),
            "is_blacklisted": bool(clip.get("is_blacklisted")),
            "blacklist_reason": str(clip.get("blacklist_reason") or ""),
            "border_type": str(clip.get("border_type") or "none"),
            "source_crop": quality.get("median_crop"),
        })
    payload = {
        "kind": "mbvc.material_catalog",
        "schema_version": 1,
        "library_db": str(db),
        "clip_count": len(items),
        "usable_clip_count": sum(1 for item in items if not item["is_blacklisted"]),
        "clips": items,
    }
    json_dump(Path(out_path).expanduser().resolve(), payload)
    return payload


def main() -> int:
    ap = argparse.ArgumentParser(description="Export indexed clip facts for direct LLM directing")
    ap.add_argument("--library-db", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    payload = export_catalog(args.library_db, args.out)
    print(json.dumps({
        "catalog": str(Path(args.out).expanduser().resolve()),
        "clip_count": payload["clip_count"],
        "usable_clip_count": payload["usable_clip_count"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
