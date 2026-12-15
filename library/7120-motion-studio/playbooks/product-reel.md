# Playbook: Product reel

A short film that shows a product or service working, built from real UI. Typical subjects: a church website, an ad-grant or SEO service, a software product, a client church launch. Load it at setup (SKILL.md phase 0). references/house-rules.md applies in full. Any cut that runs as a Meta ad also follows playbooks/meta-ad.md.

## Defaults

`new_project.py --type product-reel` sets these (plan I7).

| Setting | Default |
|---|---|
| dur | 30 s (20-30 s) |
| fps | 30 |
| formats | 16x9 (primary), 9x16, 4x5 |
| subframes, shutter | 8, 0.5 centered |
| audio | ElevenLabs music as `track` mode, plus ElevenLabs sfx files. Ask the user before spending credits. vidIQ music is the fallback; synth punchy is a last resort, flagged to the user. The scaffold leaves `synth`/`punchy` in place as a placeholder until the track exists. |
| loudness | -14 LUFS, true peak -1.0 dBTP |
| deliver.targets | youtube, meta, web, phone-preview |
| alpha, loop | no, no |
| brand | your brand (`--brand <your-brand>`); a client launch uses the client's captured kit for its content |
| Project folder | Your own motion folder, e.g. `Motion/<slug>-<yyyy-mm>/` |

## What matters here

- **Real UI only.** Every screen comes from `capture.py site` or `capture.py element` at device scale 2. Crop and animate the real thing. Never invent a screen, a dashboard, a number or a state the product does not have.
- **No prices on camera.** Never show prices or savings claims unless the user asks. Never put your pricing next to tool pricing.
- **One real proof number.** Only a number the user or brand kit approves. Any other number needs a source in docs/sources.md and the user's OK.
- **Brand.** Your own text uses the brand kit (its fonts, accent and dark canvas). Captured client UI keeps its own brand. Follow the kit's copy rules and no em dashes.
- **Audience.** The audience the brand kit serves. Never pitch a product as a fix for a smaller or weaker version of that audience.
- **Every format composed.** 16x9, 9x16 and 4x5 each laid out with `pick()`, never cropped from another. 9x16 fills the Reels band (x 65-1015, y 269-1248).
- **Unlaunched products stay private.** Confirm in intake before an unreleased product's UI appears anywhere public.

## Intake specifics

Pre-fill from the request, the product's notes and a site capture, then ask only what is open.

| Question | Pre-filled answer (Recommended) | Notes |
|---|---|---|
| Which product? | The one named in the request | One product per reel |
| Which real screens? | Live public pages, captured at 1440 and 390 wide | Client dashboards, ad accounts or analytics: the user names the account and the numbers that may show (confirm in intake) |
| Which three features? | The three a buyer would pay for, drafted from the product page | Each must be a real action the UI performs |
| Proof number? | A sourced number from the brand kit | Or a sourced product metric the user approves |
| CTA and destination? | The product's landing page | confirm the URL; it goes on the end card and in sources.md |
| Where will it run? | YouTube 16:9, Meta 4:5 + 9:16, and a muted landing-page loop | The I7 targets cover all of them |
| Length? | 30 s | 24 s when the features are simple |
| Client launch: who approves, and whose logo signs? | The client approves its content; your brand signs a portfolio cut | confirm in intake |

Never ask about prices (they stay off camera), fonts, colours or specs.

## Structure

Grid: 120 BPM, 4/4, `beat_offset` 0. A bar is 2 s, so 30 s is 15 bars. Something new every 2-4 s.

| Bars | Time (s) | Beat | On screen | Cue |
|---|---|---|---|---|
| 1-2 | 0-4 | Hook | The problem in about 5 words of huge kinetic type, building in word by word on springs (a mark by 0.15 s, fully legible by about 1.0-1.3 s), never finished at frame 0 | `hook` |
| 3-4 | 4-8 | Product | The product appears and its real UI assembles piece by piece, on the beat | `product` |
| 5-6 | 8-12 | Feature 1 | A UI moment: the cursor does a real action on the downbeat; a caption names the benefit | `f1` |
| 7-8 | 12-16 | Feature 2 | Same grammar, a different action | `f2` |
| 9-10 | 16-20 | Feature 3 | Same grammar, a different action | `f3` |
| 11-12 | 20-24 | Proof | One real number lands and holds | `proof` |
| 13-15 | 24-30 | Lockup + CTA | The logo lockup lands on the 24.0 downbeat, the CTA is legible by 25.0, both hold to the end | `logo`, `cta` |

