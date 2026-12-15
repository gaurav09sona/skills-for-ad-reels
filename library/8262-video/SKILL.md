---
name: video
description: >
  Edit a demo video made with @swamp/video from chat: turn a screen recording
  into a finished video, then change the cut by quoting what was said ("cut
  where I said ...", "don't speed up the part where ...", "keep the bit
  about ..."), fix captions, re-render, and write the YouTube description and
  chapters, and stage it for ops to publish. Use when the user names
  @swamp/video, a video-edit / video-recut / video-describe / video-stage
  workflow, an edit.txt next to a recording, or asks to cut, speed up, slow
  down, caption, describe or stage a screen recording.
---

# Editing videos with @swamp/video

A take is one recording. Everything about it lives in two places:

- **swamp data** on fixed instances the workflows create: `video-transcript`
  (words with timings), `video-screen` (idle stretches, on-screen text,
  credential boxes), `video-edit` (the edit list: the source of truth for the
  cut), `video-render` (output paths), `video-describe`.
- **files** next to the recording: `<rec>.polished.mp4` (soft captions),
  `<rec>.captioned.mp4` (burned captions), `<rec>.polished.srt`,
  `<rec>.thumbnail.jpg`, and a work dir `<rec>.video/` holding `edit.txt`,
  `storyboard.png` and `youtube.txt`.

All times you pass are **raw recording time** (seconds or `m:ss`), never output
time. The transcript and edit.txt show raw times.

## First cut

```bash
swamp workflow run @swamp/video/video-edit \
  --input recordingPath=<path> --input "title=<headline>"
```

`cards` is `simple` (a title card; needs `title`), `none`, `custom`
(`cardsFrom=<instance>` with a `cards` resource) or `brand` (needs
@swamp/video/brand; when it is installed, run its
`@swamp/video/brand/video-edit` workflow instead, which renders the brand cards
and passes them on). Pass `retakeMarkers` (raw seconds) when the user marked
retakes; a spoken "retake" is also honoured when Whisper heard it.

Afterwards, tell the user the before/after lengths from the log, where the files
are, and anything pixelated (each credential box is logged).

## Changing the cut from chat

Read the edit list first so you quote real words:

```bash
cat <rec>.video/edit.txt
```

Each line is a sentence: `N [m:ss] | words`. `{braced}` text is cut (words or
pauses, e.g. `{~2.4s}`); an unbraced `~2.4s` plays at normal speed and `>>12.0s`
plays fast-forward.

Then call the edit methods on `video-edit` (each rewrites edit.txt to match):

| User says                         | Call                                                                        |
| --------------------------------- | --------------------------------------------------------------------------- |
| "cut where I said X"              | `cut --input quote="X"`                                                     |
| "cut from where I said X to Y"    | `cut --input quote="X" --input untilQuote="Y"`                              |
| "cut 12:30 to 13:05"              | `cut --input start=12:30 --input end=13:05`                                 |
| "put back the part about X"       | `keep --input quote="X"`                                                    |
| "don't speed up the part where X" | `speed --input quote="X" --input untilQuote="<next words>" --input speed=1` |
| "speed that wait back up"         | `speed --input start=... --input end=... --input speed=auto`                |
| "open cold, up to where I say X"  | `cold-open --input quote="X"` (or `--input end=0:07`)                       |
| "no cold open"                    | `cold-open --input clear=true`                                              |

```bash
swamp model method run video-edit cut \
  --input recordingPath=<path> --input "quote=we can scratch that"
```

`occurrence=2` picks the second time a phrase was said. A wait that should stay
but play faster or slower takes `speed=<n>`.

`cut` and `keep` act on whole waits: a time range that covers only part of a
wait is refused (the message names the wait), so widen it or use `speed`.
`speed` changes only waits that play (`>>`, or a kept `~`); to bring back a wait
that was cut, `keep` it first. Chat edits refuse while edit.txt holds hand edits
that were not imported: import them (or run video-recut) first.

For caption fixes, or many changes at once, edit `edit.txt` directly: retyping a
word changes only its caption, deleting or bracing words cuts them, `>>` ↔ `~`
switches a wait between fast-forward and normal speed, and bracing a wait
(`{>>30.1s}`) cuts it. Never turn `>>` into `~` to cut a wait: that plays it in
real time. Braces must not nest (the import says which line is wrong).

A cold open plays the opening words (the hook) before the title card and its
music; a fast-forward bed never plays under it (a `bedMode: full` bed does,
unless intro music is playing). In edit.txt it is a `[cold-open]` token after
the hook's last word: move it to move the hook, delete it for none. A first cut
can open cold with video-edit's `coldOpenUntil` (the words ending the hook, or a
time). The hook needs an intro card (any cards mode but `none`);
`coldOpenTransition: fade` on the media instance crossfades into the card
instead of cutting.

