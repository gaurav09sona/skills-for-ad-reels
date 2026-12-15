# Ad video workflows

Each workflow assumes the checks of SKILL.md "Before the first command". `<i>` is a shot index from
`video show` (it starts at 0); tell the customer the shot number (`<i>` + 1) next to it.

## 1. A video for a creative of a topic

1. `segmently ad-creative creatives list <topicId>` → the video creative's item id.
2. `segmently ad-creative video show <itemId>`. `no_video_plan` → step 3; a plan → step 4.
3. Plan with AI (cents; with `--with-keyframes` one image per shot). Quote it, show the customer the step and
   its cost, then confirm:
   `segmently ad-creative video plan <itemId> --duration <sec> --with-keyframes --dry-run`, then the same with
   `--confirm --wait`
   Lengths must add up from the model's shot lengths (`video formats`). On `gemini-omni-1.1-flash` every shot
   is 4, 6, 8 or 10 s, so an odd total such as 15 s is impossible: offer 14 or 16.
4. `video show <itemId>` and `video frames <itemId>`: shots, lengths, prompts, frames, `liveSync.mode`.
5. Fix the plan for free with `video shots` (Rule 2: `--shot <i>`), reference images with `video refs add`.
6. Render the shots that have no clip: Rule 1 with `--missing`.
7. `video takes <itemId>`, `video cut <itemId>` → `status`, `videoUrl`, `durationSec`.
8. Deliver: workflow 5.

## 2. A video without a topic

1. `segmently ad-creative video formats` → a format id, its lengths and ratios; `segmently ai models list
   --json` → `videoModels[]` → the model: lengths, aspects, modes, references, dialect, price. A photoreal person
   in the frames rules out Seedance on OpenRouter (it refuses person-like images).
2. `segmently ad-creative video create --template <formatId> --duration <sec> --aspect 9:16 --model <id>`
   (free; `custom_video` takes any W:H from 1:3 to 3:1). Keep the printed item id: this video never appears in
   `creatives list`. It starts in live sync mode `cli`: the app canvas follows every CLI write.
   Copy an existing video instead: `video create --from <itemId>` (shots, references and frames in use; no
   takes, no cut, no topic).
