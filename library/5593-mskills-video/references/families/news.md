# Family: News and content

AI news, analysis, "X in 100 seconds", rankings and paper explainers for YouTube (3–12 min, 16:9) plus their Shorts. Platform policy, packaging, upload and the measured WorldofAI video live in `../youtube.md`; this file adds the editorial process, the series format and the build. Tags as there: [official], [vendor], [practice], [measured] (yt-dlp + ffmpeg + whisper here, 2026-12-05), [unverified]. All URLs checked 2026-12-05.

## 1. When to use, and the formats

Use it when the video's value is information that dates (a release, a paper, a rumour, a ranking), told by a channel that will publish again next week. Not for a brand film (`../story.md`) or a single 30 s clip (`../social.md`).

| Format | Length | One video answers | Measured example |
|---|---|---|---|
| Single-story explainer | 5–8 min | "What happened and does it matter to me?" | Fireship Code Report 5:16, Filipe Deschamps 7:03 |
| "X in 100 seconds" | 100–170 s | "What is it, in one go?" | Fireship TanStack Start 2:18 |
| Paper explainer | 6–10 min | "What did they do, does it hold up?" | Two Minute Papers 6:53 |
| Analysis / roundup | 12–30 min | "What do this week's documents say?" | AI Explained 27:55, Matt Wolfe 14:58 |
| Ranking | 8–12 min | "Which one should I use for X?" | none measured; built from §5 rules |

The owner's channel publishes in EN, PT and FR: one script per language, rewritten not translated, re-timed (`../story.md` § Writing the VO, item 12); one upload per language, each with its own title and captions (`../youtube.md` § 6).

## 2. Structures with timings

**100 s ("X in 100 seconds"):** 0–12 s what it is + who made it (name on screen) · 12–40 s the problem it solves, as history (Fireship spends 32 % here) · 40–85 s it working: the one command, the one output, two features · 85–100 s the catch and the close line. No sponsor, no subscribe ask, one idea.

**3 min (news snippet / Short-able story):** 0–15 s the claim and the proof on screen · 15–45 s context (what existed before) · 45–120 s what is new, with the primary source on screen · 120–160 s what it means for the viewer + the limit · 160–180 s verdict in one line, end screen.

**8 min (single-story or paper explainer, mid-roll eligible from 8:00, `../youtube.md` § 1):**

| Part | Share | 8:10 cut | Measured analogue |
|---|---|---|---|
| Cold open: claim + proof + promise | 8–13 % | 0:00–0:50 | Code Report 13 %, TMP 15 % |
| Background the viewer needs | 15–20 % | 0:50–2:20 | Code Report 19 % (how RSA works) |
| The story / the method, from the primary source | 25–40 % | 2:20–5:00 | TMP 44 % (paper walk-through) |
| Your test or your check of the claim | 15–25 % | 5:00–6:40 | Matt Wolfe 19 % benchmarks + 37 % demos |
| Limits, in their own chapter | 7–10 % | 6:40–7:20 | TMP 7 % ("three areas where it struggles") |
| What it means + verdict | 7–10 % | 7:20–7:55 | Matt Wolfe 14 % "bottom line" |
| Sponsor (if any) after the first payoff, then sign-off | ≤ 14 % | 7:55–8:10 | Code Report 14 %, TMP 8 % (both at the end) |

## 3. Script template and a worked example

```
TITLE (≤ 60 chars that matter) | THUMB (2–4 words) | FORMAT | LANG | DATE CHECKED
CLAIM IN ONE LINE (the sentence the viewer repeats):
SOURCES (primary first; each with URL + date read): S1 official post · S2 paper/model card · S3 independent measure · S4 quotes
CLAIMS TABLE: claim → source id → condition ("on X benchmark, batch 128, English only") → checked by
BEATS: [time] VO line | on screen | source lower-third id | type: hook/build/turn/payoff
LIMITS (≥ 1, from the source's own limitations section):
CORRECTIONS LOG (filled after publish):
```

**Worked example: "Parakeet TDT 0.6B v2 in 100 seconds"** (EN, 2.6 words/s ≈ 260 words; FR/PT scripts written separately, ~15–20 % longer before cuts).

