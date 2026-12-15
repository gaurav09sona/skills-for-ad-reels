import argparse
from pathlib import Path

from faster_whisper import WhisperModel


def srt_time(seconds: float) -> str:
    millis = max(0, round(seconds * 1000))
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    secs, millis = divmod(millis, 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input")
    parser.add_argument("output")
    parser.add_argument("--language", default="es")
    args = parser.parse_args()

    model = WhisperModel("tiny", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(
        args.input,
        language=args.language,
        vad_filter=True,
        beam_size=3,
    )

    output = Path(args.output)
    with output.open("w", encoding="utf-8") as handle:
        for index, segment in enumerate(segments, start=1):
            text = " ".join(segment.text.strip().split())
            if not text:
                continue
            handle.write(
                f"{index}\n{srt_time(segment.start)} --> {srt_time(segment.end)}\n{text}\n\n"
            )


if __name__ == "__main__":
    main()