3. Write each shot: `video shots <itemId> --shot <i> --keyframe-prompt "..." --motion-prompt "..."`
   (free). Optional: `--end-frame-prompt`, `--start-from previous-end` (after a references shot the shot gets the last frame of that
   shot's active take as its own first frame), `--refs <ids>`.
4. Reference images: `video refs add <itemId> --file <path> --kind product --name "..." --description
   "what to keep of it"` (free).
5. First frames: `video keyframes <itemId> --shot <i>` (cents, one image each; quote first), or the customer's
   image with `video add-frame <itemId> --shot <i> --file <path>` (free; `--role last` for the end frame).
6. A whole shot in one write (instead of step 3): `video export --item <itemId> --out plan.json`, edit the shot
   (`durationSec`, `renderMode`, `intent.*`, `instructions`, `beats`, `dialogue` with `speakerRef` = a
   reference id, `audioIntent`), `video apply --file plan.json --dry-run`, then `--confirm`; read back with
   `video export`.
7. `segmently ad-creative doctor --item <itemId>` → the next command; check `effectiveRenderMode` is the mode you
   meant (Seedance defaults to `references`).
8. Render: Rule 1. Read the take's `status` and `error`, not only the exit code. Then deliver: workflow 5.
9. Done with the CLI: offer `video live <itemId> off` so the app can edit.

A creator clip that is not an ad (a person talking in their own voice): workflow 14.

## 3. Fix one shot

1. Ask what is wrong: the picture, the movement, or one bad take.
2. `video show <itemId>`, `video takes <itemId>`, `video frames <itemId> --shot <i>`.
3. Go down the ladder in SKILL.md "Fixing a shot" and stop at the first step that fixes it:
   - another take: `video use-take <itemId> --shot <i> --take <takeId>` (free, re-stitches the cut);
   - another frame: `video use-frame <itemId> --shot <i> --frame <frameId>` (free);
   - new words: `video shots <itemId> --shot <i> --motion-prompt "..."` (free);
   - one change to a good frame: `video frame-edit <itemId> --shot <i> --frame <frameId> --change "..."
     --preserve "..." --dry-run`, then `--confirm` (about $0.04), then `video use-frame` with the new frame;
   - a new frame: `video keyframes <itemId> --shot <i>` (cents; quote first);
   - another model for this shot: `video shot model <itemId> --shot <i> --model <id>`, retime to its lengths;
   - a new take: `video render <itemId> --shot <i> --dry-run`, then Rule 1.
4. A frame or prompt change does not change the clip until a new take is rendered. Say so.
5. A take or frame that should not be offered again: `video archive <itemId> --shot <i> --take <takeId>`
   (undo with `video restore`).

## 4. Recover a render that died or timed out

1. Do not run `render` again yet.
2. The task id: stderr `started task <taskId>`, or the JSON result.
3. `segmently ad-creative task show <taskId>`, then `video takes <itemId>`.
4. By the state:
   - running → wait, then read again;
   - done → `video cut`, workflow 5;
   - a take with media `lost` → `video recover-take <itemId> --shot <i> --take <takeId>` (free);
   - failed, nothing running → tell the customer what exists and what is missing; a new render needs a new
     dry run, a new yes and a new key.
5. If you only lost the result and still have the key: the same command with the same
   `--idempotency-key` returns the first task (`replayed: true`) and starts nothing new.

## 5. Deliver the files

- The cut: `video cut <itemId>` → `status`, `videoUrl`, `posterUrl`, `durationSec`.
- Save it: `video download <itemId> --out <path>` (free). Another ratio: `--aspect 1:1 | 4:5 | 16:9 | 9:16 |
  3:4` (a centre crop of the cut). One shot's clip: `--shot <i>`.
- `file_exists`: another `--out`, or `--force` only if the customer agrees to overwrite.
- The storyboard or canvas link for the app: `video open <itemId>`.

## 6. Hand the video back to the app

When the CLI work is done and the video is in live sync mode `cli`:
`segmently ad-creative video live <itemId> off` (the app edits; CLI writes are refused until it is turned on
again). Ask the customer before doing it if they may still want CLI changes.

## 7. Edit or extend a finished take

For one change in a take that is otherwise good, or more seconds on it. The result is a new take; the source stays.

1. `video takes <itemId>`: pick a take with `status` `completed` and its length; note the shot index `<i>` (Rule 2)
   and the take id.
2. The model: `segmently ai models list --role video-edit` (or `video-extend`) `--json`. Check `takeOp.operation`
   (`instruction`, `object-swap`, `restyle`, `motion-transfer`), `takeOp.source` against the take's length,
   `takeOp.inputs` (reference images needed, presets), `takeOp.instruction.required`, `priceBasis`. For an extend also
   `durationsSec` (what it adds) and `takeOp.maxTotalSec`. Only listed ids.
3. Extra inputs, if the operation needs them: `video refs add <itemId> --file <path> --kind product --name "..."`
   for the new object or the character (`--ref <refId>`); a restyle preset id from `segmently ai models show
   <modelId> --json` → `presets[]`. For an extend, attach a reference (`video refs <itemId>` lists the ids) only
   when the added seconds must show something the end of the take does not: a product close-up, a face after it
   turns back, another corner of the room. Without one the model invents it from the source and the prompt; say
   the same thing in `--instruction`. Library images only (add one with `video refs add`); the shot's own
   references are never attached on their own; a model with `takeOp.inputs.images` 0 refuses `--ref`.
4. Quote: `video edit <itemId> --shot <i> --take <takeId> --model <id> --instruction "<what changes; what stays the
   same>" --dry-run` (or `video extend … --seconds <n> --instruction "<what happens in the added seconds>"
   --dry-run`; add `--operation`, `--ref`, `--preset` as the model needs; an extend takes `--ref` too). Read `takeOp` (`billedSeconds`, `resultSeconds`, `usd`, and `referenceCount` when references are sent: it must equal the number
   of ids passed) and `capViolations[]`. Tell the customer: shot `<i>`+1, the model, what changes, the
   billed seconds and the total, the length of the result. Wait for yes.
5. After the yes: the same command with `--confirm --idempotency-key <key> --wait` (add `--no-use` to keep the source
   take in use). Note the key and the task id.
6. Read back: `video takes <itemId>`: the new take (`derivedFrom` = the source, `extensionRound`, `status`, `error`,
   `billable`), then `video cut <itemId>`. Say what the customer should check in the clip.
7. Not right: `video use-take <itemId> --shot <i> --take <sourceTakeId>` (free, the source take and its length come
   back); another edit on the new take is allowed and is a new quote and a new yes.
8. A died command: Rule 3. The same key returns the first task; an op is never submitted twice by the server after it
   was accepted. If the shot shows `video_outcome_unknown`, clear that first; edit and extend have no
   `--confirm-resubmit`.

## 8. Draw scene images with another frame model

1. `segmently ai models list --role video-frame --json` (or `--format table`): the models, `frameOps` and
   `usdPerImage`. A model that cannot take images (Soul) draws from the prompt alone.
2. Styles, if the model has them (free): `segmently ai models styles <modelId>` → ids, `defaultStyleId`.
3. Quote: `video keyframes <itemId> --shot <i> --image-model <modelId> [--style <id>] [--candidates 4] [--seed <n>]
   [--no-references] --dry-run`. A shot with described references is refused unless `--no-references`. Read the
   price line (`4 × <unit> = <total>`) and `capViolations[]`. Tell the customer: the model, how many pictures, the
   total. Wait for yes.
4. `--confirm` (one paid call, whatever the batch size). The first picture is used at once.
5. Read back: `video frames <itemId> --shot <i>` lists the pictures with `model`, `style`, `seed` and one shared
   candidate group; look at them with the customer, then `video use-frame <itemId> --shot <i> --frame <frameId>`
   (free) for the one to keep. The clip changes only after a new render of that shot (workflow 3).

## 9. Collect a render the provider never confirmed

1. Find it: `video takes <itemId>` lists a failed take with `billable: unknown` and the line "collecting automatically (attempt n of
   24 ...)", "stopped after 2 h", "stalled" or "superseded"; `task show <taskId>` prints the provider request id.