- A 24 s cut (12 bars): hook 2 bars, product 1, each feature 2, proof 1, lockup 2.
- Holds use the social rule: the larger of 2.0 s and 0.5 s + words / 3. A feature caption of 6 words needs 2.5 s, which a 2-bar feature allows. The end card holds at least 2.5 s.
- **The cursor.** Position runs on `track()` with the `default` spring; the press uses `snappy`. It moves like a hand: travel, settle, then click on the beat. The UI responds on the click.
- **Before and after.** Capture both states of every action with `capture.py element`. capture.py never clicks, so when a state needs a click or a login to reach, ask the user for a URL or a screenshot that shows it. Never fake the after state.
- **Zoom.** Never show a capture larger than its own pixel size: a 2880 px capture fills at most 2880 px of frame. For a closer look, capture that element on its own.
- **The landing-page variant** is the same reel, muted (web target). If the page loops it, the jump from the end card back to the hook is a hard cut. A seamless hero loop is a separate piece (playbooks/loop.md).
- `poster_t` defaults to half the film, a feature moment that is fully built. Every thumbnail comes from `poster_t`, never from frame 0 or a mid-entrance frame.

## Copy

- Every line goes through your own copy/voice skill if you have one, then the copy check (references/intake.md).
- Hook: the problem from the viewer's side, about 5 words, sentence case.
- Feature captions: one line each, 6 words at most, naming what the viewer gets.
- End card: the CTA in 4 words at most, plus the destination when it helps.
- Never: prices, savings claims, words the brand kit bans, small-church framing, em dashes.

## Look

| Style | Use it when |
|---|---|
| UI Morph | The product is one interface: a container morphs between real UI states while a cursor drives every change |
| Native UI | The product lives on familiar surfaces: a search result, a map pack, a social feed, an inbox |
| Swiss Grid | Several features need clean structure; captures sit in a strict grid with bold labels |
| Data Story | The proof or the product is a number, sourced and approved |

- Two of these become the style frames. Pick the pair ledger.md hasn't used lately for product reels.
- Captured UI stays flat: no glows, gradients or shadows on its chrome.
- Editorial Kinetic may carry the hook type only. Cinematic Title, Scripture Light and Retro Broadcast don't fit product work.

## Sound

- Music is an ElevenLabs track (`audio.mode` `track`, `stretch_to_bpm` true), 120 BPM, -14 LUFS, true peak -1.0 dBTP (references/sound.md). Ask the user before spending credits. vidIQ music is the fallback; synth `punchy` is a last resort and gets flagged to the user, because it sounds cheap next to a real track.
- Effects are ElevenLabs sfx files placed as timeline entries `{"t", "file", "anchor"?, "gain_db"?, "pan"?}`: a click on every cursor click, on the same frame; a pop as UI pieces assemble; a whoosh on big moves; a riser ending on the proof downbeat (set `anchor` to the file's length so it ends at t); a thump under the logo lockup at 24.0; a shimmer on the CTA.
- SFX sit 12-20 dB under the music and each belongs to a visual event.
- The 16x9 cut carries the sound on YouTube. The web cut ships muted, so the picture must work alone.

## QA specifics

Beyond the critique loop (references/critique.md) and `python qa.py all`:

1. **Provenance.** Every UI image in scene.js maps to a row in docs/sources.md (URL, capture date, file). Put each feature still beside its capture: the same UI, the same data.
2. **Prices.** Search scene.js and the captures for "$", "/mo", "per month", "save", "off" and percentages. Remove any hit the user has not approved (a `--hide` selector at capture time removes it cleanly).
3. **Sharpness.** No capture shown above its native pixel size. Check `render.py strip --at <zoom moment>` for soft text.
4. **Cursor on the beat.** `render.py strip --at <click time>`: the press lands on the click frame, and the `click` SFX at the same time in audio/score_report.json.
5. **Three compositions.** `render.py stills --t 2,10,26` in every format: each composed for its frame. `qa.py safezone --fmt 9x16` and `--fmt 4x5` exit 0.
6. **Phone read.** Captions and the proof number read in the phone sheet at 360 px wide. Tiny UI text may not, as long as the caption carries the point.
7. **Muted web cut.** The story works with no sound.
8. **Client data.** Every client name, number or face on screen is on the user's approved list in docs/brief.md.

## Deliverables

`python finalize.py` writes into the project folder:

| Target | Files |
|---|---|
| youtube | `<base>-16x9.mp4`, `<base>-16x9-thumb.png` |
| meta | `<base>-feed-v<N>.mp4` (4x5), `<base>-story-v<N>.mp4` (9x16), each with its `-thumb.png` |
| web | `<base>-<fmt>-web.mp4` (muted, CRF 20), `<base>-<fmt>-web.webm` (VP9, muted), `<base>-<fmt>-poster.jpg` |
| phone-preview | `<base>-<fmt>-phone-preview.mp4` |

- If any cut runs on Meta, the basename follows the Meta convention `<funnel>-<concept>`; otherwise use a plain descriptive basename.
- finalize also writes `README.md`. Add the ledger.md row at delivery.

## Out of scope without the user's explicit yes

- Uploading to YouTube or Meta, or creating or changing ads.
- Putting the loop on any website: editing the site, committing, pushing or deploying.
- Showing prices, savings claims, client data or unreleased product UI in public.
- Publishing a client launch reel before the client approves it.
- Committing or pushing anything else.
