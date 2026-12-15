# Styles

Naming a style beats describing one. Without a named look, the model falls back to centered text on a gradient with everything fading in. Each style below is a grammar: how type behaves, what moves and on which spring, what carries the transitions, what the texture and sound are.

Pick one per piece, write docs/style_guide.md from it, and record its name in ledger.md when the piece ships. Fonts and colours always come from the brand kit (tokens.json, exposed as `--c-*` and `--f-*`). When a style names a face or a colour, it means the kit's role, never a new font. Springs, staggers and techniques are defined in motion-craft.md.

The Sound lines below name a sound vocabulary (scribble, tick, riser, thump and so on). On meta-ad and product-reel pieces those sounds come from ElevenLabs effect files and an ElevenLabs music track, and the synth is only the fallback (references/sound.md). No style opens a social piece on finished text: the hook builds in (house-rules.md).

## At a glance

| Style | Feel | Best for | Main spring | Proven |
|---|---|---|---|---|
| Annotated Artifact | a reviewer marks up the real thing | audits, reviews, offers | default, heavy | a 15 s audit-offer ad |
| Native UI | looks like the viewer's own phone | Meta prospecting | snappy | a chat-style Meta ad |
| Editorial Kinetic | a magazine spread that moves | thought leadership, YouTube | heavy | its headline grammar, an audit ad |
| UI Morph | one shape, never cut | product reels, hero loops | default | |
| Cinematic Title | light in a dark room | sermon bumpers, series titles | gentle | a church series bumper |
| Scripture Light | the Word, unhurried | verse cards, readings | gentle | a bumper's scripture cards |
| Swiss Grid | rational and precise | how it works, process, pricing | default | |
| Paper and Collage | handmade, on twos | community stories, kids, thank-yous | default, held | |
| Data Story | a number built in front of you | proof points, results | default | an audit scorecard |
| Bold Minimal | one idea per frame, huge | stings, bumpers, retargeting | heavy | |
| Map and Place | here, specifically | locations, outreach, local SEO | default, gentle | |
| Retro Broadcast | a 1990s TV bumper | youth, throwbacks, sparingly | snappy | |

## Annotated Artifact

- **Feel:** a sharp reviewer marks up a real thing on screen, and the mark becomes the message.
- **Use for:** audits, reviews, before and after, "you already have a score" offers. Meta ads for audit-style offers, local SEO and websites.
- **Type:** the display face for the claim, with a small eyebrow naming the audience. A handwriting face for annotations only, if your kit has one. The artifact keeps its own type: a client site keeps its client's fonts.
- **Colour:** dark stage, the artifact in its own colours, one ink colour from the accent. The ink can use `mix-blend-mode: multiply` so it sat in the page. Amber appears only as a data colour for low scores.
- **Motion signature:** ink draws on with stroke-dash wipes (0.6 s, `E.inOutCubic`). Hand circles wobble a few percent and overshoot their start point. The artifact sits in a slow 3D drift (tilts easing toward flat, scale 1.00 to 1.07 over 2.6 s). Marks lift off the artifact and become UI. Rows tick in on sixteenths, re-rank, and the top three expand into cards.
- **Transitions:** shape continuity. The mark carries across: circle, progress ring, timer, then the four logo bug shapes. Spring pushes for headlines. Rows leave to the right in rank order.
- **Texture:** fine grain, vignette, brand texture: single bug shapes, rotated in 15-degree steps, at 3-5% opacity per the brand guide (one ad ran 2.8%), drifting with parallax.
- **Sound:** punchy synth. Scribble under every stroke, a pentatonic tick per row, a bell when the score locks, pops on the cards, a riser into the morph, an impact and bell chord on the logo downbeat.
- **Proven in:** a 15 s audit-offer ad, 4:5 main cut and 9:16.
- **Watch-outs:**
  - The artifact is real, or a clearly fictional example whose domain does not resolve (gracehillcommunity.church; gracehillchurch.org is a live church).
  - Data comes from the current source, never from an old build.
  - Early builds eased their moves. New work moves on springs.
  - The next ad in a series needs a new concept and a different style.

## Native UI

