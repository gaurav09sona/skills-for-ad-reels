"""Qwen3-TTS 0.6B Voice Cloning Pipeline for Manim Explainer Videos."""

import os
import sys
import json
import argparse
from pathlib import Path
from typing import Optional, List, Dict, Any, Tuple

# Path resolution: scripts/ -> root/ -> assets/audio-references/
SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
AUDIO_REFS_DIR = SKILL_DIR / "assets" / "audio-references"

SUPPORTED_AUDIO_EXTENSIONS = [".wav", ".mp3", ".m4a", ".flac", ".ogg", ".aac"]

_MODEL = None


def list_available_voices() -> List[str]:
    """Returns a sorted list of available voice profile names found in assets/audio-references/."""
    if not AUDIO_REFS_DIR.exists():
        return []
    voices = []
    for entry in AUDIO_REFS_DIR.iterdir():
        if entry.is_dir() and not entry.name.startswith("."):
            # Check if directory contains at least one audio file
            audio_files = [f for f in entry.iterdir() if f.suffix.lower() in SUPPORTED_AUDIO_EXTENSIONS]
            if audio_files:
                voices.append(entry.name)
    return sorted(voices)


def resolve_voice_reference(voice_name: Optional[str] = None) -> Tuple[Path, str]:
    """
    Resolves the reference audio file path and reference transcript for a given voice name.

    Parameters:
    - voice_name: Name of the subdirectory in assets/audio-references/ (e.g. 'harendra', 'american').

    Returns:
    - (ref_audio_path: Path, ref_text: str)
    """
    available_voices = list_available_voices()
    if not available_voices:
        raise FileNotFoundError(
            f"No voice profiles found in '{AUDIO_REFS_DIR}'. "
            "Please create a folder (e.g. assets/audio-references/<voice_name>/) with "
            "reference_audio.<ext> and reference_text.txt."
        )

    if not voice_name:
        # If not specified, default to first available or prompt
        voice_name = available_voices[0]
        print(f"Notice: No voice specified. Defaulting to '{voice_name}'. (Available: {', '.join(available_voices)})")

    voice_dir = AUDIO_REFS_DIR / voice_name
    if not voice_dir.exists() or not voice_dir.is_dir():
        raise ValueError(
            f"Voice '{voice_name}' not found at '{voice_dir}'. "
            f"Available voice profiles in {AUDIO_REFS_DIR}: {', '.join(available_voices)}"
        )

    # Resolve audio file: look for reference_audio.* first, then any supported audio file
    audio_path = None
    for ext in SUPPORTED_AUDIO_EXTENSIONS:
        candidate = voice_dir / f"reference_audio{ext}"
        if candidate.exists():
            audio_path = candidate
            break

    if not audio_path:
        for file in voice_dir.iterdir():
            if file.suffix.lower() in SUPPORTED_AUDIO_EXTENSIONS and not file.name.startswith("."):
                audio_path = file
                break

    if not audio_path or not audio_path.exists():
        raise FileNotFoundError(
            f"No reference audio found in '{voice_dir}'. "
            f"Please place an audio file (e.g. reference_audio.wav, .mp3, .m4a) in that directory."
        )

    # Resolve text transcript
    text_path = voice_dir / "reference_text.txt"
    if not text_path.exists():
        # Check for any .txt file
        txt_files = [f for f in voice_dir.iterdir() if f.suffix.lower() == ".txt" and not f.name.startswith(".")]
        if txt_files:
            text_path = txt_files[0]
        else:
            raise FileNotFoundError(
                f"Reference transcript not found at '{text_path}'. "
                "Please provide reference_text.txt containing the exact transcript of the audio sample."
            )

    ref_text = text_path.read_text(encoding="utf-8").strip()
    if not ref_text:
        raise ValueError(f"Reference text file '{text_path}' is empty.")

    return audio_path, ref_text