Sources: S1 model card huggingface.co/nvidia/parakeet-tdt-0.6b-v2 (release 2025-05-01; 600 M params; CC-BY-4.0; English only; 6.05 average WER on the Open ASR Leaderboard, greedy, no LM; RTFx 3380 at batch 128; up to 24 min per pass; ~120 000 h of training audio, 110 000 h pseudo-labelled; WER 11.88 at SNR 0) · S2 Open ASR Leaderboard, huggingface.co/spaces/hf-audio/open_asr_leaderboard (read the rank on the day you record; its results file returned 401 without a Hugging Face login on 2026-12-05: log in with a read token, or chart the model only against itself and say rivals were not verified) · S3 Xu et al. 2023, "Efficient Sequence Transduction by Jointly Predicting Tokens and Durations", arXiv 2304.06795 (up to 2.82× faster inference than a conventional transducer on ASR).

| Time | VO (excerpt) | On screen | Source |
|---|---|---|---|
| 0–8 | "On a data-centre GPU, in batches, this model transcribes an hour of audio in about a second." | a batch of files moving through at once, the lab's number labelled as the lab's (one pass is capped at 24 min, so never one 60-min file) | S1 (RTFx 3380, batch 128); your own run on your machine shown as such |
| 8–20 | "It's Parakeet TDT, 600 million parameters, from NVIDIA, free under CC-BY." | title card + model card | S1 |
| 20–45 | "Normal transducers check the audio frame by frame. TDT also predicts how many frames to skip." | motion graphic: frames, a token, a jump | S3 |
| 45–75 | "On the Open ASR Leaderboard it averages about six words wrong in a hundred." | bar chart, axis from 0, rivals as of the recording date | S2, date on chart |
| 75–90 | "But: English only, and in loud noise errors roughly double." | limit card: 6.05 → 11.88 WER at SNR 0 | S1 limitations |
| 90–100 | "If you need local English captions, try it this week." (Update before reuse: NVIDIA released parakeet-tdt-0.6b-v3 with 25 European languages on 2025-08-04, so the old "for French or Portuguese, wait" is false.) | the one install line; end card | own verdict |

## 4. Measured references (one recent video each, 480p, auto-subs or whisper base.en)

Cuts from `select='gt(scene,0.3)'` as in `../youtube.md` (cuts ≤ 0.4 s apart merged); at 0.12 in brackets, because animation and screen recordings hide cuts from 0.3. wpm = words ÷ full length.

| Channel (subs) · video · date | Length | Shots, mean / median s | wpm | Picture | Hook (first 15 s) | Title pattern · thumbnail |
|---|---|---|---|---|---|---|
| Fireship (4.35 M) · "TanStack Start in 100 Seconds" 1fUBWAETmkk · 2026-02-20 | 2:18 | 16, 8.6 / 4.8 (22, 6.3) | 206 | big kinetic words, memes, code editor with emoji pointers; no face, no captions | definition in one sentence + a joke about the rival | "X in 100 Seconds" · logo + 2 words, teal band "100 SECONDS OF" |
| Fireship Code Report · "Did AI just crack the 49 year old math…" _uakNjlJ718 · 2026-12-02 | 5:16 | 52, 6.1 / 3.2 (95, 3.3) | 203 | memes, blog comments, the lab's post, arXiv, NIST chart, motion graphics; dated ident at 0:40 ("December 2nd… The Code Report") | "while you were…" joke → the rumour stated → the promise "we'll learn how RSA works" | question title · real face + "RSA fallout" + series badge |
| Two Minute Papers (1.85 M) · "DeepMind Just Showed Us What AI Was Made For" qDpU-JsDfz4 · 2026-12-02 | 6:53 | 4, 103 / 82 (27, 15.3) | 154 | illustrated 2D animation of the method, the paper's own charts, highlighted paper text, product UI; ident "Dear fellow scholars" at 2:30 | "Imagine a hurricane suddenly changing direction…" stakes first | lab + superlative · lab logo + "REVOLUTION" on a generated forest |
| AI Explained (461 k) · "'We may release models we can't control'…" 0Kw6_DTZPrY · 2026-11-02 | 27:55 | 21, 80 / 51 (75, 22.3) | 177 | ~90 % primary documents (lab reports, system cards, posts) scrolled with yellow highlights, few interview clips; no face | "half the internet got hacked… this counts as a quiet few days" (anti-hype) | quoted line in single quotes + names · two CEO photos + the quote |
| Matt Wolfe (1.04 M) · "OpenAI GPT-6.2 Astra is Here - It's Not What You Think" JVHkb8PTMvc · 2026-11-18 | 14:58 | 65, 13.8 / 7.6 (138, 6.5) | 188 | posts and benchmark sites with face-cam in a circle, full face for the verdict; edited by an AI agent, which he says in a 2-min postscript | news + the buried line from the announcement + "people who tested it are not excited" | "X is Here - It's Not What You Think" · own face + lab logo + 6 words |
| 3Blue1Brown (8.81 M) · "We've been asking: 'What if AI solved the Riemann Hypothesis?'" zqzk43bSdDI · 2026-11-22 | 13:38 | 31, 26 / 20 (34, 24) | 180 | interview montage, 14 chapters (one per mathematician) with a timeline bar dating each interview; manual captions; ends on an on-screen **correction** chapter | cold open on an interviewee's quote | quoted question · ζ(s)=0 + the faces |
| Filipe Deschamps (816 k, PT) · "Você Usa NPM? Alerta Grave" sU8NZbpI_s4 · 2025-09-09 (his latest news video) | 7:03 | 18, 23.5 / 17 (31, 13.6) | 187 | talking head on blue, posts and npm pages beside him, his own check command | "Não rode npm install… o maior ataque de supply chain da história" (instruction + stake) | question + alarm · "npm / CONFIRA SE VOCÊ FOI INFECTADO!" + hand up |

