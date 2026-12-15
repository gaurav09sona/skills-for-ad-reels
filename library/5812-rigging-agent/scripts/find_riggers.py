#!/usr/bin/env python3
"""Find riggers in the local database matching a location + equipment type.

Usage:
    python find_riggers.py --state OH --equipment injection_molding
    python find_riggers.py --city Cleveland --state OH
    python find_riggers.py --postal 44102 --equipment cnc --limit 5
"""
from __future__ import annotations
import argparse
import json
from datetime import datetime

from rigger_db import load_db


def _months_since(date_str) -> float:
    if not date_str:
        return 9999.0
    try:
        d = datetime.fromisoformat(str(date_str))
        return (datetime.now() - d).days / 30.0
    except Exception:
        return 9999.0


def score(rigger: dict, *, state=None, city=None, equipment=None) -> float:
    s = 0.0
    if state and (rigger.get("state") or "").upper() == state.upper():
        s += 50
    if city and (rigger.get("city") or "").lower() == city.lower():
        s += 30
    if equipment and equipment in (rigger.get("equipment_types") or []):
        s += 25
    elif equipment and "heavy_general" in (rigger.get("equipment_types") or []):
        s += 10
    months = _months_since(rigger.get("last_used_date"))
    if months < 12:
        s += max(0, 20 - months)
    s += (rigger.get("rating") or 0) * 2
    return s


def find(*, state=None, city=None, postal=None, equipment=None, limit=10):
    db = load_db()
    cands = []
    for r in db["riggers"]:
        sc = score(r, state=state, city=city, equipment=equipment)
        if sc <= 0 and not (state or city or postal or equipment):
            sc = 1
        if sc > 0:
            cands.append((sc, r))
    cands.sort(key=lambda x: -x[0])
    return [r for _, r in cands[:limit]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--state")
    ap.add_argument("--city")
    ap.add_argument("--postal")
    ap.add_argument("--equipment", choices=["injection_molding", "cnc", "presses",
                                            "extrusion", "blow_molding", "robots",
                                            "heavy_general"])
    ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--json", action="store_true", help="Emit JSON for downstream tools")
    args = ap.parse_args()

    results = find(state=args.state, city=args.city, postal=args.postal,
                   equipment=args.equipment, limit=args.limit)

    if args.json:
        print(json.dumps(results, indent=2, default=str))
        return

    if not results:
        print("No riggers in your database match those criteria.")
        print("Consider running web_search_riggers.py to find new candidates.")
        return

    print(f"Found {len(results)} rigger(s):\n")
    for i, r in enumerate(results, 1):
        loc = ", ".join(filter(None, [r.get("city"), r.get("state")]))
        eq = ", ".join(r.get("equipment_types") or [])
        last = r.get("last_used_date") or "never"
        last_load = r.get("last_used_load") or ""
        rating = "★" * (r.get("rating") or 0)
        print(f"{i}. {r['company']} — {loc}")
        print(f"   {r.get('contact_name', '')} · {r.get('phone', '')} · {r.get('email', '')}")
        print(f"   Equipment: {eq}")
        print(f"   Last used: {last}  {('— ' + last_load) if last_load else ''}")
        if rating:
            print(f"   Rating: {rating}")
        if r.get("notes"):
            print(f"   Notes: {r['notes']}")
        print()


if __name__ == "__main__":
    main()