Then re-render, which reads edit.txt back first:

```bash
swamp workflow run @swamp/video/video-recut \
  --input recordingPath=<path> --input "title=<same headline>"
```

The music under fast-forwards is not in edit.txt: "no music under the short
ones", "softer fades" or "keep the music going between them" are the media
instance's `bedMinSeconds`, `bedFadeSeconds` and `bedMergeSeconds` (README,
Tuning the bed); change them there, run its `show`, then video-recut with
`--input media=<instance>`.

"Quiet music under the whole thing" is `--input bedMode=full` on video-edit or
video-recut, with a media instance that has `bed` set. "Louder" or "quieter" is
its `bedLevel` (dB, default -12), and "duck it under my voice" is `bedDuck`.

"Start the intro music at the hit" (or later, or at a time they name) is the
media instance's `musicStart`, in seconds into the track: set it there and run
`show`; never trim a copy of the track.

## Joining takes

A second take goes into the first by naming both on video-recut:

```bash
swamp workflow run @swamp/video/video-edit \
  --input recordingPath=<new take> --input cards=none
swamp workflow run @swamp/video/video-recut \
  --input 'takes=["<first>","<new take>"]' --input cards=none
```

Run video-edit on the new take only: on a take already edited it rebuilds the
edit list and transcribes it again. Each take keeps its own edit.txt, and chat
edits name that take's `recordingPath`. Rerun video-recut with the same `takes`
afterwards. The joined files are `<first>.joined.*` unless `output` says
otherwise. For a crossfade, set `takeTransition: fade` on the media instance.
Only the first take can open cold.

## Describing it

Draft the title, a two-to-three sentence summary and chapters from the
transcript (`swamp data get video-transcript <take>`) and the screen text
timeline (`swamp data get video-screen <take>`; anything that looked like a
credential reads `[<kind> redacted]` there). Chapter starts are raw times taken
from edit.txt line stamps. Show the draft, then:

```bash
swamp workflow run @swamp/video/video-describe \
  --input recordingPath=<path> --input "title=..." --input "summary=..." \
  --input-file chapters.yaml   # chapters: [{start: "0:00", title: ...}, ...]
```

YouTube needs at least three chapters, each 10s or longer, starting at 0:00;
describe drops chapters that don't fit and omits them all below three. Pass
`presenter=<instance>` (a @swamp/video/presenter) to add the call to action and
links.

For a joined video, `recordingPath` is the joined path (`<first>.joined`, or the
`output` given to video-recut). Draft chapters take by take, from each take's
own transcript and edit.txt stamps, and give each chapter `take`: the take name
or its recording path (a chapter without one is in the first take).

## Staging it for ops

This extension doesn't publish: ops does, from its own extension. Stage the take
instead: it goes to ops' Cloud Storage bucket as a new version, through upload
URLs ops signs, and the ops workflow checks it, waits for approval and publishes
it. Staging and publishing are outward-facing: run them only when the user asks,
after they've read `youtube.txt`.

You drive both serves; the user does one step. `OPS` below is
`https://ops.swamp-club.com`. The upload URLs are short-lived credentials: never
ask for them in chat, never print, move or save them yourself. They reach the
stage only through a local vault key, or read by stage itself from ops
(`video-ship`, below).

1. **Describe** (optional): re-run video-describe if the user wants a different
   title or description for this version.
2. **Clear leftovers.** `swamp vault list-keys default`: any
   `youtube-upload-urls-*` key there is from an earlier run and has expired.
   Offer to delete them (`swamp vault delete default <key> --force`).
3. **Sign URLs on ops.** Tell the user the version and `expiresAt` it prints
   (three hours):

   ```bash
   swamp workflow run @swamp/staff/youtube-upload-urls --server OPS \
     --input slug=<slug>
   ```

