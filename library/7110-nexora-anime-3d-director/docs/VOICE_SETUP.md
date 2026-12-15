# Voice setup (no `.env` required for basic operation)

During local setup, NEXORA installs Piper and downloads the default English Amy/Joe models where network and platform permit. The model files are stored under `models/voices/` and are excluded from the small Skill ZIP. English dialogue selects Amy/Joe by character gender presentation.

The upstream Piper voice catalogue currently does not list Indonesian. For Indonesian dialogue, NEXORA uses a system guide voice if available; this is synthetic and can sound robotic. For natural Indonesian dialogue, use uploaded recorded voice lines, a connected licensed TTS provider, or a separately reviewed local model. A model with unclear license is never auto-downloaded by default.

To explicitly install an available upstream voice, use `python scripts/download_voice_models.py --voice en_US-amy-medium`. Check the model card and licence before commercial use.
