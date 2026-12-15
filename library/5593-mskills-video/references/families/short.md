# Family: Short social (15–60 s, 9:16)

Product clip, tip, news snippet, cut-down of a long film, series episode. Platform specs, safe zones, the never-do list, music, AI labels and the generic 15/30/60 s beats live in `../social.md`: read it first; this file adds what is specific to the family. Checked 2026-12-05. [vendor] = a company's own word or data, [practice] = creator convention, no study, [unverified] = not confirmed at a primary source; studies are named as studies.

## 1. When to use, and the sub-formats

Use when the film is one idea a phone viewer gets muted in under a minute. Brand: ucast.me (`../brand-ucast.md`); audience: language learners, teachers, event organisers; one script per language (pt, fr, en), never a word-for-word translation.

| Sub-format | For | ucast.me use |
|---|---|---|
| Product clip | one feature, request → result | Langwave word saved, Spokenote dictation, Live subtitle on a phone |
| Tip | one habit the viewer can try today | "watch with the translation below, save 3 words" |
| Say it like a native | textbook form vs what people say | "Je ne sais pas" → "chais pas"; "Você está" → "cê tá" |
| Before / after | one pain, the same moment fixed | the talk nobody in row 8 understood → subtitles on every phone |
| Mini-dialogue | 2–4 lines of a real exchange, L2 + L1 | café order, "Pode repetir?" (Babbel's "How to flirt in German") |
| Myth vs fact | a wrong belief, refuted, with the reason | "You need a teacher to practise speaking" |
| POV | the viewer in a situation ("POV: the speaker switched to Portuguese") | event organiser, exchange student |
| Quiz with a pause | a choice, a held beat, the answer | Noslen's "Qual é o certo? a) / b)" |
| Series episode | same opener, numbered, a reason to follow | "A2 em 30 s, ep. 4" |
| Cut-down / news snippet | the strongest moment of a master film; one change and what it means | § 6; news rules in `../social.md` § 1 |

Evidence for the edu formats is thin, keep it in its place:
- The quiz and the pause rest on retrieval practice (Roediger & Karpicke 2006, *Psychological Science* 17(3), DOI 10.1111/j.1467-9280.2006.01693.x) and the pretesting effect: an attempted, even failed, answer before the explanation helps (Richland, Kornell & Kao 2009, *J. Exp. Psych.: Applied* 15(3), DOI 10.1037/a0016496). Both are lab studies, not short-video studies.
- Captions in L2 help L2 listening and vocabulary (Montero Perez, Van Den Noortgate & Desmet 2013, meta-analysis, *System* 41(3), DOI 10.1016/j.system.2013.07.013); bilingual subtitles (L2 + L1) beat captions on meaning recognition and L1 subtitles on meaning recall, but lose to captions on form recognition (Wang & Pellicer-Sánchez 2022, *Language Learning*, DOI 10.1111/lang.12495; eye-tracking, 112 learners).
- TikTok for vocabulary: one quasi-experiment with junior-high learners (Puspita et al. 2024, *JL3T*, DOI 10.32505/jl3t.v10i2.9411) and case studies (Lee 2024, DOI 10.4324/9781003367543-14) [found 2026-12-05, full texts not read: unverified]. Short video "works for learning" is not established; that a viewer watches it is.
- "6 minutes" (Guo, Kim & Rubin 2014, L@S, DOI 10.1145/2556325.2566239) is about MOOC lectures, not shorts; do not quote it for 30 s clips.
- Creator lore, no study: "one word per caption holds attention", "question hooks win", "loops double watch time", "say it like a native goes viral" [practice].

## 2. Beat sheets by sub-format (seconds)

The generic 15/30/60 rows are in `../social.md` § 5; these are the edu and product variants. Spoken budget 2.3–2.5 words/s; a learner-facing L2 line at ~1.8 words/s and said twice.

| Length | Tip / product clip | Quiz / say-it-like-a-native | Mini-dialogue / lesson |
|---|---|---|---|
| 15 s | 0–1.5 the result on screen + spoken hook · 1.5–10 three shots of the product doing it · 10–13 result held · 13–15 name on the last shot, cuts into frame 0 | 0–2 the question with a) / b) · 2–5 pause, a 3-2-1 bar, no VO · 5–11 the answer + why in one line · 11–15 the form said twice, slower the second time | 0–2 the situation in L1 ("Au café, à Lisbonne") · 2–11 two lines, each L2 then L1 · 11–15 the key phrase alone, said twice |
| 30 s | 0–2 hook · 2–7 the pain (a face, a moment) · 7–22 three steps, one shot each, 1.5–3 s cuts · 22–27 result · 27–30 name, loop | 0–3 question · 3–6 pause · 6–14 answer + why · 14–24 two more examples in context · 24–30 "comment the one you use" | 0–3 situation · 3–20 four lines · 20–26 the phrase to keep, said twice · 26–30 a cue to reply ("et toi ?") |
| 60 s | 0–3 hook · 3–10 why it matters · 10–48 three tips, each opening with its own on-screen number (re-hook every ~12 s) · 48–55 payoff · 55–60 "Part 2" tease or name | 0–3 question · 3–6 pause · 6–20 answer · 20–50 three related pairs, each a mini-quiz with a 1.5 s pause · 50–60 recap of the 4 forms on one card | 0–3 situation · 3–35 the dialogue twice (full speed, then slow with L1) · 35–50 the 3 chunks to reuse · 50–60 the viewer's turn: L1 prompt, 3 s silence, the model answer |