Patterns [measured]: news reads at 154–206 wpm, far above `../story.md`'s 140–150; for a multilingual audience stay ≤ 170. Every hook states the claim inside 15 s and two (Code Report, Matt Wolfe) say the plan of the video. Five of seven show a primary document on screen (paper, lab post, model card, system card); source links in the description range from 2 (TMP) to 29 (AI Explained), and the Code Report links none. Series identity is a fixed ident line, not a fixed script.

## 5. Editorial checklist

- [ ] **Primary first:** the official post, paper (arXiv/DOI), model card, system card or repo before any article or tweet. Secondary sources only for reaction, named as such. Builders and sellers are not neutral sources (Kapoor & Narayanan 2022, "Eighteen pitfalls to beware of in AI journalism", normaltech.ai/p/eighteen-pitfalls-to-beware-of-in, pitfalls 11–12) [practice].
- [ ] **Claims table filled** (§3): every number has its source, condition and the date read. A lab's own benchmark is said as "OpenAI's numbers" (Matt Wolfe: "these are from OpenAI posts, so take that for what it's worth") [measured].
- [ ] **Verify before releasing; speed or format never excuses inaccuracy** (SPJ Code of Ethics, spj.org/ethicscode.asp; a 2026 revision is in progress, cjr.org/feature/society-professional-journalists-spj-revising-the-ethics-code-ethical-precepts-ai-voice-content-creators.php) [practice]. A rumour story is about the rumour (Code Report: who said it, why it spread, what the papers actually say).
- [ ] **Limits get their own beat,** not buried at the end (pitfalls 13–14); numbers say what they measure (17).
- [ ] **No hype verbs or human comparisons:** "revolution", "changes everything", "thinks", "learns like us" (pitfalls 1–5); FTC rules in `../story.md` § Claims about AI.
- [ ] **Benchmarks honestly:** bars start at 0 (datawrapper.de/academy/why-our-column-and-bar-charts-start-at-zero; data.europa.eu/apps/data-visualisation-guide/starting-bars-at-zero) [practice]; for small differences use a dot plot with a labelled non-zero axis instead of cutting bars. Bar length computed from the value, never drawn: OpenAI's GPT-5 launch drew 52.8 % taller than 69.1 % (flowingdata.com/2025/08/07/openai-botches-the-charts-in-gpt-5-introduction/) [press]. Same benchmark, same setting, rivals the source also reports; the chart carries "Source: <org>, <date read>" and "lab-reported" when it is.
- [ ] **Quotes verbatim,** with speaker, venue and date on screen; a clip runs only the seconds your point needs, with spoken commentary (`../youtube.md` § 3–4). In France the quote exception requires short, justified quotes with author and source (CPI art. L122-5 3° a, legifrance.gouv.fr) and in Brazil "na medida justificada para o fim a atingir, indicando-se o nome do autor e a origem" (Lei 9.610/98 art. 46 III, planalto.gov.br/ccivil_03/leis/l9610.htm) [official text read via secondary copies; unverified as applied to video].
- [ ] **Disclose ties:** past sponsorship by the company covered is said aloud ("OpenAI has sponsored this channel in the past; this video is not sponsored" — Matt Wolfe) [measured]; paid promotion per `../youtube.md` § 4.
- [ ] **Corrections policy, public:** fix in the description's first line and a pinned comment, dated; if the error is in the picture, trim or blur in Studio (support.google.com/youtube/answer/9057455, /9057652; unedited videos over 100 k views may not save edits unless in YPP) [official]; or add an end chapter as 3Blue1Brown did ("Correction: … the '250,000 pages' estimate was a joke") [measured]. Wrong headline claim = new video or unlist, never silence. Log every correction in `script.md`.

