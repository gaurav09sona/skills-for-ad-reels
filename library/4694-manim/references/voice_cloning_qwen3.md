# Qwen3-TTS 0.6B Voice Cloning Integration for Manim

This guide details how **Qwen3-TTS 0.6B** is integrated into our Manim skill to automatically clone human voices and generate studio narration for all your videos using profiles organized in `assets/audio-references/`.

---

## 1. Overview & Architecture

**Qwen3-TTS-12Hz-0.6B-Base** is an advanced open-source text-to-speech model developed by the Qwen team (Alibaba Cloud):
- **Model Checkpoint**: `Qwen/Qwen3-TTS-12Hz-0.6B-Base` (~0.6B parameters, ~2.5GB weights)
- **Rapid Zero-Shot Cloning**: Clones any voice from just **3–10 seconds** of reference audio.
- **Speech Tokenizer**: `Qwen3-TTS-Tokenizer-12Hz` multi-codebook speech encoder delivering natural prosody, breathing rhythms, and expressive clarity.
- **Hardware Acceleration**: Runs on Apple Silicon (`MPS`) and NVIDIA GPUs (`CUDA`), with CPU fallback.
- **Pipeline Location**: `scripts/voice_clone_pipeline.py`.

---

## 2. Voice Profiles in `assets/audio-references/`

Each human voice or accent is organized into its own named directory within `assets/audio-references/`:

```
assets/audio-references/
├── american/
│   ├── reference_audio.mp3       # 3–10s audio sample (.wav, .mp3, .m4a supported)
│   └── reference_text.txt        # Exact transcript of the reference sample
└── harendra/
    ├── reference_audio.m4a       # 3–10s audio sample
    └── reference_text.txt        # Exact transcript of the reference sample
```

### Adding a New Voice or Accent
1. Create a directory named after the speaker or accent: `assets/audio-references/<voice_name>/`.
2. Add a clean 3–10 second voice recording (`reference_audio.wav`, `reference_audio.mp3`, or `reference_audio.m4a`).
3. Add the exact verbatim transcript as `reference_text.txt`.

> 🔒 **Privacy Guarantee**: All `reference_audio*` and `reference_text*` files in `assets/` are excluded by `.gitignore` so your personal voice samples and transcripts are **never committed or pushed to GitHub**.

---

## 3. Mandatory Pre-Production Intake Grilling

During **Phase 0 (Intake Prompting)**, the agent **MUST ALWAYS GRILL** the user on the audio engine:
1. **Narration Engine Choice**: Proceed with **Kokoro TTS** or **Qwen3-TTS Voice Clone**?
2. **If Voice Clone**: Which accent or person voice profile from `assets/audio-references/` should be used (e.g., `american`, `harendra`, or a new voice directory)?
3. **Execution**: The agent supplies the chosen voice name via the command line argument `--voice <voice_name>` when running `scripts/voice_clone_pipeline.py`.

---

## 4. Video Creation & Synthesis Pipeline

```mermaid
flowchart TD
    A["User Video Request"] --> B["Phase 0: Intake Grilling (Kokoro vs Voice Clone + Voice Name)"]
    B --> C["Phase 1: Script Storyboard (scripts/<Topic>_YouTube_Script.md)"]
    C --> D["Phase 2: User Approval Gate"]
    D --> E["scripts/voice_clone_pipeline.py --voice <voice_name>"]
    E --> F["assets/audio-references/<voice_name>/reference_audio.* + reference_text.txt"]
    F --> G["Scene Narration WAVs (scene_1_narration.wav, scene_2_narration.wav)"]
    G --> H["Faster-Whisper Word Alignment (timing.json)"]
    H --> I["Manim Scene Animation Synced to Cloned Voice"]
    I --> J["Final Rendered Video with Cloned Voice"]
```

---

## 5. Command Line Interface (CLI)

The pipeline script is located at `scripts/voice_clone_pipeline.py`.

```bash
# 1. List all available voice profiles
python scripts/voice_clone_pipeline.py --list-voices

# 2. Synthesize a single sentence with a chosen voice
python scripts/voice_clone_pipeline.py --voice harendra --text "Welcome to this deep dive on backpropagation." --output voice/scene1.wav

# 3. Batch synthesize all scenes from a JSON storyboard
python scripts/voice_clone_pipeline.py --voice american --scenes scripts/scenes.json --output-dir voice/
```

### CLI Arguments
- `-v, --voice`: Name of the voice directory in `assets/audio-references/` (e.g. `harendra`, `american`).
- `-t, --text`: Text string to synthesize (or positional argument).
- `-o, --output`: Output WAV path (default: `voice/cloned_voice.wav`).
- `-s, --scenes`: Path to JSON file containing a list of scenes: `[{"id": "scene_1", "text": "..."}]`.
- `-d, --output-dir`: Output directory for multi-scene batch audio generation (default: `voice`).
- `--list-voices`: Inspect and list all detected voice profiles in `assets/audio-references/`.
- `--language`: Synthesis language (default: `English`).
- `--ref-audio`, `--ref-text`: Optional direct path overrides.

