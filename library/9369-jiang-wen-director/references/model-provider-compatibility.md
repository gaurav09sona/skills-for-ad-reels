# Model Provider Compatibility

Use this file when the user asks to support Codex, Claude Code, MiniMax, Kimi, GLM, OpenAI, Gemini, Qwen, Doubao/即梦, Kling, Runway, Pika, Midjourney, ComfyUI, Replicate, Hermes, OpenClaw, or "市面所有模型".

## Core Principle

Do not write one prompt that assumes every model has the same capabilities. Produce a neutral production package first, then add provider adapters.

Neutral package:

```text
manifests/
├── project_manifest.json
├── assets_manifest.json
├── storyboard_manifest.json
└── model_adapter_manifest.json

adapters/
├── codex/
├── claude-code/
├── minimax/
├── kimi/
├── glm/
├── qwen/
├── gemini/
├── doubao-jimeng/
├── kling/
├── runway/
├── pika/
├── midjourney/
├── comfyui/
├── replicate/
├── generic-openai-compatible/
├── generic-image-model/
└── generic-video-model/
```

For any provider not listed above, create:

```text
adapters/{provider_slug}/
├── capabilities.json
├── prompts.md
└── execution_notes.md
```

`capabilities.json` is the contract that lets the pipeline adapt without rewriting the core skill.

## Capability Categories

| Category | Examples | Use |
| --- | --- | --- |
| Coding/file agents | Codex, Claude Code, OpenClaw, Hermes Desktop, Kimi Claw | Read/write project files, run scripts, inspect manifests |
| Long-context text models | Kimi, GLM, Claude, Gemini, Qwen, OpenAI compatible | Script, diagnosis, prompt expansion, QC |
| Image models | MiniMax image, GLM-Image/CogView, Seedream, GPT Image, Midjourney, ComfyUI, Replicate image models, generic image tools | Character sheets, scene sheets, color storyboard panels, strict 3x3 grids |
| Video models | MiniMax video, 即梦/Seedance, Kling, Runway, Pika, Replicate video models, generic I2V/T2V | 10-15 second unit clips from prompt + refs |
| Vision/review models | GLM vision, Kimi multimodal, GPT/Claude/Gemini vision, Qwen vision | Check consistency, identify broken panels, verify 3x3 grid |

Official-source notes:

- MiniMax docs describe image generation from text and video generation modes including text-to-video, image-to-video, first-and-last-frame, and subject-reference video.
- Kimi/Moonshot platform emphasizes long context, multimodal understanding, and tool calling.
- Zhipu/GLM docs include image generation families such as GLM-Image/CogView and visual models for multimodal review.
- Claude Code docs emphasize project files such as `CLAUDE.md`, local file context, and pasted/dragged images.

## Universal Capability Contract

Every provider adapter must declare capability rather than pretending all models behave the same.

```json
{
  "provider": "",
  "adapter_version": "1.0",
  "capabilities": {
    "text_in": true,
    "image_in": false,
    "audio_in": false,
    "video_in": false,
    "image_out": false,
    "video_out": false,
    "local_file_access": false,
    "reference_images": false,
    "first_last_frame": false,
    "subject_reference": false,
    "batch_mode": false,
    "negative_prompt": true,
    "json_mode": false,
    "tool_calling": false,
    "requires_remote_upload": false
  },
  "input_files": [],
  "output_files": [],
  "needs_user_credentials": false,
  "notes": ""
}
```

If a field is unknown, set it to `unknown` and write what must be confirmed. Do not invent support.

## Required Manifests

### `project_manifest.json`

```json
{
  "project_name": "",
  "version": "1.0",
  "format": "vertical_short_drama",
  "aspect_ratio": "9:16",
  "stages": [
    {"id": 1, "name": "script_and_checklist", "file": "docs/01_剧本与流程清单.md", "status": "done"},
    {"id": 2, "name": "shot_units", "file": "docs/02_镜头表与单元切分.md", "status": "done"},
    {"id": 3, "name": "blocking", "file": "blocking/03_站位图.md", "status": "done"},
    {"id": 4, "name": "colored_storyboard_and_3x3_grid", "file": "storyboards/04_分镜表_故事版.md", "status": "done"},
    {"id": 5, "name": "video_prompts", "file": "docs/05_Seedance_Prompt_逐单元.md", "status": "done"},
    {"id": 6, "name": "video_generation", "status": "optional_waiting"},
    {"id": 7, "name": "auto_editing", "status": "optional_waiting"}
  ]
}
```

