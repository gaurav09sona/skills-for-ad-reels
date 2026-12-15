# SETUP — what Tasteframe needs on the computer

The official install file. An AI reads it when `guard.mjs` reports a missing tool, or once on a new computer.
Facts checked 2026-11-05 on macOS 15 (Apple silicon). [V] = checked that day, [?] = not checked.

## Rules for the AI (follow every time)
1. Run the **check** first. Install only what fails.
2. **Ask the user before each install.** Say the name, why, the size, and the exact command. Wait for a clear yes.
3. Never type, paste or store a key, password or token for the user. The user sets keys themselves.
4. After each install, run the check again. Report pass or fail with the real output line.
5. A **required** item that fails stops the work: say what failed and the next fix.
6. An **optional** item that is missing does not stop the work. Continue, and say once, clearly:
   `WARNING: <name> missing -> <what will be skipped or done the slow way>`.
7. Use the pinned versions below. Never switch to `latest` in the middle of a project.
8. Install into user folders (`~/.tasteframe/...`, Homebrew, npx cache). No `sudo` unless the user asks for it.

## Required

| Name | Why | Check (macOS) | Install (macOS) | Pin | Size |
|---|---|---|---|---|---|
| Node.js | runs guard.mjs, HyperFrames, Playwright | `node -v` (>= 22) | `brew install node` (or mise/nvm) | 22 LTS or newer; tested 24.18.0 [V] | ~100 MB |
| Python | faster-whisper, small helpers (earshot if installed) | `python3 --version` (>= 3.10) | `brew install python@3.12` | 3.10+; tested 3.12.10 [V] | ~100 MB |
| ffmpeg-full (drawtext) | encode, mix, loudness; `contact-sheet.sh` needs `drawtext` for time labels | `/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg -hide_banner -filters \| grep -w drawtext` | `brew install ffmpeg-full` (keg-only; contact-sheet.sh finds it by path) | 9.0.2 [V] | ~400 MB with deps [?] |
| HyperFrames | default renderer for motion graphics (engines/render.md) | `npx -y hyperframes@0.9.12 --version` | none: `npx -y hyperframes@0.9.12 ...` downloads it on first use | 0.9.12 (needs Node >= 22) [V] | 24 MB unpacked [V] |

Plain Homebrew `ffmpeg` has no `drawtext` [V]: sheets still build, but without time labels. Keep it for everything
else; install `ffmpeg-full` as well, not instead.

## Recommended

| Name | Why | Check | Install (macOS) | Pin | Size |
|---|---|---|---|---|---|
| Playwright + Chromium | frame screenshots, Booster Pack lint-frames.mjs | `npx -y playwright@1.64.1 --version` | `npx -y playwright@1.64.1 install chromium` | 1.64.1 (Node >= 20) [V] | Chromium ~150-200 MB per build [?] |
| faster-whisper | local speech-to-text: VO read-back (director/qa.md), reference clips; free, offline | `~/.tasteframe/venv/bin/python -c "import faster_whisper; print(faster_whisper.__version__)"` | `python3 -m venv ~/.tasteframe/venv && ~/.tasteframe/venv/bin/pip install faster-whisper==1.2.1` | 1.2.1 [V]; model `small` | model ~0.5 GB on first use [?] |
| pythainlp | optional: joins Thai pieces into words in `scripts/word-map.py` (Apache-2.0) | `python -c "import pythainlp"` | `pip install pythainlp` | no key | small |
| ms aligner packages | optional: millisecond word timing in `scripts/word-map.py` (`--text`, `--scribe`, `--gemini`, `--align`). Without them the script falls back to the plain route | `python -c "import torch, torchaudio, transformers, scipy, rapidfuzz"` | `pip install numpy scipy torch torchaudio transformers safetensors huggingface_hub pythainlp rapidfuzz` | no key. Scribe credits only with `--scribe` | ~3 GB model download on first run [V]. Not tested on human Thai speech [?] |

faster-whisper note [V]: if `transcribe(path)` fails with `open() got an unexpected keyword argument 'metadata_errors'`
(PyAV version clash), decode with ffmpeg to 16 kHz mono float and pass the array instead of the path.

## Optional