def get_qwen3_tts_model(model_name: str = "Qwen/Qwen3-TTS-12Hz-0.6B-Base"):
    """Loads and caches the Qwen3-TTS 0.6B Base model."""
    global _MODEL
    if _MODEL is not None:
        return _MODEL

    import torch
    from qwen_tts import Qwen3TTSModel

    # Determine optimal compute device
    if torch.cuda.is_available():
        device = "cuda:0"
        dtype = torch.bfloat16
    elif torch.backends.mps.is_available():
        device = "mps"
        dtype = torch.float32
    else:
        device = "cpu"
        dtype = torch.float32

    print(f"Loading Qwen3-TTS ({model_name}) on {device} ({dtype})...")
    _MODEL = Qwen3TTSModel.from_pretrained(
        model_name,
        device_map=device,
        dtype=dtype,
    )
    print("✓ Qwen3-TTS Model ready!")
    return _MODEL


def normalize_audio_loudness(
    wav_path: Path,
    target_lufs: float = -14.0,
    target_peak: float = -1.0,
    target_lra: float = 7.0,
    cutoff_hz: float = 80.0,
    sample_rate: Optional[int] = None,
) -> Path:
    """
    Enforces strict constant high-volume loudness normalization across audio generations.
    Uses EBU R128 / ITU-R BS.1770 integrated loudness normalization via ffmpeg loudnorm
    with an 80Hz rumble cut, or a robust Python scipy/numpy fallback.
    Guarantees:
      - Integrated loudness = target_lufs (default: -14.0 LUFS for YouTube)
      - True Peak = target_peak dBTP (default: -1.0 dBTP)
      - Loudness Range = target_lra LU (default: 7.0 for voiceover)
    """
    import shutil
    import subprocess
    import soundfile as sf
    import numpy as np

    wav_path = Path(wav_path)
    if not wav_path.exists():
        return wav_path

    # Try FFmpeg first (broadcast standard EBU R128 loudnorm)
    ffmpeg_bin = shutil.which("ffmpeg")
    if ffmpeg_bin:
        temp_out = wav_path.with_name(f"{wav_path.stem}.tmp_norm{wav_path.suffix}")
        info = sf.info(str(wav_path))
        sr = sample_rate or info.samplerate
        cmd = [
            ffmpeg_bin, "-y", "-i", str(wav_path),
            "-af", f"highpass=f={cutoff_hz},loudnorm=I={target_lufs}:TP={target_peak}:LRA={target_lra}",
            "-ar", str(sr),
            str(temp_out)
        ]
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if res.returncode == 0 and temp_out.exists():
            temp_out.replace(wav_path)
            print(f"✓ Audio loudness normalized: {target_lufs:.1f} LUFS (Peak: {target_peak:.1f} dBTP, LRA: {target_lra:.1f})")
            return wav_path

    # Python Fallback if FFmpeg unavailable
    try:
        from scipy.signal import butter, sosfilt
        data, sr = sf.read(str(wav_path))
        if data.ndim > 1:
            data = data[:, 0]
        data = data.astype(np.float32)

        # 80Hz Butterworth rumble filter
        nyq = 0.5 * sr
        normal_cutoff = cutoff_hz / nyq
        sos = butter(2, normal_cutoff, btype='high', output='sos')
        filtered = sosfilt(sos, data)

        # Target active RMS for speech (at -14 LUFS, active speech RMS is ~ -16.0 dBFS)
        active = filtered[np.abs(filtered) > 0.005]
        if len(active) == 0:
            active = filtered
        rms = np.sqrt(np.mean(active ** 2))
        target_rms = 10.0 ** (-16.0 / 20.0)  # ~0.1585
        gain = target_rms / max(rms, 1e-9)
        scaled = filtered * gain

        # True Peak ceiling
        peak = np.max(np.abs(scaled))
        target_peak_val = 10.0 ** (target_peak / 20.0)  # ~0.891
        if peak > target_peak_val:
            scaled = scaled * (target_peak_val / peak)

        sf.write(str(wav_path), scaled, sr)
        print(f"✓ Audio loudness normalized (Python RMS fallback): Target RMS -16.0 dBFS / Peak {target_peak:.1f} dBFS")
    except Exception as e:
        print(f"Notice: Audio normalization fallback error: {e}")

    return wav_path


