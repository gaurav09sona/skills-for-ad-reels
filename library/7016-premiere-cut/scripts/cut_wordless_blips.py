#!/usr/bin/env python3
"""Find kept timeline fragments that contain NO transcript words.

Breath, mouth noise and movement in a long pause sit ABOVE auto-editor's
silence threshold, so the silence pass keeps them as tiny slivers — and they
dodge verification too: a render re-transcription has no words to flag there,
and a quiet-stretch scan doesn't fire because they aren't quiet. This pass
closes that gap mechanically: any video clipitem in the cut XML whose source
span holds no transcript word is a noise blip.

    cut_wordless_blips.py <final.xml> <transcript.json> <utts.json> <takes.json> [source.wav]

With the source WAV (16k mono) it ALSO trims room-tone heads and tails off
kept clips: noise in the -32..-28dB band is loud enough for auto-editor to
keep but reads as silence to the ear (a 0.6s quiet clip head is the first thing
you notice in Premiere). Trims are word-clamped — a span is only trimmed when
no transcript word claims time inside it — so a quietly-spoken word can never
be eaten (whisper's word offsets are too sloppy to trust on their own).

Prints every finding and writes <utts> and <takes> back out with the spans
appended as extra delete-spans — then re-run cut_retakes_premiere.sh with the
same files and they are gone. Idempotent: run again and it finds nothing.
"""
import array
import json
import math
import sys
import wave
import xml.etree.ElementTree as ET

xml_path, tr_path, utts_path, takes_path = sys.argv[1:5]
wav_path = sys.argv[5] if len(sys.argv) > 5 else None

root = ET.parse(xml_path).getroot()
tb = int(root.findtext(".//sequence/rate/timebase"))
keeps = []
for track in root.findall(".//sequence/media/video/track"):
    for ci in track.findall("clipitem"):
        a, b = int(ci.findtext("in")) / tb, int(ci.findtext("out")) / tb
        keeps.append((a, b))
keeps.sort()

tr = json.load(open(tr_path))
words = [w for s in tr["segments"] for w in s["words"]]
mids = [w["start"] + w.get("duration", 0) / 2 for w in words]

# A keep is a blip when no word's midpoint lands within it (with slack for
# whisper's sloppy timings — a word claimed up to 0.35s outside still counts).
SLACK = 0.35
blips = []
for a, b in keeps:
    if not any(a - SLACK <= m <= b + SLACK for m in mids):
        blips.append((a, b, f"(wordless noise blip, {b - a:.2f}s)",
                      "no transcript words in this kept fragment "
                      "— breath/mouth noise above the silence threshold"))

# Room-tone head/tail trims (needs the source wav). The speech/noise gate is
# CALIBRATED FROM THE RECORDING, not a constant: a fixed threshold always
# leaves a blind band between "quiet enough to cut" and "actual speech".
# Speech level = 90th percentile of all 30ms window RMS values (the top of the
# bimodal loud cluster — whisper timings are too sloppy to sample speech by);
# room tone = 10th percentile. The gate sits 8dB under speech, but never
# closer than 6dB above room tone. Two consecutive 30ms windows over the
# gate = speech; word-clamp guards quiet real words.
if wav_path:
    w = wave.open(wav_path)
    sr, pcm = w.getframerate(), w.readframes(w.getnframes())
    win = int(0.03 * sr) * 2

    def win_db(t):
        i = int(t * sr) * 2
        chunk = pcm[i:i + win]
        if len(chunk) < 4:
            return -99.0
        samples = array.array("h", chunk[: len(chunk) // 2 * 2])
        rms = math.sqrt(sum(x * x for x in samples) / len(samples)) if samples else 0
        return 20 * math.log10(max(rms, 1) / 32768)

    all_lvls = sorted(win_db(i * 0.03) for i in range(int(len(pcm) / 2 / sr / 0.03)))
    speech_db = all_lvls[len(all_lvls) * 9 // 10]
    room_db = all_lvls[len(all_lvls) // 10]
    # heads need a tighter gate than tails: breath noise sits ~7dB under
    # speech and still reads as silence to the ear, so "speech" for a clip
    # HEAD means within 6dB of measured speech level
    GATE = max(speech_db - 6, room_db + 6)
    print(f"calibrated: speech {speech_db:.1f}dB, room tone {room_db:.1f}dB, head gate {GATE:.1f}dB")

    def loud(t):
        return win_db(t) > GATE

    def word_free(a, b):
        return not any(a - SLACK <= s <= b + SLACK for s in (w2["start"] for w2 in words))

    for a, b in keeps:
        if any(x[0] == a and x[1] == b for x in blips):
            continue
        # head: quiet run >= 0.25s -> trim to first-loud minus a small pad
        t = a
        while t < b - 0.06 and not (loud(t) and loud(t + 0.03)):
            t += 0.03
        if t - a >= 0.25 and word_free(a, t - 0.12):
            blips.append((a, t - 0.12, f"(room-tone clip head, {t - a:.2f}s quiet)",
                          "quiet head above the silence threshold — trimmed to speech onset"))
        # tail: trailing-off speech hides UNDER the speech gate with word times
        # too sloppy for the clamp to catch (ate "through automation" once), so
        # tails are only trimmed when they are true ROOM TONE, not merely quiet
        t = b
        while t > a + 0.06 and win_db(t - 0.03) < room_db + 8 and win_db(t - 0.06) < room_db + 8:
            t -= 0.03
        if b - t >= 0.6 and word_free(t + 0.25, b):
            blips.append((t + 0.25, b, f"(room-tone clip tail, {b - t:.2f}s at room level)",
                          "tail at room-tone level — trimmed after speech decay"))

utts = json.load(open(utts_path))
takes = json.load(open(takes_path))
existing = [(u["start"], u["end"]) for u in utts]

added = 0
for a, b, label, reason in blips:
    # skip anything already inside a planned cut (idempotence)
    if any(ea - 0.2 <= a and b <= eb + 0.2 for ea, eb in existing):
        continue
    i = max(u["i"] for u in utts) + 1
    utts.append({"i": i, "start": round(a, 3), "end": round(b, 3), "text": label})
    takes["groups"].append({"delete": [i], "keep": [], "reason": reason})
    added += 1
    print(f"cut {a:8.2f} - {b:8.2f}  {label}")

if added:
    json.dump(utts, open(utts_path, "w"), indent=1)
    json.dump(takes, open(takes_path, "w"), indent=1)
print(f"{added} wordless blip(s) appended to {utts_path} / {takes_path}"
      if added else "no wordless blips — timeline is clean")
