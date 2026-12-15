# NEXORA optional production tools

NEXORA's core skill upload does not include large model weights, binaries, API secrets, or third-party software installers. Install only the capabilities you actually need.

## Whisper ASR

When an uploaded voiceover has no transcript, the production pipeline attempts to install Whisper on demand. To install it in advance use `bash scripts/install_optional_tools.sh whisper`. Whisper model weights download on first use. `tiny`/`base` are faster; `small` is a useful starting point; `medium`/`large`/`turbo` require more compute. Whisper transcribes speech and can provide segment/word times, but it does not assign speakers and does not produce phoneme-level viseme alignment. For multi-speaker scenes, use speaker-labelled SRT/VTT or a speaker map.

## Rhubarb Lip Sync

Install the platform binary using `python scripts/install_rhubarb.py`. Rhubarb analyzes an isolated dialogue track and returns mouth-shape cues. Those cues are not guaranteed phoneme-perfect timing; prefer provider timestamped phonemes/visemes or a forced aligner for high precision. NEXORA maps cues into VRM expressions where the avatar supports the expressions.

## MediaPipe motion capture

When `--reference-video` is supplied, the one-command workflow attempts to install MediaPipe and download the model on demand. To install it in advance use `bash scripts/install_optional_tools.sh mocap`. Place a compatible Pose Landmarker `.task` file at `models/mocap/pose_landmarker_full.task` or pass its actual path with `--model`. Extract landmarks:

```bash
python scripts/mocap_extract.py --video reference.mp4 --model models/mocap/pose_landmarker_full.task --output mocap/pose.json --sample-fps 30
python scripts/mocap_retarget.py --input mocap/pose.json --project projects/<id>/project.json --character-id char-protagonist
```

MediaPipe pose landmarks are not a complete production mocap solve. They do not guarantee foot locking, finger tracking, face capture, or contact mechanics; validate and clean the retargeted curves.

## Runway video/image generation

`scripts/providers/runway_client.py` supports text-to-image, text-to-video and image-to-video task workflows when `RUNWAYML_API_SECRET` or `RUNWAY_API_KEY` is securely injected into the process environment. Never store the key in a Skill ZIP, project file, prompt or repository. Runway usage is account/credit billed. Output URLs are downloaded to a local asset path because provider URLs may expire.

Examples:

```bash
python scripts/providers/runway_client.py image --prompt "anime fantasy forest at dawn" --output assets/forest.png --ratio 16:9
python scripts/providers/runway_client.py text-to-video --prompt "anime warrior walks through a rainy neon street" --output assets/plate.mp4 --duration 5 --ratio 16:9
```

Use the `--model` option when the chosen model supports the requested task. Check provider model availability and pricing before long or batch jobs.

## OpenAI image generation

`scripts/providers/openai_image.py` uses the OpenAI Images API when `OPENAI_API_KEY` is securely injected. API calls can incur costs. The default model is configurable with `--model`; choose only a model available to the connected account.

## DaVinci Resolve

NEXORA exports an FCPXML timeline with the final picture plus separate dialogue, music and SFX stems. Import the `.fcpxml` file into DaVinci Resolve and relink media if prompted. This is an interchange handoff; it does not claim to automate the Resolve GUI. Direct Resolve scripting depends on the installed Resolve edition and scripting settings.

## No `.env` is required for Skill upload

The Claude Skill ZIP contains no `.env` and no secret values. In Claude environments, prefer connected provider tools/MCP. For local API adapters, provide credentials via a secure process environment or secret manager; do not put them in the Skill archive.
