# Intake: questions, sources and style frames before any motion

Ask before motion design starts, so branding, sources and direction are right the first time. Never ask anything you could have looked up. Both hold. Do the homework silently, then ask sharp questions with your best answer already filled in as the recommended option.

The intake ends when the user has picked a style direction and approved the on-screen copy. No scene code before that, except the stills that make up the style frames.

## Step 1. Silent prep (no questions yet)

1. Scaffold the project (SKILL.md, phase 0) so capture tools and docs exist.
2. Read memory: the MEMORY.md entries for the product, offer, church, series or channel, and the files they link. Note open issues that touch this piece (a mismatched call length, a retired claim, a live campaign).
3. Read brands/<brand>/brand.md and tokens.json. A client church with no kit gets a capture in step 6.
4. If the request names a URL, run `python capture.py site <url> --widths 1440,390` now. Your questions can then show what exists.
5. Read playbooks/<type>.md (section "Intake specifics") and taste.md. taste.md holds answers the user already gave once: Bible translation, editors' software, show names, client folders. Never ask those again.
6. Read ledger.md. Note the last three styles used for this brand and piece type.
7. Draft your best answer to every question below. Those drafts become the recommended options.

## Step 2. Round 1: the job (one AskUserQuestion call, up to four questions)

A talking-head piece skips this table: playbooks/talking-head.md (Intake specifics) replaces Round 1.

Ask only what the request and your prep leave open. The usual set:

| Question | Options (recommended first, pre-filled) |
|---|---|
| Where will it run? (multiSelect) | The playbook's destinations, e.g. "Facebook + Instagram Feed 4:5 and Reels 9:16 (Recommended)", "YouTube 16:9", "Sunday screens 1080p", "Website hero loop" |
| What should the viewer do or feel at the end? | Concrete actions drafted from the offer or series, e.g. "Book the free consultation (Recommended)" |
| Who is it for? | e.g. "Church leaders at mid-size churches (Recommended)", "Sunday congregation", "First-time guests", "Podcast viewers" |
| How long? | Lengths with a reason, e.g. "15 s, the Feed sweet spot (Recommended)", "30 s", "6 s bumper" |

## Step 3. Round 2: brand, sources, look and sound (one AskUserQuestion call)

| Question | Options |
|---|---|
| Which brand system? | "Your brand kit (Recommended)", "Client: <name>, captured from <url>", "A series identity built on your kit" |
| What should we build from? (multiSelect) | Only sources that exist: "Real screenshots of <url>", "The real logo files", "Photos from <folder>", "The <name> slides, rasterized" |
| Which look? | Two or three named styles from styles.md that fit and that the ledger hasn't used recently, each with a one-line description, plus "I'll send a reference (frame, video or folder)". Never offer "same as last time" for a Meta variant. |
| What sound? (and voice-over, below) | Social pieces: "ElevenLabs music and sound effects (Recommended)", "vidIQ-generated track (25 credits)", "I'll supply a track", "No audio, captions only". Church rooms: "Synthesized cinematic score (Recommended)", "vidIQ-generated track (25 credits)", "I'll supply a track", "No audio, captions only". |

On a social piece, say in the sound option what a yes spends (for example "one 17 s track and about six effects"), so the answer is also the credit approval. Never offer the synthesized punchy score as an option: it is a last resort you flag afterwards (references/sound.md).

**Voice-over? (folded into "What sound?")** Round 2 already holds four questions, the most one AskUserQuestion call takes, so the voice rides in the sound question. When a voice could carry the piece (an explainer, a voiced ad, anything the user says they narrate), offer these, pre-filled from taste.md:
- "Your voice: your ElevenLabs clone for the drafts, your own recorded take for the final, over ElevenLabs music (Recommended)"
- "Your voice alone, no music" (`audio.mode` "voice")
- "A teammate's clone for their own piece"
- "No voice-over: ElevenLabs music and sound effects" (church rooms: "No voice-over: synthesized cinematic score")

A voice option approves the music credits it names, as above, but not yet the voice credits: the script isn't written. After the copy check, run `python voice.py estimate` on the approved lines and ask with that number before `voice.py clone --spend` (SKILL.md phase 4). A voiced piece scaffolds with `--vo`.

