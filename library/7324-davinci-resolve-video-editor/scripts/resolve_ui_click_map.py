from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path
from typing import Any


DEFAULT_MAP_PATH = Path(__file__).resolve().parents[1] / "references" / "ui-click-map.json"


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def base_map() -> dict[str, Any]:
    return {
        "schema": "davinci-resolve-ui-click-map/v1",
        "updated_at": utc_now(),
        "window_profile": {
            "title_hint": "DaVinci Resolve Studio",
            "layout_hint": "edit",
            "reference_width": None,
            "reference_height": None,
        },
        "points": {},
        "effect_bindings": {},
    }


def load_map(path: Path) -> dict[str, Any]:
    if path.exists():
        with path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
        if not isinstance(data, dict):
            raise ValueError(f"Invalid map file: {path}")
        return data
    return base_map()


def save_map(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data["updated_at"] = utc_now()
    with path.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


def normalize_point(x: int, y: int, width: int | None, height: int | None) -> dict[str, Any]:
    point: dict[str, Any] = {"x": int(x), "y": int(y)}
    if width and width > 0:
        point["nx"] = round(x / width, 6)
        point["reference_width"] = int(width)
    if height and height > 0:
        point["ny"] = round(y / height, 6)
        point["reference_height"] = int(height)
    return point


def resolve_point(record: dict[str, Any], width: int | None, height: int | None) -> dict[str, Any]:
    x = record.get("x")
    y = record.get("y")
    nx = record.get("nx")
    ny = record.get("ny")
    if width and nx is not None:
        x = round(float(nx) * width)
    if height and ny is not None:
        y = round(float(ny) * height)
    result = dict(record)
    result["resolved_x"] = x
    result["resolved_y"] = y
    if width is not None:
        result["window_width"] = width
    if height is not None:
        result["window_height"] = height
    return result


def cmd_init(args: argparse.Namespace) -> int:
    data = base_map()
    if args.window_width:
        data["window_profile"]["reference_width"] = args.window_width
    if args.window_height:
        data["window_profile"]["reference_height"] = args.window_height
    save_map(args.map_file, data)
    print(args.map_file)
    return 0


def cmd_set_point(args: argparse.Namespace) -> int:
    data = load_map(args.map_file)
    point = normalize_point(args.x, args.y, args.window_width, args.window_height)
    point["kind"] = args.kind
    if args.group:
        point["group"] = args.group
    if args.notes:
        point["notes"] = args.notes
    data.setdefault("points", {})[args.name] = point
    if args.window_width:
        data["window_profile"]["reference_width"] = args.window_width
    if args.window_height:
        data["window_profile"]["reference_height"] = args.window_height
    save_map(args.map_file, data)
    print(json.dumps({args.name: point}, indent=2, ensure_ascii=False))
    return 0


def cmd_bind_effect(args: argparse.Namespace) -> int:
    data = load_map(args.map_file)
    effect_bindings = data.setdefault("effect_bindings", {})
    binding = effect_bindings.setdefault(args.effect_name, {})
    if args.source_point:
        binding["source_point"] = args.source_point
    if args.drop_point:
        binding["drop_point"] = args.drop_point
    if args.notes:
        binding["notes"] = args.notes
    save_map(args.map_file, data)
    print(json.dumps({args.effect_name: binding}, indent=2, ensure_ascii=False))
    return 0


def cmd_get_point(args: argparse.Namespace) -> int:
    data = load_map(args.map_file)
    point = data.get("points", {}).get(args.name)
    if point is None:
        raise SystemExit(f"Unknown point: {args.name}")
    resolved = resolve_point(point, args.window_width, args.window_height)
    if args.json:
        print(json.dumps(resolved, indent=2, ensure_ascii=False))
    else:
        print(f"{resolved['resolved_x']} {resolved['resolved_y']}")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    data = load_map(args.map_file)
    points = data.get("points", {})
    bindings = data.get("effect_bindings", {})
    if args.json:
        print(json.dumps({"points": points, "effect_bindings": bindings}, indent=2, ensure_ascii=False))
        return 0
    for name in sorted(points):
        rec = points[name]
        extras = []
        if rec.get("group"):
            extras.append(rec["group"])
        if rec.get("kind"):
            extras.append(rec["kind"])
        if rec.get("notes"):
            extras.append(rec["notes"])
        suffix = f" ({' | '.join(extras)})" if extras else ""
        print(f"{name}: {rec.get('x')},{rec.get('y')}{suffix}")
    if bindings:
        print("\nEffects:")
        for name in sorted(bindings):
            rec = bindings[name]
            print(f"{name}: source={rec.get('source_point', '-')}, drop={rec.get('drop_point', '-')}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manage saved Resolve UI click points.")
    parser.add_argument(
        "--map-file",
        type=Path,
        default=DEFAULT_MAP_PATH,
        help=f"Path to the click map JSON (default: {DEFAULT_MAP_PATH})",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init", help="Create a new click map file.")
    init_parser.add_argument("--window-width", type=int)
    init_parser.add_argument("--window-height", type=int)
    init_parser.set_defaults(func=cmd_init)

    set_point_parser = subparsers.add_parser("set-point", help="Store a named click point.")
    set_point_parser.add_argument("name")
    set_point_parser.add_argument("x", type=int)
    set_point_parser.add_argument("y", type=int)
    set_point_parser.add_argument("--window-width", type=int)
    set_point_parser.add_argument("--window-height", type=int)
    set_point_parser.add_argument("--kind", default="click")
    set_point_parser.add_argument("--group")
    set_point_parser.add_argument("--notes")
    set_point_parser.set_defaults(func=cmd_set_point)

    bind_parser = subparsers.add_parser("bind-effect", help="Bind an effect to source and drop points.")
    bind_parser.add_argument("effect_name")
    bind_parser.add_argument("--source-point")
    bind_parser.add_argument("--drop-point")
    bind_parser.add_argument("--notes")
    bind_parser.set_defaults(func=cmd_bind_effect)

    get_parser = subparsers.add_parser("get-point", help="Resolve a named point to window pixels.")
    get_parser.add_argument("name")
    get_parser.add_argument("--window-width", type=int)
    get_parser.add_argument("--window-height", type=int)
    get_parser.add_argument("--json", action="store_true")
    get_parser.set_defaults(func=cmd_get_point)

    list_parser = subparsers.add_parser("list", help="List saved points and bindings.")
    list_parser.add_argument("--json", action="store_true")
    list_parser.set_defaults(func=cmd_list)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