Rules: the answer never appears before the pause ends; the episode number sits in the first frame of a series; the L2 form is always spoken by a real voice or a voice labelled as generated (`../social.md` § 6).

## 3. Script templates with worked examples

**A. Langwave tip (30 s, en; fr and pt written apart).** Hook (0–2, on screen + VO): "Your series is already a language class." · Pain (2–7): a learner pausing a French series, rewinding, phone dictionary open. · Steps (7–22): "Turn on the subtitle." / "The translation sits below." / "Click a word: it's saved." Rebuilt UI in components, one action per shot. · Result (22–27): the saved-words list, three words from that scene. · Name (27–30): "Langwave, by ucast.me" over the last shot, framed as frame 0. Caption post: "Voice generated." if TTS. Claims: only what the site says (`../brand-ucast.md` § Apps).

**B. ucast.me Live event clip (15–30 s, pt for a Brazilian audience).** Hook (0–2): a phone in a hand, the subtitle appearing in French while the speaker talks Portuguese, on-screen "Ele fala português. Ela lê em francês." · Before (2–6): the same seat, a confused face, the speaker's words unreadable. · After (6–20): the big screen with the translated subtitle, three phones in three languages; organiser at the back nodding. · Name (20–30): "ucast.me Live: legenda traduzida no telão e no celular." Rules: the audience QR code on the projector is blurred or out of frame in the TikTok and Reels cuts (`../social.md` § 3); real event footage needs the speaker's and the audience's consent recorded in `credits.md`; a simulated or sped-up demo says so on screen.

**C. Language mini-lesson (30 s, pt for French learners, A2).** Kicker frame 0: "A2 em 30 s · ep. 4" + "Pode repetir?" · Situation (0–3, fr): "Tu n'as pas compris. Tu dis quoi ?" · Lines (3–20): "Pode repetir, por favor?" / "Mais devagar, por favor." / "O que quer dizer…?", each L2 in the accent colour, L1 below in ink-2, said at A2 speed. · Keep (20–26): the three phrases on one card, said once more. · Your turn (26–30): "À toi : demande de répéter." 2 s silence, then the model answer; the last frame is the episode card again (loop). Post text: the three phrases, written, for search.

## 4. Measured references

Downloaded with yt-dlp from YouTube Shorts on 2026-12-05 (TikTok and Instagram not tried). Cuts: ffmpeg `scene>0.3`, eye-corrected where flat white UI or animation fooled it (marked ~). First word: whisper-cli large-v3-turbo on the first 12 s, ±0.3 s. Caption y is the line's centre on a 1920-tall frame, from contact sheets. Loop: SSIM first vs last frame. Face share: frames with a human face / 16 sampled.