2. `video collect-take <itemId> --shot <i>` (add `--take <takeId>` for a take the default does not name). Free: say so to the
   customer, no quote is needed. Read the one sentence it prints.
3. Still rendering: wait the time it says (about 2 minutes) and run it again. Collected: `video takes` shows the new take;
   look at the clip with the customer; the failed take is closed.
4. Provider failed: nothing was charged; `video render <itemId> --shot <i> --dry-run` is a new purchase (Rule 1). Not
   collectable (`no_operation_id`, a Segmently-key render): the customer looks in the provider's console; a clip they
   download goes in with `add-take --file <clip> --resolves-outcome` (free).
5. Only when none of that works and the customer accepts a possible second charge: Rule 3's `--confirm-resubmit`.

## 10. Make a person speak

1. What can speak: `video models` (column `speech`, and `lip-sync` kinds); `video modes <modelId>` for one model.
2. Written lines on a shot: `video shots <itemId> --shot <i> --say "<line>" --speaker <refId>`; a model that speaks says them in
   the next render (quote first, workflow 3). A new take of a person speaking a supplied voice or line:
   `video lipsync <itemId> --shot <i> --say "<line>" --dry-run` (or `--voice <refId>`; a voice FILE is first added
   with `video refs add <itemId> --file <file> --kind other --name <name>`, because a dry-run writes nothing).
3. Read the quote (`lipSync`: kind, model, seconds, usd), send the one-line quote, wait for yes, then `--confirm --idempotency-key
   <key> --wait`. Read back with `video takes` (the take shows `lip-sync`); the model's own audio may be replaced by the
   approved voice.
4. Changing only the mouth of a take you already have is not available (`lipsync_provider_unavailable`); `--rerender` re-makes
   every pixel and is priced as an edit.

## 11. Upscale a take

1. `video takes <itemId>` for the take and its resolution; the target must be above it.
2. `video upscale <itemId> --shot <i> --resolution 1080p --dry-run` (add `--model flux` for a take Omni did not make once Flux is
   switched on). Read the `upscale` block; tell the customer the model, the target and the total; wait for yes.
3. `--confirm --idempotency-key <key> --wait`; the new take is put in use unless `--no-use`. Read back with `video takes`.

## 12. Rearrange, rename and trim for free

1. `video show <itemId>` and `video takes <itemId>`: the shots, their indexes (from 0, Rule 2), the takes and their lengths.
2. Order: `video shots <itemId> --move <n> --to <m>`. Read `video show` again: the indexes changed and the cut is out of
   date; `video use-take` on any shot (or a render) refreshes it.
3. Title: `video rename <itemId> --title "<text>"` (1 to 80 characters).
4. A reference with a better picture: `video refs replace <itemId> --ref <refId> --file <img>`; takes drawn with the old
   picture read "references changed": render them again only if the customer wants it (workflow 3).
5. A part of a take: `video trim <itemId> --shot <i> --take <takeId> --from <s> --to <s>` keeps it, `video cut-out` (same
   flags) removes it. Both make a new take beside the others: look at it, then `video use-take <itemId> --shot <i> --take
   <newTakeId>` (or pass `--use`). Free.
6. Split a shot at a point: `video split <itemId> --shot <i> --at <s>`; the second part is a new shot right after.
7. A retried insert: send the same `video shots --insert-at ... --idempotency-key <key>` again; the same key adds nothing.
8. Each refusal is the server's sentence with its code (commands.md); nothing was changed by a refused write.

## 13. Fix only a part of a take