If the user offers a reference, save it in build/refs/. For a video, run `python capture.py frames <video> --every 0.5` and write style notes from the sheet: palette, type, shot lengths, transitions, camera, texture, how text enters and exits. For a single frame, run `python capture.py palette <image>` and Read the image. For a folder of past work, Read the images and write the same notes. Naming a style beats describing one, so tie your notes to a named style in styles.md where one fits. Take the grammar of a reference, never its content, logos or characters.

## Step 4. Copy check (one message, only when the user didn't supply copy)

Draft every on-screen line in order, with word counts and planned hold times, through your own voice and copy skill if you have one, or the brand kit's voice rules. Ask the user to approve or edit it. For a voiced piece the copy is the script: every line the voice says, which becomes the captions word for word, plus any on-screen text it doesn't say (the end-card URL). The approved lines go into build/script.json. In the same message ask for what only they know: must-include facts, must-avoid items, the deadline. For church pieces, ask for the Bible translation the first time only, then record it in taste.md.

## Rules for good questions

- Put the recommended option first, label it "(Recommended)" and fill it from your prep.
- Make options concrete: real words, real formats, real style names. "Something modern" is not an option.
- Never ask about colours, fonts, logo locations, audience age mix, safe zones or file specs. The kit, memory and formats.json answer those.
- When the request already answers a question, drop it and record the assumption in brief.md.
- Two AskUserQuestion rounds at most, plus the copy check. Combine rounds when the request already settles most of them.
- Anything the user answers once (translation, editors' tools, show name, client folder) goes into taste.md with the date.
- Exception to the never-ask list: any row still marked "Open" in taste.md's "Answers recorded once" table (for example the dark canvas) gets asked the first time it matters, then recorded and never asked again.

## Autopilot

"Autopilot", "just make it", "surprise me", or a request that already answers everything: skip the question rounds. Write every assumption under Assumptions in brief.md, render both style frames and pick one yourself, log why in brief.md, and list the assumptions at the top of your delivery message so the user can correct them.

## Source pack standards

| Source | Standard |
|---|---|
| Logo | From the brand kit (copied into build/assets/logo/). Animate the real PNG, or vectors from `tools/logo_vectors.py` when shapes must move. Never redraw, recolour, stretch, tilt, rotate or add strokes, glows or shadows. |
| Website and product UI | `capture.py site` or `capture.py element` at device scale 2. Crop to the moment. Real data. Never invent screens. |
| Fictional example content | A fictional church domain must not resolve. Check with `nslookup <domain>`: no answer means safe. |
| Photos | Real photos of the real church or people, with a known license. No AI-generated faces standing in for real people. |
| Lottie files | From the LottieFiles free library, imported with `capture.py lottie`: every colour mapped to a brand token, the source, author and licence logged. Icons and illustration only, never a logo, UI or type (references/lottie.md). |
| Slides and PDFs | Rasterize at twice the size they appear on screen (PyMuPDF `page.get_pixmap(dpi=...)`). |
| Fonts | Kit fonts only, loaded through brand.json. `render.py check` fails when a font doesn't load. No CDN fonts: every asset lives in build/. |
| Scripture | Verbatim in the church's translation. Reference format: "Romans 1:16". |
| Numbers and claims | Sourced. Use only claims and counts the brand kit or the user supplies. |
| References | Saved in build/refs/ with notes on what to take (pacing, type, palette) and what to leave (content, logos, characters). |

Record every asset in docs/sources.md: what it is, where it came from, its path in build/, and its status.

## Step 5. Style frames (the last intake gate)

1. Fill docs/brief.md. Every REQUIRED slot gets an answer or an assumption.
2. Choose two contrasting named styles: different type behaviour, composition and texture, never a recolour of one idea. One may be the style the user named. The other should push somewhere new.
3. For each direction, build the hook frame and the end card in scene.js as static compositions, and render them at the primary format: `python render.py stills --t <hook>,<end> --fmt <primary>`. Optionally add one frame in the second format, to show the layout reflows instead of cropping.
4. Send all four stills with SendUserFile and one short message. Name the directions ("A: Annotated Artifact", "B: Editorial Kinetic"), give each a one-line feel, list the source pack in a few bullets (logo file, fonts, screenshots, references), and show the approved copy if it changed.
5. Ask with AskUserQuestion: "A (Recommended)", "B", "A's layout with B's type", "Neither: here's what to change".
6. Write docs/style_guide.md for the winner and log the approval in brief.md (date and what the user picked).

Only now does motion work begin.