## 6. Visual system: build once, reuse every episode

| Component | Holds | Rule |
|---|---|---|
| `TitleCard` | series ident + episode title + date | the date is part of the ident (Code Report says it aloud) |
| `ChapterCard` | 1–1.5 s, ≤ 3 words | named for the claim, feeds description chapters (`../youtube.md` § 7) |
| `BarChart` / `DotPlot` | values, unit, higher-is-better, source, date, highlight | bars from 0 enforced in code; dot plot may zoom, axis labelled |
| `QuoteCard` | verbatim text, speaker, role, venue, date, URL | text ≤ 25 words on screen; longer quotes paraphrased and marked so |
| `SourceLowerThird` | "Source: <org>, <doc>, <date>" | visible whenever anything third-party is |
| `ScreenFrame` | browser or terminal chrome around a recording, URL bar visible, highlight box | the URL is the attribution; zoom via `Camera.tsx` to ≥ 28 px text |
| `LimitCard` | the limit and its number | same weight as the claim card, never smaller |
| `Thumbnail` `<Still>` | 2–4 words + one logo or face | the hook frame (`../youtube.md` § 5) |

One palette, one type scale and one ident per series; the content of every episode changes. Matt Wolfe's AI-edited episode looked "like a lot of videos on YouTube" (purple background, animated text, presenter in a box) by his own account [measured]: generic templates are the risk `../youtube.md` § 3 names.

## 7. Never do (on top of `../youtube.md` § 3) and review checks

- [ ] A newer version of the model, paper or product exists? Search the vendor's page and Hugging Face for v+1 on the day; an outdated verdict is a P0.
- [ ] Your own test is in the episode, timed and scored. Speech model example (Mac): `uv pip install mlx-audio`, load once, time the first and a warm pass on your own narration, then the word error rate against the script with numbers normalised (`jiwer`); say on screen that clean synthetic speech is the easy case.
- [ ] A script shape with swapped nouns, or an episode without your own test, check or verdict: each episode needs a new angle and original analysis to stay clear of "inauthentic content" (support.google.com/youtube/answer/1311392) [official].
- [ ] A chart screenshot from the lab as the only evidence, a truncated bar axis, a chart without date and source.
- [ ] A rumour told as fact, or a "confirmed" not traced to a primary source.
- [ ] A quote cut so it says more than the speaker said; a cloned voice of a real person reading it (`../youtube.md` § 3).
- [ ] An AI narrator without disclosure where `../youtube.md` § 4 requires it; own voice is preferred for a news channel (trust, corrections said by you) [practice]. Voices in `../tools.md` § Narration.
- [ ] A Short that only works with the long video's context, or with a third-party clip over 60 s.
- Review adds to `../review.md`: open the claims table and tick every number against its source on screen; every chart's axis min = 0 for bars; every third-party frame has a lower third; limits beat present; corrections line ready in the description template.

**Seams for news:** a hard cut whenever the evidence changes (a new source, chart or test); one accent move at most (a blur or push into the own test); the own-test result on screen within 1 s of the turn, never an empty terminal.

## 8. Remotion recipe

