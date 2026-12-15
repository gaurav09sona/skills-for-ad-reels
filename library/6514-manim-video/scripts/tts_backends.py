"""
Text-to-speech engines for voiceover.py, behind one small interface.

A backend turns one line of narration into one audio file. voiceover.py does
everything else (caching, silence trimming, the manifest, mixing), so adding an
engine means writing `synthesize()` and, if it has a model to load, `load()`:

    from tts_backends import Backend, register

    @register("myengine")
    class MyEngine(Backend):
        ext = "wav"                       # the format synthesize() writes
        default_voice = "narrator"
        install = "pip install myengine"  # shown when the import fails

        def load(self):                   # runs once, before the first line
            self.engine = self._import("myengine").Engine(self.voice)

        def synthesize(self, text, out, previous_text=None, next_text=None):
            self.engine.save(text, out, speed=self.speed)

Choose the engine in video.json, e.g. "tts": {"backend": "kokoro", "voice": "af_heart"}.
A value like "my_tts:MyEngine" imports the class from my_tts.py beside video.json.

Heavy libraries are imported inside load(), so this module itself only needs
the standard library: `mix` and `verify` never touch a TTS engine.
"""

import importlib
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

BACKENDS = {}


def register(name):
    """Class decorator: make a backend selectable as "backend": name."""
    def decorate(cls):
        cls.name = name
        BACKENDS[name] = cls
        return cls
    return decorate


class BackendError(RuntimeError):
    """The engine can't run; the message says how to fix it."""


class Backend:
    name = "base"
    ext = "wav"
    default_voice = None
    install = ""

    def __init__(self, voice=None, lang=None, speed=1.0, model=None, options=None, root="."):
        self.voice = voice or self.default_voice
        self.lang = lang
        self.speed = float(speed or 1.0)
        self.model = model
        self.options = dict(options or {})
        self.root = Path(root)
        self._loaded = False

    def cache_id(self):
        """Everything that changes the sound. Clips are re-voiced when any of it changes."""
        return dict(backend=self.name, voice=self.voice, lang=self.lang, speed=self.speed,
                    model=self.model, options=self.options)

    def ensure_loaded(self):
        if not self._loaded:
            self.load()
            self._loaded = True

    def load(self):
        pass

    def synthesize(self, text, out, previous_text=None, next_text=None):
        raise NotImplementedError

    def _import(self, module):
        try:
            return importlib.import_module(module)
        except ImportError as err:
            hint = f" Install it with: {self.install}" if self.install else ""
            raise BackendError(f"{self.name}: can't import {module!r} in {sys.executable} ({err}).{hint}") from err


def secret(name, root):
    """An API key from the environment or a .env file. Keys never belong in video.json."""
    value = os.environ.get(name)
    env = Path(root) / ".env"
    if not value and env.exists():
        for line in env.read_text().splitlines():
            key, _, val = line.partition("=")
            if key.strip() == name:
                value = val.strip().strip("'\"")
    if not value:
        raise BackendError(f"Set {name} in the environment or in {env} (never in video.json).")
    return value


def post(url, body, headers, attempts=5):
    """POST JSON, return the response bytes; retry rate limits and server errors."""
    request = urllib.request.Request(
        url, data=json.dumps(body).encode(), method="POST",
        headers={"Content-Type": "application/json", **headers},
    )
    last = None
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                return response.read()
        except urllib.error.HTTPError as err:
            detail = err.read().decode(errors="replace")[:400]
            if err.code != 429 and err.code < 500:
                raise BackendError(f"{url} returned {err.code}: {detail}") from err
            last = f"{err.code}: {detail}"
        except urllib.error.URLError as err:
            last = err.reason
        time.sleep(2 * 2**attempt)
    raise BackendError(f"{url} kept failing ({last}).")


# ── Local engines ────────────────────────────────────────────────────────────

