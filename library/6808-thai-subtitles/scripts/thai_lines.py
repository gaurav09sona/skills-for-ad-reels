"""Thai line-breaking helpers shared by make_subs.py and check_subs.py.

Thai has no spaces between words, so a line may only break at a real word boundary.
pythainlp (pip install pythainlp) finds the boundaries; without it we break only at spaces or at '|'.
"""
from __future__ import annotations

import unicodedata

# Words that dictionaries often split in the middle (loanwords). Add your own brand / product words here.
KEEP_TOGETHER = [
    "แอดมิน", "แชท", "คอมเมนต์", "อินบ็อกซ์", "แคปชัน", "คอนเทนต์", "เฟซบุ๊ก", "เช็กอิน", "เช็กลิสต์", "เช็ก",
    "พรีออเดอร์", "ออเดอร์", "สต็อก", "แพ็กเกจ", "เบเกอรี่", "รีสอร์ต", "สตูดิโอ", "ทรีตเมนต์", "สติกเกอร์",
    "ไลน์โอเอ", "ติ๊กต็อก", "ยูทูบ", "อินสตาแกรม", "เอไอ", "แชตจีพีที", "โปรโมชัน", "ออนไลน์", "แอป",
]
# A line should not END with these (they lead into the next words)
BAD_LINE_END = {"ที่", "และ", "หรือ", "กับ", "ของ", "ใน", "ให้", "ไป", "มา", "ก็", "จะ", "ไม่", "ได้", "เป็น", "ว่า",
                "จาก", "เพื่อ", "โดย", "แต่", "ยัง", "ถ้า", "เมื่อ", "ก่อน", "หลัง", "จน", "เพราะ", "ซึ่ง", "คือ"}
# A line should not START with these (they belong to the previous words)
BAD_LINE_START = {"นะ", "ค่ะ", "ครับ", "คะ", "ล่ะ", "เลย", "มาก", "อยู่", "ด้วย", "กัน", "บ้าง", "เอง", "นะคะ",
                  "นะครับ", "จ้ะ", "จ้า", "ค่า", "แล้ว"}
GOOD_LINE_START = {"แต่", "และ", "แถม", "ก่อน", "เพราะ", "แค่", "ก็", "ถ้า", "เพื่อ", "หรือ"}


def base_len(text: str) -> int:
    """Visible width in characters: Thai vowel/tone marks above or below a letter take no width."""
    return sum(1 for ch in text if unicodedata.category(ch) != "Mn")


def has_pythainlp() -> bool:
    try:
        import pythainlp  # noqa: F401
        return True
    except ImportError:
        return False


def tokens(text: str) -> list[str]:
    """Word tokens that join back to exactly `text`. Uses pythainlp + KEEP_TOGETHER when available."""
    if has_pythainlp():
        from pythainlp.tokenize import word_tokenize
        from pythainlp.util import dict_trie
        from pythainlp.corpus.common import thai_words

        global _TRIE
        try:
            trie = _TRIE
        except NameError:
            trie = _TRIE = dict_trie(set(thai_words()) | set(KEEP_TOGETHER))
        return word_tokenize(text, custom_dict=trie, engine="newmm", keep_whitespace=True)
    out, word = [], ""
    for ch in text:
        if ch == " ":
            if word:
                out.append(word)
            out.append(" ")
            word = ""
        else:
            word += ch
    return out + ([word] if word else [])


def _score(left: str, right: str, max_chars: int, left_last: str, right_first: str) -> float:
    a, b = base_len(left), base_len(right)
    score = 100 - 1.4 * abs(a - b) - 3 * max(0, a - max_chars) - 3 * max(0, b - max_chars)
    if left_last in BAD_LINE_END:
        score -= 35
    if right_first in BAD_LINE_START:
        score -= 35
    if right_first in GOOD_LINE_START:
        score += 10
    if left.rstrip().endswith((",", "!", "?", ".")):
        score += 8
    if a <= max_chars and b <= max_chars:
        score += 12
    return score


def best_split(text: str, max_chars: int) -> tuple[str, str] | None:
    """Best place to cut `text` into two parts at a word boundary, or None if there is no boundary."""
    toks = tokens(text)
    best, best_score = None, float("-inf")
    for i in range(1, len(toks)):
        left, right = "".join(toks[:i]).strip(), "".join(toks[i:]).strip()
        if not left or not right:
            continue
        left_words = [t for t in toks[:i] if t.strip()]
        right_words = [t for t in toks[i:] if t.strip()]
        score = _score(left, right, max_chars, left_words[-1], right_words[0])
        if score > best_score:
            best, best_score = (left, right), score
    return best


def wrap(display: str, max_chars: int) -> list[str]:
    """Lines for one cue. '|' = the author's own break (always respected). Long lines are split at word edges."""
    lines = []
    for part in [p.strip() for p in display.split("|") if p.strip()]:
        if base_len(part) <= max_chars:
            lines.append(part)
            continue
        split = best_split(part, max_chars)
        if split is None:
            raise ValueError(f"บรรทัดยาวเกิน {max_chars} ตัวและหาจุดตัดคำไม่ได้ — ใส่ | เอง: {part}")
        lines.extend(wrap(split[0], max_chars) + wrap(split[1], max_chars))
    return lines