4. **The user vaults them.** Give the user this command to run with `!` (needs
   `jq`; the `sed` skips the banner `--server` prints before the JSON, and if
   the fetch fails nothing is stored, so stage says the key isn't found):

   ```bash
   swamp data get marketing-youtube-signer uploadUrls.<slug> --server OPS --json 2>/dev/null \
     | sed -n '/^{/,$p' | jq -c '.content // empty' | swamp vault put default youtube-upload-urls-<slug> -y
   ```

5. **Stage.**

   ```bash
   swamp workflow run @swamp/video/video-stage --input recordingPath=<path> \
     --input key=youtube-upload-urls-<slug> --input slug=<slug>   # tags, playlistId
   ```

   No Google credentials are needed. It prints the version and `gs://` address;
   `swamp data query 'modelName == "video-stage" && name == "<slug>"' --select content`
   has them too. Only once it has staged, delete the vault entry: the URLs are
   used up. If it failed, keep the key for a re-run (see below).

   ```bash
   swamp vault delete default youtube-upload-urls-<slug> --force
   ```

6. **Publish on ops**, detached, because it waits for approval. Wait until the
   run is `suspended`:

   ```bash
   swamp workflow run @swamp/staff/youtube-publish --server OPS --detach \
     --input slug=<slug> --input version=<version>
   ```

7. **Show the verified plan** from
   `swamp data get marketing-youtube verified.<slug> --server OPS`: the action
   (first upload, update or new cut), title, privacy (a first upload is
   private), version and manifest SHA. Approve only on an explicit yes:

   ```bash
   swamp workflow approve @swamp/staff/youtube-publish approve --run <id> \
     --resume --server OPS
   ```

   Without `--resume` the run stays suspended until a separate `resume`.
8. **Report** `published.<slug>` from
   `swamp data get marketing-youtube published.<slug> --server OPS`: `url`,
   `videoId` and `privacyStatus`.

When it goes wrong:

- **The URLs expired, or the version already exists:** sign new URLs (step 3);
  vaulting them again overwrites the key.
- **Stage failed part-way:** re-run step 5 with the same key while the URLs
  last; only a file that already finished needs new ones. Delete the key once it
  has staged.
- **An ops step fails at launch or in its worker:** ops steps run on per-run
  Cloud Run jobs. Read
  `swamp report get @swamp/workflow-summary --workflow <name> --server OPS` and
  pass infra errors to ops instead of retrying.
- **Same slug:** staging again updates the same YouTube video.

Staff need run and approve on `@swamp/staff/*` on ops, and data read on
`marketing-youtube-signer` for step 4.

### Without the hand step: video-ship

When the user wants it unattended (a scheduled or gated workflow), or asks to
skip the vault copy, run `video-ship` instead of steps 3 to 6. It signs on ops,
stages with the URL set read from ops in memory, starts the publish detached and
returns once the ops run is `suspended` at its approval. Then continue at step
7, with the run id from `swamp data get video-ops <slug>`:

```bash
swamp workflow run @swamp/video/video-ship --input recordingPath=<path> \
  --input slug=<slug>   # tags, playlistId; edit="" for an adopted video
```

## A video rendered elsewhere

When the video wasn't made here (another renderer wrote the mp4, captions,
thumbnail and description), adopt it instead of running video-edit and
video-describe, then stage it by the same path with `edit=""`:

```bash
swamp model @swamp/video/render method run adopt video-render \
  --input recordingPath=<mp4> --input srt=<srt> --input thumbnail=<jpg>
swamp model @swamp/video/describe method run adopt video-describe \
  --input recordingPath=<mp4> --input youtubeTxt=<youtube.txt> --input render=video-render
```

describe `adopt` also takes `title` and `description` (and `chapters` for a
description without chapter lines). It refuses chapter lines YouTube would
ignore and names them: fix those lines with the user rather than dropping them.

## Things to check before saying it's done

- A `pixelating ...` warning for every credential the user expects hidden. If
  something sensitive shows that OCR missed, cut that range.
- `allow` on the screen analysis for text that looks secret but isn't.
- Hand-written forced speeds survive re-imports only while the wait stays `>>`.
