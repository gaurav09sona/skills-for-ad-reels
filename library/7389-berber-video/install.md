---
name: berber-video-install
description: Install Berber Video into the current agent or environment and wire up ffmpeg + the ElevenLabs API key so the user can start editing videos with Grok immediately.
---

# Berber Video install

Use this file only for first-time install or reconnect. For daily editing, read `SKILL.md`. Always read `helpers/` — that's where the scripts live.

## What you're doing

You're setting up a conversation-driven video editor called **Berber Video**, powered by **Grok (xAI)**. After install, the user drops raw footage into any folder, chats with Grok (or any agent using Grok), and says "edit these into a launch video." You do the rest by reading `SKILL.md`.

Three things must exist on this machine:

1. The `berber-video` repo cloned somewhere stable.
2. `ffmpeg` on `$PATH` (plus optional `yt-dlp` for online sources).
3. An ElevenLabs API key in `.env` at the repo root (for Scribe transcription).

And one thing should be true about the current agent / session:

4. It can discover `SKILL.md` — either via a skills directory, system prompt import, or by the user pasting / referencing it when talking to Grok.

## Install prompt contract

- Do everything yourself. Only ask the user for things you cannot generate — the ElevenLabs API key, and confirmation before package installs that need sudo.
- Prefer a stable clone path like `~/Developer/berber-video` (not `/tmp`, not `~/Downloads`).
- The skill references helpers by bare name (`transcribe.py`, `render.py`). That works because SKILL.md and `helpers/` ship together — keep them as siblings.
- After install, verify by running one real command against one real file. Don't declare success on file-existence checks alone.

## Steps

### 1. Clone to a stable path

```bash
test -d ~/Developer/berber-video || git clone https://github.com/YOUR_USERNAME/berber-video ~/Developer/berber-video
cd ~/Developer/berber-video
```

If the repo is already there, `git pull --ff-only` and continue.

> Replace `YOUR_USERNAME/berber-video` with the actual GitHub repo URL after the user publishes it.

### 2. Install Python deps

```bash
# Prefer uv if available; fall back to pip.
command -v uv >/dev/null && uv sync || pip install -e .
```

`pyproject.toml` lists `requests`, `librosa`, `matplotlib`, `pillow`, `numpy`. No console scripts — helpers are invoked directly as `python helpers/<name>.py`.

### 3. Install ffmpeg (+ optional yt-dlp)

`ffmpeg` and `ffprobe` are hard requirements. `yt-dlp` is only needed if the user wants to pull sources from URLs. Animation engines such as HyperFrames, Remotion, and Manim are installed lazily the first time a project actually needs them.

```bash
# macOS
command -v ffmpeg >/dev/null || brew install ffmpeg
command -v yt-dlp >/dev/null || brew install yt-dlp     # optional

# Debian / Ubuntu
# sudo apt-get update && sudo apt-get install -y ffmpeg
# pip install yt-dlp

# Arch
# sudo pacman -S ffmpeg yt-dlp

# Windows (PowerShell / winget)
# winget install ffmpeg
```

If a package manager requires a sudo / admin prompt, tell the user the exact command and wait. Do not invent a password.

### 4. Register the skill (if the agent supports it)

Figure out which agent / environment you are running under:

- **Claude Code / Codex / similar** (if the user is using a multi-model setup that also supports Grok):
  ```bash
  mkdir -p ~/.claude/skills
  ln -sfn ~/Developer/berber-video ~/.claude/skills/berber-video
  ```

- **Cursor / Continue / Aider / custom agents pointing at xAI API**:
  Symlink into the agent's skills or knowledge directory if it has one, or simply tell the user to `@SKILL.md` or paste the content when starting a session with Grok.

- **Pure Grok chat (grok.com / X app)**:
  No permanent registration needed. The user (or you) can always say "read SKILL.md and helpers/" at the start of a new editing session. Grok can keep the context in the conversation.

If you can't tell which environment you're in, ask the user once: "Are we using pure Grok chat, Cursor, Claude Code, or something else?" Then pick the right path.

### 5. ElevenLabs API key (+ optional xAI key)

Scribe (ElevenLabs) does all transcription. Without a key, nothing transcribes.

1. Check existing state:

    ```bash
    [ -n "$ELEVENLABS_API_KEY" ] && echo "env"
    grep -q '^ELEVENLABS_API_KEY=..' ~/Developer/berber-video/.env 2>/dev/null && echo "dotenv"
    ```

2. If neither is set, ask the user exactly once:

    > I need an ElevenLabs API key for transcription (word-level timestamps, speaker diarization, filler tagging). Grab one at https://elevenlabs.io/app/settings/api-keys and paste it here — I'll write it to `~/Developer/berber-video/.env`. Or if you already have it exported as `ELEVENLABS_API_KEY`, say "use env" and I'll skip.

    When the user pastes a key, write it to `~/Developer/berber-video/.env`:

    ```bash
    printf 'ELEVENLABS_API_KEY=%s\n' "$KEY" > ~/Developer/berber-video/.env
    chmod 600 ~/Developer/berber-video/.env
    ```

    Optionally add a line for xAI if the user wants programmatic Grok calls later:

    ```
    XAI_API_KEY=...
    ```

    Never echo the key back. Never commit `.env`.

3. Sanity check (optional):

    ```bash
    curl -s -o /dev/null -w '%{http_code}\n' \
      -H "xi-api-key: $(sed -n 's/^ELEVENLABS_API_KEY=//p' ~/Developer/berber-video/.env)" \
      https://api.elevenlabs.io/v1/user
    ```

### 6. Verify end-to-end

```bash
python ~/Developer/berber-video/helpers/timeline_view.py --help >/dev/null && echo "helpers OK"
ffprobe -version | head -1
```

Full transcription test is optional at install time — it burns Scribe credits. Better to wait until the user hands you their first clip.

### 7. Hand off

Tell the user, in one short message:

- Where the skill is installed (`~/Developer/berber-video`).
- That they should `cd` into their footage folder and start chatting with Grok (or their agent).
- That a good first message is: *"edit these into a launch video"* or *"inventory these takes and propose a strategy."*
- That all outputs land in `<videos_dir>/edit/` — the repo stays clean.
- Remind them this is **Berber Video**, optimized for **Grok by xAI**.

## Keeping the skill current

- `cd ~/Developer/berber-video && git pull --ff-only` pulls the latest code.
- If `pyproject.toml` changed deps, re-run `uv sync` / `pip install -e .` after pulling.

## Cold-start reminders

- Symlink the **whole directory**, not just `SKILL.md`. The helpers need to sit next to it.
- `ffmpeg` from static builds works fine. Any modern (≥ 4.x) build is enough.
- `yt-dlp` is optional. Don't block install on it.
- Node.js/npm are only needed for HyperFrames or Remotion. HyperFrames currently requires Node.js 22+.
- HyperFrames, Remotion, and Manim are optional animation engines. Install them lazily per project.
- Never run transcription as part of install verification unless the user explicitly asks.
