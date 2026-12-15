# YouTube: formats, policy, packaging, upload

For videos published on YouTube, above all AI-news explainers. Policy rules carry the official URL, all checked 2026-12-05. [official] = YouTube/Google page; [vendor] = a company's own data; [practice] = creator convention, no study; [measured] = measured here with yt-dlp and ffmpeg on 2026-12-05; [unverified] = not confirmed at a primary source.

## 1. Formats

| Format | Length | Shape | Notes |
|---|---|---|---|
| Long explainer (one paper, one idea) | 6–12 min | intro → context → the thing working → why it matters → limits → close | Two Minute Papers 7:58, Fireship 5:46 [measured] |
| AI-news roundup (the week) | 20–35 min | cold open listing 3–4 items → one chapter per item → sponsor in the first third → close | Matt Wolfe 33:00 with 20+ chapters [measured] |
| Product deep-dive (one model or tool) | 15–25 min | claim + demo → specs → benchmarks → install → tests → verdict | WorldofAI 23:21 [measured] |
| Shorts | ≤ 3 min, 9:16 or square | one fact, one demo, a loop | support.google.com/youtube/answer/12779649 [official] |

- Mid-roll ads need ≥ 8:00; ship at 8:10 or more when you want them. support.google.com/youtube/answer/6175006 [official]
- No data on the ideal length for news explainers; vidIQ says match the runtime to the viewer's goal (vidiq.com/blog/post/best-youtube-video-length) [vendor]. 7–15 min is common advice [practice, unverified].

## 2. Anatomy of an AI-news video (measured)

Reference: WorldofAI, "Qwen 4 35B IS THE BEST Local AI Model Yet! Basically Opus Locally! (Fully Tested)", youtube.com/watch?v=wN78r3uUcBk, uploaded 2026-12-04, 95 k views in a day, 259 k subscribers [measured]. (The link is the Qwen 4 35B LLM video, not a Qwen TTS video.)

| Part | Time | Share | Shot length* | What is on screen |
|---|---|---|---|---|
| Hook | 0:00–0:43 | 3 % | ~3 s | GPU b-roll → terminal at 90 tok/s → the model's own zombie-game build playing |
| News recap | 0:43–1:33 | 4 % | held 20–40 s | the lab's announcement post, slow push-in |
| Subscribe ask | 1:33–1:45 | 1 % | — | "Sorry to interrupt…": at 1:33, before any demo |
| Benchmarks, specs | 1:45–4:40 | 12 % | ~10 s | benchmark charts, model card, tweets |
| Sponsor | 4:40–6:02 | 6 % | ~40 s | the sponsor's own demo; disclosed by voice ("This part of the video is sponsored by…") |
| Speed, install, "can I run it?" | 6:02–8:24 | 10 % | ~10 s | terminal, Hugging Face page, Unsloth guide, VRAM table |
| Tests and comparisons | 8:24–19:46 | 49 % | ~14 s | full-screen captures of what the model built (games, SVGs, sites), side-by-side vs a rival |
| Agentic test | 19:46–21:15 | 6 % | ~15 s | coding-agent session |
| Verdict and CTA wall | 21:15–23:21 | 9 % | ~25 s | own site, newsletter, back-catalogue; last 30 s is 8 calls to action |

\* Mean shot length from `select='gt(scene,0.3)'`: 108 shots, mean 13.0 s, median 7.3 s; the hook averages 4.1 s, the sponsor 41 s. Screen recordings that scroll or zoom without a hard cut are not counted, so real visual change is faster than this [measured].

