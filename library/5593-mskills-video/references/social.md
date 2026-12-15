# Social: Reels, TikTok, LinkedIn

Short vertical films for Instagram Reels, TikTok and LinkedIn: product clips, tips, AI-news snippets, cut-downs of a longer film, series episodes. YouTube long-form is in `youtube.md`; Shorts only briefly here.

Checked 2026-12-05. Platforms change rules monthly: re-read the linked page before a campaign. [vendor] = the platform's or a company's own word or data; [practice] = creator or studio convention, no study; [unverified] = not confirmed at a primary source. Studies are named as studies; everything else is lore until shown otherwise.

## 1. Formats

| Format | Length | Shape | Notes |
|---|---|---|---|
| Product clip | 15–30 s | request → real app working → result → name | the AI-product chain in `story.md` § Structures, one feature, one output |
| Tip or how-to | 20–45 s | the problem in words on frame 1 → 2–4 steps → the result shown | one tip per video; the payoff is a visible result, not a claim |
| News snippet | 20–40 s | the headline as the hook → what changed in one line → what it means for the viewer → source on screen | your face or your product reacting; never a re-upload of the vendor's clip (§ 3) |
| Cut-down | 15–60 s | open on the film's strongest moment, not its slow opening; end before the end card or on a loop | from your own film only; re-cut, do not trim (Descript: "find the moment that works, cut everything before it", descript.com/blog/article/edit-short-form-video) [vendor] |
| Series episode | 30–60 s | fixed opener (same words, same first shot) → episode → "Part N" in the caption | same slot, same look; builds a reason to follow [practice] |

- Under 60 s posts everywhere without a second cut; Runway and ManyChat give 15–60 s as the band that works across Reels, TikTok and Shorts [vendor, no study].
- Reels up to 3 min are eligible for recommendation to non-followers (Instagram creators blog, 21 Jan 2025, creators.instagram.com/blog/the-latest-with-instagram) [vendor]; longer uploads reach followers only.

## 2. Specs and safe zones

All three: 1080×1920, 9:16, H.264 + AAC, 30 fps, bt709, `-movflags +faststart` (`remotion.md` § Commands). Burn the captions in.

| | Instagram Reels | TikTok | LinkedIn | YouTube Shorts |
|---|---|---|---|---|
| Max length | 3 min recommended to non-followers; uploads to 15–20 min for some accounts [unverified, vendor blogs disagree] | 10 min recorded in app; 60 min upload in some markets [unverified, TechCrunch 16 May 2024 called it a test] | 15 min, 75 KB–5 GB (linkedin.com/help/linkedin/answer/a7486279) [vendor] | 3 min for vertical or square uploads since 15 Oct 2024 (support.google.com/youtube/answer/15424877) [vendor] |
| Length that works | 15–60 s; up to 90 s for a tip | 15–60 s | under 2 min; 15–30 s for awareness ads (LinkedIn via Social Media Today, 5 Jun 2025) [vendor] | 15–60 s |
| Shape | 9:16 full screen, high resolution, no borders (creators.instagram.com/blog/instagram-recommendations-eligibility-tips-creators) [vendor] | 9:16; other ratios get black bars | 9:16 (+24 % CTR, LinkedIn 2025 [vendor]) or 1:1 / 4:5 when desktop matters; vertical ads show on mobile only (linkedin.com/help/linkedin/answer/85306) | 9:16 |
| Top clear | 14 % ≈ 270 px (Meta ads guide, reported) [unverified at Meta] | ~160–240 px [unverified, third-party templates disagree; use the template in TikTok Ads Manager] | little UI over the video | ~180 px [unverified] |
| Bottom clear | 35 % ≈ 670 px for ads; organic caption overlay is smaller [unverified at Meta] | ~440–660 px, grows with caption length (ads.tiktok.com help: "the longer the caption, the smaller the safe zone") [vendor] | small | ~390 px [unverified] |
| Right clear | 6 % ≈ 65 px sides; buttons on the right | ~120–150 px for the button rail [unverified] | — | ~120 px [unverified] |
| Cover | pick a frame or upload a 1080×1920 cover; centre 1080×1350 shows on the grid [practice] | pick a cover frame with the title in the middle third [practice] | thumbnail matches the video's ratio (answer/85306) [vendor] | — |

