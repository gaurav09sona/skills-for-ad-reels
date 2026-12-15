# Ad video commands: cost, errors, limits, output

Every verb is `segmently ad-creative video <verb> <itemId> [flags]` unless noted. Flags: `--help` on the verb.
`--json` (an option of the `ad-creative` group) prints exactly one JSON document on stdout; notes and
progress go to stderr.

## Verbs by cost

| Verb | Cost | Changes | Notes |
|---|---|---|---|
| `show`, `takes`, `frames`, `cut`, `open`, `refs` (list), `formats` (no item id) | free | nothing | `show` has no frames: use `frames`; `takes --shot <n>` lists one shot's takes, and a Gemini Omni take shows its interaction id (`interactionId`, table column `interaction`) |
| `segmently ad-creative task show <taskId>` | free | nothing | the only way to read a running render; there is no task list |
| `create` (no item id) | free | new video | from a format (`--template`, alias `--format`), or a copy with `--from <itemId>` |
| `shots` (edit, `--delete`, `--insert-at` with prompts, `--move <n> --to <m>`) | free | plan | sends the revision it read; `--move` is alone and moves a shot (`video_move_invalid`); `--insert-at` takes `--idempotency-key <key>` (the retry key of the insert) and, in the same call (one request, one revision), `--start-from previous-end`, `--refs`, `--mode` and `--ref-frames` for the new shot; `--mode frames\|references\|text`, `--ref-frames none\|first\|first-last` (with `--mode references` or on a references shot), `--shot <n> --resolution <r\|default>` |
| `use-take`, `use-frame`, `archive`, `restore` | free | plan | nothing is deleted; `restore --removed-shot <id> --purge` deletes a removed shot for good |
| `add-frame`, `add-take`, `retry-import`, `recover-take` | free | plan | images png/jpg/webp ≤ 10 MB; clips mp4/mov/webm ≤ 2048 MB |
| `refs add | edit | archive | restore` | free | references | `refs add` takes an image, a voice (any audio file or an https link; `--media audio` for a link or a file whose name does not say) or a video clip, with `--part <in>-<out>` (a clip or a voice: the part a shot sends; the file is kept whole) or `--from-take <takeId> --shot <n> --what clip\|sound` (the clip or the sound of a take; nothing is uploaded); `refs` lists per reference the media type, the length, the part, the source (`take #2 of shot 1`, `upload`, `link`), the version and, for each shot that selects a clip or a voice, `sent as @video1` or `not sent · <reason>` (one free quote) |
| `refs part --ref <refId> --in <s> --out <s> \| --whole` | free | a clip's or a voice's part | `setReferencePart`: the server cuts the part once from the whole file and counts `version` up; `--whole` sends the whole file again; a part outside the file is `video_reference_part_invalid`; an image has no part |
| `refs replace --ref <refId> --file <file> \| --url <https>` | free | a reference's file, in place | an image, a clip or a voice (`--media audio` when the name does not say); a file of another kind is `video_reference_media_mismatch`; the id, name, role and shots stay, `version` counts up and any part is cleared |
| `rename --title <t> \| --title-file <path>` | free | the video's title | 1 to 80 characters; no plan revision change |
| `trim` / `cut-out --shot <i> --take <id> --from <s> --to <s> [--use]` | free: ffmpeg only, no model | a NEW take (a part kept / the rest joined) | the source stays; the new take is beside the others unless `--use`; the part is at least 0.5 s |
| `split --shot <i> --at <s>` | free | plan: two shots on the same take | the new shot follows the original |
| `settings` (`--model`, `--end-frame-anchor`, `--resolution <r>`, `--audio on\|off`), `live`, `shot model` (`--model` / `--clear`) | free | video settings | `live` is never refused; models: only ids from `ai models list` → `videoModels[]` |
| `export --item <id> [--out <file>]` | free | nothing | the plan as `segmently/video-plan@1` |
| `apply --file <f> --dry-run` / `--confirm` | free | plan | dry run sends nothing; confirm applies op by op, stops at the first refusal |
| `segmently ad-creative doctor --item <id>` / `--topic <id>` | free | nothing | seven steps and the next command; exit 1 while not ready |
| `segmently ad-creative topic export --topic <id>` | free | nothing | topic, angles, creatives with a plan summary (≤ 100) |
| `download` | free | a local file | `--force` overwrites; `--shot <index>` saves one clip; `--aspect` a crop |
| `segmently ad-creative task cancel <taskId>` | free | stops a video task | finished clips stay |
| `plan` | AI, cents; `--with-keyframes` adds one image per shot | plan | `--dry-run` quote, then `--confirm`. On an existing plan it keeps the shot grid (`--duration` is ignored), rewrites prompts and keeps clips |
| `keyframes` | AI, cents: one image (four with `--candidates 4` on a frame model that draws batches, e.g. Soul: one call) | a new frame, used at once (the first of a batch) | `--dry-run` quote, then `--confirm`; refused while a render runs: pick the frame later with `use-frame`; `--image-model <id>` (`ai models list --role video-frame`), `--style <id>`, `--seed <n>`, `--no-references` are sent only when typed |
| `frame-edit --shot <n> --frame <id> --change <t> --preserve <t>…` | AI, about $0.04 | a new frame, not used | `--dry-run` quote, then `--confirm`; pick it with `use-frame`; never retried on its own |
| `shots --insert-at` without prompts | AI, cents | plan | the new shot's prompts are written by AI |
| `render` | priced: `--dry-run` quote | takes, cut | `--confirm` + own `--idempotency-key` (SKILL.md, Rule 1); `--model` and `--resolution` for this render only; `--confirm-resubmit` after `video_outcome_unknown` |
| `edit --shot <i> --take <id> --model <id> [--operation instruction\|object-swap\|restyle\|motion-transfer] [--instruction <t>] [--ref <refId>…] [--preset <id>] [--resolution <r>] [--no-use]` | priced: `--dry-run` quote (billed seconds, often the source in plus the result out) | a new take; in use and re-stitched unless `--no-use` | `--confirm` + own `--idempotency-key` + `--wait`; the key is printed before the request; the model by `ai models list --role video-edit`; no `--confirm-resubmit` |
| `edit ... --from <s> --to <s>` | priced: `--dry-run` quote (`takeOp.part {scope, window}`: the window's seconds are billed) | a new take: only the part is replaced | as `edit`; `--compare` takes the part too; `extend` takes none |
| `reshoot --shot <i> --take <id> --model <shotModelId> --from <s> --to <s> [--instruction <t>] [--resolution <r>] [--no-use]` | priced: `--dry-run` quote | a new take: the part made again in frames mode, spliced back | `--confirm` + own `--idempotency-key` + `--wait`; takes no `--ref`, `--operation`, `--preset`, `--say`, `--compare` |
| `extend --shot <i> --take <id> --model <id> --seconds <n> [--instruction <t>] [--ref <refId>…] [--resolution <r>] [--no-use]` | priced: `--dry-run` quote (with `--ref` it counts the images: `takeOp.referenceCount`) | a new take = the source followed by the added seconds | as `edit`; the model by `ai models list --role video-extend`; Seedance needs an instruction; `--ref` (repeatable, library images only, never the shot's own references) is for what the added seconds must show and the end of the take does not; a model whose `takeOp.inputs.images` is 0 refuses it |
| `collect-take --shot <i> [--take <id>] [--idempotency-key <k>] [--no-wait]` | free: reads the provider's result by the stored request id, submits nothing | a new take (collected), or closes the failed one | no quote, no `--confirm`; waits by default; still rendering exits 0 ("collect again in about 2 minutes"); needs the project's own Higgsfield or OpenRouter key; `--take` is the way to a take a later render replaced |
| `add-take --shot <i> --file <clip> --resolves-outcome` | free | plan | also closes the shot's unconfirmed render with the clip you already have |
| `edit` / `extend` with `--compare` | free: one quote, nothing runs | nothing | prices every listed model of the operation for the take, cheapest first; no `--model`, `--confirm`, `--dry-run`, `--idempotency-key`, `--no-use`, `--wait`; a restyle needs `--preset`; `--json` prints `takeOpCompare` |
| `upscale --shot <i> --resolution 1080p\|4k [--take <id>] [--model omni\|flux] [--creative]` | priced: `--dry-run` quote (`upscale {...}`) | a new take at the higher resolution, in use unless `--no-use` | `--confirm` + own `--idempotency-key`; takes no instruction, `--ref` or `--compare`; Flux is switched off until its live check |
| `lipsync --shot <i> --voice <refId\|file> \| --say <text> [--take <id> [--rerender]] [--model <id>]` | priced: `--dry-run` quote (`lipSync {...}`) | a NEW take of a person speaking | `--confirm` + own key; no consent flag (owner 2026-10-31); mouth-only on an existing take is refused (`lipsync_provider_unavailable`) |
| `models [--role <r>] [--json]`, `modes <modelId> [--json]` (no item id) | free | nothing | every capability of every catalog video model, and the flag that reaches it |
| `ai models list --role video-edit \| video-extend \| video-frame`, `ai models show <modelId>`, `ai models styles <modelId>` | free | nothing | the models of a role; one model's entry (a restyle model also lists `presets[]` with the project's Higgsfield key); the styles of a frame model (Soul) |

## Exit codes

- `0`: done. A `render --dry-run` also exits 0 when `capViolations` is not empty.
- `2`: the CLI refused before sending anything. Nothing changed.
- `1`: a server answer, a failed `--wait`, a timeout. Read the state before you retry.

## Error codes and the next step

Refused by the CLI (exit 2):

| Code | Meaning | Next |
|---|---|---|
| `auth_required` | not logged in | ask the customer to run `segmently auth login` |
| `invalid_arguments` | a flag is wrong | fix the flag (`--help`) |
| `no_video_plan` | the creative has no plan | `video plan` (AI) or, for a video without a topic, `video create` |
| `not_a_video_creative` | the item is an image creative | pick a video creative |
| `shot_not_found`, `take_not_found`, `frame_not_found`, `removed_shot_not_found` | an id or index does not exist | `video show` / `takes` / `frames`; remember `--shot` starts at 0 |
| `live_sync_off` | the app owns the video | ask before `video live <itemId> on` (SKILL.md, live sync) |
| `confirmation_required` | a paid verb without `--confirm` | quote, a yes, then `--confirm` |
| `quote_refused` | the server would not price it | read the reason; fix the plan |
| `chain_shot_owns_no_frame` | a chain shot: its first frame is the previous shot's last frame, so it has no frame of its own | change the previous shot instead |
| `no_cut` | nothing is stitched yet | render the shots first |
| `file_exists` | the download target exists | another `--out`, or `--force` if the customer agrees |
| `file_not_found`, `file_too_large` | a local file problem | check the path and the size limits |
| `cancel_unsupported` | the task is not a video task | nothing to cancel |

Server answers (exit 1):

| Code | Meaning | Next |
|---|---|---|
| `video_plan_revision_conflict` | the plan changed since the read | `video show`, check the shot, apply once more |
| `video_render_in_progress` | a render is running | `task show`; wait or `task cancel` |
| `video_nothing_to_render` | `--missing` found no shot without a clip | nothing to do, or `--shot <index>` for a new take |
| `video_cap_exceeded` | a cap is violated (each one listed) | fix the plan; see Limits |
| `video_shot_history_full` | the shot keeps 20 takes and 20 frames, archived ones included (index is 0-based) | reuse what exists, or copy the video with `video create --from <itemId>` (no takes are copied) |
| `video_model_duration_not_supported` | the length is not one the model makes | a length from `video formats` |
| `video_previous_end_frame_missing` | the first shot cannot start from a previous end frame | `--start-from own` |
| `image_request_too_large` (exit 1) | a frame draw's reference images and prompt would go over Google's 20 MB limit; nothing was sent or charged | remove a reference or use smaller images |
| `video_aspect_not_allowed` | the aspect is not allowed for this format | `video formats` |
| `video_model_unpriced` | the model has no price | another `--model` |
| `video_model_unknown`, `video_model_unavailable` | the id is not listed or not available here | an id from `ai models list` → `videoModels[]` |
| `video_provider_key_missing`, `video_provider_key_unavailable` | the project has no key for that provider | tell the customer; pick a model whose provider has a key |
| `video_outcome_unknown` | the server cannot tell whether the provider rendered (and charged) | read `video takes`; `video collect-take` (free); `add-take --resolves-outcome`; only with a new yes: `render --shot <i> --confirm --confirm-resubmit` |
| `video_render_mode_not_supported` | the model cannot render this shot's mode, or the frame choice or text-only shot beside it (`details.reason`: `not_in_profile`, `frames_with_references_not_supported`, `text_only_not_supported`; `allowed` lists what it takes) | `video shots --mode frames`, another `--ref-frames`, or another model |
| `video_resolution_not_supported` | the model does not list that resolution (`details.allowed` lists them) | one of `allowed`, or another model |
| `video_omni_video_inputs_disabled` | a Gemini Omni edit or extend of a take Omni did not make here; uploaded video is switched off | edit or extend an Omni take, or another model |
| `omni_interaction_not_continuable` (409, `details.reason` `made_before_omni_fix`) | the Omni take was made before the Omni fix of 2026-11-02 (it was created in the background, and Google cannot continue such an interaction); the server says «This take was made before the Omni fix of 2026-11-02; re-render the shot to continue it.» | nothing was charged; with the video inputs on an edit or upscale sends the clip by itself (the quote says so), so this answer comes only for an extend, a spoken line, or the inputs off: re-render the shot, then edit, extend or upscale the new take |
| `video_references_invalid` | a voice reference with sound off, or `shots --refs` holding a voice on a shot whose model takes none (the sentence names the models that do) | `video settings --audio on`, or archive the voice reference; or change the shot's model |
| `video_plan_op_invalid` | a plan change broke its own shape (`--ref-frames` beside a frames shot, a text-only shot beside references) | fix the flag |
| `video_references_over_limit`, `video_reference_image_too_small` | too many references for the model, or an image under its `minSidePx` | archive one; a larger image |
| `video_prompt_too_long` (also a quote cap violation) | the compiled prompt is over a documented `maxChars` (Kling 3.0 and O3: 2,500) | shorten the motion prompt or the instructions |
| `video_frame_edit_source_missing` | the frame to edit does not exist on that shot | `video frames --shot <i>` |
| `video_take_op_invalid` | the edit or extend breaks a model rule: an instruction too long, too many reference images or a model that takes none, a `--ref` id that is not in the video's library or is archived, a restyle preset missing or not on the model's list, a length off the model's step | read the sentence; fix the flag; `video refs <itemId>` lists the ids |
| `video_edit_source_out_of_range` | the take is shorter or longer than the model takes, or too small a picture for an object swap | another take or model: `ai models list --role video-edit` → `takeOp.source` |
| `video_extend_too_long` | the added seconds are not a length the model makes, or source plus added is over its total | other seconds, or another model (`takeOp.maxTotalSec`) |
| `video_edit_instruction_missing` | the model needs an instruction | `--instruction "..."` |
| `video_take_not_editable`, `video_take_archived`, `video_take_not_on_shot`, `video_take_source_missing` | the take has no finished clip, is archived, is not on that shot, or its clip is no longer stored | `video takes`; `video restore`; another take |
| `video_model_role_mismatch` | an edit model asked to extend (or the reverse), or either named as a shot model | `ai models list --role video-edit` or `video-extend` |
| `video_take_not_collectable` | `collect-take` was refused before any task (`details.reason`: `not_unknown`, `no_operation_id`, `provider_not_supported`, `model_unknown`) | read the sentence; `add-take --resolves-outcome` with a clip you have; the resubmit only as the last way |
| `video_collect_invalid` | a malformed collect (the CLI sends none) | report it |
| `collect_unsupported_by_server` | the builder predates `collect-take`: it would render the shot (exit 1, nothing sent) | another environment or a newer builder |
| `take_op_compare_unsupported_by_server` | the builder predates `--compare` | another environment or a newer builder |
| `video_reference_audio_invalid` | a voice file or link refused (`details.reason`: `media_type`, `link_not_supported` (an asset that is no file of the project, or a link the fetch guard refused: the answer says why), `role`, `too_large` (over Cloud Storage's 5 TiB per-file maximum, or a voice that decodes to more than a WAV file holds: 2 GiB of sound), `not_audio`, `format`, `too_short` (no sound at all)) | any audio file with sound (no length limit in the library: the model's seconds are checked when a shot is quoted; no shortest length), role `voice` or `other`; any layout and rate is taken (stored as 48 kHz stereo at most); `not_audio` = no audio stream, `format` = the bytes could not be decoded; `too_large` = export it compressed (m4a, mp3) or shorter; `--kind` is one of product, character, style, location, other (there is no kind `voice`) |
| `video_reference_audio_unsendable` | a render refused before spend: the voices a shot sends add up to more than the model's documented total (`total_too_long`); a voice a shot cannot send is not refused, it is «not sent» with a reason (`video refs`) | a part of a voice (`video refs part`), or fewer voices |
| `video_reference_clips_too_large` | a render refused before spend: the WHOLE clips a shot sends add up to more than 128 MiB (what one render holds in memory; our bound, not a provider's). A clip with a part sends the part, never this | `video refs part` (or `refs add --part`) on the clip, or a smaller clip |
| `video_reference_part_invalid`, `video_reference_origin_invalid` | `refs part` or `refs add --part` on an image (`details.reason` `image`) or with a part that is not longer than 0 s, lies outside the file, or cannot be cut from this clip (`range`: its converted part would pass our conversion bound, or its picture is over 3840 x 2160 or needs more than 160 MB of memory to re-encode, which the answer says); `--from-take` naming a shot or a take that is not this video's, or a file beside it | a part inside the file (`video refs` shows its length); another take; no `--file` beside `--from-take` |
| `lipsync_model_not_supported`, `lipsync_no_person_image`, `lipsync_voice_too_long`, `lipsync_voice_invalid`, `lipsync_provider_unavailable` | a lip-sync refused before spend: a model that cannot do that kind (the answer names the ones that can), no person image, a voice longer than the model's clip, not a voice of the library, mouth-only on an existing take | another model; add an identity reference (a `--say` with no first frame speaks through the shot's identity reference on a model that renders from references) or draw the first frame; a shorter voice; `--rerender` |
| `video_shot_grid_not_allowed`, `create_shots_unsupported_by_server` | `video create --shots` named a grid the model cannot make, or the builder predates the flags (the CLI names the video it made) | other `--shots` / `--duration-per-shot`; a newer builder, and do not run the create again |
| `take_op_unsupported_by_server` | the quote has no take-op line: this builder predates edit and extend (nothing was charged) | another environment or a newer builder |
| `take_op_references_unsupported_by_server` | an extend with `--ref` whose quote does not count the images (no `takeOp.referenceCount`): this builder ignores them; `--dry-run` only warns, `--confirm` is refused (nothing was charged) | another environment or a newer builder |
| `video_frame_model_unknown`, `video_frame_model_references_unsupported`, `video_frame_model_edit_unsupported`, `video_frame_model_anchor_unsupported` | the frame model is not listed, or cannot take this shot's references, a frame edit or an end frame | `ai models list --role video-frame`; `--no-references`; another model |
| `video_frame_style_invalid`, `video_frame_candidates_invalid`, `video_frame_seed_invalid` | a style, batch size or seed the model does not take | `ai models styles <modelId>`; 1 or 4 pictures; a seed of 1 to 1,000,000 |
| `higgsfield_styles_unavailable` | the styles list could not be read just now | the same command in a moment |
| `frame_options_unsupported_by_server`, `styles_unavailable_by_server` | an older builder ignores the frame options or the styles read | another environment or a newer builder |
| `image_model_frame_only` | a frame-only model (Soul) was named where no frame is drawn | use it only with `video keyframes` |
| `video_move_invalid` | `--move` / `--to` is not a shot position of the video, or they are equal | `video show`; positions count from 0 |
| `video_title_invalid` | the title is empty or over 80 characters | a shorter title |
| `video_insert_key_invalid` | the `--idempotency-key` of an insert is blank or over 128 characters | a key of 1 to 128 characters |
| `video_reference_media_mismatch`, `video_manual_media_invalid` | `refs replace` with a file of another media type than the reference (a picture for a clip, a clip for a voice), or a file the server cannot read (or an image over 10 MB), or a clip that has to be converted to mp4 whose picture is over 3840 x 2160 or needs more than 160 MB of memory to convert (the answer says which) | a file of the reference's own kind; another file; for a clip to convert: an H.264 mp4, or an export at 1080p or smaller |
| `video_part_invalid` | a part (`trim`, `cut-out`, `edit --from/--to`, `reshoot`) outside the take, under 0.5 s, or a cut-out of the whole take | `video takes` for its length; another part |
| `video_split_invalid` | the split point is at 0, at the end, outside the shot or leaves under 0.05 s | another `--at` |
| `take_op_scope_unsupported_by_server`, `take_op_reshoot_unsupported_by_server` | the quote of a part edit has no `takeOp.part`, or a reshoot has no take-op line: this builder predates them; `--dry-run` only warns, `--confirm` is refused (nothing was charged) | another environment or a newer builder |
| `video_change_order_mismatch`, `video_change_shot_has_records` | an apply or shot change conflicts with the plan | export again and redo the edit |
| `quote_refused` (exit 2) | a confirmed paid verb whose quote has a cap violation or skips a shot | fix the plan; nothing was spent |
| `feature_unavailable` (exit 2) | the builder lacks the feature (`segmently capabilities --json`) | another environment or a newer builder |
| `video_item_too_large` | the video's document would pass 900 KB (the only size bound of ours: a very long text, a plan of very many shots, or a history that is full); the sentence names which | shorten the text or plan fewer shots; for history `restore --removed-shot <id> --purge` for removed shots |
| `video_media_import_failed` | a URL import failed; the record is kept | the exact `retry-import` command in the message; do not add it again |
| `shot_clip_missing`, `video_cut_missing` | no clip to save | render or pick a take first |
| `quote_unavailable` | no quote right now | try the dry run again later; never `--confirm` without one |
| `video_export_busy`, `video_export_interrupted` | a stitch or export is busy | run the same command again in a moment |
| `request_timeout` | the server may still finish it | read the state (SKILL.md, Rule 3) before any retry |
| `download_timeout` | the download took too long | `--timeout-ms` |
| `api_error` "AI usage is blocked by quota or credits" / "Subscription capability required" | billing blocks AI on this project | tell the customer; do not retry |

Warnings (in the quote or on stderr): `video_item_large` (the video is close to its size limit), `video_prompt_long` (the prompt is longer than the model is known to take, an estimate no provider documents: Seedance 2.5 4,000, Kling 4.0 2,500; it is sent and may be cut),
`video_model_rerouted` (the chosen model is retired; another one renders), stale end frames (below).

## Limits

| Limit | Value |
|---|---|
| Shots per video | no limit of ours; the video model's shot lengths and the 900 KB size of the video's document bound it |
| Video length | no limit of ours (the sum of the shot lengths) |
| Shot lengths | per model: `ai models list --json` → `videoModels[].durationsSec` (Omni 4, 6, 8, 10; Seedance 4–30; Kling 3.0 3–15). A format's `lengthsSec` is the whole video's starting length; a shot can then be retimed to any length its model makes |
| Edit or extend a take | per model: `ai models list --role video-edit` or `video-extend --json` → `takeOp.source` (the take's length), `takeOp.maxTotalSec`, `durationsSec` (the seconds an extend adds), `takeOp.inputs`, `takeOp.instruction`. Seedance 2.5: a source up to 30 s (a take under 4 s is accepted and billed as 4 s, an estimate until the bill probe), an extend adds 4–30 s, no total limit of ours |
| Takes and frames kept per shot | 20 each, archived ones included |
| References | no limit of ours on the library, a name, a description or a chip; a frame draw sends as many as the frame model takes (`references.image.max`, 14 with the previous frame and style references); per model `roles`, `minSidePx` |
| Prompt length | per model `promptDialect.maxChars` on the compiled text. A documented value (Kling 3.0 and O3, 2,500) refuses (`video_prompt_too_long`); an estimate (Seedance 2.5 4,000, Kling 4.0 2,500) only warns (`video_prompt_long`) and the request is sent |
| Files | images png/jpg/webp ≤ 10 MB; reference clips and voices ≤ 5 TiB (Cloud Storage's per-file maximum); a manual take clip (`add-take --file`) mp4/mov/webm ≤ 2048 MB |

`segmently ai models list --json` → `videoModels[]`: per model `durationsSec`, `aspects`, `resolutions`,
`modes {supported, incompatible, defaultRenderMode}`, `references`, `audio`, `promptDialect`, `usdPerSecond`,
`priceSource`. `--role video-shot | video-edit | video-extend | video-frame` lists the models of that role (without
it `videoModels[]` holds the shot models; frame models are in `frameModels[]`). An edit or extend entry adds `takeOp`
(`operation`, `source {minSec, maxSec}`, `inputs {images, imagesMin, presets}`, `outputLength`, `maxTotalSec`,
`instruction {required, maxChars}`) and `priceBasis` (which seconds `usdPerSecond` multiplies); a frame entry adds
`frameOps` (`edit`, `anchor`, `candidates`, `styles`) and `usdPerImage`. A model that is switched off for now is not
listed. A model without the video's aspect renders 9:16 and crops (the quote's `aspect.note`).

## End frames and chains

- `video shots --start-from previous-end`: the shot starts from the previous shot's end frame in use and
  follows it when it changes. The first shot cannot. A previous shot that renders from references (or text) sends
  no end frame of its own: its active take's LAST FRAME is stored as THIS shot's own first frame (a copy taken now,
  one commit on this shot; the answer says so with a note, and the previous shot is not touched). The link is gone
  then (the shot starts from its own first frame), and the frame reads "first frame out of date" once the previous
  shot's take in use is another take. A frames shot still needs its own end frame, and so does a references shot with
  `--ref-frames first-last`.
- `video keyframes --role last` draws a shot's end frame from its first frame.
- A stale end frame was drawn on another first frame than the one the render starts from. By default the
  render keeps it and the quote warns; `--redraw-stale-end-frames` (or `video settings --end-frame-anchor
  redraw`) redraws it, priced in the quote.

## Output fields

`video show --json`: `itemId`, `status`, `planRevision`, `targetDurationSec`, `totalDurationSec`,
`liveSync {mode, changedAt, changedBy}`, `model`, `aspectRatio`, `outputAspect`, `fit`, `framePolicy`,
`endFrameAnchorRule`, `references[]` (with `role`, `controls`, `excludes`, `priority`), `shots[]` (each with
`index`, `revision`, `model`, `renderMode`, `effectiveRenderMode`, `activeFrameId`, `activeEndFrameId`,
prompts, `instructions`, length, `takes[]` with `status`, `error`, `billable`, `costEstimateUsd`,
`lastRenderAttempt`, `takeDayCount`), `removedShots[]`, `cut {status, videoUrl, posterUrl, durationSec}`,
`links`. Beats, dialogue and audio intent are only in `video export`.

`render --dry-run --json`: `{dryRun: true, quote: {model, label: "list estimate", pricePerSecondUsd,
shots[{index, durationSec, costUsd, model, provider, payer, keySource}], videoSeconds, videoCostUsd,
keyframes{count, unitUsd, costUsd}, providers[], totalUsd, perShot[], perProvider[], total{usd}, priceSource,
caps, capViolations[{code, message, segmentIndex}], killSwitch, wouldCallVideoProvider, aspect{outputAspect,
renderAspectRatio, note}, warnings[], keySource}}`. Prices are USD list estimates; with a cap violation the
line price may use a length the shot does not have: fix the violation first.

`edit` / `extend --dry-run --json`: `{dryRun: true, quote}` with the quote above, one `shots[]` row on the edit
model whose `durationSec` is the billed seconds, no frames (`keyframes.count` 0), and `takeOp {shot, kind, modelId,
billedSeconds, resultSeconds, usd, priceBasis, referenceCount?}` (`referenceCount`: the reference images the op sends, only when there are any). The stderr line reads `edit shot 0: 10s billed (input+output), 5s
result, $2.77` (`..., 5s result, 2 reference images, $2.77` with references). A quote with no `takeOp` line is refused (`take_op_unsupported_by_server`).

A part edit's quote (`edit ... --from --to`) and a reshoot's carry `takeOp.part {scope {fromSec, toSec}, window {fromSec, toSec}, seams}`; `billedSeconds` and `resultSeconds` are the window's. The stderr line reads `edit shot 0: 3s billed (input+output), 3s result, part 1-3s of the take (the model gets 0.5-3.5s), $1.20`. `trim` and `cut-out` answer the new `take`; `split` answers `split {shotId, newShotId, atSec}`; `refs replace` and `refs part` answer the `reference` with its new `version` (and its `part`); `refs` answers each reference with `part {inSec, outSec, text}`, `source`, `version` and `sends [{shot, sent, handle?, reason?, takers?, text}]`; `rename` answers the stored `title`.

Started tasks (`plan`, `render`, `edit`, `extend`, `reshoot`): stderr prints `started task <taskId>`; a replayed key prints
`note: replayed: ... no second render was started`. `edit` and `extend` print their `--idempotency-key` on stderr
BEFORE the request, and the JSON result carries `taskId` and `idempotencyKey`.

## Environment and project

Environment: `--env`, else `SEGMENTLY_ENV`, else the configured default, else prod. Project: `-p` /
`--project`, else `SEGMENTLY_PROJECT`, else the configured default.