- **Hook (first 30 s):** "See this here? I'm running Qwen 4 35B A3B… on my RTX 4090… over 90 tokens per second completely locally and for free… it even created this zombie game clone… without a single error. This is possibly the best local model you can run right now." Proof on screen in second 1, the claim by second 27, the promise of the video ("after today's video") by second 33 [measured].
- **Voice:** 3 609 words in 23:21 = 155 wpm; Matt Wolfe 175, Two Minute Papers 159, Fireship 212 [measured]. Loudness −23.8 LUFS integrated, LRA 2.7 LU (heavily compressed voice) [measured]. Human or synthetic voice: [unverified], not established from the audio.
- **Picture:** no talking head, no burned-in captions, no presenter at any point; 100 % screen captures, official posts, charts and the model's own outputs, plus one stock GPU b-roll [measured].
- **Chapters:** 24, the first at 0:00, each named for a claim or a test ("Insanely Low Hallucination Rate", "Minecraft Clone"), not a topic [measured].
- **Description:** sponsor link in line 1, a 2-paragraph summary, community/paywall links, 3 "must watch" back-catalogue links, the sources (official post, Hugging Face, API, the X posts whose clips were used), a recap list, timestamps, 7 hashtags, then a 33-keyword "Tags:" paragraph [measured]. That last block is what YouTube calls "excessive tags in the description" (§3); do not copy it.
- **Tags field:** 35 tags, including rival model names [measured].
- **Thumbnail:** no face; the lab's logo with a verified tick, "INTRODUCING / QWEN 4 35B" (4 words) in glowing white on dark purple, a coloured border [measured]. The peers: Fireship = a real CEO photo + "ERGO first look"; Two Minute Papers = "DEEPMIND IS BACK" on a generated forest; Matt Wolfe = his own face behind a newspaper "HUGE AI NEWS" + 4 lab logos [measured]. Shared pattern: 2–4 words, one or a few company logos, maximum contrast, readable at phone size.
- **Title:** superlative + named rival + proof tag: "BEST… Basically Opus Locally! (Fully Tested)". Peers use a question ("…can it beat China?") or "It's Not What You Think" [measured].
- **Sources shown:** the lab's post and others' X posts are shown full screen and credited in the description, not on screen [measured].

## 3. Never do (gets the channel demonetized or removed)

- [ ] **Template mass production.** Same structure, same stock, same AI voice, swapped topic, many a day: "inauthentic content" (renamed from "repetitious content" on 2025-07-15), not monetizable. "AI-generated content made with generic or unoriginal templates giving the impression of mass production" and "slideshows or scrolling text with little narrative or educational value" are named. support.google.com/youtube/answer/1311392 [official]
- [ ] **Emotionally manipulative formulas** and **AI personas delivering sensitive topics** (finance, health) are also inauthentic content, per the July 2026 clarification (techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos) [official per TechCrunch; no changelog entry on the help page].
- [ ] **Reused clips without transformation.** A lab's demo or another creator's video with music, captions or reading-out-loud on top is reused content. Allowed: clips used in a critical review, reactions with spoken commentary, edits with a storyline. "Viewers can tell that there's a meaningful difference." Permission from the owner does not change this. Same URL [official].
- [ ] **Clips longer than the point you make about them.** Fair use weighs purpose, nature, amount (the "heart" of a work can fail even if short) and market effect; credit is not a defence, "there aren't any magic words". support.google.com/youtube/answer/9783148 [official]
- [ ] **Three copyright strikes in 90 days** = termination of the channel and its associated channels. A Content ID claim is not a strike; a dispute filed without a valid reason can turn into one. support.google.com/youtube/answer/2814000 [official]
- [ ] **Music from outside the YouTube Audio Library on a monetized video without proof of licence.** "Only Audio Library tracks are known to be copyright-safe" (support.google.com/youtube/answer/3376882) [official]. CC BY tracks such as Kevin MacLeod's get third-party Content ID claims that take months to clear (incompetech.com/music/royalty-free/youtube-contentid.html) [vendor].
- [ ] **A Short over 1 min with any Content ID claim** is blocked worldwide. support.google.com/youtube/answer/15424877 [official]
- [ ] **Misleading title or thumbnail:** promising what the video does not show ("maliciously misleading titles, thumbnails, descriptions"). Also no video made "solely to drive users off of YouTube". support.google.com/youtube/answer/2801973 [official]
- [ ] **Keyword stuffing:** a list of tags in the description, or rival names you never mention. support.google.com/youtube/answer/146402 [official]. More than 60 hashtags and YouTube ignores all of them (support.google.com/youtube/answer/6390658) [official].
- [ ] **A real person's AI voice or face** saying or endorsing something they did not, even disclosed: "not a free pass to impersonate". support.google.com/youtube/answer/2801947 [official]. Their privacy complaint can remove it (support.google.com/youtube/answer/7671399) [official]. No CEO "reading" the announcement in a cloned voice.
- [ ] **A thumbnail or channel art that passes as the lab's official channel** (its logo + a verified tick + "Introducing…" with no sign of who made it). Impersonation of an organisation is in the same policy [official]; whether the reference thumbnail's style crosses the line: [unverified].
- [ ] **Undisclosed realistic synthetic content** (§4). Repeatedly not disclosing → YouTube adds the label, removes content or suspends YPP. support.google.com/youtube/answer/14328491 [official]
- [ ] **Undisclosed sponsorship.** Tick paid promotion; the voice line alone is not the setting. support.google.com/youtube/answer/154235 [official]
- [ ] **Wrong made-for-kids setting.** Set "No, it's not made for kids" for tech news; the setting is your legal duty under COPPA. support.google.com/youtube/answer/9528076 [official]