### `assets_manifest.json`

```json
{
  "characters": [],
  "scenes": [],
  "storyboard_panels": [
    {
      "shot_id": "S001",
      "relative_path": "storyboards/panels_png/S001.png",
      "absolute_path": "",
      "purpose": "storyboard_panel",
      "required_for": ["image_model", "video_model", "vision_review"]
    }
  ],
  "video_grids": [
    {
      "unit_id": "U01",
      "relative_path": "video_grids/U01_3x3_无文字参考图.png",
      "grid_type": "strict_3x3",
      "tiles": 9,
      "no_text": true
    }
  ]
}
```

### `storyboard_manifest.json`

```json
{
  "units": [
    {
      "unit_id": "U01",
      "duration": 15,
      "shots": ["S001", "S002", "S003"],
      "panel_paths": [],
      "grid_path": "",
      "seedance_prompt_id": "U01"
    }
  ]
}
```

### `model_adapter_manifest.json`

```json
{
  "adapters": {
    "codex": {"path": "adapters/codex/README.md", "role": "file_generation_and_automation"},
    "claude_code": {"path": "adapters/claude-code/CLAUDE.md", "role": "file_context_and_review"},
    "minimax": {"path": "adapters/minimax/video_prompts.json", "role": "image_video_generation"},
    "kimi": {"path": "adapters/kimi/context_bundle.md", "role": "long_context_script_and_qc"},
    "glm": {"path": "adapters/glm/image_prompts.md", "role": "image_generation_and_vision_review"},
    "qwen": {"path": "adapters/qwen/context_bundle.md", "role": "long_context_script_and_vision_review"},
    "gemini": {"path": "adapters/gemini/vision_review.md", "role": "multimodal_review_and_prompt_expansion"},
    "doubao_jimeng": {"path": "adapters/doubao-jimeng/seedance_units.json", "role": "seedance_video_generation"},
    "kling": {"path": "adapters/kling/video_units.json", "role": "image_or_text_to_video"},
    "runway": {"path": "adapters/runway/video_units.json", "role": "image_or_text_to_video"},
    "pika": {"path": "adapters/pika/video_units.json", "role": "image_or_text_to_video"},
    "midjourney": {"path": "adapters/midjourney/image_prompts.md", "role": "image_generation_prompting"},
    "comfyui": {"path": "adapters/comfyui/workflow_inputs.json", "role": "local_or_remote_workflow_inputs"},
    "replicate": {"path": "adapters/replicate/prediction_inputs.json", "role": "hosted_model_prediction_inputs"},
    "generic_openai_compatible": {"path": "adapters/generic-openai-compatible/chat_messages.json", "role": "chat_completion_prompting"},
    "generic_image_model": {"path": "adapters/generic-image-model/prompts.md", "role": "colored_keyframe_generation"},
    "generic_video_model": {"path": "adapters/generic-video-model/video_units.json", "role": "text_or_image_to_video"}
  }
}
```

## Adapter Rules

### Codex

Create `adapters/codex/README.md`:

- list exact files to read;
- list commands/scripts to run;
- include validation checklist;
- preserve local file paths.

### Claude Code

Create `adapters/claude-code/CLAUDE.md`:

- tell Claude Code to read `manifests/project_manifest.json` first;
- reference files with local paths;
- ask it to inspect PNG storyboards, HTML preview, and manifests;
- keep tasks file-based.

### MiniMax

Create:

- `adapters/minimax/image_prompts.md`
- `adapters/minimax/video_prompts.json`

Rules:

- Keep image prompts and video prompts separate.
- For video, include mode hints such as text-to-video, image-to-video, first-last-frame, or subject-reference when the user's CLI/API supports them.
- Do not invent MiniMax API flags; use placeholders for model name, auth, upload IDs, and endpoint until the user provides exact command/API syntax.

### Kimi / Moonshot

Create `adapters/kimi/context_bundle.md`:

- compress the project into long-context Markdown;
- include script, manifests, shot units, visual rules, and QC checklist;
- use Kimi mainly for long-context reasoning, rewriting, consistency review, and prompt expansion unless user provides image/video tooling.

