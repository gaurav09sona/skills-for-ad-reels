---
name: segmently-cli-ad-video-guide
description: "Use when a Segmently ad creative video is planned, edited, rendered, fixed or downloaded through the CLI (`segmently ad-creative video ...`): shots, prompts, shot lengths, reference images, first or end frames, takes, render quotes and paid renders, the stitched cut, live sync with the app, a render that timed out or died (and collecting its result), a revision conflict, a take/frame limit, comparing edit models, upscaling a take, a person speaking a voice or a line (lip-sync), or what a model can do; also moving, renaming, trimming, cutting out or splitting shots and takes, swapping a reference image, editing or re-shooting only a part of a take. Also when the Segmently Launch Assistant names segmently-cli-ad-video-guide."
---

# Segmently CLI Ad Video Guide

The video of an ad creative is a plan of shots. Each shot has prompts, a length, a first frame (and an
optional end frame) and takes: rendered clips, one of them in use. The cut stitches the takes in use. This
skill drives that loop through the public Segmently CLI. `--help` on every verb lists its flags; this skill
holds the rules and facts the help text does not.

Topics, angles and image creatives: `segmently-cli-ad-creative-guide` (`segmently ad-creative topic | angles |
creatives`).

## Before the first command

1. `segmently ad-creative video --help`. If a verb named here is missing, update the CLI
   (`npm install -g @segmently/cli`).
2. `segmently auth status`. On `auth_required` (exit 2) ask the customer to run `segmently auth login`.
   Ad-creative commands use the user login only. Never print tokens.
3. Project and environment: `-p <projectId>` or the saved default; `--env` (default: prod).
4. The creative's item id: `segmently ad-creative creatives list <topicId>`, the app URL (`?item=`), or the
   output of `video create`. Videos made with `video create` never appear in `creatives list`: keep the id.

## Where it stands: doctor

`segmently ad-creative doctor --item <itemId>` (or `--topic <topicId>`) reads only and prints seven steps
(topic, angles, video, shots, frames, render, cut) with the exact next command; a paid step is printed in its
`--dry-run` form. It exits 1 while the video is not ready: that is a status, not an error. Start here when you
pick up a video, and run it again after each stage.

## Rule 1 — Money: quote, a yes to that amount, then confirm

Every paid verb prints its quote and refuses without `--confirm` (exit 2 `confirmation_required`):
`video render`, `video edit`, `video extend`, `video reshoot`, `video upscale`, `video lipsync`, `video plan`, `video keyframes`,
`video frame-edit` (and `angles generate`, `creatives generate` in the creative guide). Free reads, no `--confirm`:
`video collect-take`, `video edit|extend --compare`, `video models`, `video modes`. Every render goes through these steps, in this
order (`video edit`, `video extend` and `video reshoot` take the same steps on their own quote: "Edit or extend a finished take", "A part of a take"):

1. `segmently ad-creative video render <itemId> (--shot <index> | --missing) --dry-run`
2. Read `totalUsd`, `shots[]`, `model`, `warnings[]` and `capViolations[]`. A dry run exits 0 even when a cap
   is violated: a non-empty `capViolations` stops the render until the plan is fixed.
3. Send the customer one line: what renders, the model, the total, the warnings. Ask yes or no.
4. Only after a yes that follows that number: the same command with `--confirm`, your own
   `--idempotency-key <key>` (8–128 characters of `A-Z a-z 0-9 : . _ -`, for example `itm123-shot1-r2`)
   and `--wait`. Note the key and the task id: they are the only safe way back after a failure (Rule 3).