- The skill's caption zone (y 360–1420, clear of the right 120 px) fits organic posts on all three. **A post that will be boosted as a Meta ad keeps every word above y 1250** (35 % bottom) and inside x 65–1015.
- Check with the platform's own overlay before shipping: Meta Ads Manager "Safe zone guardrail", TikTok Ads Manager safe-zone template.

## 3. Never do (reach cut, post removed or account restricted)

**Instagram**
- Never post a reel with another app's watermark (a TikTok logo, CapCut end card), blur, low resolution or borders: not recommended (creators.instagram.com/blog/instagram-recommendations-eligibility-tips-creators) [vendor].
- Never re-upload someone else's video, even with credit. Borders, watermarks, speed changes, subtitles or a credit in the caption do not count as your input (creators.instagram.com/original-content-guidelines) [vendor].
- Never let an account mostly repost: since 30 Apr 2026 accounts whose recent reels, photos and carousels are mostly unoriginal lose recommendations entirely, judged over a rolling 30 days (creators.instagram.com/blog/rewarding-original-creators-on-instagram; TechCrunch 30 Apr 2026) [vendor]. Since 2024 the original replaces identical reposts in recommendations (TechCrunch 30 Apr 2024).
- Never re-post your own reel as a new reel ("avoid re-uploading reels already on Instagram", same eligibility page) [vendor].
- Never fill most of the frame with text (same page) [vendor].
- Never post photorealistic AI video or a realistic AI voiceover without the "AI info" label: Meta "may require" the label and "there may be penalties" (meta.com/help/artificial-intelligence/1783222608822690) [vendor]. The skill's TTS narration counts as a realistic AI voice.
- Never use the licensed music library on a business account for a promotional post: it is for personal, non-commercial use (Instagram help, via Soundstripe and Meta Audio API docs) [vendor].
- Never break the recommendation guidelines (violence, vaping, sexual suggestion): the post and, repeated, the account become ineligible [vendor].

**TikTok**
- Never post realistic AI scenes or people without the AI-generated label: unlabelled content "may be removed, restricted, or labeled by our team" (tiktok.com/community-guidelines/en/integrity-authenticity) [vendor]. The auto-label, once applied, cannot be removed.
- Never post "unoriginal or reused material without anything new": ineligible for the For You feed (same page) [vendor]. A clip downloaded from Reels, a news clip from a vendor, a cross-post with another app's watermark.
- Never put a QR code in the video: ineligible for the For You feed (same guidelines, as reported) [vendor].
- Never use music outside the Commercial Music Library on a business account; the general library "cannot be used for commercial purposes" (ads.tiktok.com/help/article?aid=10005905) [vendor]. Own-licensed tracks need a licence that covers TikTok and the Music Usage Confirmation step (Soundstripe) [unverified].
- Never post repeatedly what fails the For You standards: the whole account becomes temporarily ineligible (TikTok newsroom, "safeguarding recommendations") [vendor].
- Never post AI content that is misleading on matters of public importance or harms a person, label or not (integrity-authenticity) [vendor]. An AI-news snippet with a fabricated quote is this.

**LinkedIn**
- Never post a YouTube link where a native upload would do: the native player autoplays in the feed; external links are widely held to get less reach [practice, unverified at LinkedIn].
- Never ship without captions: 80 % of LinkedIn video views are muted (LinkedIn marketing blog, 2018) [vendor, dated]; 92 % of mobile viewing is sound-off (LinkedIn via Social Media Today, 2025) [vendor].
- Never put the key words below y 1250 in a 9:16 ad, or rely on 9:16 for desktop reach (vertical ads show on mobile only, answer/85306) [vendor].

## 4. Always do

