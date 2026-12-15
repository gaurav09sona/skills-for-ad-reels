# Family: Product (explainer, launch, feature demo, tutorial)

30–90 s films where the product does the work on screen. For the site, YouTube, Product Hunt and launch pages. Checked 2026-12-05. Tags: [measured] = counted here from the downloaded film, [vendor] = a platform's or company's own word, [practice] = convention with no study, [unverified] = not confirmed at a primary source. Story, motion, sound and review rules are already in `story.md`, `craft.md`, `review.md` and `remotion.md`; this page adds only what is particular to product films.

## 1. When to use, and the four sub-types

Use it when the viewer must leave knowing what the product does and wanting to try it. For who-we-are films, use Brand. For 9:16 clips, use `social.md`. For the YouTube long form, use `youtube.md`.

| Sub-type | Job | Length | Voice | Ends on |
|---|---|---|---|---|
| Explainer | an unknown product: who it is for, the problem, how it solves it | 60–90 s | VO usually needed | URL plus trial |
| Launch | something new from a known product: what changed | 30–60 s | music and type are enough (§ 4) | name, tagline, URL |
| Feature demo | one feature, one moment, request → result | 20–45 s | type or a short VO | the feature name, URL |
| Tutorial | the viewer does a task after watching | 60–90 s per task; chain longer tasks as chapters | VO and step captions | the finished result, the next step |

**A launch can skip the struggle. An explainer cannot.** The measured launches (§ 4) open on the UI because their audience already knows the problem. ucast.me is unknown, so its films need the fall. The ucast.me event film scored 5.8/10 because the struggle and the reaction were never visible (`plates.md` § 6). In a product film, show the struggle inside the product: the third rewind, the empty field, the wrong subtitle. Show the payoff as a change of behaviour: the playhead that no longer stops, the person who now raises a hand.

## 2. Structures with timings

The turn sits at 65–75 % (`story.md`). Hold the end card for at least 2 s (`review.md`).

| | 30 s (demo or launch clip) | 60 s (explainer) | 90 s (launch or explainer) |
|---|---|---|---|
| Hook | 0–3 the problem visible in the UI, or the payoff first | 0–5 a person and the moment it goes wrong | 0–5 cold open on the result |
| Fall | 3–8 the struggle, a repeated failed action | 5–15 the struggle grows, 2 beats | 5–20 the problem, from the viewer's side |
| Product | 8–20 one feature, request → result in one chain | 15–40 at most 2 features, one of them the hero | 20–62 three moments, 12–15 s each, one feature per moment |
| Turn | 20–23 the proof: the behaviour changes | 40–46 the reaction shot | 62–68 the real output and the person who changes |
| Close | 23–27 one claim, at most 2 lines | 46–55 the new normal | 68–84 what you get: platforms, the condition of each claim, the trial |
| End | 27–30 logo, URL, held still | 55–60 end card | 84–90 end card |

Tutorial: 0–5 show the finished result first (preview the task; van der Meij & van der Meij 2013, *Technical Communication* 60(3), 205–228). Then one numbered step per segment, 8–20 s each, with a clear start and end. The step caption stays on screen while the step plays. Finish on the result and one line on where to go next. Keep each task video short, about 3 min at most, cut into segments (van der Meij 2013, as summarised by eLearning Industry; the exact 8 guidelines are [unverified]; revised to 11 by van der Meij & Hopfner 2022, *Technical Communication* 69(3)). For educational video, Brame (2016) adds cutting everything that is not the task, and signalling (*CBE—Life Sciences Education* 15(4) es6, DOI 10.1187/cbe.16-03-0125). Guo et al. (2014) found that viewers re-watch and skim tutorials, so give chapters and stable step numbers [practice inference].

## 3. Script template, and a worked ucast.me example

```
Product · sub-type · length · formats · where it plays
Viewer (who, what they already know) · the one sentence to repeat
Protagonist · the struggle as a visible action in the UI · the payoff as a changed behaviour
Feature: the ONE thing it does (copied from the product page, with its condition)
| t | role | on screen (UI state, cursor, zoom target) | VO or type | honesty label |
End card: name · one line · URL · trial or price condition
Fake data: names, texts and media used, with their licence
```

**Langwave, "The word that stays", feature demo, 30 s, 16:9 master and 9:16 cut.** Sentence to repeat: "Click the word. It stays." Feature, from the site: subtitle over any video with the translation below; click a word to save it (`brand-ucast.md`).

