#!/usr/bin/env python3
"""Add or update a rigger in the dealer's database.

Designed to be called by the skill with structured args after the dealer
confirms ("yes, add Bayshore Rigging"). All fields except company + city are
optional and can be filled in over time as the dealer works with the rigger.
"""
from __future__ import annotations
import argparse
import json
from datetime import datetime

from rigger_db import load_db, save_db, make_id, find_by_id, EQUIPMENT_TYPES


def add_or_update(rec: dict, *, replace: bool = False) -> dict:
    db = load_db()
    if "company" not in rec or "city" not in rec:
        raise ValueError("company and city are required")
    rec.setdefault("id", make_id(rec["company"], rec["city"]))
    rec.setdefault("source", "personal")
    rec.setdefault("equipment_types", [])
    rec.setdefault("capabilities", [])
    rec.setdefault("added_at", datetime.now().isoformat(timespec="seconds"))

    bad = [t for t in rec["equipment_types"] if t not in EQUIPMENT_TYPES]
    if bad:
        raise ValueError(f"Unknown equipment_types: {bad}. "
                         f"Pick from {sorted(EQUIPMENT_TYPES)}")

    existing = find_by_id(db, rec["id"])
    if existing and not replace:
        for k, v in rec.items():
            if v not in (None, "", []):
                existing[k] = v
        existing["updated_at"] = datetime.now().isoformat(timespec="seconds")
        out = existing
    elif existing and replace:
        db["riggers"].remove(existing)
        db["riggers"].append(rec)
        out = rec
    else:
        db["riggers"].append(rec)
        out = rec

    save_db(db)
    return out


def log_use(rigger_id: str, *, load_desc: str, date=None, rating=None, note=None):
    """Record that a rigger ran a load. Updates last_used_* and appends to history."""
    db = load_db()
    r = find_by_id(db, rigger_id)
    if not r:
        raise KeyError(f"No rigger with id {rigger_id!r}")
    r["last_used_date"] = (date or datetime.now().date().isoformat())
    r["last_used_load"] = load_desc
    if rating is not None:
        r["rating"] = int(rating)
    history = r.setdefault("history", [])
    entry = {"date": r["last_used_date"], "load": load_desc}
    if rating is not None:
        entry["rating"] = int(rating)
    if note:
        entry["note"] = note
        # Keep the freshest note also at top level for quick reads
        r["notes"] = note
    history.append(entry)
    save_db(db)
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", help="JSON string with full rigger record")
    ap.add_argument("--company"); ap.add_argument("--city"); ap.add_argument("--state")
    ap.add_argument("--phone"); ap.add_argument("--email"); ap.add_argument("--website")
    ap.add_argument("--equipment", help="Comma-separated equipment_types")
    ap.add_argument("--notes")
    ap.add_argument("--replace", action="store_true")
    args = ap.parse_args()

    if args.json:
        rec = json.loads(args.json)
    else:
        if not (args.company and args.city):
            ap.error("--company and --city are required (or pass --json)")
        rec = {"company": args.company, "city": args.city, "state": args.state,
               "phone": args.phone, "email": args.email, "website": args.website,
               "notes": args.notes}
        if args.equipment:
            rec["equipment_types"] = [t.strip() for t in args.equipment.split(",") if t.strip()]
    out = add_or_update(rec, replace=args.replace)
    print(f"Saved: {out['company']} ({out['city']}, {out.get('state','')}) — id={out['id']}")


if __name__ == "__main__":
    main()
