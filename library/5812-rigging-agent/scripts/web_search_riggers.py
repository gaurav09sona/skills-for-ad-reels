#!/usr/bin/env python3
"""Emit web-search queries the skill should run via the WebSearch tool.

This script doesn't fetch the web itself — it gives the model a clean,
deterministic set of queries to run, then exposes a save_candidate() helper
the skill calls once the dealer approves a result.
"""
from __future__ import annotations
import argparse
import json
from datetime import datetime

from rigger_db import load_db, save_db


def build_queries(*, city=None, state=None, postal=None, equipment=None) -> list[str]:
    loc = postal or f"{city}, {state}" if (city and state) else (state or city or "")
    eq_map = {
        "injection_molding": ["injection molding mover", "IMM rigger", "plastics machinery mover"],
        "cnc": ["CNC machine rigger", "machine tool mover", "CNC machinery installer"],
        "presses": ["press rigging", "stamping press mover", "hydraulic press installer"],
        "extrusion": ["extruder mover", "extrusion line rigger"],
        "blow_molding": ["blow molder rigger"],
        "robots": ["industrial robot mover", "robot integrator rigger"],
        "heavy_general": ["heavy machinery rigger", "industrial mover"],
    }
    eq_terms = eq_map.get(equipment, ["machinery rigging", "heavy equipment movers"])
    qs = []
    for t in eq_terms:
        qs.append(f'"{t}" near "{loc}"' if loc else f'"{t}"')
    if loc:
        qs.append(f"machinery rigging companies {loc}")
        qs.append(f"millwright services {loc}")
    return qs


def cache_search(location_key: str, candidates: list[dict]):
    db = load_db()
    db["last_web_search_cache"][location_key] = {
        "searched_at": datetime.now().isoformat(timespec="seconds"),
        "candidates": candidates,
    }
    save_db(db)


def save_candidate(candidate: dict) -> dict:
    """Promote a web-search candidate into the riggers database (source='web')."""
    from add_rigger import add_or_update
    candidate.setdefault("source", "web")
    return add_or_update(candidate)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--city"); ap.add_argument("--state"); ap.add_argument("--postal")
    ap.add_argument("--equipment", choices=["injection_molding", "cnc", "presses",
                                            "extrusion", "blow_molding", "robots",
                                            "heavy_general"])
    args = ap.parse_args()
    qs = build_queries(city=args.city, state=args.state, postal=args.postal,
                       equipment=args.equipment)
    print(json.dumps({"queries": qs,
                      "instructions": "Run each query with the WebSearch tool. "
                                      "For each hit collect company, phone, email, "
                                      "website, city, state, equipment types mentioned. "
                                      "Present 3–5 best candidates to the dealer. "
                                      "Only call save_candidate() on the ones the "
                                      "dealer approves."}, indent=2))


if __name__ == "__main__":
    main()