@register("kokoro")
class Kokoro(Backend):
    """Kokoro-82M: natural, fast on CPU, Apache-2.0. The voice's first letter is its language:
    a = US English, b = UK English, e = Spanish, f = French, h = Hindi, i = Italian,
    j = Japanese, p = Brazilian Portuguese, z = Mandarin."""

    default_voice = "af_heart"
    install = "pip install kokoro soundfile pip (Python 3.10-3.12), plus espeak-ng (brew/apt install espeak-ng)"
    sample_rate = 24000

    def load(self):
        kokoro = self._import("kokoro")
        self._import("soundfile")
        self.pipeline = kokoro.KPipeline(
            lang_code=self.lang or self.voice[0],
            repo_id=self.options.get("repo_id", "hexgrad/Kokoro-82M"),
        )

    def synthesize(self, text, out, previous_text=None, next_text=None):
        import numpy as np
        import soundfile as sf

        parts = []
        for result in self.pipeline(text, voice=self.voice, speed=self.speed, split_pattern=r"\n+"):
            audio = getattr(result, "audio", None)
            if audio is None and isinstance(result, tuple):
                audio = result[2]
            if audio is not None:
                audio = audio.detach().cpu().numpy() if hasattr(audio, "detach") else np.asarray(audio)
                parts.append(audio.astype(np.float32))
        if not parts:
            raise BackendError(f"kokoro produced no audio for: {text[:60]}")
        sf.write(str(out), np.concatenate(parts), self.sample_rate)


@register("piper")
class Piper(Backend):
    """Piper: very fast and light (onnxruntime, no torch), dozens of languages.
    `voice` is a downloaded model name (looked up in options.data_dir, default ./voices)
    or a path to an .onnx file."""

    default_voice = "en_US-lessac-medium"
    install = "pip install piper-tts, then: python -m piper.download_voices <voice> --data-dir voices"

    def load(self):
        piper = self._import("piper")
        model = Path(self.voice)
        if model.suffix != ".onnx":
            model = self.root / self.options.get("data_dir", "voices") / f"{self.voice}.onnx"
        if not model.exists():
            raise BackendError(
                f"piper: no voice model at {model}. Download it with: "
                f"python -m piper.download_voices {self.voice} --data-dir {model.parent}"
            )
        self.piper = piper.PiperVoice.load(str(model))
        self.config_cls = getattr(piper, "SynthesisConfig", None)

    def synthesize(self, text, out, previous_text=None, next_text=None):
        import wave

        with wave.open(str(out), "wb") as wav:
            if hasattr(self.piper, "synthesize_wav"):  # piper-tts 1.3 and later
                config = None
                if self.config_cls is not None:
                    config = self.config_cls(length_scale=1 / self.speed, speaker_id=self.options.get("speaker_id"))
                self.piper.synthesize_wav(text, wav, syn_config=config)
            else:  # piper-tts 1.2
                self.piper.synthesize(text, wav, length_scale=1 / self.speed, speaker_id=self.options.get("speaker_id"))


@register("xtts")
class XTTS(Backend):
    """Coqui XTTS-v2: 17 languages (Hindi included) and voice cloning from a ~10 s clip
    (options.speaker_wav). Heavy (torch, ~2 GB model) and slow on CPU. The model is under
    the Coqui Public Model License: non-commercial use only."""

    default_voice = "Ana Florence"
    install = "pip install coqui-tts"

    def load(self):
        if os.environ.get("COQUI_TOS_AGREED") != "1":
            raise BackendError(
                "xtts: the XTTS-v2 weights are licensed for non-commercial use only (Coqui Public Model "
                "License). Ask the user; if they accept, run with COQUI_TOS_AGREED=1 in the environment."
            )
        torch = self._import("torch")
        api = self._import("TTS.api")
        device = self.options.get("device") or ("cuda" if torch.cuda.is_available() else "cpu")
        self.tts = api.TTS(self.model or "tts_models/multilingual/multi-dataset/xtts_v2").to(device)

    def synthesize(self, text, out, previous_text=None, next_text=None):
        kwargs = dict(text=text, language=self.lang or "en", file_path=str(out), speed=self.speed)
        sample = self.options.get("speaker_wav")
        if sample:
            kwargs["speaker_wav"] = str(self.root / sample)
        else:
            kwargs["speaker"] = self.voice
        self.tts.tts_to_file(**kwargs)