---

## 6. Python API Usage

```python
from scripts.voice_clone_pipeline import clone_voice, synthesize_video_scenes, list_available_voices

# Inspect available voices
voices = list_available_voices()
print("Available voices:", voices)  # ['american', 'harendra']

# Single line synthesis with specific voice
clone_voice(
    text="Welcome to this deep dive on backpropagation.",
    output_wav_path="output/scene1.wav",
    voice="harendra",
)

# Multi-scene video batch synthesis
scenes = [
    {"id": "scene_1", "text": "What if the formula you memorized in school was actually incomplete?"},
    {"id": "scene_2", "text": "To see why, let's look at the geometry of this coordinate curve."}
]
results = synthesize_video_scenes(
    scenes=scenes,
    output_dir="output/audio",
    voice="american",
)
```

---

## 7. Strict Constant High Volume Normalization Across Generations

Qwen3-TTS outputs raw floating-point audio whose dynamic range and active RMS energy fluctuate across generation batches and individual scenes depending on sentence length, phoneme density, and reference audio conditioning.

To prevent jarring inter-scene volume jumps and quiet scenes, `scripts/voice_clone_pipeline.py` **automatically enforces strict broadcast loudness normalization** on every generated WAV file:
- **EBU R128 / ITU-R BS.1770 Integrated Loudness**: `-14.0 LUFS` (YouTube broadcast target for crisp, full-bodied narration).
- **True Peak Ceiling**: `-1.0 dBTP` (guarantees zero inter-sample distortion or digital clipping).
- **Loudness Range (LRA)**: `7.0 LU` (tight dynamic range tailored for voiceovers so whispered/soft syllables are brought to full clarity).
- **Sub-Bass Rumble Filter**: `80Hz` 2nd-order highpass (removes DC offset and low-frequency room resonance).

```bash
# Explicit flags (defaults are active automatically)
python scripts/voice_clone_pipeline.py --voice american --text "..." --output voice/scene_1.wav --target-lufs -14.0 --target-peak -1.0 --lra 7.0
```

---

## 8. Automatic Word-Level Alignment for Manim

Once `scripts/voice_clone_pipeline.py` synthesizes the voice tracks:
1. `faster-whisper` processes each scene's WAV file to generate `timing.json` with word-accurate start and end timestamps.
2. Manim animations (`Transform`, `Indicate`, `Create`) are triggered at the exact millisecond you speak the corresponding word in the cloned voice:

```python
# Synchronize animation precisely when you say the word 'tangent'
tangent_word = get_word_timestamp("timing.json", "tangent")
self.wait_until(tangent_word.start)
self.play(Create(tangent_line), run_time=tangent_word.duration)
```

---

## 9. Audio Pacing Calibration & Prosodic Scripting Rules

### A. Reference Audio Speed Calibration (ICL Pacing Control)
Qwen3-TTS zero-shot voice cloning inherits phoneme duration, speaking tempo, and vocal rhythm directly from the reference audio:
- Fast reference audio (>180 WPM) forces the synthesizer to rush through words regardless of punctuation.
- Audit reference audio speaking rate:
  $$\text{WPM} = \frac{\text{Word Count of } \texttt{reference\_text.txt}}{\text{Duration (seconds) of } \texttt{reference\_audio}} \times 60$$
- If reference $\text{WPM} > 165$, apply high-quality pitch-preserving time-stretching with FFmpeg to calibrate baseline pacing to **150–165 WPM**:
  ```bash
  ffmpeg -y -i reference_audio_orig.wav -filter:a "atempo=0.82" -ar 24000 reference_audio.wav
  ```
- Keep the slowed `reference_audio.wav` as the primary reference file in `assets/audio-references/<voice_name>/`.

### B. Voiceover Scripting Punctuation Syntax
When writing narration in `scenes.json` or storyboard scripts:
- **`...` (Thought Pauses)**: Put ellipses between complete semantic clauses and at thought conclusions to allow ideas to breathe.
- **`,..` (List Micro-Steps)**: Use comma-dots for sequential operations, equations, or list items (`two inputs,.. multiply by a weight,.. add a bias,..`).
- **Trailing `?...` / `!...`**: Use at questions or realizations to trigger natural rising/falling pitch trajectories followed by contemplative silence.
- **Contractions**: Always prefer spoken contractions (`it's`, `can't`, `here's`, `doesn't`) over formal written prose (`it is`, `cannot`).
- ❌ **Banned**: Never insert artificial ellipses every 2–3 words. Pauses must align strictly with human semantic boundaries.

