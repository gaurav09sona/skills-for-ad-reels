# Kling capabilities and input limits

## Official plugin model selection

Use these [official plugin specifications](sources.md) for prompt planning and settings advice. A recommendation is conditional on the selected interface and account. Keep tool names, model IDs and field names outside the creative prompt.

| Variant | Input choices | Duration and output |
| --- | --- | --- |
| 4.5 Preview (`kling-video-v4_5_preview`) | `text_to_video` or `image_to_video` with a first frame and optional last frame | 3–45 seconds in whole seconds. 1080p or 480p draft. |
| 4.0 (`kling-video-v4_0`) | Text, image timeline including last-only and intermediate frames, or `omni_ref_video` for combined references and editing | 3–30 seconds. Prefer 1080p for delivery. Confirm HDR support at the chosen resolution. |
| 4.0 Flash (`kling-video-v4_0_flash`) | Text, one opening frame, or supported Omni images, videos and Elements | 3–20 seconds at 720p. No first-and-last pair or intermediate frames. |

Preserve each explicit setting. Only for 4.0 and Flash, an unspecified duration can be planned around five seconds for one action or ten for dialogue or two connected beats. When silence is essential, verify the interface can disable sound. Prompt wording alone cannot guarantee silence.

### Kling 4.5 Preview

- **Frames.** Image mode requires `first_image`. Add `tail_image` only for a supplied endpoint. With a first image the plugin permits an empty prompt (`""`). Still give motion direction when asked to write a prompt. A second independent reference, intermediate `keyframe_*`, audio or video reference, saved voice, Element, HDR or direct edit requires a different route.
- **Defaults.** For eligible members use 30 seconds and 1080p where unspecified. Reserve 480p for a requested draft, preview render or lower cost. “Preview” in the model name alone does not request a draft. A 10-second, 480p fallback applies only if the profile is unavailable and the live interface reports those defaults.
- **Framing.** `auto` is the default. Explicit options are 21:9, 16:9, 4:3, 1:1, 3:4 and 9:16. Honor a requested ratio even with a first image, flagging any crop conflict. Otherwise preserve the opening composition or infer the text-only framing from the destination.
- **Size and count.** The prompt ceiling is 16,000 tokens. `imageCount` selects 1–4 results, defaults to one and requires VIP above one. It does not increase the number of input images.
- **Access.** The plugin requires both account availability and active Kling membership for 4.5 Preview and draft upgrades. A visible model alone cannot establish access. If the user reports missing access or `AUTH.MembershipNeed` for an explicit 4.5 request, a single 31–45 second clip or an upgrade, offer two paths. They can check availability and membership to keep the request, or choose a compatible available model for a new generation within its limits. Specify any necessary duration, resolution or input changes. Regeneration cannot upgrade the existing draft.

### Draft upgrade versus editing

An eligible 480p draft can become a 1080p final through `draft_to_final_video` only if complete, unexpired and marked `canUpscaleFinal=true`. The operation uses the latest `workRef` as `source_work` and restores the original settings, prompt and inputs. No new prompt or uploads are needed. A change to the action or content requires separate creative work.

For a footage edit, the plugin's 4.0 Omni route requires a 3–30 second video with a short edge of at least 700 pixels. A 480p draft needs an eligible upgrade first. A 31–45 second result still exceeds the edit limit at 1080p. Explain the constraint before proposing a shorter source.

## Kling 4.0 web guide

Summary of sections 1.1, 1.2, 3.1, 3.2, and the FAQ in the official [Kling 4.0 User Guide](https://kling.ai/quickstart/kling-4-model-user-guide); the page was dated 2026-10-26 when last checked on 2026-10-28. These are documented launch specifications, not an API schema. Verify changeable options in the selected model, entry point, and provider.

### Output and model boundaries

| Item | Full Kling 4.0 | Flash / caveat |
| --- | --- | --- |
| Duration | 3–30 seconds, 1-second increments, default 10 seconds | FAQ: Flash up to 20 seconds. Do not infer its minimum or default from the full model |
| Resolution | 720p / 1080p / 4K | Flash up to 720p |
| Keyframes | Up to 10, with first, last, start-and-last, and middle frames at any timeline position | FAQ: Flash does not currently support start-and-last frames or multiple keyframes; first-frame-only support is not stated |
| Omni aspect ratio | 21:9 / 16:9 / 1:1 / 9:16 / Auto; default Auto | Verify provider controls |
| Keyframes aspect ratio | Before images: 21:9 / 16:9 / 1:1 / 9:16. After images: follows the first keyframe | Do not promise an independent ratio selection after upload |
| Prompt length | Up to 8,000 tokens | A ceiling, not a target; tokens are not characters |
| Audio | Two-channel stereo; generated speech, ambience, effects, and music | Audio input is for voice profiles, not music/effects uploads |
| HDR | 1.2 table lists 10-bit HDR at 1080p/4K; 1.1 overview says coming soon | Availability unresolved; check the actual interface |
| Video extension | 1.1: upload a video and extend it multiple times, up to 2 minutes | Coming soon; do not present as a currently available single 120-second generation |

Sections 1.2 and 3.1 list speech support for Chinese, English, Japanese, Korean, Spanish, Portuguese, German, French, and Hindi, plus named variants: Sichuanese and Cantonese dialects; Beijing, Northeastern, and Taiwanese Mandarin accents; and American, British, and Indian English accents. Text rendering lists the same nine languages plus emojis and logos. Validate language, accent, and spelling in generated output. Audio-visual synchronization and Smart Storyboard are enabled by default with no separate toggles, and multi-shot splitting is on by default; do not invent enable switches.

### Omni inputs

| Type | Limit |
| --- | --- |
| Images | Up to 10; at most 30 MB each; aspect ratio 2:5–5:2 |
| Reference videos | Up to 5; 3–30 seconds each; combined duration at most 30 seconds; at most 300 MB each; aspect ratio 2:5–5:2 |
| Voice profiles | Up to 3 per task; source audio 5–30 seconds and at most 50 MB per file |
| Elements | Up to 7, including at most 3 video elements; source footage for creating a video element is 3–8 seconds |
| Combined references | Up to 15 across images, videos, voice profiles, and elements |

**Shared video quota:** reference videos, videos for editing, and video elements share the maximum of 5 clips and 30 seconds combined. Video elements consume both the element allowance and the shared video allowance. The guide does not say how a video element counts toward the combined 15-asset total; count it once, check both category restrictions, and confirm in the interface when close to the ceiling.

Examples: four 8-second reference clips exceed the duration allowance at 32 seconds. Five 5-second clips plus one 3-second video element fit the duration ceiling at 28 seconds but exceed the clip allowance at six. Ten images, three static elements, and three voice profiles satisfy individual category ceilings but exceed the combined allowance at 16 assets.

Editing supports up to five clips including one primary video, with each clip 3–30 seconds and the combined duration at most 30 seconds. Additional reference footage is not exempt from the shared quota. If file sizes or durations are unknown, do not claim they were validated; ask only for the information needed. Do not silently discard or trim assets to make them fit.

### Keyframes inputs

Up to 10 images, at most 30 MB each, aspect ratio 2:5–5:2, and up to 8,000 prompt tokens. Duration and resolution options match Omni. Section 2.1 lists images as the only supported upload, and section 3.2 states that this entry does not support reference-asset uploads. These images define timeline states, not extra Omni reference slots. Do not prescribe additional video, element, or voice-reference uploads in this entry.