- **Feel:** it looks like something on the viewer's own phone, not an ad.
- **Use for:** Meta prospecting to pastors, problem hooks, objections answered in a chat, "a pastor's notes" ideas.
- **Why:** native beats polished in ad research; check your own account's results.
- **Type:** the prop's own UI scale and weight, set in a neutral sans (the kit's body face). Casual typed register. A 3-7 word overlay headline that names the audience.
- **Colour:** the app's native light or dark palette. Accent only where the app has one (a send bubble, a link). No brand frame.
- **Motion signature:** real interaction physics.
  - Chat bubbles land whole after a typing indicator (snappy). Notes arrive a line at a time.
  - Scrolls run on `track` (default). A tap is a small press dip on snappy.
  - The phone can sit still, full-bleed, like a screen recording.
- **Transitions:** cuts on the beat between screens, or the app's own push (a screen slides in from the right on default). No designed transitions.
- **Texture:** none. Honesty is the texture: status bar, keyboard, believable content.
- **Sound:** UI ticks, clicks and pops on the real interactions. A light minimal bed, or none.
- **Proven in:** the static winners above, and in motion by a Saturday-night group-chat ad.
- **Watch-outs:**
  - Build a generic native look in HTML. Never a pixel copy of a specific company's interface or logo.
  - Never present a message as coming from a real person or company. Never fabricate reviews or results. Use generic names, never real clients.
  - Meta rejects ads that imitate system notifications or show non-functional buttons, play icons or checkboxes (confirm in intake against the current policy).
  - No logo lead and no CTA buttons inside the native frame. The end card may carry them.
  - Typewriter text over four words is banned, so bubbles and lines arrive whole.
  - Safe zones still apply when the frame looks full-screen.

## Editorial Kinetic

- **Feel:** a magazine spread that moves. Big confident type, strict hierarchy, one strong image.
- **Use for:** thought-leadership clips, YouTube intros and chapter cards, podcast quote cards, LinkedIn video.
- **Type:** the display face at extreme scale contrast (one huge line, a small caption). Tight leading, flush left on an asymmetric grid, one emphasized word per line.
- **Colour:** two-tone (dark and white, or paper and ink), plus the accent on the emphasis word.
- **Motion signature:**
  - Line-by-line mask slides on heavy, 70-80 ms between lines. The emphasis word lands last.
  - Lines push each other with `track` as the layout reflows. Images reveal with mask wipes.
  - The camera barely moves.
- **Transitions:** spring pushes: outgoing lines rise out as the next set rises into the same masks. Cuts on downbeats.
- **Texture:** light paper grain. Hairline rules that divide content, never frame borders.
- **Sound:** minimal synth or a restrained punchy bed, with ticks on line arrivals.
- **Proven in:** one audit ad's headlines use this grammar (mask slides, push swaps).
- **Watch-outs:** fake magazine furniture (issue numbers, page numbers, corner labels) is an AI tell. One emphasized word per line. No widows. One reading line at a time.

## UI Morph

- **Feel:** one shape that never cuts. The product tells its own story.
- **Use for:** product reels (your own products), service walkthroughs, website hero loops, UI explainers.
- **Type:** the kit's body face at video sizes: at least 42 px on the 1080 side where it must be read.
- **Colour:** warm neutral canvas, one accent, real product colours inside the shape.
- **Motion signature:**
  - One container's x, y, width, height, radius and fill run on `track` (default) through 8-12 states.
  - Content swaps with `swapAlpha`. Tab indicators stretch with `edges`.
  - A cursor drives every change with real clicks: x and y on different springs, presses on snappy.
  - Tiny overshoot on UI, none on type.
- **Transitions:** none. The morph is the transition.
- **Texture:** none. No glows, gradients or shadows on UI chrome.
- **Sound:** a click on every press, a tick on every state change, a punchy bed with something on every beat. The course template runs 120 BPM for 8 bars (16 s).
- **Proven in:** nothing in-house yet. The course's reference UI morph loop drew 907K views.
- **Watch-outs:**
  - Real product UI and data only (`capture.py element` at device scale 2). Never invented screens.
  - When it loops, the last frame equals the first, cursor position and velocity included.
  - Start on a downbeat. No dead beats.

## Cinematic Title

- **Feel:** light in a dark room. One line at a time. Reverent, never slick.
- **Use for:** sermon series bumpers, church title sequences, Christmas and Easter openers, anniversary films.
- **Type:** wide-tracked caps in a geometric sans. Use the kit's display face, with its body face in bold for references. Light weights (200-300) for big words, 500-600 for the payoff word. References at least 26 px, tracked, in the secondary colour.
- **Colour:** a deep navy field in a radial gradient, one warm gold light, a warm-white type colour and one cool colour for references. Take the values from the brand kit.
- **Motion signature:**
  - Lines rise and fade on gentle. No slam.
  - Hero words reveal centre-out (100-110 ms per character step) while their tracking settles over about 2 s.
  - A comet head draws threads and glyphs.
  - A perspective camera (tilt, spin, distance) moves through the 3D genealogy spiral.
  - A slow push from 1.000 to 1.035 over the last 3.6 s. No shake.