5. Read back: `video takes <itemId>` (each take's `status` and `error`), then `video cut <itemId>`. Read the
   take even when `--wait` exited 0: a task that ended in `error` can still exit 0 today.

A pre-approval counts only when it names a limit ("up to $5") and the quote is inside it with no cap
violation and no warning that changes what renders. Nothing else approves an amount the customer has not
seen:

| Thought | Reality |
|---|---|
| "They said: don't bother me with quotes, just do it." | They have not seen a number. Send the one-line quote; wait for yes. |
| "I read the quote myself and it matches the scope." | Matching scope is not consent to spend. |
| "We are in a rush." | The quote is one line and one word back. It is never skipped. |
| "They already paid for this render; I'm just running it again." | A new key starts a new paid render. Rule 3 first. |
| "The dry run exited 0." | Read `capViolations`; exit 0 does not mean the render can run. |

The cents verbs follow the same steps: `--dry-run` prints `{ perShot, perProvider, total, priceSource }`
(`video plan`'s storyboard call is counted, not priced, so its total can read 0; each image is about $0.04).
List them in the plan you show the customer and get one yes for that plan. A confirmed run whose quote lists a
cap violation, or skips a shot (a `references`-mode shot has no frame to draw), exits 2 `quote_refused` and
spends nothing. Never repeat a paid verb in a loop: one paid call per approved step.

The quote does not show the final text the model gets: the server compiles the motion prompt, the
instructions and the references in the model's dialect at render time, and `compiledPrompt` in
`video show --json` / `video export` stays empty until then. Keep the motion prompt well under the model's
`promptDialect.maxChars` so the compiled text fits: over a documented value (Kling 3.0 and O3, 2,500) it is refused (`video_prompt_too_long`); over an estimate (Seedance 4000, Kling 4.0 2,500) it is sent with a `video_prompt_long` warning and may be cut.

## Rule 2 — Shot numbers: people count from 1, `--shot` from 0

The app, the customer and most server messages call the first shot "shot 1". The flags `--shot` and
`--insert-at` take the shot's `index` from `video show`, which starts at 0. The customer's "shot 2" is
`--shot 1`.

Before any write to a shot: read `video show`, find the shot by its content (role, prompts), and name both
forms to the customer: "shot 2 (`--shot 1`)". One server message prints the 0-based index:
`video_shot_history_full`.

## Rule 3 — An unknown outcome is read before any retry

A render whose command died (network drop, `request_timeout`, or a `--wait` timeout saying "outcome
ambiguous") may still be running, or may have finished.

1. Find the task id: stderr prints `started task <taskId>` right after the start; the JSON result has it too.
2. `segmently ad-creative task show <taskId>`, then `segmently ad-creative video takes <itemId>`.
3. Then, by what you read:
   - still running: wait and read again; `task cancel <taskId>` only if the customer asks (finished clips stay);
   - finished: nothing to buy; continue with `video cut` and `video download`;
   - a take whose media is `lost`: `video recover-take <itemId> --shot <index> --take <takeId>` (free);
   - failed, nothing running, the shot still missing: a new render is a new purchase. New dry run, new yes,
     new key.
4. Replaying the same command with the same `--idempotency-key` is safe. While that request is the item's
   latest render, the server returns the first task (`replayed: true`, "no second render was started") and
   charges nothing. A new key, or no key, starts and charges a new render.

`video_render_in_progress` means a render is already running: wait for it or cancel it; do not start another.

`video show --json` → each shot's `lastRenderAttempt` (state, attempt id, time) says what the server knows.
`video_outcome_unknown` (exit 1) means the server cannot tell whether the provider rendered (and charged). The
order is: read the takes; collect the result for free (next section); add the clip the customer already has with
`add-take --resolves-outcome` (free); only when the shot is still missing and the customer accepts a possible
second charge, run `video render <itemId> --shot <index> --confirm --confirm-resubmit` after a new quote and a new
yes.

## Collect a render the provider never confirmed

A render that ended with an unknown outcome stored the provider's request id. Reading its result costs nothing:
`segmently ad-creative video collect-take <itemId> --shot <index> [--take <takeId>]` (no quote, no `--confirm`).
The server also tries on its own every 5 minutes for 2 hours on a project's own Higgsfield or OpenRouter key; `video
takes` says where that stands in one line per take.

- Outcomes it prints: `collected` (the clip is a new take of the shot), still rendering (exit 0, "collect again in
  about 2 minutes"), the provider confirmed the render failed (nothing was charged, the take is closed), could not
  read the provider's answer (nothing changed; retry later), the project's provider key was refused (fix the key,
  then collect again), or the clip was ready but could not be downloaded (a billed failure; a second collect finds
  nothing).
- It also collects a PAID result that never became a take: the provider finished and billed the render, but the
  clip could not be fetched, stored or given its audio (the take is marked `paidResultUncollected`). Free; the cost
  is not counted again. A shot stuck "running" after the provider finished first ends on its own (the server
  resumes it with a status read and fetch only); collect it once it has ended with such a take.
- Without `--take` it collects the take of the shot's last render. A take a LATER render replaced is not the default
  target (its late clip would replace the clip the customer has): the sentence says so and names
  `collect-take --take <takeId>`, which still collects it.
- Not collectable (`video_take_not_collectable`, `details.reason`): `not_unknown`, `no_operation_id` (the provider
  never gave a request id: look at its console), `provider_not_supported` (a render on Segmently's key, e.g. Google),
  `model_unknown`. Then: add the clip with `add-take --resolves-outcome` if the customer has it, and the paid
  resubmit only as the last way.
- `task show <taskId>` prints `provider request: <provider> <id> (shot N (--shot n), <state>)` so the clip can be found
  in the provider's console. Steps: `references/workflows.md`, workflow 9.

## Who edits the video: live sync

`video show` → `liveSync.mode`:

- `cli`: the CLI edits; the app canvas is read-only, and an edit someone is making in the app is lost.
- `app`: the app edits; every CLI write, `render --confirm` included, is refused with `live_sync_off` (exit 2).
- no mode (videos of a topic): both sides can edit.

Reads, `render --dry-run` and `download` work in every mode, and `video live` itself always works.
`live_sync_off` is not a reason to flip the switch: ask first, because a person editing in the app loses
their unsaved change when it turns on. When the CLI work is done, offer `video live <itemId> off` so the app
can edit again. Videos made with `video create` start in mode `cli`.

## Writes and readback

- Write verbs send the plan revision they just read; there is no revision flag. On
  `video_plan_revision_conflict`: `video show` again, check that the shot is still the one meant (indexes
  shift after an insert or a delete), apply once more.
- Exit 2: the CLI refused before sending anything, so nothing changed. Exit 1: a server answer or a failed
  wait; read the state before you assume anything.
- Read back after every write: `video show` (plan), `video frames` (frames; `show` has none), `video takes`,
  `video cut`. A `shots` call that fails part-way prints `note: ... was applied before the failure`.
- `shots --instruction` (`mustHave`, `should`, `niceToHave`, `forbidden`) is compiled into the frame and video
  requests in the model's dialect.
- `video show --json` has the plan and shot revisions, models, render modes, active frames and the last render
  attempt, but not the beats, dialogue or audio intent: read those in `video export`.

## Model and render mode

- The model resolves shot → video → project → platform. Set it with `video create --model`, `video settings
  --model` (the whole video), `video shot model <itemId> --shot <n> --model <id> | --clear`, or once with
  `render --model`. `segmently ai models list --json` → `videoModels[]` gives each model's lengths, aspects,
  modes and their exclusions, reference limits and roles, prompt dialect and `usdPerSecond`; use only listed ids.
  The list is by role: without `--role` `videoModels[]` holds the shot models; `--role video-edit`, `video-extend`
  and `video-frame` list the models for editing a take, extending a take and drawing frames.
- A shot renders in `frames` mode (the model gets its first frame, end frame and motion prompt) or `references`
  mode (the model gets the shot's reference images and no frame is drawn). Set it with `video shots --mode`.
  Check the model's `modes.defaultRenderMode`: a model whose default is `references` (Seedance) renders a shot
  from references unless you set `--mode frames`; `effectiveRenderMode` in `video show --json` is what will run.
- Inside a mode: `video shots --shot <n> --mode references --ref-frames none|first|first-last` also sends the shot's
  first (and last) frame beside the references (a model that takes the first frame only as a hint says so in the quote:
  `video_first_frame_hint`); `--mode text` is a frames shot with no frame at all, from the prompt alone. A model that
  cannot do the choice refuses it with `video_render_mode_not_supported` and the choices it takes (`reason`, `allowed`).
  `--mode references` on a shot that already stores frames beside its references keeps them; clear them with `--ref-frames none`.
  Prompt handles: Gemini Omni counts from 0 (`<IMAGE_REF_0>` is the first reference, `<VIDEO_REF_0>` the first clip);
  Seedance and Kling count from 1 (`@image1`, `@image_1`); `video models` / `video modes` say "n counts from".
  `--mode references` with no reference selected renders from frames: `video shots` and the quote warn
  `video_references_mode_no_references`; select references with `--refs`.
  A shot that continues from the previous clip (`chain`) cannot take the first frame as a hint (Seedance): the quote refuses it.
  Seedance + references + an EXACT frame is refused (its reference endpoint ignores a frame): on Higgsfield the first frame
  goes only as an approximate hint (`video shots <itemId> --shot <n> --mode references --ref-frames first`), first-last is
  refused; Seedance on OpenRouter takes references or frames, not both. The refusal names the command.
  `ad-creative doctor` counts the frames a references shot stores and none for a text-only shot.
  `video show --json` prints `referenceFrames`, `textOnly` and `resolution` for a shot that has them.
- Resolution: `video render|edit|extend --resolution 360p|480p|720p|1080p|4k` for one request,
  `video shots --shot <n> --resolution <r>` for one shot (`default` clears it), `video settings --resolution <r>` for the
  whole video; the order is request, shot, video, then 720p. A model that does not list it refuses with
  `video_resolution_not_supported` and `details.allowed`. Sound: `video settings --audio on|off`; Gemini Omni and Kling 4.0
  always render with sound and the quote says so (`video_audio_always_on`).
- References: `video refs add|edit --role identity|product|location|style|wardrobe|motion|voice|other`,
  `--uses a,b`, `--not c`, `--priority n` (1 is sent first). In `frames` mode they steer the drawing of frames;
  in `references` mode they are what the video model sees. The export names `--uses`/`--not` `controls` /
  `excludes`; `video refs` → `usedInShots` counts shots from 1.
- A model may refuse what it sees: Seedance 2.5 on OpenRouter refuses any image that looks like a real person,
  including the first frame in `frames` mode (take `error`, not billed). For a photoreal person pick another
  listed model (Omni, Kling, Higgsfield Seedance), retime to its lengths, quote again.
- A model may not render the video's aspect: the quote's `aspect.note` says so ("rendered at 9:16 and cropped to
  3:4"); check that the frames survive the crop.

## Many fields at once: export and apply

`video export --item <itemId> --out plan.json` writes the whole plan as `segmently/video-plan@1`. Edit the
file (per shot: `durationSec`, `model`, `renderMode`, `startFrom`, `intent.*`, `instructions`,
`referenceIds`, `beats`, `dialogue`, `audioIntent`; reference fields; `video.model`), then
`video apply --file plan.json --dry-run` (lists the changed fields and the ops, sends nothing) and
`video apply --file plan.json --confirm` (one op at a time on the file's revision, stops at the first refusal,
reports every op). The format is closed: a typo is refused with its JSON pointer. `apply` edits existing shots
and references only: add references, frames and shots with their own verbs, then export again. There is no undo:
export again to see the state. Read back with `video show` after `--confirm`.

## Reorder, rename, trim, split: the canvas edits, free

Every edit the app canvas makes has a verb. All are free (no model, no `--confirm`), send the plan revision they
read, and are refused with `live_sync_off` while the app holds the video. Positions and `--shot` count from 0 (Rule 2).

- Move a shot: `video shots <itemId> --move <n> --to <m>` (alone: no other shot flag with it). A position the video
  does not have, or the shot's own, is `video_move_invalid`. Takes, frames and ids stay; the cut is out of date until
  `video use-take` or a render refreshes it. Read `video show`: the indexes changed.
- Insert a shot you may have to send twice: `video shots <itemId> --insert-at <n> --role <r> --duration <s>
  --keyframe-prompt "..." --motion-prompt "..." --idempotency-key <key>` (1 to 128 characters). The same key within
  10 minutes answers the first insert and adds nothing; send the same body. Without the flag nothing is deduplicated.
  The same call may carry `--start-from previous-end`, `--refs <ids>`, `--mode frames|references|text` and `--ref-frames
  none|first|first-last`: they ride in the insert itself (one request, one revision; a position of 0 cannot start from
  a previous end). The server checks them before it writes anything, so if an option is refused nothing is inserted.
  An insert without prompts still gets its AI-written prompts, options included.
- Rename: `video rename <itemId> --title "<text>"` or `--title-file <path>` (1 to 80 characters, else
  `video_title_invalid`). A title is not plan content: the revision does not move.
- Swap a reference's file in place: `video refs replace <itemId> --ref <refId> --file <file> | --url <https>`: an image
  for an image reference (10 MB at most), a clip for a clip, an audio file for a voice (`--media audio` when the file's
  name does not say). The id, name, role, controls and shots stay; the reference's `version` counts up, any part is
  cleared and a take drawn with the old file reads "references changed". A file of another kind than the reference is
  `video_reference_media_mismatch`; a file the server cannot read, or an image over 10 MB, is `video_manual_media_invalid`.
- Send only a part of a clip or a voice: the library keeps the WHOLE file, and a shot sends the file or a part of it.
  `video refs add ... --part <in>-<out>` (seconds of the file, for example `--part 2-9.5`) adds it with a part;
  `video refs part <itemId> --ref <refId> --in <s> --out <s>` sets or moves the part and `--whole` sends the whole file
  again. The server cuts the part once (a clip is re-encoded, so the cut is frame-exact) and counts the `version` up, so a
  take drawn before reads "references changed". A part must lie inside the file (`video_reference_part_invalid`, reason
  `range`); an image has no part (reason `image`). The part has no shortest or longest length of ours: what a model takes
  is its catalog limit, checked when the shot is quoted. `--part 9-2`, `--part abc` or `--in` without `--out` are refused
  before any request (exit 2).
- A clip or the sound of a take of this video as a reference: `video refs add <itemId> --from-take <takeId> --shot <n>
  --what clip|sound --kind <k> --name <n> [--part <in>-<out>]` (`--shot` counts from 0, as everywhere). The server reads
  the take's own stored clip, so nothing is uploaded; `--what sound` is the take's audio as a voice (a take with no sound
  is `video_reference_audio_invalid`, reason `no_audio`). A frame of a take is not added here: it is an image, added in
  the app or with `--file`.
- Keep a part of a take: `video trim <itemId> --shot <n> --take <takeId> --from <s> --to <s>` makes a NEW take of that
  part; `video cut-out` (same flags) makes a new take without it, the rest joined at `--from` (a jump cut). Seconds are
  of the source take; the source stays. The new take lies beside the others: `--use` puts it in use at once, else
  `video use-take`. ffmpeg only, nothing is billed. `video_part_invalid`: the part is outside the take, under 0.5 s,
  or (cut-out) the whole take or leaving under 0.5 s; `video_take_not_editable`: the take has no finished clip.
- Split a shot: `video split <itemId> --shot <n> --at <s>` makes two shots on the SAME take, each with its own in and out
  point and its part of the length; the new shot comes right after the original (later indexes shift). A point at 0, at
  the end or leaving a piece under 0.05 s is `video_split_invalid`; the number of shots has no limit of ours.
- Sound is per video, not per shot: `video settings --audio on|off`. There is no per-shot audio verb.

## Fixing a shot: cheapest first

Ask what is wrong (the picture, the movement, one bad take) before spending anything.

1. Another existing take: `video use-take` (free; the cut is re-stitched).
2. Another existing frame: `video use-frame` (free; the clip changes only after a new render).
3. Prompts, length, start, references, mode: `video shots` (free). Order, title, a part of a take, a split: "Reorder, rename, trim, split".
4. One change to a good frame: `video frame-edit <itemId> --shot <n> --frame <frameId> --change "<what>"
   --preserve "<what stays>"` (one image, about $0.04, quote first). It stores a new frame and keeps the frame
   in use; pick the edit with `video use-frame`. It never retries: after a timeout read `video frames` first.
5. A new frame: `video keyframes` (cents; with a frame model such as Soul, several pictures in one call: "Scene
   images with another frame model") or the customer's image with `video add-frame` (free).
6. The customer's own clip: `video add-take` (free).
7. One change to a take that is otherwise good, or more seconds on it: `video edit` / `video extend` (paid, quote
   first; the result is a new take: "Edit or extend a finished take"); only a part of it: `video edit --from --to` or
   `video reshoot` ("A part of a take").
8. A new take: `video render --shot <index>` (Rule 1).

## Edit or extend a finished take

`video edit` changes one thing in a finished take and keeps the rest (what an instruction names, an object swap,
a restyle, or another character moving like the take); `video extend` adds seconds at its end. Both are paid,
make a NEW take of the same shot and leave the source take as it was. They follow Rule 1 on their own quote:

- Models: `segmently ai models list --role video-edit` (or `video-extend`); use only listed ids. An edit model
  cannot extend and the reverse, and neither renders a shot (`video_model_role_mismatch`). Each entry's `takeOp`
  says what the model does (`operation`), the source length it takes, the reference images it needs and whether
  an instruction is required; `priceBasis` says which seconds are billed.
- The quote's `takeOp` line has `billedSeconds`, `resultSeconds` and `usd`. The billed seconds are not the
  result's: on Seedance they are the source in plus the result out, so editing a 5 s take bills about 10 s, about
  the price of a 10 s render. Put those numbers in the one-line quote to the customer.
- `--shot` counts from 0 (Rule 2); `--take` is a `completed` take from `video takes`. `--instruction` says what
  changes and what stays; Seedance edit and extend refuse without one. `--no-use` keeps the source take in use;
  otherwise the new take is put in use and the cut is re-stitched (an extend makes the shot longer).
- Every limit is the server's and is checked before any spend: a source length outside the model's, an archived or
  unfinished take, a missing instruction, a clip that is no longer stored. Read the sentence and change the
  command; nothing was charged. An op has no `--confirm-resubmit`: if the shot's last render is
  `video_outcome_unknown`, clear it first (Rule 3).
- Read back with `video takes`: the new take lists `derivedFrom` (the take it was made from) and
  `extensionRound`; check `status`, `error` and `billable`. Steps: `references/workflows.md`, workflow 7.
- Source lengths are the model's own: Seedance edit/extend up to 30 s (a take under 4 s is billed as 4 s), Kling O3 edit 3–15.5 s, Kling Omni edit 3–10 s, Gemini Omni
  edit/upscale 10 s, Omni extend of its own take up to 37 s (40 s in all). A take that only rounding puts over a limit is accepted
  (a Seedance "10 s" take measures 10.04–10.08 s); a take another model made is cut to 10.00 s for Omni.
- Which edit model? `video edit|extend ... --compare` (free: one quote, nothing runs) prices every listed model of
  the operation for this take, cheapest first (`model | price | billed s | result s | basis | note`; a refused row
  names its code). A restyle compare needs `--preset`. `--json` prints the server's `takeOpCompare`. Then ask for
  the one model's own quote with `--dry-run`.
- `--instruction-file <path>` sends a long instruction from a UTF-8 file as it is. `--ref` takes library references
  of any kind the model lists (images; on Seedance also clips and voices).

## A part of a take: edit it, or shoot it again

Both are paid and follow Rule 1 on their own quote; the result is a NEW take of the same shot and the source stays.

- `video edit ... --from <s> --to <s>` edits only that part (`--from` and `--to` come together, in seconds of the take;
  a part is at least 0.5 s and lies inside the take, else `video_part_invalid`). The model is sent a WINDOW of the take
  (the part widened to the model's minimum source length, centred, inside the take) and only the part is spliced back,
  its two edge frames blended with the original. The quote prices the window: `takeOp.part {scope, window}`, and
  `billedSeconds` / `resultSeconds` are the window's. stderr says `part 1-3s of the take (the model gets 0.5-3.5s)`.
  `--compare` takes the part too. `video extend` takes no part.
- `video reshoot <itemId> --shot <n> --take <takeId> --model <shotModelId> --from <s> --to <s> [--instruction <t>]` makes
  the part again on a SHOT model (`ai models list --role video-shot`) in frames mode, between the take's own frames at the
  part's edges; only the part is spliced back. Without `--instruction` the take's own motion prompt is the prompt. It
  takes no `--ref`, `--operation`, `--preset`, `--say` or `--compare`.
- A builder that predates part edits ignores the scope and quotes the whole take: the quote then has no `takeOp.part`,
  `--dry-run` warns and `--confirm` is refused (`take_op_scope_unsupported_by_server`, nothing charged). A reshoot on such
  a builder is `take_op_reshoot_unsupported_by_server`.
- Read back with `video takes`: the new take's `derivedFrom` names the source take and the part (`scope`).

## Upscale a take

`video upscale <itemId> --shot <n> --resolution 1080p|4k [--take <takeId>] [--model omni|flux] [--creative]` makes a
NEW take at a higher resolution, same length; it is its own paid verb with its own quote (`upscale { sourceResolution,
resolution, billedSeconds, usd }`), never an edit. `--model omni` (Gemini Omni; the default for a take Omni made)
re-renders the clip at full generation price and can change faces on a take Omni did not make; `--model flux`
(FLUX Video Upscale on OpenRouter; the default for every other take) enlarges every frame as it is and keeps the take's
audio, factor 1.5 to 3; it is billed per megapixel-second of the OUTPUT frame (measured on two dev runs: about 0.0158 USD
precise), so a 4k upscale costs about four times a 1080p one, and two takes upscaled to the same frame cost the same. Flux ships switched off until its live check: a Flux upscale answers `video_model_unavailable`.
The target must be above the take's own resolution (`video_take_op_invalid`, reason `resolution_not_higher`).

## A person speaks: lines, a voice, lip-sync

- Written lines: `video shots --shot <n> --say "<line>" [--speaker <refId>] [--say-at <sec>] [--language <code>]`
  (repeat `--say` in the order told; `--clear-dialogue` removes them). A model whose catalog says it speaks
  (`video models` column `speech`) says them with lips in sync; any other keeps the lines stored and the quote warns
  `video_dialogue_not_spoken`. `video extend --say` adds lines to an Omni take that Omni can continue; on an uploaded video (another model's take) the server refuses dialogue, because Google's docs say an uploaded video with someone talking cannot be extended with dialogue (`video_take_op_invalid`, `dialogue_not_supported`).
- A voice: add any audio file as a reference (`video refs add <itemId> --file voice.m4a --kind character --name "..."`:
  mp3, wav, m4a, aac, ogg, opus, flac and more, in any channel layout and at any rate; the server reads the bytes, the
  extension is only a hint: pass `--media audio` for a file with another extension or none, such as .webm or .wma) or a link
  (`--url https://.../line.m4a`, `--media audio` when the link's path does not say what it is). It is stored as WAV (stereo
  at most, 48 kHz at most); an audio or clip upload takes at most 5 TiB (Cloud Storage's per-file maximum: the server
  streams the file and holds none of it; not a provider's limit), so export a larger file compressed (m4a, mp3) or at a lower quality; a voice that
  decodes to more than a WAV file holds (2 GiB of sound, about 3.1 hours in stereo at 48 kHz) is refused `too_large` in words that say so; select
  it on a references shot. A file has no length limit: the library keeps it whole. What a SHOT sends is the model's: Seedance
  2.5 takes "30 seconds total per media type" of voices (and of clips), so send a long file by a part (`--part`,
  `video refs part`); a shot whose voices still add up to more is refused before spend (`video_reference_audio_unsendable`,
  reason `total_too_long`); there is no shortest length (only a file with no sound is refused).
  `video refs` lists each reference's media type, length, part (`2.0–8.0 of 40.0 s`), source (`take #2 of shot 1`, `upload`,
  `link`) and version, and, for each shot whose own selection holds a clip or a voice, `sent as @video1` or
  `not sent · <reason>`: it asks the free quote what the shot sends (`frames_mode`, `text_only`, `model_takes_none` with
  the models that take it, `audio_alone`, `clip_alone`, `sound_off`). A reference a shot cannot send is never a refusal:
  the shot renders without it and says why. Only Seedance 2.5 on Higgsfield takes a voice
  today (Gemini Omni's voice input is marked unsupported in the catalog: Google's API says "Uploading audio references is
  unsupported in the current version of the API", and `video models` / `video modes` print that sentence): `video shots --refs <ids>`
  with a voice on a shot whose model takes none is refused in words that name the models that do. There is no kind `voice`: `--kind` is one of product, character, style, location, other, and an audio file's `--role` is `voice` or `other`; Seedance 2.5 on Higgsfield takes up to 10 voices per shot. The whole table of the voice and clip limits: workflow 14.
  `segmently assets upload-audio <file> [projectId]` uploads any audio file by the same signed upload and has the server convert it
  to the same stored WAV; it prints the WAV's URL (`--raw-url` prints only that). It adds no reference to a video; a
  local server cannot sign uploads, so it works against dev (`--env dev`). A voice is not sent while sound is off for a model that has a sound switch (`not sent · sound is off for the video`); on Seedance 2.5 on Higgsfield a voice alone is sent (the provider: "Audio-only references are supported"). A lip-sync with a voice needs sound on (`video_references_invalid`).
- `video lipsync <itemId> --shot <n> --voice <refId|file> | --say "<line>" [--take <id> [--rerender]]
  [--model <id>]` makes a NEW take of a person speaking (paid; quote first). No consent flag is needed (owner
  2026-10-31: `--attest-synthetic` is gone); the take records its lineage (the voice reference and the model). `--take` with
  `--voice` re-renders the WHOLE take (`--rerender`; every pixel is made again, not only the mouth); changing only
  the mouth of an existing take has no provider yet (`lipsync_provider_unavailable`, 409). Refusals before spend:
  `lipsync_model_not_supported` (names the models that can; with no `--model` the
  shot's model is used, else the video's), `lipsync_no_person_image`, `lipsync_voice_too_long`, `lipsync_voice_invalid`.
  A voice FILE is added to the library only on `--confirm`: on `--dry-run` it exits 2 and asks to add it first with
  `video refs add <itemId> --file <file> --kind other --name <name>` (then quote with `--voice <refId>`).
- Video clips are references too: `video refs add --file clip.mp4` (at most 5 TiB, Cloud Storage's per-file maximum; an H.264 mp4 is stored as it is at any picture size, a clip that must be converted to mp4 up to 96 MB after it; Seedance 2.5 takes
  up to 10 clips, Kling 4.0 up to 5; a clip has no length limit in the library). The server decodes and re-encodes a picture only to CONVERT a clip (a mov, a webm, an mp4 with another codec) or to cut a PART of it, and refuses there
  (`video_manual_media_invalid` for a conversion, `video_reference_part_invalid` for a part), in words that name what was refused: a picture over 3840 x 2160 (our picture bound for a conversion), or a picture that needs more than 160 MB of memory
  (our memory bound for a conversion: 10-bit HEVC at 4K, AV1 above 1080p). The way out is the same: export it at 1080p or smaller; a clip to convert can also be exported as an H.264 mp4 (stored at any size, with no poster above 3840 x 2160),
  and a part can be skipped (use the whole clip). A converted clip or a part is written at 1280 x 720 at most (never enlarged).
  What a SHOT sends is smaller: a whole clip is
  sent only up to 128 MiB in all per shot (what one render holds in memory: our bound, not a provider's), so a clip over it is
  sent only as a part (`--part`, `video refs part`); a shot whose whole clips are over it is refused before spend
  (`video_reference_clips_too_large`, with that advice); `video models` shows each model's limits. A link (`--url`) has no size or
  speed limit of ours: only a host that sends nothing for 30 s stops it (`video_reference_import_failed`); for a host that cannot deliver
  steadily, download the file and add it with `--file`.

## What can this model do

`segmently ad-creative video models [--role video-shot|video-edit|video-extend] [--json]` (free) prints one row per
catalog video model: frames, frames beside references, image/video/voice references, resolutions, audio, speech, lip-sync
and take operations. `video modes <modelId>` prints every capability of ONE model with the command that reaches it. Use
them before promising a mode: never state a model's capability from memory. Which models THIS project reaches: `ai models list`.

## Scene images with another frame model

`video keyframes` draws a shot's first frame (with `--role last` its end frame) with the shot's frame model.
`segmently ai models list --role video-frame` lists the frame models and what each takes (`frameOps`: `edit`,
`anchor`, `candidates`, `styles`; `usdPerImage`); choose one with `--image-model <id>`. A text-only model such as
Soul (Higgsfield, on the project's own Higgsfield key) draws from the prompt alone:

- A shot with described references is refused (`video_frame_model_references_unsupported`): remove them, use a
  model that takes images, or draw without them with `--no-references`. `video frame-edit`, and an end frame drawn
  from the first frame, are refused on such a model.
- `--candidates 4` draws four pictures in ONE paid call (the quote prints `4 × <unit> = <total>`): the first is
  used at once, the others are listed by `video frames` with one shared candidate group, and `video use-frame`
  picks one. `--style <id>` (ids: `segmently ai models styles <modelId>`, free) and `--seed <n>` repeat a look; a
  frame lists its `model`, `style` and `seed`.
- The steps are Rule 1's. A model chosen for a shot's frames stays that shot's frame model until changed.

## Load references as needed

- `references/commands.md`: verbs by cost, error codes and the next step for each, limits, JSON fields.
- `references/workflows.md`: a video from a creative, a video without a topic, fixing a shot, recovering a
  render, delivering files, editing or extending a take, drawing scene images with another model, rearranging
  and trimming for free, fixing only a part of a take, a person
  speaking, upscaling, a UGC video that is not an ad (a person in their own voice; the voice and lip-sync limits).

## Response shape

For a plan of actions:

```text
Goal:
Video: <itemId>, live sync <mode>, revision <n>
Steps: one per line — command — cost: free | cents | quote
Needs your yes: <the paid steps>
Check after: <the readback commands>
```

The quote line: `Render shots 1–3 (--missing) on <model>: <videoSeconds> s, $<totalUsd> (list estimate).
<warnings>. Run it?`
