#!/usr/bin/env python3
"""
caption_reel.py — Stage 4 (Kdenlive). Add an editable, word-synced caption track to the cut.

  python3 caption_reel.py REFINED_WORDS.json TAKE_DIR [NAME] [chars_per_line=14]

Unlike the DaVinci skill (which re-transcribes via CreateSubtitlesFromAudio), we already have exact
word timestamps, so captions are DETERMINISTIC and need no re-transcription: we group the kept words
into short reel lines (<= chars_per_line) and re-project their times into CUT-timeline time (the cut
removed the silences/flubs, so a word's caption must shift left by the removed gaps). Output is a real
Kdenlive subtitle track: a sidecar "<NAME> cut.kdenlive.ass" + the subtitlesList wiring + an
avfilter.subtitles filter on the sequence tractor (so it also burns in on a melt render).

Style it in Kdenlive's subtitle panel, or pass a custom ASS style line (see kdenlive_xml._write_ass).
Regenerates the whole "<NAME> cut.kdenlive" (the captions are part of the cut file).
"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cut_from_words import build_cut, keep_segments, FILLERS


def _norm(w):
    """Normalize a token for matching (lowercase, strip surrounding punctuation) — same as FILLERS."""
    return w.lower().strip(".,!?…\"'")


def _load_words(words_json):
    """Transcript -> [(start_s, end_s, raw)] in SOURCE time, fillers dropped, sorted."""
    data = json.load(open(words_json))
    words = []
    for seg in data.get("segments", []):
        for w in seg.get("words", []):
            if w.get("start") is None or w.get("end") is None:
                continue
            raw = w["word"].strip()
            if raw.lower().strip(".,!?…\"'") in FILLERS:
                continue
            words.append((float(w["start"]), float(w["end"]), raw))
    words.sort(key=lambda x: x[0])
    return words


def _group_words_to_events(mapped, chars_per_line, keywords):
    """mapped: [(cut_start_s, cut_end_s, text, clip_idx)] in CUT-timeline seconds, in order.
    Group into <= chars_per_line lines (breaking at clip boundaries), -> [(start_frame, end_frame, text)]."""
    import kdenlive_xml as K
    keywords = keywords or set()
    events, cur, cur_seg = [], [], None

    def flush():
        if cur:
            text = " ".join(K.ass_keyword(x[2]) if _norm(x[2]) in keywords else x[2] for x in cur)
            events.append([round(cur[0][0] * K.FPS), round(cur[-1][1] * K.FPS), text])

    for cs, ce, t, sj in mapped:
        line = " ".join(x[2] for x in cur)
        if cur and (sj != cur_seg or len((line + " " + t).strip()) > chars_per_line):
            flush(); cur = []
        cur.append((cs, ce, t)); cur_seg = sj
    flush()

    for i in range(len(events)):            # clamp so captions never overlap; min 1 frame
        if i + 1 < len(events):
            events[i][1] = min(events[i][1], events[i + 1][0])
        if events[i][1] <= events[i][0]:
            events[i][1] = events[i][0] + 1
    return [tuple(e) for e in events]


def caption_events(words_json, chars_per_line=14, keywords=None):
    """Return [(start_frame, end_frame, text)] in CUT-timeline frames, derived from the transcript's
    keep_segments() cut (the one-shot path: captions match the freshly-built cut).

    keywords: optional set of normalized words to render in the Heavy Helvetica "loud voice" (larger)
    via an inline ASS override; every other word stays in the base Times New Roman serif style."""
    words = _load_words(words_json)
    segs = keep_segments(words_json)        # same kept clips as the cut
    C = [0.0]                               # cut-start time of each kept segment
    for a, b in segs:
        C.append(C[-1] + (b - a))

    mapped = []                             # (cut_start, cut_end, text, seg_idx)
    for ws, we, t in words:
        for j, (a, b) in enumerate(segs):
            if a - 0.02 <= ws < b + 0.02:
                cs = C[j] + max(0.0, ws - a)
                ce = C[j] + min(b - a, we - a)
                mapped.append((cs, ce, t, j))
                break                       # word lives in a removed gap -> dropped
    return _group_words_to_events(mapped, chars_per_line, keywords)


def caption_events_from_clips(words_json, live_clips, skip, chars_per_line=14, keywords=None):
    """Map transcript words onto the LIVE edited V1 clips (read back from the timeline) by SOURCE-AUDIO
    time, so captions follow hand trims / deletes / reorders. live_clips: [(start_frame, in_frame,
    dur_frame)] (in_frame = VIDEO source frame; audio source frame = in_frame - skip, mirroring build_cut
    where v_in = round(a*FPS)+skip). A word at source-audio time t inside a clip lands at the clip's
    timeline start + (t - clip_audio_start); words in trimmed-out/deleted regions match nothing -> dropped."""
    import kdenlive_xml as K
    words = _load_words(words_json)
    wins = []                               # per-clip: (src_audio_start_s, src_audio_end_s, timeline_start_s)
    for (sf, inf, df) in sorted(live_clips, key=lambda c: c[0]):
        a = (inf - skip) / K.FPS
        wins.append((a, a + df / K.FPS, sf / K.FPS))
    mapped = []
    for ws, we, t in words:
        for j, (a, b, ts) in enumerate(wins):
            if a - 0.02 <= ws < b + 0.02:
                cs = ts + max(0.0, ws - a)
                ce = ts + min(b - a, we - a)
                mapped.append((cs, ce, t, j))
                break
    return _group_words_to_events(mapped, chars_per_line, keywords)


def main():
    # pull the optional --keywords "a,b,c" flag out, leaving the positional args intact
    argv, keywords = [], set()
    it = iter(sys.argv[1:])
    for a in it:
        if a == "--keywords":
            keywords = {_norm(w) for w in next(it, "").split(",") if w.strip()}
        elif a.startswith("--keywords="):
            keywords = {_norm(w) for w in a.split("=", 1)[1].split(",") if w.strip()}
        else:
            argv.append(a)

    words_json, take = argv[0], argv[1].rstrip("/")
    name = argv[2] if len(argv) > 2 else "Reel " + os.path.basename(take)
    chars = int(argv[3]) if len(argv) > 3 else 14

    P, segs = build_cut(words_json, take, name)
    events = caption_events(words_json, chars, keywords)
    P.set_subtitle(events)
    out = P.save(os.path.join(take, name + " cut.kdenlive"))
    print(f"wrote {out}")
    print(f"  {len(events)} captions (~{chars} chars/line) + sidecar {os.path.basename(out)}.ass")


if __name__ == "__main__":
    main()
