#!/usr/bin/env python3
"""Shared helpers for the rigger database (.dealer_riggers.json)."""
from __future__ import annotations
import json
import re
from pathlib import Path
from datetime import datetime

DB_PATH = Path("/mnt/user-data/uploads/.dealer_riggers.json")

EQUIPMENT_TYPES = {
    "injection_molding", "cnc", "presses", "extrusion",
    "blow_molding", "robots", "heavy_general",
}


def _empty_db() -> dict:
    return {"riggers": [], "preferred_radius_miles": 250, "last_web_search_cache": {}}


def load_db() -> dict:
    if not DB_PATH.exists():
        return _empty_db()
    try:
        data = json.loads(DB_PATH.read_text())
        data.setdefault("riggers", [])
        data.setdefault("preferred_radius_miles", 250)
        data.setdefault("last_web_search_cache", {})
        return data
    except Exception:
        return _empty_db()


def save_db(db: dict) -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    DB_PATH.write_text(json.dumps(db, indent=2, default=str))


def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")


def make_id(company: str, city: str) -> str:
    return f"{_slug(company)}-{_slug(city)}" or f"rigger-{datetime.now():%Y%m%d%H%M%S}"


def find_by_id(db: dict, rigger_id: str):
    for r in db["riggers"]:
        if r.get("id") == rigger_id:
            return r
    return None