| t (s) | Role | On screen | VO (≈ 40 words, music under) |
|---|---|---|---|
| 0–3 | hook | A French cooking video, subtitle «Épluchez les pommes de terre». The playhead is dragged back. | "Third time." |
| 3–8 | fall | Two more rewinds. A small counter reads ↺ 3. The cursor hesitates over the word. | "Still lost on one word." |
| 8–13 | build | Langwave turns on: the Portuguese line slides in under the French. Zoom 1.6× on the two lines. | "Langwave puts your language under the line." |
| 13–19 | build | Click on «Épluchez». The word card opens, then flies to the saved list. Zoom follows the card. | "Click the word. It stays." |
| 19–25 | turn (65–75 %) | Another video, «Épluchez les carottes». The playhead does not stop. Pull back to the full player. | "Next week, it comes back. You don't stop." |
| 25–30 | end | Langwave · ucast.me, "Learn a language with the videos you already watch.", ucast.me/en/langwave, held still. | (music resolves) |

Honesty: the card says "Simulated playback" whenever the UI is rebuilt rather than captured. Before claiming that saved words are marked in later videos, ask the owner; the turn above only claims the learner's own change. Use your own or CC footage for the cooking video and record it in `credits.md`. Before narrating, get the spoken form of "Langwave" from the owner (`brand-ucast.md` § Lexicon).

## 4. Measured references

Seven official films, downloaded at ≤ 480p on 2026-12-05. Shots were counted with ffmpeg `select='gt(scene,0.3)'`. The UI share and the time of first UI were read from 1 fps contact sheets. All [measured] unless marked.

| Film (channel, date) | Length | Shots (mean) | VO | First UI | Real UI share | How the UI is shown | CTA |
|---|---|---|---|---|---|---|---|
| Introducing Linear Agent (Linear, 2026-03-24, youtube.com/watch?v=mRql2VJ99gM) | 55 s | 1 continuous camera | none, music | 0 s | ~78 % | one tilted 3D plane with depth of field; the camera travels from prompt to result | "Linear. At your command." and logo, no URL |
| Introducing v0 (Vercel, 2023-10-11, ?v=By9wCB9IZp0) | 47 s | 1 continuous | none | 3 s (prompt), 13 s (app) | ~77 % | flat full-screen UI, prompt typed, pan and zoom, cursor | v0.dev, Vercel logo |
| Introducing Loom AI (Loom, 2023-08-29, ?v=apqd3aEMnuY) | 47 s | 1 continuous | none | 7 s | ~51 % | rebuilt UI cards floating on a brand background, a caption over each, webcam bubble | logo only |
| Introducing Notion 3.0: Agents (Notion, 2025-09-18, 15.8 M views, ?v=R1cF4T4lgI4) | 90 s | 7 (12.8 s) | none | 4 s | ~64 % | clean rebuilt UI with cropped zooms; a mascot carries the emotion; full-frame typed prompt | "Get started at notion.com" |
| Introducing Figma Motion (Figma, 2026-06-25, ?v=l3HuAYXyOTo) | 68 s | 21 (3.2 s, median 2.0) | none | 4 s | ~81 % | close crops of one control, oversized cursor, teammates' cursors | "Set your ideas in motion" and logo |
| Eleven v3 cinematic launch (ElevenLabs, 2025-06-12, ?v=nuT-L5Dq1yM) | 75 s | 2 | the product's own voices, ~145 words (~116 wpm) | 11 s | ~33 % | glass UI cards on a gradient, plus abstract orbs | logo |
| Arc 1.0 (The Browser Company, 2023-07-25, ?v=n5Vwrj1gEWs) | 34 s | 20 (1.7 s, median 1.2) | none | 26 s | ~12 % | archive footage of failed "v1.0" inventions, then a UI collage | "download now · arc.net" |

