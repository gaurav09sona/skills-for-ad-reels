"""TEMPLATE - copy to scripts/build_captions.py and fill in for this voiceover.

Two things are run-specific and must be rewritten every time:
  CORRECTED   one Roman-Hinglish token per ASR word, index-aligned 1:1. Use None
              to drop an ASR duplicate. NEVER Devanagari - it must not reach the
              screen. Fix names against canonical sources; keep the timing.
  PAGE_STARTS the index of the first token of each caption page. Break on
              meaning and breath, 5-6 words max, and keep each page on one line
              (the printed char count per page tells you if it will wrap).

Everything below those two lists is mechanical and should not need editing.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
asr = json.loads((ROOT / "work" / "asr_chunked.json").read_text(encoding="utf-8"))
words = asr["words"]

# index -> corrected Roman Hinglish token. Index maps 1:1 onto the ASR words.
CORRECTED = [
    "KYA", "TUMHE", "PATA", "HAI", "BLACK", "MYTH", "WUKONG", "KA", "YE",
    "SKELETAL", "NIGHTMARE", "DUSKVEIL", "HAMESHA", "SE", "MONSTER", "NAHI",
    "THA", "WO", "KABHI", "WUKONG", "KA", "ALLY", "AUR", "CELESTIAL", "COURT",
    "KA", "EK", "DIVINE", "WARRIOR", "THA", "KYUNKI", "DUSKVEIL", "KO",
    "DEKHKAR", "LAGTA", "HAI", "YE", "CHAPTER", "4", "KE", "SECRET", "AREA",
    "MEIN", "CHHIPA", "HUA", "BAS", "EK", "AUR", "RANDOM", "DEMON", "HAI",
    "DO", "HEALTH", "BARS", "EK", "HORRIFYING", "TRANSFORMATION", "AUR",
    "AISA", "SECOND", "PHASE", "JO", "TUMHARI", "SAARI", "HEALING", "KHATAM",
    "KAR", "DETA", "HAI", "LEKIN", "ISKA", "ASLI", "NAAM", "DUSKVEIL", "NAHI",
    "THA", "USKA", "NAAM", "THA", "DAWN", "STAR", "EK", "POWERFUL",
    "CELESTIAL", "ROOSTER", "AUR", "BODHI", "SATTVA", "PILANPO", "KA", "BETA",
    "POISON", "AUR", "INSECT", "DEMONS", "KE", "LIYE", "WO", "EK", "NATURAL",
    "DEATH", "SENTENCE", "THA", "ORIGINAL", "JOURNEY", "MEIN", "JAB", "EK",
    "DEADLY", "SCORPION", "DEMONESS", "NE", "SAB", "KO", "HELPLESS", "KAR",
    "DIYA", "THA", "TAB", "DAWN", "STAR", "KI", "SIRF", "EK", "CRY", "NE",
    "USE", "INSTANTLY", "KHATAM", "KAR", "DIYA", "AUR", "HUNDRED", "EYED",
    "DAOIST", "KO", "HARANE", "WALI", "WEAVER'S", "NEEDLE", "BHI", "DAWNSTAR",
    "KI", "CELESTIAL", "POWER", "SE", "BANAI", "GAYI", "THI", "LEKIN", "YAHIN",
    "SE", "USKI", "KAHANI", "DARK", "HO", "JAATI", "HAI", "GAME", "KI",
    "JOURNAL", "LORE", "STRONGLY", "HINT", "KARTI", "HAI", "KI", "DAWNSTAR",
    "KI", "BODY", "MEIN", "EK", "GOLDEN", "COCOON", "IMPLANT", "KARKE", "USE",
    "EK", "EXPERIMENT", "BANA", "DIYA", "GAYA", "USKE", "DIVINE", "FEATHERS",
    "KHATAM", "HO", "GAYE", "USKI", "BODY", "SADD", "KAR", "SKELETAL", "HO",
    "GAYI", "AUR", "USKA", "MIND", "POORI", "TARAH", "CORRUPT", "HO", "GAYA",
    "DAWN", "STAR", "KHATAM", "HUA", "AUR", "USI", "BODY", "SE", "PAIDA",
    "HUA", "DUSK", "VEIL", "ISLIYE", "DUSK", "VEIL", "KO", "DEFEAT", "KARNE",
    "KE", "BAAD", "TUMHE", "WEAVER'S", "NEEDLE", "MILTI", "HAI", "US",
    "CELESTIAL", "WARRIOR", "KI", "ORIGINAL", "POWER", "KA", "AAKHRI", "BACHA",
    "HUA", "FRAGMENT", "DUSKVEIL", "KOI", "JANM", "SE", "VILLAIN", "NAHI",
    "THA", "WO", "GODS", "KE", "EXPERIMENT", "SE", "BANA", "HUA", "EK",
    "LIVING", "NIGHTMARE", "THA", "AB", "SACH", "SACH", "BATAO", "DUSKVEIL",
    "TUMHE", "EK", "MONSTER", "LAGA", "THA", "YA", "APNI", "IDENTITY", "KHO",
    "CHUKA", "VICTIM", "COMMENT", "HAWK", "AUR", "MAIN", "NEXT", "VIDEO",
    "LE", "AAUNGA",
]

assert len(CORRECTED) == len(words), f"{len(CORRECTED)} corrections vs {len(words)} words"

tokens = []
for index, (text, word) in enumerate(zip(CORRECTED, words)):
    if text is None:  # ASR emitted a duplicate token; drop it, keep the first
        continue
    tokens.append(
        {
            "index": index,
            "text": text,
            "startMs": int(round(word["start"] * 1000)),
            "endMs": int(round(word["end"] * 1000)),
            "asrText": word["word"],
            "confidence": word["prob"],
        }
    )

# Enforce monotonic, non-overlapping spans and a minimum readable dwell.
for i, token in enumerate(tokens):
    if i and token["startMs"] < tokens[i - 1]["endMs"]:
        token["startMs"] = tokens[i - 1]["endMs"]
    if token["endMs"] <= token["startMs"]:
        token["endMs"] = token["startMs"] + 60
for i in range(len(tokens) - 1):
    # Let a word stay highlighted until the next one starts, so the active
    # highlight never blinks off during a natural micro-pause.
    tokens[i]["endMs"] = min(tokens[i + 1]["startMs"], tokens[i]["endMs"] + 260)

# Meaning/breath page breaks: index of the first token of each page.
PAGE_STARTS = [
    0, 4, 8, 12, 17, 22, 26, 30, 36, 42, 47, 51, 54, 57, 61, 65, 69, 73, 76,
    81, 85, 91, 97, 103, 108, 112, 118, 122, 126, 131, 136, 140, 146, 149, 154,
    158, 162, 167, 172, 176, 182, 188, 193, 198, 203, 207, 213, 215, 220, 223,
    228, 232, 235, 239, 243, 246, 251, 257, 262, 267, 273, 277,
]

by_index = {token["index"]: token for token in tokens}
pages = []
for page_no, start_index in enumerate(PAGE_STARTS):
    end_index = PAGE_STARTS[page_no + 1] if page_no + 1 < len(PAGE_STARTS) else len(CORRECTED)
    page_tokens = [by_index[i] for i in range(start_index, end_index) if i in by_index]
    if not page_tokens:
        continue
    pages.append(
        {
            "startMs": page_tokens[0]["startMs"],
            "endMs": page_tokens[-1]["endMs"],
            "tokens": [
                {"text": t["text"], "fromMs": t["startMs"], "toMs": t["endMs"]}
                for t in page_tokens
            ],
        }
    )

# A page stays up until the next one begins: no dead frame between pages.
for i in range(len(pages) - 1):
    pages[i]["endMs"] = pages[i + 1]["startMs"]
pages[-1]["endMs"] = max(pages[-1]["endMs"], tokens[-1]["endMs"])

captions = [
    {
        "text": " " + t["text"],
        "startMs": t["startMs"],
        "endMs": t["endMs"],
        "timestampMs": (t["startMs"] + t["endMs"]) // 2,
        "confidence": t["confidence"],
    }
    for t in tokens
]

out_data = ROOT / "src" / "data"
out_data.mkdir(parents=True, exist_ok=True)
(out_data / "captions.json").write_text(json.dumps(captions, indent=2), encoding="utf-8")
(out_data / "caption_pages.json").write_text(json.dumps(pages, indent=2), encoding="utf-8")
(ROOT / "work" / "transcript_corrected.json").write_text(
    json.dumps({"tokens": tokens}, indent=2, ensure_ascii=False), encoding="utf-8"
)

over = [p for p in pages if len(p["tokens"]) > 6]
longest = max(pages, key=lambda p: sum(len(t["text"]) for t in p["tokens"]))
print(f"tokens={len(tokens)} pages={len(pages)} lastEnd={tokens[-1]['endMs']}ms")
print(f"longest page chars={sum(len(t['text']) for t in longest['tokens'])} "
      f"words={len(longest['tokens'])}")
print(f"pages over 6 words: {len(over)}")
for page in pages:
    chars = sum(len(t["text"]) for t in page["tokens"])
    print(f"  {page['startMs']:6d}-{page['endMs']:6d} w={len(page['tokens'])} c={chars:2d}  "
          + " ".join(t["text"] for t in page["tokens"]))
