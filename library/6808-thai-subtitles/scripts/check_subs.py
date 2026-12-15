#!/usr/bin/env python3
"""QA for a Thai SRT: structure, length, reading speed, line width, and speech left without subtitles.

  python3 check_subs.py subs/subtitles-th.srt --canvas 9:16 --audio voice/take-01.mp3

Exit code 0 = no hard fail (warnings may remain), 1 = hard fail. A hard fail must be fixed before publishing.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_subs import CANVAS, cues_from_srt, speech_spans  # noqa: E402
from thai_lines import BAD_LINE_START, base_len  # noqa: E402

MAX_CPS, WARN_CPS = 18.0, 15.3
GAP_FAIL_S = 1.0  # uncaptioned speech longer than this = hard fail


def check(cues: list[dict], max_chars: int, spans: list[tuple[float, float]] | None) -> dict:
    fails, warns = [], []
    for i, c in enumerate(cues, 1):
        lines = [l for l in c["display"].split("|") if l.strip()]
        dur = c["end"] - c["start"]
        chars = sum(base_len(l) for l in lines)
        tag = f"#{i} {c['start']:.2f}s"
        if not lines:
            fails.append(f"{tag} ซับว่าง")
            continue
        if dur > 4.0:
            fails.append(f"{tag} ค้างนาน {dur:.2f} วิ (เกิน 4)")
        if dur < 0.5:
            fails.append(f"{tag} สั้น {dur:.2f} วิ (ต่ำกว่า 0.5) อ่านไม่ทัน")
        if len(lines) > 2:
            fails.append(f"{tag} มี {len(lines)} บรรทัด (เกิน 2)")
        for line in lines:
            if base_len(line) > max_chars + 2:
                fails.append(f"{tag} บรรทัดยาว {base_len(line)} ตัว (เกิน {max_chars}): {line}")
            elif base_len(line) > max_chars:
                warns.append(f"{tag} บรรทัดเกือบล้น {base_len(line)} ตัว: {line}")
        if len(lines) == 2 and any(lines[1].startswith(w) for w in BAD_LINE_START):
            warns.append(f"{tag} บรรทัด 2 ขึ้นต้นด้วยคำลงท้าย: {lines[1]}")
        cps = chars / dur if dur > 0 else 99
        if cps > MAX_CPS:
            fails.append(f"{tag} อ่านเร็ว {cps:.1f} ตัว/วิ (เกิน {MAX_CPS:.0f})")
        elif cps > WARN_CPS:
            warns.append(f"{tag} อ่านค่อนข้างเร็ว {cps:.1f} ตัว/วิ")
        if i < len(cues) and c["end"] > cues[i]["start"] + 1e-3:
            fails.append(f"{tag} ทับกับซับถัดไป")
    gaps = []
    if spans:
        covered = [(c["start"], c["end"]) for c in cues]
        for s, e in spans:
            t = s
            for a, b in covered:
                if b <= t or a >= e:
                    continue
                if a > t:
                    gaps.append((t, a))
                t = max(t, b)
            if t < e:
                gaps.append((t, e))
        for a, b in gaps:
            if b - a > GAP_FAIL_S:
                fails.append(f"มีเสียงพูด {a:.2f}–{b:.2f} วิ ({b - a:.1f} วิ) แต่ไม่มีซับ")
    return {"cues": len(cues), "max_cue_s": round(max(c["end"] - c["start"] for c in cues), 2),
            "hard_fails": fails, "warnings": warns,
            "speech_without_subs_s": round(sum(b - a for a, b in gaps), 2) if spans else None}


def _utf8_console() -> None:
    """Thai text on Windows consoles/pipes: force UTF-8 output."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("srt", type=Path)
    ap.add_argument("--canvas", choices=list(CANVAS), default="9:16")
    ap.add_argument("--max-chars", type=int)
    ap.add_argument("--audio", type=Path, help="final audio, to find speech that has no subtitle")
    ap.add_argument("--json", type=Path, help="also write the report as JSON")
    args = ap.parse_args(argv)
    cues = cues_from_srt(args.srt)
    if not cues:
        print("❌ อ่านไฟล์ SRT ไม่ได้หรือไม่มีซับ")
        return 1
    report = check(cues, args.max_chars or CANVAS[args.canvas]["max_chars"],
                   speech_spans(args.audio) if args.audio else None)
    for line in report["hard_fails"]:
        print(f"❌ {line}")
    for line in report["warnings"]:
        print(f"⚠️  {line}")
    print(f"{'✅ ผ่าน' if not report['hard_fails'] else '❌ ไม่ผ่าน'} · {report['cues']} ซับ · ยาวสุด {report['max_cue_s']} วิ"
          + (f" · เสียงพูดที่ไม่มีซับ {report['speech_without_subs_s']} วิ" if args.audio else ""))
    if args.json:
        args.json.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return 1 if report["hard_fails"] else 0


if __name__ == "__main__":
    _utf8_console()
    sys.exit(main())
