"""Review character plan completeness and, for library tests, family coverage."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

RECOMMENDED_FAMILIES = {"CF-CH-B", "CF-CH-G", "CF-TEEN", "CF-AD-M", "CF-AD-F", "CF-ELD"}
CORE_SLOTS = {"top", "lower", "footwear"}
MIN_EXPRESSIONS = 3


def nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def validate(data, project_cast):
    chars = data.get("characters") if isinstance(data, dict) else None
    if not isinstance(chars, list) or not chars:
        return ["expected a non-empty characters list"], []
    families = set()
    errors = []
    for i, ch in enumerate(chars, 1):
        if not isinstance(ch, dict):
            errors.append(f"character {i} must be an object")
            continue
        family = ch.get("family_id")
        if nonblank(family):
            families.add(family.strip())
        else:
            errors.append(f"character {i} missing family_id")
        expressions = ch.get("expressions")
        if not isinstance(expressions, list) or not all(map(nonblank, expressions)) or len({s.strip().casefold() for s in expressions}) < MIN_EXPRESSIONS:
            errors.append(f"character {i} must define at least {MIN_EXPRESSIONS} distinct expressions")
        wardrobe = ch.get("wardrobe")
        if not isinstance(wardrobe, dict) or any(not nonblank(wardrobe.get(slot)) for slot in CORE_SLOTS):
            errors.append(f"character {i} wardrobe needs a top, lower and footwear decision (use 'integrated' or 'barefoot' as appropriate)")
    warnings = []
    if not project_cast:
        missing = RECOMMENDED_FAMILIES - families
        if missing:
            warnings.append("missing recommended families: " + ", ".join(sorted(missing)))
        if len(families) < 3:
            errors.append("not enough family diversity; need at least 3 different families in a cast test")
    return errors, warnings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--project-cast", action="store_true", help="review only characters needed in this story")
    args = parser.parse_args()
    try:
        data = json.loads(args.manifest.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    errors, warnings = validate(data, args.project_cast)
    for item in warnings:
        print(f"WARNING: {item}")
    for item in errors:
        print(f"ERROR: {item}")
    if errors:
        return 1
    print(f"Character plan checks passed with {len(warnings)} warning(s). Inspect actual silhouettes and expressions separately.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
