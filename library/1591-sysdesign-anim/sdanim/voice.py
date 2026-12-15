"""Narration: AI voiceover synced to the animation (manim-voiceover).

    from sdanim import *

    class Demo(NarratedScene):
        def construct(self):
            with self.say("A load balancer spreads traffic across servers.") as t:
                self.play(draw_all(lb, *servers), run_time=t.duration)

            # sync to a word with a bookmark
            with self.say("Requests go in <bookmark mark='out'/> and fan out."):
                self.play(send_packet(c_in))
                self.wait_until_bookmark("out")
                self.play(fan_out(c_out))

Voice engine is picked by (first wins) the scene's `tts` attribute, the
SDANIM_TTS environment variable, or "edge":

    edge     Microsoft Edge neural voices (free, natural, needs internet). Default.
             Word timings come back with the audio, so bookmarks work.
    gtts     Google Translate voice (free, flat, needs internet).
    pyttsx3  Windows/macOS system voice (offline, robotic).
    silent   No audio; each line lasts as long as it would take to read.
             Use for fast drafts and timing work without network.

Audio is cached by text+voice in media/voiceovers/, so re-renders are free.

Pronunciation: before speaking, text goes through `sdanim.pronounce.speakable`,
which spells acronyms letter by letter (API -> "A P I", QR -> "Q R"), fixes tech
names (k8s, nginx, OAuth, p99) and expands units (50ms). Subtitles keep the
original text. Add your own per scene with `pronounce = {"word": "how to say it"}`.

Clarity: Edge audio is cleaned with ffmpeg (rumble cut, a little presence boost,
loudness normalised to -16 LUFS). Turn off with `clean_audio = False`.
"""
from __future__ import annotations

import asyncio
import os
import re
import shutil
import subprocess
from contextlib import contextmanager
from pathlib import Path

from manim import logger
from manim_voiceover import VoiceoverScene
from manim_voiceover.helper import remove_bookmarks
from manim_voiceover.services.base import SpeechService, initialize_speech_service, path_to_string

from .pronounce import speakable
from .scene import SystemDesignScene

DEFAULT_VOICE = "en-US-BrianMultilingualNeural"  # crisp, articulate male; spells acronyms cleanly.
                                                 # Also good: en-US-AndrewMultilingualNeural,
                                                 # en-US-AvaMultilingualNeural, en-GB-RyanNeural
DEFAULT_RATE = "+0%"                             # natural pace; faster blurs consonants

# highpass: drop rumble; equalizer: +3 dB "presence" around 3 kHz (consonant clarity);
# loudnorm: steady broadcast loudness so quiet words are not lost.
CLARITY_FILTER = ("highpass=f=80,equalizer=f=3000:t=q:w=1.0:g=3,"
                  "loudnorm=I=-16:TP=-1.5:LRA=7")

_TICKS = 10_000_000  # manim-voiceover's AUDIO_OFFSET_RESOLUTION (100 ns units, same as Edge)


class EdgeTTSService(SpeechService):
    """Microsoft Edge read-aloud neural voices via the `edge-tts` package."""

    def __init__(self, voice: str = DEFAULT_VOICE, rate: str = DEFAULT_RATE,
                 pitch: str = "+0Hz", clean_audio: bool = True, **kwargs):
        initialize_speech_service(self, kwargs)
        self.voice, self.rate, self.pitch = voice, rate, pitch
        self.clean_audio = clean_audio and shutil.which("ffmpeg") is not None

    @staticmethod
    def _clarify(path: Path) -> None:
        """Clean the clip in place. Length is unchanged, so word timings stay valid."""
        tmp = path.with_suffix(".clean.mp3")
        r = subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(path),
                            "-af", CLARITY_FILTER, "-ar", "48000", "-b:a", "192k", str(tmp)],
                           capture_output=True)
        if r.returncode == 0:
            tmp.replace(path)
        else:
            logger.warning(f"sdanim: audio cleanup skipped ({r.stderr.decode(errors='ignore')[:200]})")
            tmp.unlink(missing_ok=True)

    async def _synth(self, text: str, out: Path):
        import edge_tts

        comm = edge_tts.Communicate(text, self.voice, rate=self.rate, pitch=self.pitch,
                                    boundary="WordBoundary")
        words = []
        with open(out, "wb") as f:
            async for chunk in comm.stream():
                if chunk["type"] == "audio":
                    f.write(chunk["data"])
                elif chunk["type"] == "WordBoundary":
                    words.append((chunk["offset"], chunk["text"]))
        return words

    def generate_from_text(self, text, cache_dir=None, path=None, **kwargs):
        cache_dir = cache_dir or self.cache_dir
        clean = remove_bookmarks(text)
        input_data = {"input_text": clean, "service": "edge", "voice": self.voice,
                      "rate": self.rate, "pitch": self.pitch,
                      "clean": CLARITY_FILTER if self.clean_audio else None}
        cached = self.get_cached_result(input_data, cache_dir)
        if cached is not None:
            return cached
        audio = path_to_string(path) if path else self.get_audio_basename(input_data) + ".mp3"
        out = Path(cache_dir) / audio
        try:
            words = asyncio.run(self._synth(clean, out))
        except Exception as e:  # network / service problems
            raise RuntimeError(
                f"edge-tts failed ({e}). Check the internet connection, or render with "
                "SDANIM_TTS=silent (draft) or SDANIM_TTS=pyttsx3 (offline voice)."
            ) from e
        if self.clean_audio:
            self._clarify(out)

        # Map each spoken word back to its character offset in the clean text.
        boundaries, pos = [], 0
        for offset, word in words:
            i = clean.find(word, pos)
            if i < 0:
                continue
            boundaries.append({"audio_offset": int(offset), "text_offset": i,
                               "word_length": len(word), "text": word, "boundary_type": "Word"})
            pos = i + len(word)
        return {"input_text": text, "input_data": input_data, "original_audio": audio,
                "word_boundaries": boundaries}


