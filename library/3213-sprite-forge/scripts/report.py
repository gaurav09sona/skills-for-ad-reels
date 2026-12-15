#!/usr/bin/env python3
"""Generic forge report: spec.json + check.json -> report.md.
Usage: report.py SPEC CHECK --out report.md [--sheet review.png] [--notes "..."]
"""
import argparse, json, os


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec"); ap.add_argument("check"); ap.add_argument("--out", required=True)
    ap.add_argument("--sheet", default=""); ap.add_argument("--notes", default="")
    a = ap.parse_args()
    spec = json.load(open(a.spec)); chk = json.load(open(a.check))
    failures = chk.get("failures", []); warnings = chk.get("warnings", [])
    lines = [f"# {spec.get('name', spec.get('slug', 'asset'))}  ({spec.get('slug', '')})", ""]
    lines.append(f"**Result:** {'PASS' if not failures else 'FAIL'}  ·  **Style:** {spec.get('style', '-')}  ·  **Class:** {spec.get('assetClass', spec.get('category', '-'))}")
    if a.sheet:
        lines += ["", f"![review]({os.path.basename(a.sheet)})"]
    lines += ["", "| Measured | Value |", "|---|---|"]
    for k, v in chk.items():
        if k in ("failures", "warnings", "ok"):
            continue
        if isinstance(v, float):
            v = f"{v:.3f}"
        lines.append(f"| {k} | {v} |")
    lines += ["", "## Fix list"] + ([f"- {f}" for f in failures] or ["- none"])
    if warnings:
        lines += ["", "## Warnings"] + [f"- {w}" for w in warnings]
    if a.notes:
        lines += ["", "## Notes", a.notes]
    lines += ["", "## Art direction", spec.get("artDirection", "") or "-", ""]
    open(a.out, "w").write("\n".join(lines))
    print(a.out, "PASS" if not failures else "FAIL", f"{len(failures)} failures, {len(warnings)} warnings")


if __name__ == "__main__":
    main()
