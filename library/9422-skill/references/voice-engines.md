# Voice engines

ElevenLabs is the production default. Use `eleven_multilingual_v2` for Chinese or mixed-language narration and `scripts/elevenlabs_project.py` for project-wide generation.

Automatic mode ranks voices exposed by the user's account, preferring Chinese or Mandarin labels, narration/professional use cases, warm/clear descriptors, and voices already owned by the account. It tries the best candidates sequentially and uses River as a universal final fallback.

Guided mode generates three short samples from the same sentence and lets the user choose by sound. Do not ask them to infer quality from voice names.

Local Piper, SAPI, or platform voices are emergency/offline options only. Use them only when the user explicitly requests offline or local speech. Never silently substitute them after ElevenLabs was requested or when its quota/authentication fails.