- Make it original: your film, your product, your face, your words. A third-party clip is only material for your commentary, and it gets a visible transformation (voice, new context, graphics), not a credit line (original-content-guidelines) [vendor].
- Upload the clean master to each platform separately; never download from one and upload to another.
- Label AI: the AI toggle on TikTok and Instagram for realistic generated picture or voice; and say "voice generated" in the caption when the narration is TTS (`SKILL.md` hard rule 3).
- Caption, keywords and hashtags in the post text, not the comments, so Search finds it (Instagram eligibility tips) [vendor].
- Instagram ranks on watch time, likes and sends; sends per reach drives reach to non-followers (Mosseri, Jan 2025, via Social Media Today; Buffer 2026) [vendor]. Make something a viewer would send to one friend: a tip they need, a line that names a shared pain.
- Keep the account consistent: one format and one look per series [practice].
- Check eligibility after posting: Instagram Account Status, TikTok analytics ("not eligible for For You" shows with the reason and an appeal) [vendor].

## 5. Hooks and structures

The hook is words + motion + (a face or the product working) in the first frame, and it reads muted.
- Evidence: Instagram tells creators to "hook viewers within the first three seconds" (eligibility tips) [vendor]; TikTok Marketing Science reports most ad-recall impact in the first 2–6 s (Creative Codes, ads.tiktok.com/business/library/Creative_Codes_ENG.pdf) [vendor]; LinkedIn: "make the first six seconds count" (2025) [vendor]; Google ABCD: face or payoff in 2–3 s (`story.md`) [vendor]. "63 % of top-CTR TikToks state the message in 3 s" circulates without a findable source [unverified].
- Lore, not studies: "the algorithm decides at 1.5 s", "cut every 1–3 s", "loops double watch time", "post at 7 pm" [practice/unverified]. Use them as defaults, measure your own retention graph.

| Length | Timing (s) | Beats |
|---|---|---|
| 15 s | 0–2 hook (the result or the question, on screen and spoken) · 2–11 the product doing it, 3–4 shots · 11–15 the result held + name, frame matching frame 0 | one claim, no CTA in picture |
| 30 s | 0–3 hook · 3–8 the problem shown (a face) · 8–24 the steps or the demo, cuts every 1.5–3 s · 24–28 result · 28–30 name, loop back | turn at ~70 % as in `story.md` |
| 60 s | 0–3 hook · 3–10 why it matters · 10–45 three beats, each with its own mini-hook line · 45–55 payoff · 55–60 name or "Part 2" tease | re-hook every ~10–15 s with a new visual or a question [practice] |

- Pacing: shots of 1–3 s in the middle, longer at the open and the payoff (`craft.md` § Editing curve applies; the absolute numbers here are creator lore) [practice].
- Loop: the last shot cuts straight back into the first (same framing, colour and motion direction), no end card on TikTok/Reels cuts; the name sits on the last shot instead [practice].
- Trend vs evergreen: trends ride a sound or a meme for days and suit TikTok and Reels; tips, demos and series stay findable by search for months. For a small brand: mostly evergreen, a trend only when it fits the product honestly (Duolingo's split of reactive trend posts, planned posts and big campaigns, Sprout Social on TikTok's framework) [vendor].
- Series: a named recurring format ("A2 em 30 s, ep. 4") with the same opener and slot.
- CTA: in the caption and the pinned comment, not in the picture; at most the URL on the last shot [practice].
- Cadence: Instagram and Buffer put consistency above volume; no study fixes a number. Start at 3 per week on TikTok and Reels, 1–2 on LinkedIn, and keep it [practice].
- Native signals: add the platform's own text or sticker, cover and sound in the app after upload; the burned-in captions still carry the meaning [practice, unverified as a ranking factor].

## 6. Captions, music and AI labels