What the numbers say:
- 6 of 7 have no narrator: on-screen type of ≤ 7 words carries the script. The voice product (ElevenLabs) lets its own output be the sound. For ucast.me, the subtitle and the dubbed voice can be that sound.
- 3 of 7 are a single camera move over the UI, so the cut count undercounts change. Measure the camera moves, not the cuts.
- The UI appears by 4 s (median) and fills about 64 % of the time. Arc is the exception and is a brand film.
- 3 of 7 put a URL on the end card.
- None films a person using a device. Faces appear only as a product feature (Loom's webcam bubble) or as archive footage. Fine for a known brand; for ucast.me, see § 1.

## 5. Showing the product

- **Record or rebuild.** Record when the claim is about real behaviour (speed, output quality, an app-store preview) or the UI changes often. Rebuild in components (`plates.md` § 3, `craft.md` § Showing the product) for hero shots, for layouts that differ per format (9:16), and for UI that is not shipped yet, labelled. The ucast.me default is a rebuild unless the owner asks for captures (`brand-ucast.md`). Mixed is normal: rebuild the frame and chrome, and play a captured clip inside it.
- **Capture setup.** Record at 2× of the output (a 1920×1080 window on a Retina display gives 3840×2160) so that a 2× zoom stays sharp. Use 60 fps for scrolling. Use light or dark mode to match the brand. Hide the dock, notifications, bookmarks and extensions. Set the system cursor larger, or hide it and draw it in Remotion. Turn off "Do Not Disturb" badges [practice]. Screen Studio does auto-zoom on clicks, cursor smoothing, a cursor that hides at rest, motion blur, and speed-up of typing; it exports up to 4K/60 (screen.studio) [vendor]. Its zoom is the reference look to copy in code.
- **Zoom and pan.** One zoom target per beat: the field being typed in, then the result. Arrive one beat before the click, and hold while it resolves. Zoom so the UI text is ≥ 28 px on screen. Pull back to show where it sits (`craft.md` § Motion, Camera). At most one zoom level change per 2 s; 1.4–2.5× is the useful range [practice].
- **Cursor.** Draw it with curved paths and spring easing, with a click pulse (`craft.md`). Path length matches the real task. The cursor never teleports, except over a labelled cut.
- **Fake data.** Plausible names from the audience's world, not "John Doe" or "Acme" (v0 used "Acme Inc", which reads as template). No real customer data, no real e-mails or faces without a release. Numbers that add up. Dates that do not age the film (Apple forbids them in previews). One language per take, matching the script.
- **One feature, one moment.** Each moment is one request → result chain, 8–15 s, with one zoom target, one caption and one sound accent. A second feature needs its own moment or its own video [practice; matches Mayer's segmenting and coherence, `craft.md`].
- **Speed and honesty.** Show a sped-up section with "2× speed" on screen (`story.md` § Claims). Real-time processing must not be compressed without a label. A rebuilt or staged UI carries "Simulated" or "UI simplified" in the corner or on the end card. Show output that the product really produces with that input. The disclosure for login, subscription or in-app purchase goes on screen or on the end card (Apple, below).

## 6. App store and launch platform rules

- **Apple App Store app preview** (developer.apple.com/app-store/app-previews, /help/app-store-connect/reference/app-preview-specifications, Review Guideline 2.3.4) [vendor]:
  - Length and number: 15–30 s, up to 3 per language, device-specific.
  - Format: H.264 10–12 Mbps or ProRes 422 HQ, ≤ 30 fps, ≤ 500 MB, stereo AAC 256 kbps; iPhone 886×1920 or 1920×886, iPad 1200×1600; poster frame defaults to 5 s.
  - Content: "previews may only use video screen captures of the app itself"; narration and text overlays are allowed. "Don't film people interacting with a device, such as an over-the-shoulder angle or fingers tapping the screen." Touch hotspots are allowed. Apple recommends native resolution "rather than zooming in", and plain dissolves or fades.
  - Banned or required: no prices, no dated or seasonal references; disclose in-app purchase, subscription or login; text readable and plays muted by default.
  - So a store preview is a different cut from the site film: captured footage only, no rebuild, no device frame shown with hands.
- **Google Play preview video** (support.google.com/googleplay/android-developer/answer/9866151) [vendor]:
  - One public or unlisted YouTube URL, not a playlist, with no timecode; ads and monetization off, not age-restricted, embeddable.
  - Only the first 30 s autoplay, so the feature goes first.
  - Landscape or portrait with no black bars; localise the UI, the type and the audio.
- **Product Hunt** (help.producthunt.com, "Build your product page") [vendor]:
  - Video is "optional but recommended" and "doesn't need to be polished"; gallery images: at least 1, at 1270×760.
  - Video by link; that it must be YouTube, that it shows as the first gallery item, and the "53 % of Products of the Day had video" figure are [unverified] (third-party guides).
  - Put the 30–60 s launch cut there, with the feature in the first 5 s and burned-in type, since it plays muted in the gallery [practice].

## 7. Never do, and review checks

Never:
- a feature list with no protagonist;
- the UI first appearing after 10 s in a demo;
- two features in one moment;
- text the zoom crops while it is being read;
- a compressed wait shown as real time;
- "AI does it for you" over a staged result;
- generic stock UI or another product's chrome;
- Lorem ipsum or Acme;
- a laptop mockup on every shot (keep device frames for mobile);
- a hand-held phone in an app-store preview;
- prices or dates in store videos;
- an end card without a URL, unless the brand is a household name.

Add to the `review.md` checks:
- [ ] Muted, with the product name hidden, a stranger can say what the product does after one viewing.
- [ ] The struggle is a visible action and the payoff a visible change of behaviour or face (not a VO claim).
- [ ] Every moment is one request → result, and every result is real output or labelled.
- [ ] UI text ≥ 28 px at every hold, and nothing the viewer must read is cropped by a zoom (360 px sheet).
- [ ] Each speed-up or simulation is labelled on screen, and the claims match the product page today.
- [ ] Store cuts pass § 6. The tutorial result appears first, and the step numbers are stable across chapters.

## 8. Remotion recipe

Captured clips go in `public/rec/`. `<Video>` from `@remotion/media` takes `trimBefore` (in frames), `playbackRate`, `muted` and an `objectFit` prop (not CSS; checked in 4.0.548, where `trimAfter` is deprecated for `durationInFrames`). Wrap it in the starter's `Camera` so the zoom and pan, the cursor and the overlays share one coordinate space (recording pixels):

```tsx
import { Video } from "@remotion/media";
import { AbsoluteFill, staticFile, useVideoConfig } from "remotion";
import { Camera, type Shot } from "./Camera";
import { brand } from "./brand";

export const Demo = ({ src, fromS, speed = 1, shots, step, children }: {
  src: string; fromS: number; speed?: number; shots: Shot[]; step?: string; children?: React.ReactNode;
}) => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ background: brand.colors.screen }}>
      <Camera shots={shots}>
        <Video src={staticFile(src)} trimBefore={Math.round(fromS * fps)} playbackRate={speed} muted objectFit="contain" />
        {children /* kit pieces in recording px: <Cursor>, <Toggle>, <WordCard>, <Window> (starter/src/kit) */}
      </Camera>
      {step && <div style={{ position: "absolute", left: 96, bottom: 72, fontFamily: brand.fonts.mono, fontSize: 32, color: brand.colors.ink }}>{step}</div>}
      {speed !== 1 && <div style={{ position: "absolute", right: 96, top: 54, fontFamily: brand.fonts.mono, fontSize: 28, color: brand.colors.ink2 }}>{speed}× speed</div>}
    </AbsoluteFill>
  );
};
```

- Shots: `[{at: 0, x: 960, y: 540, zoom: 1}, {at: 18, x: 700, y: 420, zoom: 1.8}, {at: 60, x: 700, y: 420, zoom: 1.8}, {at: 78, x: 960, y: 540, zoom: 1}]`. Repeat a key to hold, and let the move end one beat before the click.
- Captions: VO captions follow `remotion-captions`. Step captions are separate from VO captions: put them in the step slot, and keep VO captions at the bottom centre.
- Use the 9:16 layout, not a crop (`plates.md` § 7, `social.md`). Start the store cut as its own composition at 886×1920, ≤ 30 fps, captured clips only.
- Rebuilt UI: start from the UI kit (`starter/src/kit/`, `../remotion.md` § UI kit) and copy `KitDemo.tsx` as the film's skeleton: `Player` (playhead from `{at, t, scrub?}` keys, so a rewind visibly undoes the video; `label="simulated interface"`), `Cursor` (`{at, x, y, click?, dragTo?}`; grab the knob at `playheadAt(box, t, length)`), `Toggle` in the player's `barRight`, `KaraokeLine` for a subtitle, `WordCard` + `WordList` + `slotAt` for "save it", `Window` for any other app, `Morph`/`layoutAt` for a panel that grows instead of a cut. Same tokens, UI-snap easing (`craft.md` § Motion). A live subtitle appears in chunks, not letter by letter (`plates.md` § 3).
- Keys on the same frame are a cut; the kit accepts them. Starter `Camera` shots still need strictly increasing `at` (a cut = two keys on consecutive frames).