- **Transitions:** light carries everything. 0.45 s crossfades between cards, radial light swells at the big moments (0.25 s ramp in, then decay), a crossfade into dawn, and the title rising out of the horizon.
- **Texture:** bloom at 1/4 and 1/8 size, grain plates at overlay 0.16, a vignette to 0.62 at the edges, dust motes lit by the dawn.
- **Sound:** cinematic synth. Legato strings, choir and glass pads. Swells, never hits. Chords change on beats (for example D, Bm, G, Em, Gmaj9, Asus4 to A, D). 4.6 s hall, -16 LUFS for the room.
- **Proven in:** a 31 s church series bumper, 1080p60 and 1080p30, plus a title-slide PNG.
- **Watch-outs:**
  - A 15 s cut ran too fast and shipped at 31 s because people need time to read. One thing at a time, every card at least 1.5 s fully legible, key cards 2-2.5 s, the end card about 2.5 s.
  - No church logo on a series bumper.
  - Avoid jolty bumps: taiko hits, booms, dense bell ticks.
  - A fade up from black is fine in church rooms. It is banned only on social.
  - Older bumpers drew type on canvas. Here type lives in the DOM.
  - The star glint and spark burst belonged to one story moment. Don't make them a habit.

## Scripture Light

- **Feel:** the Word, unhurried, in light.
- **Use for:** scripture on Sunday screens, verse cards, devotional shorts, sermon pull quotes, Christmas and Easter readings.
- **Type:** the kit's text face at 48-72 px on 1080p church screens, broken at natural breath points. Reference at least 26 px, in "Romans 1:16" format. Verbatim in the church's translation (taste.md holds it once the user answers).
- **Colour:** a dark or dawn field, near-white text, the reference in the accent. One light source.
- **Motion signature:**
  - One phrase at a time on gentle: a short rise with a fade.
  - While a passage builds, earlier phrases dim instead of leaving.
  - Light drifts behind with `noise1`. The camera holds still while anyone reads.
- **Transitions:** dissolves and light swells. Never whips, flashes or shake.
- **Texture:** soft grain and vignette. Light that belongs to the passage (dawn, water), nothing else.
- **Sound:** ambient pads and air swells, or silence when a reader is live in the room (confirm in intake).
- **Proven in:** a church bumper's scripture cards.
- **Watch-outs:** check the text word by word against the translation. Scripture holds at least 2.0-2.5 s, longer passages longer. Never over busy motion. No clip-art doves, glowing crosses or stock sunbeams.

## Swiss Grid

- **Feel:** rational, precise, confident. Information as design.
- **Use for:** how-it-works explainers, service and process steps, pricing structure, credentials.
- **Type:** one family in strong weight contrast, flush left, big numerals. Everything on the kit's base unit and column grid.
- **Colour:** a dark or white field, black or white type, the accent used as structure (blocks, rules).
- **Motion signature:**
  - Modules move only along the grid axes, never diagonally, on default, staggered 30-60 ms.
  - Rules draw on with wipes. Blocks expand with `track` to become the next layout.
  - Everything lands on grid lines at rest.
- **Transitions:** grid-aligned pushes and wipes. A block grows to fill the frame and becomes the next scene.
- **Texture:** flat. None.
- **Sound:** minimal synth: a sub drone, ticks on the grid moves, one bell motif on downbeats.
- **Proven in:** none yet.
- **Watch-outs:** centred layouts break it. Decorative grid lines turn into frame borders and corner labels, which are banned. Without real content (real UI, a real photo, real numbers) it reads as a template.

## Paper and Collage

- **Feel:** handmade. Cut paper, tape, real photos, a little imperfection.
- **Use for:** church community stories, kids and youth, thank-you and giving pieces, anniversary recaps, volunteer asks.
- **Type:** the display face on paper scraps and labels. Handwriting only where the kit allows.
- **Colour:** paper whites and kraft, real photo colour, one accent ink.
- **Motion signature:**
  - Exposure on twos: every animated value reads the held time (motion-craft.md, section 8).
  - Pieces slide and settle on default with a small rotation seeded by `hash1`.
  - A slight boil: per-hold jitter from `hash1` of the held frame index.
  - Playful only for a celebration pop.