| Clip (id, date) | Length | 1st word | 1st text | 1st face | Cuts/10 s | Captions | Loop | Face | CTA |
|---|---|---|---|---|---|---|---|---|---|
| Duolingo "procrastinate" (xNXGmhQRwXU, 2026-12-01, 1.0 M views) | 15 s | 0.0 | 0.0 | cartoon 0.0 | 7.3 | word-by-word white pills, y ~215 | no (0.51), callback to the opening characters | 0 % | none |
| Duolingo "chuss chuss" (4JAs1ws2DCA, 2026-12-03, 756 k) | 23 s | 0.0 | 0.0 | cartoon 1.5 | ~7.5 | phrase, white, no box, y ~430 | no (0.53) | 0 % | none |
| Notion "5 tips for Custom Agents" (MbWtqeqzMHM, 2026-04-27) | 67 s | 0.0 | 0.0 | 0.0 (inset) | 2.1 | phrase in black box, y ~1550; big "Tip 3" titles | no | ~50 % | logo end card |
| Notion "What is Notion?" (ayes8sKbgA4, 2026-03-04) | 87 s | 0.4 | ~3.0 | never | ~1 (undercount) | none: kinetic type is the picture | no (0.97 = two white frames) | 0 % | logo |
| ElevenLabs "more than voice" (xhcJ3ttKFUo, 2026-11-12) | 38 s | 0.0 | 0.0 (tweet) | 0.0 | ~3.7 | 2–3 word chunks, grey box, y ~1500 | no (0.51) | ~90 % (inset) | "Try ElevenCreative today." |
| ElevenLabs "Podcasting" (H2y0qIMk6xk, 2026-11-23) | 28 s | ~0.8 | 1.5 | ~1.5 | ~1 | 2–3 word chunks, grey box, y ~1500 | no (0.35) | ~55 % | logo |
| Babbel "6 silly German words" (wxIJ5tpuyTc, 2023-01-27, 76 k) | 25 s | 0.0 | 0.0 | 0.0 | ~2.0 | word as title y ~400 + meaning; series banner y ~1530 | no (0.62) | 100 % | none |
| Babbel "How to flirt like a German" (YUM9Wp13GlI, 2023-02-12) | 33 s | ~1.0 | 0.0 | 0.0 | 2.1 | L2 orange over L1 white, y ~1370/1570 | no (0.71) | 100 % | none (punchline) |
| Speaking Brazilian "Que dia é hoje?" (HlhF4xQmFSk, 2026-05-17) | 101 s | 0.1 | 0.0 | 0.0 | ~0.5 (jump cuts) | phrase, PT dark pill over EN white pill, y ~1035–1350 | no (0.28) | 100 % | "acesse a lição completa" + URL |
| Speaking Brazilian "words change meaning" (XuG8oQz6sKI, 2026-09-28) | 167 s | 0.2 | 0.0 | 0.0 | ~0.7 | same bilingual pills | no (0.42) | 100 % | "Me diz nos comentários!" + URL |
| Prof. Noslen "Reporam ou repuseram?" (45uR5mFyW2w, 2026-11-27, 27 k) | 9 s | ~0.4 | 0.5 | 0.0 | 4.6 | typewriter phrase, white, y ~1080 | no (0.25) | 100 % | none (sketch) |
| Prof. Noslen "Nada haver? Nada a ver?" (S6nig2Vvtt4, 2026-11-26, 20 k) | 55 s | 0.0 | 0.0 | 0.0 | ~0.5 + board in at 2.5 s | karaoke, caps, 2–3 words, current word yellow, y ~1500; quiz board top half | no (0.62) | 100 % | "answer in the comments" |