class SilentService(SpeechService):
    """No speech: silent clip as long as reading the line takes (~2.6 words/s)."""

    def __init__(self, words_per_second: float = 2.6, **kwargs):
        initialize_speech_service(self, kwargs)
        self.wps = words_per_second

    def generate_from_text(self, text, cache_dir=None, path=None, **kwargs):
        from pydub import AudioSegment

        cache_dir = cache_dir or self.cache_dir
        clean = remove_bookmarks(text)
        input_data = {"input_text": clean, "service": "silent", "wps": self.wps}
        cached = self.get_cached_result(input_data, cache_dir)
        if cached is not None:
            return cached
        n = len(re.findall(r"\w+", clean))
        secs = max(0.8, n / self.wps + 0.3)
        audio = self.get_audio_basename(input_data) + ".mp3"
        AudioSegment.silent(duration=int(secs * 1000)).export(str(Path(cache_dir) / audio), format="mp3")
        return {"input_text": text, "input_data": input_data, "original_audio": audio}


_BOOKMARK = r"(<bookmark\s*mark\s*=['\"]\w*[\"']\s*/>)"


def _estimate_bookmarks(tracker, text: str) -> None:
    """Engines without word timings: place each bookmark proportionally to
    its character position in the sentence (good to within a word or two)."""
    content, dist = "", {}
    for part in re.split(_BOOKMARK, text):
        m = re.match(r"<bookmark\s*mark\s*=['\"](.*)[\"']\s*/>", part)
        if m:
            dist[m.group(1)] = len(content)
        else:
            content += part
    n = max(len(content), 1)
    tracker.bookmark_times = {k: tracker.start_t + tracker.duration * d / n for k, d in dist.items()}
    tracker.bookmark_distances = dist


def make_service(kind: str | None = None, **kw) -> SpeechService:
    kind = (kind or os.environ.get("SDANIM_TTS") or "edge").lower()
    if kind == "edge":
        return EdgeTTSService(**kw)
    if kind == "gtts":
        from manim_voiceover.services.gtts import GTTSService
        return GTTSService(**kw)
    if kind == "pyttsx3":
        from manim_voiceover.services.pyttsx3 import PyTTSX3Service
        return PyTTSX3Service(**kw)
    if kind == "silent":
        return SilentService(**kw)
    raise ValueError(f"Unknown SDANIM_TTS '{kind}'. Use edge, gtts, pyttsx3 or silent.")


class NarratedScene(SystemDesignScene, VoiceoverScene):
    """SystemDesignScene + synced voiceover. Subclass this for narrated videos.

    Class attributes to override:
        tts   = None             # "edge" | "gtts" | "pyttsx3" | "silent" (None → $SDANIM_TTS or edge)
        voice = DEFAULT_VOICE    # any Edge voice: `edge-tts --list-voices`
        rate  = DEFAULT_RATE     # "+0%", "+10%", "-5%" …
        pronounce = {}           # extra fixes, e.g. {"Kafka": "Kaf-ka", "SRE": "S R E"}
        clean_audio = True       # ffmpeg clarity pass on Edge audio
    """

    tts: str | None = None
    voice: str = DEFAULT_VOICE
    rate: str = DEFAULT_RATE
    pronounce: dict = {}
    clean_audio: bool = True

    def setup(self):
        super().setup()
        kind = (self.tts or os.environ.get("SDANIM_TTS") or "edge").lower()
        kw = ({"voice": self.voice, "rate": self.rate, "clean_audio": self.clean_audio}
              if kind == "edge" else {})
        self.set_speech_service(make_service(kind, **kw))
        logger.info(f"sdanim narration: {kind}" + (f" ({self.voice})" if kind == "edge" else ""))

    @contextmanager
    def say(self, text: str, **kw):
        """Context manager: speak `text` while the block's animations play.

        Yields a tracker: `t.duration` (seconds of speech), `t.get_remaining_duration()`.
        When the block ends, the scene waits for the speech to finish.
        Put `<bookmark mark='x'/>` in the text and call `self.wait_until_bookmark('x')`
        to start an animation exactly on a word (exact with edge, estimated otherwise).
        """
        spoken = speakable(text, self.pronounce)
        kw.setdefault("subcaption", remove_bookmarks(text))
        with self.voiceover(text=spoken, **kw) as t:
            if not hasattr(t, "bookmark_times"):
                _estimate_bookmarks(t, spoken)
            yield t

    def narrate(self, text: str, **kw):
        """Speak a line with nothing new animating (holds the current frame)."""
        with self.say(text, **kw):
            pass