| Name | Why | Needed for | Check | Install | Pin | Size |
|---|---|---|---|---|---|---|
| earshot | "ears": describe/critique a mix; bank of 252 code-made SFX (`earshot sfx render`), kits; first source in ops/sound-sources.md | not required; install only when the user wants the sound bank | `~/.tasteframe/earshot/.venv/bin/python -m earshot doctor` | see below | tag v0.4.0 [V] | torch CPU + models ~1.1 GB [V], code small |
| Depth Anything V2 Small | depth map for `recipes/depth-parallax/` (technique `cam-depth-parallax`); local, free | only that technique, and only if this copy has that folder | `~/.tasteframe/venv/bin/python -c "import torch, transformers, cv2; print('ok')"` | `~/.tasteframe/venv/bin/pip install torch transformers pillow numpy opencv-python`; the model (`depth-anything/Depth-Anything-V2-Small-hf`, Apache-2.0) downloads on first use | tested transformers 5.22.1, torch 2.15.0, opencv 5.0.0 [V] | torch ~1 GB [?], model ~100 MB [?] |
| Person cut-out | mask for Text Behind Subject in On-Camera mode (`methods/on-camera.md`) | only that effect | `npx -y hyperframes@0.9.12 remove-background --info` | none needed for the check; first run installs `onnxruntime-node`, whose install script npm may block (`EALLOWSCRIPTS`): ask the user. Other route: `pip install "rembg[cpu,cli]"` | hyperframes 0.9.12; rembg needs `-m`, because its default model is non-commercial | ~168 MB model, once |
| ElevenLabs | recommended first for Thai voice-over, transcription and sound effects. Optional: free local tools are the default. Ask the user once whether to connect it. Official docs: https://elevenlabs.io/docs | VO and made-to-order SFX only | `test -n "$ELEVENLABS_API_KEY" && echo set` (never print the key) | the AI reads the official docs; the user signs in and adds the key themselves | n/a | 0 |
| Remotion | optional second renderer (engines/render.md). Licence: free for individuals and small teams; larger companies need a paid licence. **Warn the user to read https://www.remotion.dev/license before commercial use.** | React-based jobs only | `npx -y remotion --version` [?] | `npx` downloads it on first use | not pinned [?] | n/a |

earshot is public open source: github.com/Leonxlnx/earshot, **MIT licence** [V] (remote and LICENSE checked; public
on GitHub, latest release v0.4.0, 2026-10-22). Not required: ask first, and install only when the user wants the
sound bank or mix critique. Without it, use the other sources in ops/sound-sources.md. Install (README, pinned tag):

```bash
git clone --branch v0.4.0 https://github.com/Leonxlnx/earshot ~/.tasteframe/earshot && cd ~/.tasteframe/earshot
python3 -m venv .venv
.venv/bin/python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
.venv/bin/python -m pip install -e ".[mcp]"
.venv/bin/python -m earshot doctor --fetch    # downloads the two pinned models (~1.1 GB); ask first
```

The install does not add `earshot` to PATH. Call `~/.tasteframe/earshot/.venv/bin/earshot`, or add an alias. If it is missing, nothing stops: use `director/sound-voice.md` §5.1 and report `earshot: not run`.

The SFX bank (`earshot sfx list / render`) needs no models and no network once installed [V, README]. torch is still
a package dependency, so the install is large even when only the bank is used.

Any other voice or image provider works. The user's own agent sets it up, and keys stay in env.

Depth Anything note [V]: use only the **Small** model (Apache-2.0). Base, Large and Giant are non-commercial: never install or ship them.
If `torch` is already in `~/.tasteframe/earshot/.venv`, use another venv for this: keep earshot's pin untouched.

## Other tools Tasteframe uses (not bundled, mention only)
Tasteframe does not ship these. The user installs or loads them. Official docs only.
- **GSAP**: JavaScript animation library for scene timing. Loaded from npm or a CDN by each project. Read its own licence page before commercial use.
- **puppeteer-core**: drives Chrome for `scripts/lint-text.mjs` and `scripts/check-reel.mjs`. Install it once for every job: `npm i --prefix ~/.tasteframe puppeteer-core` (the checks also look in the job folder, the skill folder and `$TASTEFRAME_HOME`). Without it a page check stops with "CHECK DID NOT RUN", which is a FAIL: never deliver on a skipped check. `CHROME_PATH` overrides the macOS Chrome path.
- **ffmpeg**: command-line tool that cuts, mixes and encodes video and audio (listed above).
- **TF_RENDER_WRAP** (optional env): a command prefix that `scripts/flow.mjs` puts before every render or capture command (`stills`, `frames`, `proxy`, `final`), e.g. `export TF_RENDER_WRAP=/path/to/render-lock.sh` so only one capture runs at a time. The wrapper gets the full command as its arguments and must run it. Unset = no wrapper.
- **Node.js** and **Python**: runtimes for the scripts (listed above).
- **Playwright**: drives a browser to take frame screenshots (listed above).

## Linux and Windows (not tested here)
- Node, Python: official installers or the system package manager. [?]
- ffmpeg with drawtext: most Linux distro builds include libfreetype (`ffmpeg -filters | grep drawtext`); Windows:
  a "full" build (e.g. gyan.dev). [?]
- Playwright: `npx -y playwright@1.64.1 install --with-deps chromium` on Linux. [?]
- Python venv paths on Windows: `.venv\Scripts\python.exe`. [V, earshot README]

## Done check (run all, paste the results to the user)
```bash
node -v; python3 --version
/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg -hide_banner -filters | grep -cw drawtext   # 1 = OK
npx -y hyperframes@0.9.12 --version
npx -y playwright@1.64.1 --version
~/.tasteframe/venv/bin/python -c "import faster_whisper"
~/.tasteframe/earshot/.venv/bin/python -m earshot doctor        # optional
test -n "$ELEVENLABS_API_KEY" && echo "ElevenLabs key set"       # optional
```

If the ElevenLabs CLI returns 401, the env key and the keyring login may both exist. Run `env -u ELEVENLABS_API_KEY elevenlabs ...`, or call REST with `SSL_CERT_FILE=/etc/ssl/cert.pem`. Never run `auth logout`. Never turn off TLS checks.