- **Transitions:** a page turn, a scrap that covers the frame and pulls away, a torn-edge mask reveal.
- **Texture:** paper grain, real paper scans with a known license, soft shadows under paper (paper is a physical object, so shadows are allowed).
- **Sound:** soft pops and thumps as pieces land, scribble for pen marks, a light keys or pluck bed.
- **Proven in:** none yet.
- **Watch-outs:** everything holds on twos, camera included, or the mix of ones and twos reads as a bug. Real photos of real people only, never AI faces. Keep one clear reading line through the clutter.

## Data Story

- **Feel:** a number you cannot argue with, built in front of you.
- **Use for:** proof points, results, Google Ad Grant explainers, local SEO before and after, YouTube stat moments.
- **Type:** tabular lining figures so digits never jitter while counting. `font-feature-settings: "lnum" 1, "tnum" 1` does not get there with the example kit: no kit face has `tnum`. Hanken Grotesk's figures are already tabular and lining; Raleway's upright cut takes `"lnum" 1` but stays proportional, so give each digit a fixed-width cell; the italic display cut has old-style figures only (recipes.md, recipe 4). A big number with a small unit. Labels in the body face.
- **Colour:** neutral chart ink, the accent on the hero series only, semantic colours for meaning (amber for low).
- **Motion signature:**
  - Axis first, then data. Bars grow from the baseline on default.
  - A count-up reads the same spring as its bar, so the number and the bar agree.
  - One series at a time. The hero data point gets the only pulse.
- **Transitions:** a chart element becomes the next scene's object: a bar becomes a card, a total becomes a ring.
- **Texture:** minimal. Faint gridlines only where they carry the scale.
- **Sound:** a pentatonic tick per data point (one tick per row), a bell on the hero number.
- **Proven in:** an audit scorecard: ten review areas, with an example church's scores summing to 47/100.
- **Watch-outs:**
  - Real numbers only, each sourced in docs/sources.md. Label example data as an example.
  - Use only counts and claims the brand kit or the user supplies.
  - Check memory's church-marketing stats note before citing a stat: "8-in-10" and "78% mobile" are folklore.
  - Count-ups end on the exact number and hold. No 3D charts.
  - Donor and giving data never goes on screen.

## Bold Minimal

- **Feel:** one idea per frame, huge, then gone.
- **Use for:** 6 s stings and bumpers, YouTube intros, retargeting ads, event teasers, countdowns.
- **Type:** the display face as large as the safe rect allows, one to three words per card.
- **Colour:** one field colour per card, alternating between two values. One accent.
- **Motion signature:** hard cuts on the grid. Each word lands on heavy as its card cuts in, settling from 1.05 to 1.0. Accents pulse on beats inside a held card.
- **Transitions:** cuts listed in `timeline.cuts`. One morph at the end into the logo.
- **Texture:** none, or grain.
- **Sound:** punchy synth: a thump on downbeats, ticks, a sound on every cut.
- **Proven in:** none yet.
- **Watch-outs:**
  - Cards that must be read hold their minimum (social: 2 s, one bar at 120 BPM). Cut words that matter on bars, not beats.
  - Dark and light field flips count as flashes: three per second at most.
  - Not for church rooms.
  - One idea per card, or it turns into a slideshow.

## Map and Place

- **Feel:** here, specifically. The places our people know.
- **Use for:** "find us" and outreach pieces, event locations, community stories, local SEO explainers ("church near me", the map pack), local pieces for client churches.
- **Type:** small tracked labels in the body face, one hero place name in the display face.
- **Colour:** water and land in two quiet values (a navy that is ocean-true suits a coastal church), roads as thin light lines, one accent pin.
- **Motion signature:**
  - The camera flies between real coordinates on `track`: gentle for church, default for ads.
  - Routes draw on with dash wipes. Pins drop on snappy.
  - Labels appear only near the camera's target.
- **Transitions:** a zoom-through from the map into a real photo of the place. A pin match-cuts to the venue.
- **Texture:** flat cartography with light grain. Never satellite imagery you have no rights to.
- **Sound:** an ambient bed, soft pops for pins, air swells under camera moves.
- **Local places:**
  - Take landmarks and names from the church's own materials.
  - Service times and the office address: confirm in intake.
- **Proven in:** none yet.
- **Watch-outs:**
  - Geography comes from a public-domain or licensed source, recorded in docs/sources.md. US Census TIGER/Line is public domain. OpenStreetMap data needs the credit "© OpenStreetMap contributors".
  - Never trace Google or Apple map screenshots.
  - No member's home or private address on a map.
  - Never a tourism brochure. Keep local-language words rare and spelled correctly, with their diacritics.