1. `video takes <itemId>`: the take, its length and the shot index `<i>`; decide the part in seconds of that take.
2. One change inside the part (an object, a colour, a movement): `video edit <itemId> --shot <i> --take <takeId> --model <editModelId>
   --instruction "<what changes; what stays>" --from <s> --to <s> --dry-run` (models: `ai models list --role video-edit`).
   Read `takeOp.part` (the part and the window the model gets) and `takeOp.billedSeconds` (the window's). Which model:
   add `--compare` (free).
3. The part must be made again from the take's own frames: `video reshoot <itemId> --shot <i> --take <takeId> --model <shotModelId>
   --from <s> --to <s> [--instruction "..."] --dry-run` (models: `ai models list --role video-shot`).
4. Tell the customer: shot `<i>`+1, the part, the window, the model, the billed seconds and the total. Wait for yes.
5. `--confirm --idempotency-key <key> --wait` (Rule 1; add `--no-use` to keep the source take in use). Note the key and the task id.
6. Read back: `video takes <itemId>` (the new take's `derivedFrom` names the source and the part), then look at the seams
   with the customer. Not right: `video use-take <itemId> --shot <i> --take <sourceTakeId>` brings the source back.

## 14. A UGC video that is not an ad (a person in their own voice)

A creator clip for a feed (a joke, a routine, a reaction): no topic, no angle, no offer, no CTA. Workflow 2 with
these choices:

1. Brief in the customer's words: who is on camera, where, what they say, how long, 9:16. No product claim, price
   or CTA unless the customer asks; a product may be in the frame as a prop.
2. Model, checked with `video models` and `video modes <modelId>`, never from memory:
   - the person speaks a recording → `higgsfield:bytedance/seedance-2.5/image-to-video` in `references` mode (its
     default): today the only model that takes a voice;
   - the person speaks written lines → a model with `speech` (`video shots --say`, workflow 10);
   - a photoreal person rules out Seedance on OpenRouter (it refuses person-like images).
3. `video create --template custom_video --duration <sec> --aspect 9:16 --model <id>` (free; keep the item id), then
   `video settings <itemId> --audio on`.
4. The person from their OWN photos or stills of their own footage, never drawn from a description:
   `video refs add <itemId> --file face.jpg --kind character --role identity --name "<who>"`; the outfit and the place
   with `--role wardrobe` / `--role location`; a movement to copy: `--file move.mp4 --kind other --role motion`.
5. The voice: `video refs add <itemId> --file voice.mp3 --kind other --role voice --name "<who> voice"` (free), then
   `video shots <itemId> --shot <i> --refs <imageId>,<voiceId>`. Use a voice the customer owns or may use: the CLI
   does not ask.
6. Draft first: the lowest resolution the model lists, quote, yes, confirm (Rule 1); watch the take (the speech
   through Higgsfield is unverified and the quote says so). Only then the final resolution.
7. Lip-sync onto a shot: workflow 10 (`video lipsync --voice <refId>`). Then deliver (workflow 5) and offer
   `video live <itemId> off`.

Limits, checked before any spend:

| What | Limit | Refusal |
|---|---|---|
| Voice file | any audio file with sound, a file or a link; no length limit in the library (no shortest, no longest); stored as WAV, stereo and 48 kHz at most; an upload takes at most 5 TiB (Cloud Storage's per-file maximum), a voice that decodes to more than a WAV file holds (2 GiB of sound) is refused | `video_reference_audio_invalid` (`details.reason`) |
| Voices of one shot | what the model takes: Seedance 2.5 "30 seconds total per media type"; send a long file by a part (`--part`, `video refs part`) | `video_reference_audio_unsendable` `total_too_long` (before spend) |
| Where a voice goes | a `references` shot; a voice the shot cannot send (frames mode, sound off, a model that takes none) is not refused: `video refs` says `not sent · <reason>`; on Seedance 2.5 on Higgsfield a voice alone is sent | `video refs`; a lip-sync with a voice needs sound on (`video_references_invalid`) |
| Models | Seedance 2.5 on Higgsfield, up to 10 voices; Gemini Omni's voice input is marked unsupported in the catalog | the quote and `video modes` say which |
| Lip-sync | a NEW paid take as long as the voice (rounded up to the model's lengths); it re-renders every pixel; the take's sound is replaced by the voice; changing only the mouth is not available | `lipsync_voice_too_long`, `lipsync_provider_unavailable` |
| Clips | an upload takes at most 5 TiB; the WHOLE clips one shot sends at most 128 MiB (our render bound; a clip with a part sends the part); Seedance 2.5 up to 10 clips, 30 s together | `video_reference_clips_too_large`; `video models` |
| References | no cap of ours on a video's library; each model's own per-type limit per shot | `video models` |
