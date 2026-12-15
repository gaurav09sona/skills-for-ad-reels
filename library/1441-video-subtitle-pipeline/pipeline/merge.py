import os
import re

MAX_SEGMENT_SECONDS = float(os.getenv("MAX_SEGMENT_SECONDS", "15"))
MAX_SEGMENT_CHARS = int(os.getenv("MAX_SEGMENT_CHARS", "80"))
_SENT_END = re.compile(r"[.?!。？！]$")


def assign_speaker(word: dict, diarization: list[dict]) -> str:
    w_start, w_end = word["start"], word["end"]
    best_speaker = None
    best_overlap = -1.0

    for seg in diarization:
        overlap = min(w_end, seg["end"]) - max(w_start, seg["start"])
        if overlap > best_overlap:
            best_overlap = overlap
            best_speaker = seg["speaker"]

    if best_overlap <= 0 and diarization:
        w_mid = (w_start + w_end) / 2
        best_speaker = min(
            diarization,
            key=lambda s: abs((s["start"] + s["end"]) / 2 - w_mid),
        )["speaker"]

    return best_speaker or "SPEAKER_00"


def group_into_turns(words_with_speakers: list[tuple[dict, str]]) -> list[dict]:
    if not words_with_speakers:
        return []

    turns = []
    current_speaker = words_with_speakers[0][1]
    current_words = [words_with_speakers[0][0]]

    for word, speaker in words_with_speakers[1:]:
        if speaker == current_speaker:
            current_words.append(word)
        else:
            turns.append({
                "speaker": current_speaker,
                "start": current_words[0]["start"],
                "end": current_words[-1]["end"],
                "text": " ".join(w["word"].strip() for w in current_words),
                "words": current_words,
            })
            current_speaker = speaker
            current_words = [word]

    turns.append({
        "speaker": current_speaker,
        "start": current_words[0]["start"],
        "end": current_words[-1]["end"],
        "text": " ".join(w["word"].strip() for w in current_words),
        "words": current_words,
    })
    return turns


def split_long_turn(
    turn: dict,
    max_seconds: float,
    max_chars: int = MAX_SEGMENT_CHARS,
) -> list[dict]:
    needs_split = (
        turn["end"] - turn["start"] > max_seconds
        or len(turn["text"]) > max_chars
    )
    if not needs_split:
        return [{"speaker": turn["speaker"], "start": turn["start"],
                 "end": turn["end"], "text": turn["text"]}]

    words = turn["words"]
    result = []
    chunk_words: list[dict] = []
    chunk_start = words[0]["start"]

    for word in words:
        word_text = word["word"].strip()

        # Decide whether to split BEFORE adding this word
        if chunk_words:
            prev_text = " ".join(w["word"].strip() for w in chunk_words)
            new_text = prev_text + " " + word_text
            duration = chunk_words[-1]["end"] - chunk_start
            prev_is_sent_end = bool(_SENT_END.search(chunk_words[-1]["word"].strip()))

            should_split = (
                (prev_is_sent_end and (duration >= max_seconds * 0.5 or len(new_text) > max_chars))
                or duration >= max_seconds
                or len(new_text) > max_chars
            )

            if should_split:
                result.append({
                    "speaker": turn["speaker"],
                    "start": chunk_start,
                    "end": chunk_words[-1]["end"],
                    "text": prev_text,
                })
                chunk_words = []
                chunk_start = word["start"]

        chunk_words.append(word)

    if chunk_words:
        result.append({
            "speaker": turn["speaker"],
            "start": chunk_start,
            "end": chunk_words[-1]["end"],
            "text": " ".join(w["word"].strip() for w in chunk_words),
        })

    return result


def merge(
    asr: dict,
    diarization: list[dict],
    max_seconds: float = MAX_SEGMENT_SECONDS,
    max_chars: int = MAX_SEGMENT_CHARS,
) -> list[dict]:
    words = [w for seg in asr["segments"] for w in seg.get("words", [])]
    words_with_speakers = [(w, assign_speaker(w, diarization)) for w in words]
    turns = group_into_turns(words_with_speakers)
    segments = [seg for turn in turns for seg in split_long_turn(turn, max_seconds, max_chars)]
    return [{"start": s["start"], "end": s["end"], "text": s["text"]} for s in segments]