What the table says: every clip speaks and shows text within 1 s (Notion's type-only film is the exception that proves the type is the hook); the language creators keep one face and almost no cuts, the brand animations cut every 1.3–1.5 s; not one is a seamless loop, they end on a punchline, a logo or a question for the comments; bilingual two-tier captions are the language-teacher standard; brand and edu captions often sit at y ~1500, below this skill's 1420 line (keep 1420: `../social.md` § 2). Not analysed: TikTok-native versions, retention graphs (owner-only data), Canva (two shorts, < 250 views).

## 5. Captions, hooks and loop endings

- **Timing:** narrate first, then word timings from Whisper: `npx remotion whisper transcribe public/vo/<id>.wav` → `Caption[]` JSON (official `remotion-captions` skill, `transcribe-captions.md`); align the script's words onto those timings and fail on any lost word (`../tools.md` § Captions). Group with `createTikTokStyleCaptions({captions, combineTokensWithinMilliseconds})`: 0 = word-by-word, 600–1200 = 2–4 word pages (remotion.dev/docs/captions/create-tiktok-style-captions) [vendor]. Each `text` keeps its leading space.
- **Style by sub-format:** product clip and tip, 2–4 word pages with the spoken word in `phos` (Noslen, ElevenLabs pattern); lesson and mini-dialogue, two tiers, L2 line 64–72 px Archivo 700 in `phos`, L1 line 44–52 px in `ink-2` below, static per line so a learner can read both (Wang & Pellicer-Sánchez 2022); word-by-word pops only for punchy hooks, never for an L2 line being learned [practice]. When a brief asks for "per-word captions" on an L2 line, keep the whole line on screen and highlight the spoken word (karaoke); that satisfies both.
- **Voice language in a learner tip:** instructions as on-screen text in the learner's L1; the voice says only the L2 example lines (a L1 narrator repeats the screen; L2 instructions are too hard at A2). Repeat the key line slower at the end. Kokoro pt-BR voices: `pf_dora`, `pm_alex`, `pm_santa` (lang code `p`); have a native speaker check colloquial forms ("cê tá", "tô") before posting.
- **Position:** centre of the caption block at y ~1150–1350, all text inside y 360–1420 and x 60–960 (right 120 px clear); a title or quiz board in y 360–800; the face between them. Box `rgba(8,13,15,0.8)` or a 2 px shadow; ≥ 4.5:1.
- **Hooks that fit ucast.me:** the result first ("Ela lê em francês o que ele diz em português") · the wrong form ("Arrête de dire *je suis d'accord avec ça*") · a choice ("a) nada haver b) nada a ver") · a number ("3 phrases pour survivre à un café à Lisbonne") · POV ("POV: le prof passe au portugais") · the pain in one line ("Row 8 didn't get a word") · the series kicker ("ep. 4"). Each reads muted in frame 0; no "Wait for it", no fake suspense.
- **Loop endings:** last shot = first shot's framing, colour and motion direction (SSIM ≥ 0.90, `../social.md` § 7); or the last line completes into the first ("…and that's why" → frame 0 "Your series is already a language class"); or the episode card closes and opens. A punchline or a question for the comments is a fine ending too: none of the measured accounts loops.

## 6. Cut-down from a master film

Step 0, when the master was not built on the starter's storyboard: port the shots you keep into a new board (`export const short` in `src/storyboard.ts`, plate, focus, VO file, music level each), then cut from that board.

Re-hook picture: a hook that previews a later moment uses a different framing from that moment (wider, letterboxed, another angle), or the build-up to the turn plays like a rewind. Check frame 0 against the first frame of every later shot: `ffmpeg -i out/final.mp4 -i out/shot.png -lavfi "[0:v]trim=end_frame=1[a];[a][1:v]ssim" -f null -`; SSIM ≥ 0.6 flags a repeat.

Ending on the last shot instead of an end card: mark it `endHold: true`, land the name on it, and freeze grain and drift for the last 2 s so the hold is completely still.

1. **Master once, at 16:9 or 9:16, with the cuts in mind:** each story beat a self-contained shot of 3–8 s, the VO one file per scene, captions from the script (SKILL.md § Video families).
2. **Pick the moment:** the shot with the payoff (the subtitle appearing, the smile), not the opening. 15 s = that payoff + one shot of the pain before it; 30 s = pain, product, payoff. Cut everything before the moment that works (Descript, descript.com/blog/article/edit-short-form-video) [vendor].
3. **Re-hook:** a new frame 0 line written for the cut, on screen and spoken (record a 2 s VO pickup; do not reuse the master's slow opening line).
4. **Reframe,** never centre-crop: focal point per shot, crop window, push instead of pan, letterbox the two-shots (`../plates.md` § 7).
5. **Re-time captions** to the cut's VO and re-run the y 360–1420 check; drop the end card for TikTok/Reels and put the name on the last shot.
6. **One project, many cuts:** each cut is a storyboard (a list of scene ids from the master plus a `hook` scene), rendered from the same source, never re-encoded from another cut. Name files `<slug>-<cut>-<lang>-<platform>.mp4`.

- After any prompt to the viewer ("À toi.", "Repeat", a quiz question), hold ≥ 3 s with the line on screen before the end, in every length.
- What the story says happened, the pictures show: a list of three saved words needs three saves on screen, or a caption that says the others came earlier.

- **Viewer turn:** during the pause no Portuguese chunk of the answer is on screen (OCR every frame of the pause; any visible answer word fails), and the hook that showed the answer leaves before the pause. The prompt names the function ("Il parle trop vite : demande-lui de ralentir") and the model answer is exactly the phrase taught for it.
- **Gloss at the payoff:** fully in the learner's language; a culture word stays in L2 only with a bracket (« pão de queijo (petit pain au fromage) »).
- **Fast vs slow line:** the not-understood line is shown as hidden or blurred, never fully printed, and the slow repeat is at least 1.5× its length.
- **Muted hook at phone size:** look at frame 0 at 360 px wide and read only text set at ≥ 56 px (at 1080 wide); the hook must make sense from that alone. A number or word the hook depends on never sits in a small kicker.
- **No face at the payoff:** name the reaction stand-in in the storyboard's `payoff` (a counter that ticks, a list that grows, a waveform that lands as text); a button lighting up alone is not a reaction.

## 7. Never do (on top of `../social.md` § 3) and review checks

- Never show the answer before the quiz pause ends; never have the L1 line disagree with the L2 line.
- Never teach a form from TTS alone without checking it with a native speaker or the teacher; never invent slang ("say it like a native" says where: Rio, Lisbon, Paris).
- Never show a scannable QR code (Live projector, slides) in a TikTok cut; blur it.
- Never film learners or an audience without recorded consent; no minors.
- Never reuse the master's opening as a short's opening; never post the same cut twice as new.
- Never cut a language-teacher style clip faster than the learner can read both caption lines (≥ 1 s + 0.3 s per word).
- Review adds: frame 0 states the hook muted; series kicker present; L2 and L1 spelled right (read every caption frame, pt/fr accents); pause length ≥ 2 s; caption block inside y 360–1420 on the 360 px-wide sheet; loop SSIM or a named non-loop ending; post text carries the phrases for search.

## 8. Remotion recipe

`Portrait` (1080×1920, 30 fps) already exists in `starter/src/Root.tsx`. Add a `Short` composition whose props are the series fields, with duration from the scenes:

```tsx
import { Composition } from "remotion";
import { z } from "zod";
import { createTikTokStyleCaptions, type Caption } from "@remotion/captions";

export const shortSchema = z.object({
  series: z.string(), episode: z.number().int(), lang: z.enum(["pt", "fr", "en"]),
  hook: z.string(), lines: z.array(z.object({ l2: z.string(), l1: z.string(), seconds: z.number() })),
  captions: z.string(), pauseSeconds: z.number().default(0),
});

<Composition id="Short" component={Short} schema={shortSchema} width={1080} height={1920} fps={30}
  durationInFrames={900} defaultProps={{ series: "A2 em 30 s", episode: 4, lang: "pt", hook: "Pode repetir?",
    lines: [], captions: "captions/ep4.json", pauseSeconds: 0 }}
  calculateMetadata={({ props }) => ({ durationInFrames: Math.round(30 * (2 + props.pauseSeconds +
    props.lines.reduce((s, l) => s + l.seconds, 0) + 2)) })} />
```

Per-word captions inside `Short`: load `staticFile(props.captions)` with `delayRender`, then `const { pages } = createTikTokStyleCaptions({ captions, combineTokensWithinMilliseconds: 800 })`; render each page in a `<Sequence from={page.startMs / 1000 * fps} durationInFrames={...}>` and colour the token whose `fromMs ≤ now < toMs` with `phos`. For an L2 line being learned, use the kit's `KaraokeLine` instead (`starter/src/kit/`, `../remotion.md` § UI kit): `<KaraokeLine words={toWords(json)} startFrame={voStart} l1="Je suis sérieux." boxed />` keeps the whole line static, lights the spoken word and puts L1 under it; `toWords` reads `{word, start, end}[]`, `Caption[]` or the `whisper-cli -ml 1 -sow -oj` JSON.

A one-object tip (the camera follows one player, no cuts) is built from the kit, not the scene kinds: `Player` at `PLAYER.inShort` (960×540) on the 1080×1920 canvas with its `box` from `layoutAt(frame, layouts)` so it changes size instead of cutting (`Morph` for any other container), `KaraokeLine` in its `overlay`, `Cursor` with a `click` key on the word (or anchored inside it with `KaraokeLine`'s `slot`), `WordCard` + `WordList` for the saved word. `KitDemo` registered at 1080×1920 shows that layout. Or install the Basic Captions element (`npx remotion elements use https://www.remotion.dev/elements/captions/basic-captions/ --composition Short --yes`) per the official `remotion-captions` skill and restyle it with the brand tokens.

Series render, one episode per props file, same template:

```bash
npx remotion render Short out/a2-ep4-pt-tiktok.mp4 --props=./episodes/ep4.pt.json --color-space=bt709 --crf=16
npx remotion still Short out/a2-ep4-cover.png --props=./episodes/ep4.pt.json --frame=0
```

Then `../social.md` § 7 steps 2–6 (safe-zone check, loop SSIM, per-platform variants, upload line).
