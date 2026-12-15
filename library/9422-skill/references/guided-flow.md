# Guided flow

Use this only when the user asks to choose or customize. Automatic mode asks no questions.

## Round 1: format and visual direction

Ask up to three decisions:

1. Style: recommend `warm-editorial`; offer 3–4 relevant alternatives and “show gallery”.
2. Format: recommend 1080×1440 vertical; offer 1920×1080 landscape or 1080×1080 square.
3. Duration: recommend 60–90 seconds; offer short 30–45 or detailed 90–150.

## Round 2: narration

Ask only if unspecified and the user remains in guided mode:

1. Language: Chinese, English, or bilingual captions.
2. Voice: recommend automatic Chinese selection; offer voice gallery or an exact voice.
3. Tone: warm explainer, energetic creator, calm documentary, or authoritative educator.

Generate three voice samples from the same 20–35 character sentence. Label them by tone, not merely account name.

```powershell
python scripts/elevenlabs_project.py --project <project> --sample-voices --sample-text "你好，我们用一分钟，把这件事讲清楚。"
```

## ElevenLabs credential boundary

- If `.env` contains a usable key, continue.
- If the user is already signed in to Chrome and asks Codex to configure it, follow `references/elevenlabs-setup.md`.
- Otherwise pause only the narration step, preserve all completed images/project files, and give the manual setup instructions.

## Stop asking

Treat “default”, “you decide”, “automatic”, “same as recommended”, or “default the rest” as permission to choose all remaining settings. Continue through rendering and verification.