## Retro Broadcast

- **Feel:** a 1990s TV bumper. VHS warmth, broadcast graphics.
- **Use for:** youth ministry, throwback and anniversary moments, playful podcast segment stings. Sparingly.
- **Type:** chunky broadcast-style settings of the kit faces. Hard offset shadows on type are a period detail (type only, never UI chrome).
- **Colour:** a period palette pulled toward the brand. Still one accent.
- **Motion signature:** crawls and tickers at constant speed (a continuous drift, the one place linear motion is right), hard-edged wipes, snappy pops, tape wobble from `noise1`.
- **Transitions:** hard wipes, channel-change cuts.
- **Texture:** scanlines, grain, tape wobble, vignette. A 4:3 safe box inside 16:9 when the gag needs it.
- **Sound:** pluck and keys voices, ticks and clicks, a whoosh on wipes.
- **Proven in:** none yet.
- **Watch-outs:**
  - Never two in a row in the ledger. Never for pastor-facing Meta prospecting unless the concept is the joke.
  - Glitch or RGB split needs a story reason.
  - Never a real network's logo, idents or characters.
  - Scanlines over small type kill legibility. Test on the phone sheet.
  - Flashing test patterns count toward three flashes per second.

## Choosing

### 1. Match the piece type and audience

| Piece type | First picks | Avoid |
|---|---|---|
| meta-ad | Native UI, Annotated Artifact, Data Story, Bold Minimal | Cinematic Title (too slow to hook), Retro Broadcast |
| sermon-bumper, church screens | Cinematic Title, Scripture Light, Paper and Collage, Map and Place | Native UI, Bold Minimal, anything with shake or hit flashes |
| product-reel | UI Morph, Swiss Grid, Annotated Artifact | Cinematic Title |
| youtube-kit | Editorial Kinetic, Bold Minimal, Swiss Grid | Native UI |
| explainer | Swiss Grid, Data Story, Editorial Kinetic, Map and Place | Retro Broadcast for the whole piece |
| loop | UI Morph, Swiss Grid, Cinematic Title as an ambient bed | Bold Minimal |

- **Older Facebook audiences:** if your audience skews older (check your own account), 4:5 comes first, type is large and every card holds 2 s or more.
- **Sunday room:** the back rows read the screen. One thing at a time, no flashes, no shake. Give time to read: one bumper grew from 15 s to 31 s.
- **YouTube viewers:** faster cutting is fine. Lower thirds hold 4-6 s.

### 2. Check the ledger

- Read ledger.md first. Never repeat the previous piece's style for the same brand and piece type.
- Meta variants in one ad set never share a style. Meta groups look-alike ads, and a recolour counts as the same ad. Make the formats genuinely different per variant.
- If the last ad used Annotated Artifact, the next one needs another style.
- When the piece ships, write the style name in its ledger row.

### 3. Present two contrasting directions

The procedure is intake.md, step 5: the hook frame and the end card for each direction at the primary format, sent as stills, with the user choosing.

- Contrast type behaviour, composition and texture. Never two recolours of one idea.
- Name both, with a one-line feel each: "A: Annotated Artifact, a reviewer grades your homepage" and "B: Native UI, a pastor's iPhone note".
- Add one frame in a second format to prove the layout reflows instead of cropping.
- Pairings that contrast well:

| Piece | A | B |
|---|---|---|
| Meta ad | Annotated Artifact | Native UI |
| Proof ad | Data Story | Bold Minimal |
| Series bumper | Cinematic Title | Paper and Collage |
| Product reel | UI Morph | Swiss Grid |
| Devotional short | Scripture Light | Editorial Kinetic |

### 4. Use references for grammar only

Take the grammar of a reference, never its content, logos or characters.

- **Grammar:** palette as hex, type family, weight and tracking, shot lengths, transition types, camera moves, texture and grain, how text enters and exits.
- **For a video reference:** save it in build/refs/, run `python capture.py frames <video> --every 0.5`, and read the sheet. Map the reference to the closest style here, then write only the differences into docs/style_guide.md.
- **Brief contagion:** hundreds of near-identical one-line prompts produced reels that rhyme. A named style plus real sources is the cure.

### 5. When no style fits

Name the new look. Write it in this file's format in docs/style_guide.md. After the user approves the shipped piece, propose adding it here in the delivery message.
