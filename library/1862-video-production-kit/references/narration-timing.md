# Narration timing — syncing image cuts to the spoken words

How to make a narrated cue's images **change on the words** — the portrait
appears as the name is spoken, the map cuts in as the place is named. This is the
one hard coordination problem the kit's primitives don't solve for you:
[`ken_burns.sh`](../scripts/ken_burns.sh) sets a sub-clip's length,
[`crossfade.sh`](../scripts/crossfade.sh) chains them, and
[`audio_attach.sh`](../scripts/audio_attach.sh) lays the narration over the chain —
but *what durations put each dissolve on the right word* is left to you.

Read alongside [build-conventions.md](build-conventions.md) (the multi-cue build
shape) and [cue-format.md](cue-format.md#composition-patterns) (narration-driven
cue length). This doc is the arithmetic that turns "which beat is about what" into
per-sub-clip durations.

> **Don't time beats by silence gaps.** The obvious shortcut — run
> `silencedetect` and cut on the pauses — drifts, because a narration's pause
> structure rarely matches its per-subject beats (a 15 s intro over one portrait,
> then three subjects packed into one breathless paragraph). Silence gaps tell you
> where the *sentences* break, not where the *subjects* change. Use word
> timestamps.

---

## 1. The timeline model

When a cue is assembled as *crossfade the sub-clips, then attach narration over
the chain*, three constants govern where things land:

| constant | source | default |
|---|---|---|
| `XFADE` | `crossfade.sh` `XFADE_DUR` | 0.8 s |
| `PAD` | `crossfade.sh` `PAD_BETWEEN` (held tail on each non-final clip) | 1.0 s |
| `LEAD` | `audio_attach.sh` `LEAD_IN` (silence before narration starts) | see §4 |

`crossfade.sh` gives each non-final clip a `PAD` tail, then overlaps adjacent
clips by `XFADE`. So the **midpoint of the i-th dissolve** — the instant a viewer
perceives the cut from beat *i* to beat *i+1* — sits at output-video time:

```
M_i = S_i − (i − 0.5)·XFADE          where  S_i = Σ_{j≤i} (dur_j + PAD)
```

Narration is then attached starting at `LEAD`, so a word spoken at **audio** time
`B` is heard at **video** time `B + LEAD`.

To land dissolve *i* on the word that names the next subject (audio time `B_i`):

```
M_i = B_i + LEAD
```

---

## 2. The solve

Set the two expressions for `M_i` equal and solve for the cumulative sum, then
difference it into per-clip durations:

```
S_i    = B_i + LEAD + (i − 0.5)·XFADE
dur_i  = (S_i − S_{i−1}) − PAD        with S_0 = 0
```

The **final** clip has no boundary after it — size it to hold through the end of
the narration plus a tail:

```
dur_N  = (audio_dur + LEAD + TAIL) − Σ_{j<N}(dur_j) − (N−1)·(PAD − XFADE)
```

A `TAIL` of ~1.3–1.5 s gives the last beat room to breathe before the cue's own
outgoing crossfade (and keeps `LEAD` pinned — see §4).

---

## 3. Getting the cut points `B_i` (optional whisper dependency)

You need the audio time each subject is first named. Read them off a word-level
transcript. **This is the kit's only speech-recognition dependency and it is
opt-in** — nothing in the build path needs it; it's a planning aid you run once
per take to produce numbers you paste into `build_clip.sh`.

```bash
# one-time: brew install whisper-cpp   (binary is `whisper-cli`)
#           grab a model, e.g. ggml-small.bin (Chinese-capable) from
#           huggingface.co/ggerganov/whisper.cpp

ffmpeg -i narration.mp3 -ar 16000 -ac 1 take.wav
whisper-cli -m ggml-small.bin -l zh -ml 1 -oj -of take take.wav
#   -ml 1  → max one token per segment = word granularity
#   -oj    → JSON with per-segment start/end times
```

Proper nouns often transcribe loosely (红夷→红仪, 雅克萨→亚克萨) — ignore the
spelling, the **timestamps** are what you want. Scan the output for the first
token of each new subject and record its start time as `B_i`.

No whisper? You can read `B_i` by scrubbing the audio in any editor and noting the
timecodes by hand — the solve in §2 is identical. Whisper just removes the manual
hunt.

---

## 4. Pin the LEAD, or the solve drifts

`audio_attach.sh`'s default `LEAD_IN=auto` resolves to `min(gap·0.3, 0.5)` where
`gap = video_dur − audio_dur`. So auto-lead equals **exactly 0.5 s whenever the
chain is ≥ 1.667 s longer than the narration** — which a normal held final beat
(TAIL ≥ ~1.4 s over several beats) always satisfies. Under that condition, solve
with `LEAD = 0.5` and it holds.

If a cue is tight (short final beat, `gap < 1.667 s`), auto-lead becomes `gap·0.3`
and every boundary shifts. Two fixes, either works:

- keep a comfortable final `TAIL` so `gap ≥ 1.667` and auto pins to 0.5, **or**
- pass `LEAD_IN` explicitly as the 4th arg to `audio_attach.sh` and solve with
  that value.

---

## 5. Worked example (chapter02 clip02 cue1 — 6 beats)

