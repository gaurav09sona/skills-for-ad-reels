"""TEMPLATE - copy to scripts/build_visual_map.py and fill in CUTS for this run.

PRESETS holds one crop per source *class*, measured from the HUD probe sheet
before any cut is chosen - never guess a global zoom. CUTS is the edit: each row
is (id, beat, END time in ms, source, source-in ms, preset, focusX, requirement,
confidence). Writing only the end time and deriving the rest guarantees the
timeline tiles the whole duration with no gap, and that every source out-point
is exactly as long as the slot it fills.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DURATION_MS = 78000

# Crop presets, measured from work/index/hud_check.jpg. Each keeps the required
# action while pushing every HUD element, in-game subtitle and uploader overlay
# outside the delivered 1080x608 window.
PRESETS = {
    # src-duskveil-a cutscenes: completely clean frame, minimum honest zoom.
    "a-clean":  {"zoom": 1.16, "focusY": 45},
    # src-duskveil-a gameplay: the boss bar sits at 82-84% of frame height,
    # so the window has to end above 80% - 1.16 left it visible.
    "a-play":   {"zoom": 1.27, "focusY": 39},
    # src-duskveil-b: uploader GPU overlay at 1-5% top, item text down to 83%.
    "b-card":   {"zoom": 1.14, "focusY": 51},
    # Scorpionlord cutscene: boss name 88%, subtitle 95%.
    "s-clean":  {"zoom": 1.19, "focusY": 41},
    # Scorpionlord gameplay: skill icons start at 68%.
    "s-play":   {"zoom": 1.43, "focusY": 35},
    # Hundred-Eyed cutscene: clean.
    "he-clean": {"zoom": 1.16, "focusY": 44},
    # Hundred-Eyed gameplay (Shirrako): icon clusters from 68%, bars to 92%.
    "he-play":  {"zoom": 1.50, "focusY": 33},
}

# id, beat, toMs, sourceId, sourceStartMs, preset, focusX, requirement, confidence
CUTS = [
    ("c01", "b01",  2040, "src-duskveil-a",  45000, "a-clean", 52,
     "The Duskveil full-body in its arena plus the game's own name card - the subject is recognisable in frame 0", 0.97),
    ("c02", "b02",  5200, "src-duskveil-a",  55500, "a-play",  48,
     "The skeletal, featherless Duskveil clashing with the player - the body the line calls a nightmare", 0.95),
    ("c03", "b03",  8640, "src-duskveil-a",   4200, "a-clean", 50,
     "Sunlit carved stone ascent to Cloudnest Peak - divine/celestial register, deliberately not the monster", 0.84),
    ("c04", "b04", 11880, "src-duskveil-a",   8600, "a-clean", 50,
     "The hidden gate into the Purple Cloud Mountain arena", 0.88),
    ("c05", "b05", 13940, "src-duskveil-a", 102000, "a-play",  48,
     "The Duskveil mid-swing in daylight phase one - the demon the line calls random", 0.86),
    ("c06", "b06", 14900, "src-duskveil-a",  61000, "a-play",  50,
     "Phase-one combat contact with the Duskveil", 0.85),
    ("c07", "b07", 16300, "src-duskveil-a", 145600, "a-clean", 50,
     "The phase-two blood moon - the fight's actual transformation beat", 0.92),
    ("c08", "b08", 19520, "src-duskveil-a", 175200, "a-play",  50,
     "Blood-moon phase-two: the boss bearing down on the player", 0.90),
    ("c09", "b09", 21580, "src-duskveil-a",  24000, "a-clean", 50,
     "Held close view of the creature's head and hide", 0.90),
    ("c10", "b10", 23220, "src-duskveil-a",  37300, "a-clean", 52,
     "The beak emerging from the hide - the game's own evidence that this was a bird", 0.91),
    ("c11", "b11", 24940, "src-duskveil-a",  39200, "a-clean", 50,
     "Full beak profile with the eye visible during the word ROOSTER", 0.93),
    ("c12", "b12", 26580, "src-scorpionlord", 12000, "s-play", 50,
     "Purple Cloud Mountain's sacred hall - honest atmosphere for the Pilanpo line, no claimed portrait", 0.80),
    ("c13", "b13", 29900, "src-hundred-eyed", 66000, "he-clean", 50,
     "The Hundred-Eyed Daoist Master's centipede body - Chapter 4's insect-demon register", 0.87),
    ("c14", "b14", 32320, "src-scorpionlord", 44600, "s-clean", 46,
     "The Scorpionlord revealed - the game's scorpion demon, on screen during SCORPION", 0.92),
    ("c15", "b15", 33500, "src-scorpionlord", 106000, "s-play", 52,
     "The Scorpionlord landing a heavy attack", 0.88),
    ("c16", "b16", 36680, "src-duskveil-a", 133000, "a-play",  50,
     "The Duskveil rearing and crying out - the rooster call the lore turns on", 0.90),
    ("c17", "b17", 37900, "src-hundred-eyed", 42400, "he-clean", 48,
     "The Hundred-Eyed Daoist Master's face, unmistakably him and not Venom Daoist", 0.94),
    ("c18", "b18", 39260, "src-duskveil-a", 461100, "a-clean", 52,
     "The Weaver's Needle itself, glowing gold", 0.93),
    ("c19", "b19", 41600, "src-hundred-eyed", 539400, "he-play", 55,
     "The needle's celestial light breaking the Hundred-Eyed Daoist Master", 0.88),
    ("c20", "b20", 43900, "src-duskveil-a", 152000, "a-clean", 50,
     "The sky turned blood red - the tonal turn", 0.82),
    ("c21", "b21", 46240, "src-duskveil-a", 478600, "a-clean", 50,
     "The game itself telling the story over the corpse", 0.83),
    ("c22", "b22", 49040, "src-duskveil-a", 494300, "a-clean", 48,
     "A hand drawing the needle out of the glowing golden mass inside the body cavity", 0.94),
    ("c23", "b23", 50600, "src-duskveil-a", 427000, "a-clean", 50,
     "The dead creature's claw and limb in close view - what the experiment left", 0.86),
    ("c24", "b24", 52200, "src-duskveil-a", 417000, "a-clean", 50,
     "Bare, featherless wing structure spread wide", 0.92),
    ("c25", "b25", 54940, "src-duskveil-a", 419200, "a-clean", 50,
     "Skull and bone structure of the dead Duskveil", 0.93),
    ("c26", "b26", 56120, "src-duskveil-a", 303000, "a-play",  50,
     "The corrupted blood-moon rage state", 0.86),
    ("c27", "b27", 58680, "src-duskveil-a",  34200, "a-clean", 50,
     "The ribbed, rotting torso in close view - the body Dawnstar was replaced inside", 0.85),
    ("c28", "b28", 59360, "src-duskveil-a", 271600, "a-play",  50,
     "Hero shot: the Duskveil at full span on the word DUSK VEIL", 0.94),
    ("c29", "b29", 61380, "src-duskveil-a", 406200, "a-play",  50,
     "The killing blow that ends the fight", 0.95),
    ("c30", "b30", 62860, "src-duskveil-b", 503400, "b-card",  50,
     "The Weaver's Needle award card, whose own text names Pilanpo's son", 0.97),
    ("c31", "b31", 66540, "src-duskveil-a", 497400, "a-clean", 50,
     "The celestial light still burning in the remains after the needle is taken", 0.88),
    ("c32", "b32", 68300, "src-duskveil-a", 128000, "a-play",  50,
     "The Duskveil standing in daylight, not attacking - the sympathetic reading", 0.86),
    ("c33", "b33", 71340, "src-duskveil-a",  15900, "a-clean", 50,
     "The vine-bound cocoon husk the creature was made inside", 0.89),
    ("c34", "b34", 73960, "src-duskveil-a", 215400, "a-play",  50,
     "Phase-two attack at its most monstrous", 0.90),
    ("c35", "b35", 75720, "src-duskveil-a", 412600, "a-clean", 50,
     "The body collapsed after defeat - the victim reading the question asks for", 0.92),
    ("c36", "b36", 78000, "src-duskveil-a",  89000, "a-play",  50,
     "Closing shot: the Duskveil airborne in daylight, still the subject of the video", 0.87),
]


def main() -> None:
    beats = {b["id"]: b for b in json.loads(
        (ROOT / "work" / "spoken_beats.json").read_text(encoding="utf-8"))["beats"]}
    cuts = []
    previous = 0
    for cut_id, beat_id, to_ms, source_id, src_start, preset, focus_x, requirement, confidence in CUTS:
        from_ms = previous
        previous = to_ms
        length = to_ms - from_ms
        cuts.append({
            "id": cut_id,
            "spokenBeatId": beat_id,
            "fromMs": from_ms,
            "toMs": to_ms,
            "spokenBeat": beats[beat_id]["spoken"],
            "visualRequirement": requirement,
            "entities": beats[beat_id].get("entities", []),
            "priority": beats[beat_id]["priority"],
            "sourceId": source_id,
            "sourceStartMs": src_start,
            "sourceEndMs": src_start + length,
            "focusX": focus_x,
            "focusY": PRESETS[preset]["focusY"],
            "zoom": PRESETS[preset]["zoom"],
            "cropPreset": preset,
            "semanticConfidence": confidence,
        })

    assert cuts[-1]["toMs"] == DURATION_MS, cuts[-1]["toMs"]
    out = ROOT / "work" / "semantic_visual_map.json"
    out.write_text(json.dumps(cuts, indent=2), encoding="utf-8")
    print(f"wrote {out}  cuts={len(cuts)}")
    print(f"average cut {DURATION_MS / len(cuts) / 1000:.2f}s")


if __name__ == "__main__":
    main()