### GLM / Zhipu

Create:

- `adapters/glm/image_prompts.md`
- `adapters/glm/vision_review.md`

Rules:

- For image generation, output colored keyframe prompts and character/scene sheet prompts.
- For visual review, ask GLM vision models to check: 3x3 grid correctness, no text/watermark, character continuity, scene continuity, and whether images match shot IDs.
- Do not invent GLM model names beyond what the user provides in the execution environment.

### Qwen

Create `adapters/qwen/context_bundle.md`:

- compress the script, manifests, storyboard table, and QC checklist into a single review bundle;
- use it for rewriting, consistency checks, prompt expansion, and multimodal review when the user's Qwen environment supports images;
- do not assume image or video generation unless the user provides that tool.

### Gemini

Create `adapters/gemini/vision_review.md`:

- ask Gemini-class multimodal models to inspect storyboard PNGs, strict 3x3 grids, scene continuity, and prompt consistency;
- if the user uses Gemini only as text, fall back to script review and prompt expansion.

### Doubao / 即梦 / Seedance

Create `adapters/doubao-jimeng/seedance_units.json`:

- one object per 10-15 second unit;
- include unit id, duration, prompt, start frame, end frame, reference images, negative prompt, and output path;
- keep exact CLI/API syntax out of this file unless the user provides it.

### Kling / Runway / Pika

Create `adapters/{kling|runway|pika}/video_units.json`:

- use the same neutral unit schema as `generic-video-model/video_units.json`;
- include `mode_hint` values such as text-to-video, image-to-video, first-last-frame, or reference-video only when supported by the user's environment;
- keep uploads, asset ids, model ids, and auth outside the file until confirmed.

### Midjourney

Create `adapters/midjourney/image_prompts.md`:

- convert character, scene, panel, and strict 3x3 grid needs into concise image prompts;
- preserve no-text/no-watermark/no-number requirements;
- do not include private bot commands, account-specific flags, or paid settings unless the user gives them.

### ComfyUI

Create `adapters/comfyui/workflow_inputs.json`:

- list prompt, negative prompt, aspect ratio, seed placeholder, reference image paths, and output paths;
- do not generate a fake workflow graph if no local workflow template exists;
- if the user has a workflow JSON, map the neutral assets into its node inputs.

### Replicate

Create `adapters/replicate/prediction_inputs.json`:

- store model-agnostic prompt/input objects and local asset paths;
- do not invent model slugs, version hashes, upload URLs, or API tokens;
- if the user names a Replicate model, add a provider-specific input mapping.

### Generic OpenAI-Compatible

Create `adapters/generic-openai-compatible/chat_messages.json`:

```json
[
  {"role": "system", "content": "You are a file-based short-drama storyboard production agent."},
  {"role": "user", "content": "Read manifests/project_manifest.json and generate or review the next stage."}
]
```

### Generic Image Model

Create `adapters/generic-image-model/prompts.md`:

- character sheet prompts;
- scene sheet prompts;
- colored storyboard panel prompts;
- strict 3x3 grid prompts;
- negative prompts.

### Generic Video Model

Create `adapters/generic-video-model/video_units.json`:

- one object per unit;
- duration, aspect ratio, prompt, start image, end image, reference images;
- negative prompt;
- output path.

### Unknown Provider

For any new model or platform:

1. Create `adapters/{provider_slug}/capabilities.json`.
2. Create `adapters/{provider_slug}/prompts.md` with neutral prompts mapped to the platform's known input style.
3. Create `adapters/{provider_slug}/execution_notes.md` listing unknowns and required user input.
4. If the provider cannot read local PNGs, list upload candidates from `manifests/assets_manifest.json`.
5. If exact API/CLI syntax is not known, stop at prompt/input files and ask for the command pattern.

## Minimum Cross-Model Delivery Checklist

Before saying the project is compatible:

1. `manifests/` exists with all four manifest files.
2. `adapters/` exists with provider folders.
3. Every image asset has both relative and absolute paths in `assets_manifest.json`.
4. Storyboard PNGs exist and are colored final keyframes.
5. Any requested 九宫格 is a strict 3x3 colored PNG.
6. Provider-specific files do not contain fake auth tokens, fake upload URLs, or invented hidden flags.
7. Optional execution stages still ask the user before running paid/external APIs or CLI tools.