Narration 71.15 s. Six beats; the audio time each *next* subject is named:

| boundary | next subject named | `B_i` (s) |
|---|---|---|
| 1 | 红夷大炮 ("用西方的冶金…") | 20.0 |
| 2 | 南怀仁 ("到了康熙年间…") | 26.4 |
| 3 | 平定三藩之乱 | 37.8 |
| 4 | 雅克萨之战 | 41.7 |
| 5 | 尼布楚条约 | 48.6 |

With `LEAD=0.5, XFADE=0.8, PAD=1.0`:

```
S = [20.9, 28.1, 40.3, 45.0, 52.7]
dur = [19.9, 6.2, 11.2, 3.7, 6.7]   +  final held beat 24.3
total video = Σdur + 5·(PAD−XFADE) = 72.0 + 1.0 = 73.0 s
gap = 73.0 − 71.15 = 1.85 ≥ 1.667  →  auto-lead pins to 0.5 ✓
```

Note beat 4 comes out at 3.7 s — the narration spends only one short clause on
平三藩. The solve *reports* that honestly; it can't invent screen time the words
don't give. When a beat lands uncomfortably short, that's a signal to revise the
**script** (add a clause, or trim a long neighbour), not to fudge the duration —
fudging just re-introduces the drift.

---

## 6. Verify

After building, sample a frame just past each boundary and confirm the new subject
is up:

```bash
# new subject should be on screen at  t = B_i + LEAD + ~0.9  (past the dissolve)
ffmpeg -ss "$(echo "$B_i + 1.4" | bc)" -i stage/cues/cueNN.mp4 -frames:v 1 chk.png
```

All boundaries should match on the first solve. If one is off by more than the
dissolve half-width (~0.4 s), re-check that `LEAD` pinned to the value you solved
with (§4).

---

## Scope & limits

- Covers the common shape: **one narration file over one crossfade chain**. A cue
  with two narration files (e.g. an intro voice over sub-clip A, then a longer
  passage over a B+C sub-chain) is two independent solves — one per attached
  audio segment — joined by their own crossfade.
- **Silent interleaved sub-clips** (a card, an archival extract with its own
  audio) still occupy `dur + PAD` on the timeline; include them in the `S_i`
  running sum even though no `B_i` names them.
- The solve targets dissolve **midpoints**. If you switch `XFADE_TYPE` to a hard
  wipe/slide, the perceived cut is the transition *start*, not its midpoint — drop
  the `+ XFADE/2` term (i.e. use `(i)·XFADE`, not `(i−0.5)·XFADE`).

---

## Multiple takes over one cue (grouped), + holding fixed-length beats

A long cue is often recorded as **several takes**, each covering a contiguous run
of beats (e.g. take A → beats 1–5, take B → 6–7, take C → 9–11), with one beat in
the middle carrying its **own** audio (an archival clip whose source VO the
narration deliberately doesn't talk over). Assemble it as independent parts and
concat:

1. **Whisper each take once** (§3) and read the per-phrase offsets. Within a take,
   the phrase where the narration moves to the next beat's subject is that beat
   boundary — set each beat's duration to its span (≈ `span + XFADE` to
   compensate for the crossfade overlap when chaining with `PAD_BETWEEN=0`).
2. Build each take's group as a crossfade chain and `audio_attach` its take:
   ```sh
   PAD_BETWEEN=0 crossfade.sh beat1 beat2 … beatN partA_v.mp4
   audio_attach.sh partA_v.mp4 takeA.mp3 partA.mp4
   ```
3. The self-audio beat (archival VO) is its own part — copy it as-is.
4. Concat the parts, normalizing SAR / fps / audio layout so `concat` accepts them
   (crossfade/pad-blur can leave mismatched SAR — the concat filter rejects that):
   ```sh
   ffmpeg -i pA.mp4 -i pB.mp4 -i pC.mp4 -i pD.mp4 -filter_complex "\
   [0:v]fps=30,scale=1920:1080,setsar=1,setpts=PTS-STARTPTS[v0];\
   [0:a]asetpts=PTS-STARTPTS,aformat=sample_rates=44100:channel_layouts=stereo[a0]; …\
   [v0][a0][v1][a1][v2][a2][v3][a3]concat=n=4:v=1:a=1[v][a]" -map "[v]" -map "[a]" …
   ```
   The seams are hard cuts (a clean scene change); restore crossfades there later
   if wanted. See cue-format.md → "Mixed audio sources within one cue".

### Holding a fixed-length beat to fill its narration

Some beats are pre-rendered videos of a fixed length (a page→zoom→spotlight
compound, an imported clip) that are **shorter** than the narration span they
must cover. Hold the final frame to fill:

```sh
ffmpeg -i beat.mp4 -vf tpad=stop_mode=clone:stop_duration=$((span-clip)) \
  -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p beat_ext.mp4
```

For a still-image beat, just raise its `ken_burns.sh` DURATION instead — `tpad`
is for beats you can't re-render at will.

### Re-timing cheaply

Re-timing beats to a fresh take means re-rendering every beat. Pair this with the
per-beat build cache ([build-cache.md](build-cache.md)) so only the beats whose
durations actually changed — plus the final assembly — re-run.
