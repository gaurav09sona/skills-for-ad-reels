"""Collect every gate's own report into one semantic_qc.json record.

Hand-typing gate results into a summary is how a run ends up claiming a PASS it
never measured. This reads each tool's actual report file, so the summary cannot
drift from what the gates produced, and it fails loudly when a report is missing
rather than quietly omitting that gate.

usage: collect_qc.py            (after all gates have run)
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def read(rel: str):
    path = ROOT / rel
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    coverage = read("work/asr_coverage.json")
    technical = read("out/qc-report.json")
    rect = read("qc/gameplay-rect.json")
    repeats = read("qc/repeat-check.json")
    seam = read("qc/loop-seam.json")
    cuts = read("work/semantic_visual_map.json") or []
    pages = read("src/data/caption_pages.json") or []
    hot = read("src/data/hot_words.json") or []

    critical = [c for c in cuts if c["priority"] == "critical"]
    other = [c for c in cuts if c["priority"] != "critical"]
    spans = [c["toMs"] - c["fromMs"] for c in cuts]
    page_chars = [sum(len(t["text"]) for t in p["tokens"]) for p in pages]
    devanagari = [t["text"] for p in pages for t in p["tokens"]
                  if any("ऀ" <= ch <= "ॿ" for ch in t["text"])]

    gates = {
        "asrCoverage": {
            "tool": "rms_profile.py",
            "threshold": "no voiced region without an ASR word",
            "pass": bool(coverage and coverage.get("pass")),
            "detail": coverage,
        },
        # qc_short.py reports {"gates": {name: bool}, "verdict": "PASS"|"FAIL"} -
        # it has no top-level "pass" key like the other tools, and reading for one
        # made this collector report FAIL against a report that said PASS.
        "technicalDelivery": {
            "tool": "qc_short.py",
            "threshold": "12/12",
            "pass": bool(technical) and technical.get("verdict") == "PASS"
                    and all(technical.get("gates", {}).values()),
            "detail": {
                "verdict": technical.get("verdict") if technical else None,
                "gatesPassed": sum(1 for v in (technical or {}).get("gates", {}).values() if v),
                "gatesTotal": len((technical or {}).get("gates", {})),
                "measured": (technical or {}).get("measured"),
                "gates": (technical or {}).get("gates"),
            },
        },
        "gameplayRect": {
            "tool": "check_gameplay_rect.py",
            "threshold": "hot pixels <= 1%, worst row <= 20 levels",
            "pass": bool(rect and rect.get("pass")),
            "detail": rect,
        },
        "noRepeatedClip": {
            "tool": "check_repeats.py",
            "threshold": "no shared source range and no pair <= 26 dHash bits",
            "pass": bool(repeats and repeats.get("pass")),
            "detail": repeats,
        },
        "loopSeam": {
            "tool": "loop_seam.py (new in this run)",
            "threshold": "no luminance or chroma cliff at the loop point",
            "pass": bool(seam and seam.get("pass")),
            "detail": seam,
        },
        "semantic": {
            "tool": "evidence-sheet review (human)",
            "threshold": "critical >= 0.90, others >= 0.80",
            "pass": bool(cuts) and min(c["semanticConfidence"] for c in critical) >= 0.90
                    and min(c["semanticConfidence"] for c in other) >= 0.80,
            "detail": {
                "cuts": len(cuts),
                "criticalCount": len(critical),
                "criticalMinConfidence": min((c["semanticConfidence"] for c in critical), default=None),
                "otherCount": len(other),
                "otherMinConfidence": min((c["semanticConfidence"] for c in other), default=None),
                "meanCutMs": round(sum(spans) / len(spans)) if spans else None,
                "shortestCutMs": min(spans, default=None),
                "longestCutMs": max(spans, default=None),
            },
        },
        "captions": {
            "tool": "build_captions.py + contact-sheet review",
            "threshold": "<= 6 words per page, no wrap, Roman Hinglish only",
            "pass": bool(pages) and not devanagari
                    and max((len(p["tokens"]) for p in pages), default=0) <= 6,
            "detail": {
                "pages": len(pages),
                "maxWordsPerPage": max((len(p["tokens"]) for p in pages), default=None),
                "longestPageChars": max(page_chars, default=None),
                "pagesOverSixWords": sum(1 for p in pages if len(p["tokens"]) > 6),
                "devanagariTokens": devanagari,
                "hotWords": hot,
                "pagesWithEmphasis": sum(
                    1 for p in pages if any(t["text"] in hot for t in p["tokens"])),
            },
        },
        "musicOffTheVoice": {
            "tool": "speech_band.py",
            "threshold": "300-3400 Hz moves by <= 0.5 dB",
            "pass": None,
            "detail": "n/a - no music track exists. shared-assets/audio has no "
                      "documented provenance (work/rights/FINDING-02), so the v2 "
                      "music master was not built.",
        },
    }

    missing = [name for name, g in gates.items()
               if g["pass"] is None and name != "musicOffTheVoice"]
    record = {
        "schemaVersion": 1,
        "run": ROOT.name,
        "gates": gates,
        "allApplicableGatesPass": all(
            g["pass"] for g in gates.values() if g["pass"] is not None),
        "missingReports": missing,
    }
    out = ROOT / "work" / "semantic_qc.json"
    out.write_text(json.dumps(record, indent=2), encoding="utf-8")

    for name, gate in gates.items():
        state = {True: "PASS", False: "FAIL", None: "n/a "}[gate["pass"]]
        print(f"  {state}  {name:22s} {gate['tool']}")
    print()
    if missing:
        print(f"MISSING REPORTS: {missing}")
    print(f"all applicable gates pass: {record['allApplicableGatesPass']}")
    print(f"-> {out}")
    raise SystemExit(0 if record["allApplicableGatesPass"] and not missing else 1)


if __name__ == "__main__":
    main()