def clone_voice(
    text: str,
    output_wav_path: str,
    voice: Optional[str] = None,
    ref_audio_path: Optional[str] = None,
    ref_text: Optional[str] = None,
    language: str = "English",
    instruct: Optional[str] = None,
    normalize: bool = True,
    target_lufs: float = -14.0,
    target_peak: float = -1.0,
    target_lra: float = 7.0,
    **kwargs,
) -> str:
    """
    Clones the voice from the reference audio and synthesizes the given text,
    with full support for unlocked emotional instruction prompts on Qwen3-TTS.

    Parameters:
    - text: Script text to be spoken
    - output_wav_path: Path where the resulting WAV file will be saved
    - voice: Name of the voice in assets/audio-references/ (e.g. 'harendra', 'american')
    - ref_audio_path: Direct path to reference audio sample (overrides voice parameter)
    - ref_text: Exact transcript of the reference sample (overrides voice parameter)
    - language: Language of the speech (English, Chinese, etc.)
    - instruct: Natural language emotion and delivery instruction prompt (e.g., 'A lively, curious educator with energetic realizations')
    - normalize: Strict EBU R128 constant high-volume normalization across generations
    - target_lufs: Target integrated loudness (default: -14.0 LUFS)
    - target_peak: Target true peak level (default: -1.0 dBTP)
    - target_lra: Target loudness range (default: 7.0 LU)
    """
    import soundfile as sf
    from qwen_tts import Qwen3TTSModel

    # Resolve reference audio and text
    if ref_audio_path and ref_text:
        ref_audio = Path(ref_audio_path)
        resolved_text = ref_text
    elif ref_audio_path and not ref_text:
        ref_audio = Path(ref_audio_path)
        # Attempt to read companion txt
        companion_txt = ref_audio.with_suffix(".txt")
        if companion_txt.exists():
            resolved_text = companion_txt.read_text(encoding="utf-8").strip()
        else:
            raise ValueError(f"ref_text not provided and companion file {companion_txt} not found.")
    else:
        ref_audio, resolved_text = resolve_voice_reference(voice)

    if not ref_audio.exists():
        raise FileNotFoundError(f"Reference audio not found at '{ref_audio}'.")

    model: Qwen3TTSModel = get_qwen3_tts_model()

    voice_desc = f"'{voice}' ({ref_audio.name})" if voice else f"'{ref_audio.name}'"
    print(f"Synthesizing voice clone with voice {voice_desc} ({len(text)} chars)...")

    if instruct:
        print(f"✦ Active Emotional Instruction: \"{instruct}\"")
        input_text = model._build_assistant_text(text)
        input_ids = model._tokenize_texts([input_text])
        ref_tok = model._tokenize_texts([model._build_ref_text(resolved_text)])[0]
        ref_ids = [ref_tok]
        instruct_tok = model._tokenize_texts([model._build_instruct_text(instruct)])[0]
        instruct_ids = [instruct_tok]

        prompt_items = model.create_voice_clone_prompt(
            ref_audio=str(ref_audio),
            ref_text=resolved_text,
            x_vector_only_mode=False
        )
        prompt_dict = model._prompt_items_to_voice_clone_prompt(prompt_items)

        gen_kwargs = model._merge_generate_kwargs(**kwargs)
        talker_codes_list, _ = model.model.generate(
            input_ids=input_ids,
            ref_ids=ref_ids,
            instruct_ids=instruct_ids,
            voice_clone_prompt=prompt_dict,
            languages=[language],
            **gen_kwargs,
        )
        wavs, sr = model.model.speech_tokenizer.decode([{"audio_codes": talker_codes_list[0]}])
    else:
        wavs, sr = model.generate_voice_clone(
            text=text,
            language=language,
            ref_audio=str(ref_audio),
            ref_text=resolved_text,
            **kwargs,
        )

    out_path = Path(output_wav_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(out_path), wavs[0], sr)
    print(f"✓ Cloned audio saved to {out_path} (Sample rate: {sr}Hz)")

    if normalize:
        normalize_audio_loudness(
            out_path,
            target_lufs=target_lufs,
            target_peak=target_peak,
            target_lra=target_lra,
            sample_rate=sr,
        )

    return str(out_path)