How enforcement works:
- **Community Guidelines:** first violation usually a warning (expires 90 days after optional policy training); then strike 1 = 1-week upload freeze, strike 2 within 90 days = 2 weeks, strike 3 within 90 days = removal; severe abuse = removal at once. support.google.com/youtube/answer/2802032 [official]
- **Advertiser-friendly guidelines:** the video stays up with limited or no ads; ask for human review. support.google.com/youtube/answer/9194476 [official]
- **YPP monetization policies:** the whole channel loses monetization (inauthentic or reused content), no strike involved. support.google.com/youtube/answer/1311392 [official]
- **2026 context:** Neal Mohan's 2026 letter names reducing low-quality AI content a priority (blog.google/intl/en-in/products/platforms/from-the-ceo-whats-coming-to-youtube-in-2026/, 2026-01-21) [official]; 16 of Kapwing's top 100 "AI slop" channels removed or emptied, ~35 M subscribers (tubefilter.com/2026/01/29/youtube-ai-slop-channel-crackdown-bans/) [press]; 130 k spam-network channels terminated in six months (Fstoppers) [unverified].

## 4. Always do

- **Your own judgement on every clip:** say what it shows, whether it holds up, what it means for the viewer; run your own test of the thing (the reference video's 49 % of tests is what makes it transformative and worth watching).
- **One distinct angle per video:** a question, a test, a verdict. Shared intro and outro are fine; a shared script shape with swapped nouns is not [official, 1311392].
- **AI disclosure ("AI use" = Yes in Studio Details) when** a real person appears to say or do what they did not, real footage or a real place is altered, a realistic scene is generated, or AI music is the focus. **Not needed for:** an AI script, AI captions, AI thumbnails, upscaling, audio repair, animation or obviously unreal visuals, and **cloning your own voice** for narration. support.google.com/youtube/answer/14328491 [official]. A generic synthetic narrator (not a real person's voice) is not on the required list; whether it needs the setting is [unverified]: say "AI voice" in the description to be safe [practice].
- **Shorts follow the same disclosure:** [unverified], not stated on the page.
- **Sources in the description, every one** (lab post, paper with DOI or arXiv, each X post or clip used), and on screen while a clip plays (§7).
- **Claims at their real condition:** "on par on 3 benchmarks the lab picked", not "basically Opus" (Hard rule 3 of this skill).
- **Music only from the YouTube Audio Library** (credit CC tracks as the library says) or a licence you can show; record it in `credits.md`.
- **Keep the clip short** (the seconds your point needs), shrink it inside your frame, talk over it.

## 5. Thumbnail and title

- Size: 16:9 at up to 3840×2160 (min width 640), Shorts 2160×3840; JPG or PNG, ≤ 50 MB. support.google.com/youtube/answer/72431 [official]. 1280×720 still works.
- 2–4 words, bigger than the title would be, ≤ 2 colours plus one accent, one company logo at most two [practice; measured on 4 channels].
- A face, if any, fills ¼–⅓ of the frame, away from the text (vidiq.com/blog/post/youtube-thumbnail-design-tips) [vendor]. Never a real person's face edited to say or feel something.
- Check it at 168×94 px (phone feed); keep text off the bottom-right corner, where the duration badge sits [practice].
- The thumbnail and the first 5 s show the same thing: YouTube's advice for the "Intro" metric is that title, thumbnail and opening match. support.google.com/youtube/answer/9314415 [official]
- Title ≤ 100 characters (support.google.com/youtube/answer/57404) [official]; the words that matter in the first ~60, where it gets cut [unverified]. Name the thing and the claim: "<Model> beats <rival> at <task>? I tested it." A "tested" or "we checked" tag names what your own test measured, and when a lab number and your number differ, both appear side by side in the same unit ("NVIDIA: ~1 s. Our MacBook: ~30 s."). Before upload, point every word of the title and the thumbnail to the frame that proves it; a word with no frame is a P0.
- Run **Test & Compare** on every long video: up to 3 titles, thumbnails or both; the winner is picked by watch-time share, not CTR; desktop Studio only, not for Shorts or made-for-kids; ~2 weeks. support.google.com/youtube/answer/13861714 [official]

## 6. Upload checklist

- [ ] Title ≤ 100 chars; thumbnail as §5; 2–3 variants queued for Test & Compare.
- [ ] Description ≤ 5 000 chars: line 1 = what the viewer gets (sponsor link below it); sources; chapters; ≤ 3 hashtags that matter (the first 3 show above the title). support.google.com/youtube/answer/57404, /6390658 [official]
- [ ] Chapters: first at 0:00, ≥ 3, ascending, each ≥ 10 s, named for the claim or test. support.google.com/youtube/answer/9884579 [official]
- [ ] Tags: a few true ones (≤ 500 chars [unverified on an official page]); none in the description.
- [ ] Video language and title/description language set (automatic captions only run in the default language). support.google.com/youtube/answer/2734796 [official]
- [ ] Captions file uploaded (SRT or VTT, from the VO script, not auto). support.google.com/youtube/answer/2734698 [official]
- [ ] Made for kids: No. Category: Science & Technology.
- [ ] AI use: Yes/No by §4. Paid promotion ticked when sponsored.
- [ ] End screen in the last 5–20 s (video ≥ 25 s, ≤ 4 elements): one video + subscribe. support.google.com/youtube/answer/6388789 [official]
- [ ] Cards on the moments a past video is named [practice; official page not read].
- [ ] Music in `credits.md`; Content ID checks clear before publishing (Studio runs them on upload) [practice].
- [ ] Shorts: ≤ 3 min, 9:16, a view counts every start or replay since 2025-03-31 (pay uses "engaged views"), so end on a frame that cuts back to the first. support.google.com/youtube/answer/10059070 [official]; techcrunch.com/2025/03/26/youtube-is-changing-how-youtube-shorts-views-are-counted [press]

## 7. How this skill builds one in Remotion

- **Story still applies:** the protagonist is the viewer with a problem the news solves ("you want Opus-level code on your own GPU"); the turn is your test result. Open on proof, not on the logo (`story.md` § Opening).
- **Hook, 0–30 s:** the most surprising output of your test playing full frame by second 1, the claim in ≤ 8 words by second 5, what the video will prove by second 30. At least 2 shots in the first 5 s.
- **Ask for the subscribe after the first payoff,** never before it (the reference asks at 1:33, before any test) [practice].
- **Screen recordings:** record your own (OBS or QuickTime, 60 fps, 2× scale), put them in `public/rec/`, and play them with `<Video>` from `@remotion/media` (`trimBefore` and `durationInFrames` in frames, `muted` under VO). Never a lab's or creator's full clip; the part you comment on.
- **Zoom on the UI:** wrap the `<Video>` in `starter/src/Camera.tsx` with `shots` on the number, the button or the line of output being discussed; zoom until text is ≥ 28 px (`craft.md` § Motion). Arrive a beat before the VO names it.
- **Others' clips inside your frame:** the clip at ~70 % width on the brand background, your annotation beside it (arrow, number, one line), the source URL in a lower third. That frame is the transformation, visibly.
- **Benchmarks:** rebuild the chart in components (one bar per model, the claim highlighted), not a screenshot; source line under it with the lab and date.
- **Captions:** the per-scene captions of the starter from `src/vo.json`, burned in for Shorts; for long videos export the same text as `captions.srt` for upload instead of burning it.
- **Chapters:** each chapter starts with a 1–1.5 s card (chapter title, 3 words) using the `title` scene kind; generate the description timestamps from `storyboard.ts` (scene start ÷ fps) so they always match the cut.
- **Sources on screen:** a lower third (`overlays.tsx`) whenever a third-party clip, post or chart is visible: "Source: <org>, <date>".
- **AI disclosure:** with a synthetic narrator, a 2 s line on the end card and in the description ("Narration: AI voice"); with any realistic generated plate (`plates.md`), set AI use = Yes and add a small "AI-generated" tag on that shot.
- **Sponsor:** its own chapter, a 1 s "Sponsored" card, under 90 s, after the first test.
- **Thumbnail:** a `<Still>` composition at 1280×720 (or 3840×2160) in the same project, rendered with `npx remotion still`, using the hook frame + ≤ 4 words.
- **Shorts cut:** the `Portrait` composition, one test, ≤ 60 s if it contains any third-party clip (Content ID blocks claimed Shorts over 1 min).
- **Sound:** master to −14 LUFS (`scripts/master.sh`); the reference sits at −23.8 LUFS integrated with LRA 2.7 LU [measured].
- **Review:** add to `review.md`'s pass: every third-party clip has spoken commentary and an on-screen source; title, thumbnail and first 5 s show the same thing; no copied template phrase from the last video.