- Burned-in captions are part of the design: the skill's `Caption` cues (≤ 2 lines, ≤ 42 characters, ≥ 1 s, `tools.md` § Captions; the starter's 9:16 layout uses 58 px and ≤ 26 characters a line, up to 3 lines on the end card so its caption is settled before the still), 56–72 px at 1080 wide, high contrast with a shadow or a box, inside y 360–1420; the current spoken word may take the accent colour. Most social viewing is muted in public (Verizon Media & Publicis Media 2019 survey: 69 % in public, 25 % in private) [vendor survey].
- LinkedIn: also upload an `.srt` (plain text, no styling; answer/85306) [vendor].
- Music for a brand account: Meta Sound Collection on Instagram (royalty-free, commercial and ad use allowed, ~14,000 tracks, Instagram help) [vendor]; TikTok Commercial Music Library (~1 M tracks per TikTok; music from the library is capped at 60 s per video per Epidemic Sound [unverified]); otherwise a track licensed for commercial social use, recorded in `credits.md` (`tools.md` § Music). Trending songs are out for business accounts.
- Music added in the app plays over the video; render that variant with VO only (§ 7) so two tracks do not clash.
- AI labels: Instagram/Facebook "AI info" for photorealistic video or realistic audio, not for stills or cartoon style (Meta help, page cited above) [vendor]; TikTok "AI-generated" for realistic scenes, people or significantly edited content [vendor]; LinkedIn shows C2PA Content Credentials when present [unverified]. Rebuilt UI in components and plain motion graphics need no label; a TTS voice that sounds human does on Meta.

## 7. How this skill renders them

1. Write one master in the `Portrait` composition (1080×1920, 30 fps): story, hook and captions designed for 9:16 first, not cropped from 16:9 (`plates.md` § 7 when plates are 16:9).
2. Captions and every word on screen in y 360–1420, clear of the right 120 px; for a Meta ad, above y 1250. `sh scripts/edge-check.sh out/portrait.mp4`, then look at a 360 px-wide contact sheet with a safe-zone overlay.
3. Loop check: the last frame must match the first.
   ```bash
   ffmpeg -v error -i out/portrait.mp4 -frames:v 1 first.png
   n=$(ffprobe -v error -select_streams v:0 -count_packets -show_entries stream=nb_read_packets -of csv=p=0 out/portrait.mp4)
   ffmpeg -v error -i out/portrait.mp4 -vf "select=eq(n\,$((n-1)))" -frames:v 1 last.png   # by frame index: -sseof fails silently when the audio is longer
   ffmpeg -i first.png -i last.png -lavfi ssim -f null - 2>&1 | grep -o 'All:[0-9.]*'   # ≥ 0.90 for a loop
   ```
4. Cut the master down to three variants, from the same project, as props or duplicated storyboard entries, never re-encoded from each other:
   - **TikTok:** ≤ 60 s, no end card (loop), music from the Commercial Music Library added in the app over a VO-only render (`--props='{"stems":"vo"}'`; listen to confirm), or a commercially licensed track in the mix.
   - **Reels:** same cut; music from Sound Collection in the app, or licensed in the mix; cover frame exported as a still (`npx remotion still Portrait out/cover.png --frame=<n>`).
   - **LinkedIn:** ≤ 90 s, slower open allowed (title held ~1 s longer), end card with the URL kept, captions burned in plus `out/portrait.srt`; add a `Square` render when the audience is on desktop.
5. Export each with the social upload line in `remotion.md` § Commands (`-movflags +faststart`, AAC, a silent track if none), run `scripts/check-mp4.sh`, and log in `credits.md` the music source per platform and whether the AI label was set.
6. Review against `review.md`, plus: hook readable muted in frame 0–60, no watermark or other platform's logo, no QR code, loop SSIM, the label decision written down.

## Examples (formats noted, not copied)

- **Duolingo** on TikTok: one mascot as a persistent character, reactive replies to comments as Duo, trend posts beside planned ones; TikTok Ad Awards 2025 "Greatest TikTok" (ads.tiktok.com/business/en/inspiration/ad-awards-duolingo-case-study; Digiday; Sprout Social) [vendor/press]. Take: a recurring character and replies-as-videos.
- **Notion** on TikTok: "test and learn", ideas crowdsourced from staff, creator partners across niches, templates and how-tos (CreatorIQ *Earned* podcast ep. 98; Ordinal analysis) [vendor/press]. Take: tip-and-template series, people other than the brand on camera.
- **Descript**: posts its long announcement on YouTube and a re-cut TikTok of the same moment (descript.com/blog/article/edit-short-form-video) [vendor]. Take: the cut-down opens on the payoff, not on the film's opening.
- ElevenLabs and Runway publish no social strategy; their feeds were not analysed here [unverified].