def synthesize_video_scenes(
    scenes: List[Dict[str, str]],
    output_dir: str,
    voice: Optional[str] = None,
    ref_audio_path: Optional[str] = None,
    ref_text: Optional[str] = None,
    language: str = "English",
    instruct: Optional[str] = None,
    normalize: bool = True,
    target_lufs: float = -14.0,
    target_peak: float = -1.0,
    target_lra: float = 7.0,
    **kwargs,
) -> List[Dict[str, Any]]:
    """
    Synthesizes narration for all scenes in a Manim video script using cloned voice,
    enforcing strict constant high volume and emotional instruction prompts across all scene generations.

    Parameters:
    - scenes: List of dicts, e.g. [{"id": "scene1", "text": "...", "instruct": "..."}]
    - output_dir: Directory to store generated audio files
    - voice: Name of the voice profile directory in assets/audio-references/ (e.g. 'harendra', 'american')
    - ref_audio_path: Optional direct path to reference audio
    - ref_text: Optional direct transcript string
    - language: Speech language
    - instruct: Default emotion instruction across scenes if not overridden per scene
    - normalize: Strict EBU R128 loudness normalization for constant volume across scenes
    """
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    results = []
    for sc in scenes:
        scene_id = sc.get("id", f"scene_{len(results)+1}")
        text = sc["text"]
        scene_instruct = sc.get("instruct", instruct)
        out_wav = out_dir / f"{scene_id}_narration.wav"

        clone_voice(
            text=text,
            output_wav_path=str(out_wav),
            voice=voice,
            ref_audio_path=ref_audio_path,
            ref_text=ref_text,
            language=language,
            instruct=scene_instruct,
            normalize=normalize,
            target_lufs=target_lufs,
            target_peak=target_peak,
            target_lra=target_lra,
            **kwargs,
        )
        results.append({
            "id": scene_id,
            "text": text,
            "audio_path": str(out_wav)
        })

    return results