Turnaround target [practice]: sources and claims table 1–2 h → script 1 h → VO 30 min → render from data 30 min → review 30 min. Everything that changes per episode is data; the components (§6) do not change.

`episodes/<date>-<slug>.json`:
```json
{ "series": "ucast news", "lang": "pt", "date": "2026-12-05",
  "sources": { "S1": { "org": "NVIDIA", "doc": "model card", "url": "https://huggingface.co/nvidia/parakeet-tdt-0.6b-v2", "read": "2026-12-05" } },
  "scenes": [
    { "id": "hook", "kind": "screen", "rec": "rec/hook.mp4", "vo": "…", "source": "S1" },
    { "id": "wer", "kind": "chart", "chart": { "type": "bar", "unit": "WER %", "higherIsBetter": false, "labReported": false,
      "source": "S2", "rows": [ { "label": "Parakeet TDT 0.6B v2", "value": 6.05, "highlight": true } ] } },
    { "id": "limit", "kind": "limit", "text": "English only · WER 11.88 at SNR 0", "source": "S1" } ] }
```

1. Add `chart`, `quote` and `limit` kinds to `storyboard.ts` and `Video.tsx` (`../remotion.md` § Starter kit); the episode JSON is the composition's `inputProps`, and `calculateMetadata` sets the duration from `src/vo.json`.
2. In `BarChart`, `domain = [0, max * 1.1]`; throw if a bar chart gets a non-zero minimum, and draw each bar as `value / max` of the track. The source line and date come from `sources[chart.source]`; a missing source fails the render.
3. Render all languages and formats from one bundle with `bundle()` → `selectComposition({inputProps})` → `renderMedia()` in a loop, one render at a time (remotion.dev/docs/dataset-render) [vendor].
4. Generate description chapters and the source list from the same JSON (scene starts ÷ fps; every `sources` entry with URL and date).
5. Shorts: a `Portrait` render of one story from the same JSON (`"scenes": ["hook","wer","limit"]`), captions burned in, opening on the payoff (`../social.md` § 7). YouTube Studio's own clip tool also cuts a Short from the long video and links back to it (support.google.com/youtube/answer/15824265) [official]; use it only when the 16:9 frame reads at 9:16.
6. Check: `scripts/check-mp4.sh`, `scripts/edge-check.sh` on both formats, master to −14 LUFS, then §7 review.


## Where the own test runs

The hands-on model test runs in the cloud, never on the user's machine: the vendor's free web demo, a Hugging Face Space, a free hosted model, or a Claude Code cloud session. Record the URL, the exact prompt, the output and the wall-clock time measured from our side. No local llama.cpp, mlx or ollama runs and no source builds: a 15B model on a 16 GB laptop leaves it unusable.

**Open weights on a cloud CPU (tested 05/12/2026, Qwen3.5-9B Q4_K_M).**
- Launch a one-time cloud scheduled task (`/schedule`, environment `claude-code-default`) on the skills repo. Its prompt writes everything to `bench/<model>/` on a branch `bench/<model>`, pushes it, and opens no PR. The video project then reads the files with `git show origin/bench/<model>:…`. A local subagent with remote isolation can fail in a repo whose `.git` is unusual; the scheduled task does not.
- The sandbox has 4 vCPU (Xeon, AVX-512) and 15 GB of RAM, with no GPU. A 9B model at Q4 fits, using 10.2 GiB peak RSS; anything past about 12B at Q4 does not.
- GitHub release downloads return 403 there, so llama.cpp is built from source in the sandbox, which takes about 4 min. That build is fine: it runs in the cloud, not on the user's machine.
- Speed is about 4 tok/s for generation and 22–32 tok/s for the prompt. With thinking on, which is the default for Qwen3.5, a one-line translation took 28 min, 6,453 thinking tokens for a 57-token answer. Cap each prompt (`-n 4096`) or also run it with thinking off, and give the run about 1 h. The wait itself can be the story; show it as a time-lapse with the real clock on screen.
- Measure TTFT through `llama-server` streaming (`llama-cli` does not print it), and peak RSS from `wait4` rusage when `/usr/bin/time` is missing.
- The official `Qwen/<model>-GGUF` repo may not exist; take unsloth or bartowski and name the repo on screen. If the model card has no release date, say none.
