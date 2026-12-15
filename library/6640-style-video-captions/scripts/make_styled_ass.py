import argparse
import re
from dataclasses import dataclass
from pathlib import Path


STOP_WORDS = {
    "a", "al", "algo", "con", "como", "de", "del", "el", "ella", "en", "es",
    "esta", "este", "esto", "la", "las", "lo", "los", "más", "me", "mi", "muy",
    "no", "o", "para", "pero", "por", "que", "se", "si", "sin", "su", "sus",
    "te", "tu", "un", "una", "y", "ya",
}


@dataclass
class Cue:
    start: float
    end: float
    text: str


def parse_time(value: str) -> float:
    hours, minutes, rest = value.replace(",", ".").split(":")
    return int(hours) * 3600 + int(minutes) * 60 + float(rest)


def ass_time(seconds: float) -> str:
    centis = max(0, round(seconds * 100))
    hours, centis = divmod(centis, 360_000)
    minutes, centis = divmod(centis, 6_000)
    secs, centis = divmod(centis, 100)
    return f"{hours}:{minutes:02}:{secs:02}.{centis:02}"


def parse_srt(path: Path) -> list[Cue]:
    blocks = re.split(r"\r?\n\r?\n+", path.read_text(encoding="utf-8-sig").strip())
    cues = []
    for block in blocks:
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        timing_index = next((i for i, line in enumerate(lines) if "-->" in line), None)
        if timing_index is None:
            continue
        left, right = [value.strip() for value in lines[timing_index].split("-->", 1)]
        text = " ".join(lines[timing_index + 1 :])
        text = re.sub(r"<[^>]+>", "", text)
        if text:
            cues.append(Cue(parse_time(left), parse_time(right), text))
    return cues


def escape_ass(text: str) -> str:
    return text.replace("\\", r"\\").replace("{", r"\{").replace("}", r"\}")


def choose_keyword(words: list[str]) -> int:
    candidates = [
        (i, len(re.sub(r"\W", "", word)))
        for i, word in enumerate(words)
        if re.sub(r"\W", "", word).lower() not in STOP_WORDS
    ]
    return max(candidates, key=lambda item: item[1])[0] if candidates else len(words) - 1


def split_cue(cue: Cue, max_words: int = 5) -> list[Cue]:
    words = cue.text.split()
    if len(words) <= max_words:
        return [cue]
    chunks = [words[i : i + max_words] for i in range(0, len(words), max_words)]
    total = sum(len(chunk) for chunk in chunks)
    cursor = cue.start
    output = []
    for chunk in chunks:
        duration = (cue.end - cue.start) * len(chunk) / total
        output.append(Cue(cursor, cursor + duration, " ".join(chunk)))
        cursor += duration
    output[-1].end = cue.end
    return output


def styled_text(text: str) -> str:
    words = text.split()
    if not words:
        return ""
    keyword = choose_keyword(words)
    rendered = []
    for index, word in enumerate(words):
        safe = escape_ass(word.upper())
        if index == keyword:
            rendered.append(
                r"{\fnBarlow Condensed\c&H00FF802F&\i1\fscx116\fscy116}"
                + safe
                + r"{\fnArchivo Black\c&H00FFFFFF&\i0\fscx100\fscy100}"
            )
        else:
            rendered.append(safe)
    return " ".join(rendered)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input_srt")
    parser.add_argument("output_ass")
    parser.add_argument("--font", default="Archivo Black")
    parser.add_argument("--font-size", type=int, default=70)
    parser.add_argument("--margin-v", type=int, default=330)
    args = parser.parse_args()

    cues = []
    for cue in parse_srt(Path(args.input_srt)):
        cues.extend(split_cue(cue))

    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Caption,{args.font},{args.font_size},&H00FFFFFF,&H00FF802F,&H00331A07,&H90331A07,0,0,0,0,100,100,0,0,3,4,2,2,90,90,{args.margin_v},1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    animation = r"{\fad(80,100)\fscx92\fscy92\t(0,140,\fscx104\fscy104)\t(140,220,\fscx100\fscy100)}"
    events = [
        f"Dialogue: 0,{ass_time(cue.start)},{ass_time(cue.end)},Caption,,0,0,0,,{animation}{styled_text(cue.text)}"
        for cue in cues
    ]
    Path(args.output_ass).write_text(header + "\n".join(events) + "\n", encoding="utf-8-sig")


if __name__ == "__main__":
    main()