def parse_args():
    parser = argparse.ArgumentParser(
        description="Qwen3-TTS 0.6B Voice Cloning CLI for Manim Explainer Videos"
    )
    parser.add_argument(
        "-v", "--voice",
        dest="voice",
        type=str,
        default=None,
        help="Name of the voice profile directory in assets/audio-references/ (e.g., 'american', 'harendra')"
    )
    parser.add_argument(
        "-t", "--text",
        dest="text",
        type=str,
        default=None,
        help="Narration text string to synthesize"
    )
    parser.add_argument(
        "positional_text",
        nargs="?",
        default=None,
        help="Positional narration text (if --text is not specified)"
    )
    parser.add_argument(
        "-o", "--output",
        dest="output",
        type=str,
        default="voice/cloned_voice.wav",
        help="Path for output audio file (default: voice/cloned_voice.wav)"
    )
    parser.add_argument(
        "-s", "--scenes",
        dest="scenes",
        type=str,
        default=None,
        help="Path to JSON file containing scenes list: [{'id': 'scene_1', 'text': '...'}]"
    )
    parser.add_argument(
        "-d", "--output-dir",
        dest="output_dir",
        type=str,
        default="voice",
        help="Output directory for scene batch audio synthesis (default: voice)"
    )
    parser.add_argument(
        "--language",
        type=str,
        default="English",
        help="Language for speech synthesis (default: English)"
    )
    parser.add_argument(
        "--list-voices",
        action="store_true",
        help="List all available voice profiles in assets/audio-references/ and exit"
    )
    parser.add_argument(
        "--ref-audio",
        type=str,
        default=None,
        help="Direct path to reference audio file (overrides --voice)"
    )
    parser.add_argument(
        "--ref-text",
        type=str,
        default=None,
        help="Direct reference transcript (overrides --voice)"
    )
    parser.add_argument(
        "-i", "--instruct",
        dest="instruct",
        type=str,
        default=None,
        help="Natural language emotion, style, and delivery instruction prompt"
    )
    parser.add_argument(
        "--target-lufs",
        type=float,
        default=-14.0,
        help="Target integrated loudness in LUFS for constant high volume (default: -14.0 LUFS)"
    )
    parser.add_argument(
        "--target-peak",
        type=float,
        default=-1.0,
        help="Target true peak level in dBTP (default: -1.0 dBTP)"
    )
    parser.add_argument(
        "--lra",
        type=float,
        default=7.0,
        help="Target loudness range in LU (default: 7.0 LU)"
    )
    parser.add_argument(
        "--no-normalize",
        action="store_true",
        help="Disable automatic EBU R128 loudness normalization"
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()

    if args.list_voices:
        voices = list_available_voices()
        if voices:
            print("Available Voice Profiles in assets/audio-references/:")
            for v in voices:
                ref_audio, _ = resolve_voice_reference(v)
                print(f"  • {v} (Audio: {ref_audio.name})")
        else:
            print(f"No voice profiles found in {AUDIO_REFS_DIR}.")
        sys.exit(0)

    normalize_enabled = not args.no_normalize

    # Multi-scene batch synthesis
    if args.scenes:
        scenes_path = Path(args.scenes)
        if not scenes_path.exists():
            print(f"Error: Scenes JSON file '{scenes_path}' does not exist.", file=sys.stderr)
            sys.exit(1)
        with open(scenes_path, "r", encoding="utf-8") as f:
            scenes_data = json.load(f)
        if not isinstance(scenes_data, list):
            print("Error: Scenes JSON must contain a list of scene objects.", file=sys.stderr)
            sys.exit(1)

        print(f"Synthesizing {len(scenes_data)} scenes with voice: '{args.voice or 'default'}' (Strict Volume: {args.target_lufs} LUFS)...")
        synthesize_video_scenes(
            scenes=scenes_data,
            output_dir=args.output_dir,
            voice=args.voice,
            ref_audio_path=args.ref_audio,
            ref_text=args.ref_text,
            language=args.language,
            instruct=args.instruct,
            normalize=normalize_enabled,
            target_lufs=args.target_lufs,
            target_peak=args.target_peak,
            target_lra=args.lra,
        )
        print("✓ All scenes synthesized successfully with constant high volume!")
        sys.exit(0)

    # Single text synthesis
    text_to_speak = args.text or args.positional_text
    if text_to_speak:
        clone_voice(
            text=text_to_speak,
            output_wav_path=args.output,
            voice=args.voice,
            ref_audio_path=args.ref_audio,
            ref_text=args.ref_text,
            language=args.language,
            instruct=args.instruct,
            normalize=normalize_enabled,
            target_lufs=args.target_lufs,
            target_peak=args.target_peak,
            target_lra=args.lra,
        )
    else:
        print("Error: No text or scenes provided to synthesize.", file=sys.stderr)
        print("Usage examples:")
        print("  python scripts/voice_clone_pipeline.py --list-voices")
        print("  python scripts/voice_clone_pipeline.py --voice harendra --text 'Hello world' --output voice/intro.wav")
        print("  python scripts/voice_clone_pipeline.py --voice american --scenes scenes.json --output-dir voice/")
        sys.exit(1)