@register("say")
class MacSay(Backend):
    """macOS built-in voices (`say -v '?'` lists them, e.g. Samantha, Daniel, Lekha for Hindi).
    Robotic, but instant and offline: good for drafting the timing."""

    ext = "aiff"

    def load(self):
        if not shutil.which("say"):
            raise BackendError("say: only available on macOS. Try the espeak backend on Linux.")

    def synthesize(self, text, out, previous_text=None, next_text=None):
        cmd = ["say", "-o", str(out), "-r", str(round(self.options.get("rate", 180) * self.speed))]
        if self.voice:
            cmd += ["-v", self.voice]
        subprocess.run(cmd, input=text.encode(), check=True)


@register("espeak")
class Espeak(Backend):
    """espeak-ng: tiny, offline, 100+ languages, robotic. Good for drafts on Linux."""

    default_voice = "en-us"
    install = "brew install espeak-ng / sudo apt install espeak-ng"

    def load(self):
        if not shutil.which("espeak-ng"):
            raise BackendError(f"espeak: espeak-ng isn't on PATH. Install it with: {self.install}")

    def synthesize(self, text, out, previous_text=None, next_text=None):
        rate = round(self.options.get("rate", 165) * self.speed)
        subprocess.run(["espeak-ng", "-v", self.voice, "-s", str(rate), "-w", str(out), "--stdin"],
                       input=text.encode(), check=True)


# ── Cloud engines ────────────────────────────────────────────────────────────

@register("elevenlabs")
class ElevenLabs(Backend):
    """ElevenLabs: top quality, 30+ languages, paid per character. Needs ELEVENLABS_API_KEY.
    `voice` is a voice ID (from the voice's page in the ElevenLabs library). `options` are
    voice_settings (stability, similarity_boost, style, use_speaker_boost)."""

    ext = "mp3"
    default_voice = "JBFqnCBsd6RMkjVDRZzb"  # "George": warm, unhurried
    defaults = dict(stability=0.55, similarity_boost=0.75, style=0.0, use_speaker_boost=True)
    enforces_language = ("eleven_turbo_v2_5", "eleven_flash_v2_5")

    def load(self):
        self.key = secret("ELEVENLABS_API_KEY", self.root)

    def synthesize(self, text, out, previous_text=None, next_text=None):
        model = self.model or "eleven_multilingual_v2"
        body = dict(text=text, model_id=model, voice_settings={**self.defaults, **self.options, "speed": self.speed})
        if previous_text:  # neighbouring lines keep the intonation continuous across clips
            body["previous_text"] = previous_text
        if next_text:
            body["next_text"] = next_text
        if self.lang and model in self.enforces_language:  # other models reject language_code
            body["language_code"] = self.lang
        Path(out).write_bytes(post(
            f"https://api.elevenlabs.io/v1/text-to-speech/{self.voice}?output_format=mp3_44100_128",
            body, {"xi-api-key": self.key, "Accept": "audio/mpeg"},
        ))


@register("openai")
class OpenAITTS(Backend):
    """OpenAI text-to-speech. Needs OPENAI_API_KEY. options.instructions steers the delivery
    ("calm teacher, slight Indian accent") on gpt-4o-mini-tts."""

    default_voice = "coral"

    def load(self):
        self.key = secret("OPENAI_API_KEY", self.root)

    def synthesize(self, text, out, previous_text=None, next_text=None):
        body = dict(model=self.model or "gpt-4o-mini-tts", voice=self.voice, input=text, response_format="wav")
        if self.options.get("instructions"):
            body["instructions"] = self.options["instructions"]
        if self.speed != 1.0:
            body["speed"] = self.speed
        Path(out).write_bytes(post("https://api.openai.com/v1/audio/speech", body, {"Authorization": f"Bearer {self.key}"}))


def load_backend(tts, root="."):
    """Build the backend described by video.json's "tts" block."""
    name = tts.get("backend", "kokoro")
    if ":" in name:  # "module:Class" from the project folder
        module, _, attr = name.partition(":")
        sys.path.insert(0, str(Path(root).resolve()))
        cls = getattr(importlib.import_module(module), attr)
    elif name in BACKENDS:
        cls = BACKENDS[name]
    else:
        raise BackendError(f"Unknown TTS backend {name!r}. Built in: {', '.join(BACKENDS)}; or use 'module:Class'.")
    return cls(
        voice=tts.get("voice"), lang=tts.get("lang"), speed=tts.get("speed", 1.0),
        model=tts.get("model"), options=tts.get("options"), root=root,
    )
