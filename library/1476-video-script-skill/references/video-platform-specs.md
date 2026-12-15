# Video Platform Specifications

Platform-specific format rules for the two supported video platforms: YouTube (long-form) and Facebook Video.

---

## 1. YouTube (Long-Form)

YouTube long-form is a different beast. The algorithm rewards watch time, session duration, and click-through rate (CTR). Every structural decision serves these metrics.

### Format

| Spec | Value |
|---|---|
| Aspect Ratio | 16:9 (horizontal) |
| Resolution | 1920x1080 (minimum) / 3840x2160 (4K preferred) |
| Optimal Length | 8-20 minutes (varies by niche) |
| Max Length | 12 hours |
| Audio | High quality — external mic expected |
| Chapters | Required — timestamp chapters in description |
| End Screen | Last 20 seconds — subscribe + next video |
| Cards | Up to 5 per video — use at retention dips |

### Hook Window

- **You have 3-5 seconds** before the back button.
- The first 30 seconds determine whether the viewer watches to the end.
- Pattern interrupt in the first 5 seconds: change angle, add B-roll, text overlay, or sound effect.
- State the VALUE of watching the full video in the first 30 seconds.

### Script Format Rules

```
STRUCTURE:
HOOK (0-15s) → INTRO/PROMISE (15-30s) → BODY (segments) → RECAP (last 30-60s) → CTA + END SCREEN (last 20s)

SEGMENT STRUCTURE (repeat for each body segment):
- Open with a claim or question (10-15s)
- Deliver the content (30-90s)
- End with a mini-cliffhanger to the next segment
- Insert pattern interrupt every 60-90 seconds

RULES:
1. Hook + intro combined must be under 30 seconds.
2. Use [CHAPTER: title] markers for timestamp chapters.
3. Each chapter/segment should be 2-5 minutes.
4. Pattern interrupts every 60-90 seconds (B-roll, angle change, joke, visual, data).
5. Place [CARD: link] markers at key reference points.
6. Include [END SCREEN: subscribe + next video] in last 20 seconds.
7. Total segments: 4-8 for a 10-minute video, 6-12 for a 20-minute video.
8. Recap the full video in 30-60 seconds before the CTA.
```

### YouTube-Specific Requirements

**Thumbnail:**
- Design thumbnail FIRST, then write the hook to match.
- 3 elements max: face (emotion), text (3-5 words), contrast color.
- A/B test thumbnails using YouTube's built-in test feature.
- Title + thumbnail must work as a pair — together they form the "click promise."

**Title:**
- Under 60 characters (truncation happens after ~55 on mobile).
- Include one primary keyword near the front.
- Use power words: "Actually," "Real," "Honest," "Complete," "No BS."
- Curiosity gap titles outperform direct titles by 20-30%.

**Description:**
- First 2 lines appear before "Show More" — put the hook + keywords there.
- Timestamps in description = chapters on the video player.
- Include 3-5 naturally placed keywords.
- Link to related videos, resources, and social media.

**Retention Architecture:**
- The biggest retention drop happens at the 30-second mark. If you survive that, you're in good shape.
- Second biggest drop: when the viewer feels they "got the answer." Use open loops to prevent early exits.
- Place your strongest segment in positions 2 and 4 (the "retention valleys" between high points).
- The last 30 seconds should recapture attention — many viewers skip to the end.

### YouTube Word Count Guidelines

| Duration | Minimum Words (Arabic) | Minimum Words (English) |
|---|---|---|
| 5 minutes | 750 | 650 |
| 8 minutes | 1200 | 1050 |
| 10 minutes | 1500 | 1300 |
| 15 minutes | 2250 | 2000 |
| 20 minutes | 3000 | 2600 |

### Sample Long-Form Script Structure (Arabic — فصحى)

```
HOOK (0-15s):
[TEXT ON SCREEN: "الخطا اللي يقتل ٩٠٪ من المشاريع"]
"في مشروع واحد من عشرة ينجح. والسبب مو المنافسة. السبب غلطة وحدة يسوّونها كل أصحاب المشاريع — وأنت يمكن تسوّيها الحين."

INTRO/PROMISE (15-30s):
"في هذا الفيديو، راح أشرحلك الغلطة هذي بالتفصيل. وراح أعطيك خطة عملية تبدأ فيها من بعد ما تخلص الفيديو. خلّني أبدي."

[CHAPTER: المشكلة الحقيقية (00:30)]
"أول شي، لازم تفهم ليش المشاريع تفشل..."
[Body content — 2-3 minutes]
[End with mini-cliffhanger: "بس المشكلة مو هنا. المشكلة الأكبر جاية في الخطوة اللي بعدها."]

[CHAPTER: السبب الجذري (03:00)]
"السبب الجذري وراء فشل المشاريع هو..."
[Content — 3-4 minutes]
[Pattern interrupt at ~5:00: change to B-roll, different angle, or story segment]
[Mini-cliffhanger: "الحين فهمت المشكلة. الحين تعال نشوف الحل — وهو أبسط مما تتوقع."]

[CHAPTER: الحل العملي (07:00)]
"الحل في ٣ خطوات..."
[Content — 3-4 minutes]
[End with: "بس فيه شي واحد لازم تسويه قبل ما تبدأ — وراح أحكيلك ايش هو."]

[CHAPTER: التطبيق (11:00)]
"خلّني أوريك بالتطبيق..."
[Content — 2-3 minutes with practical demonstration]

RECAP (13:00-14:00):
"خلّني ألخصلك كل شي: المشكلة هي [X]. السبب هو [Y]. الحل هو [Z]. الخطوة الأولى اللي تسوّيها الحين هي [具体 action]."

CTA + END SCREEN (14:00-14:20):
"إذا الفيديو فادك، اشترك وفعّل الجرس عشان ما يفوتك أي فيديو جديد. وأيضاً شوف الفيديو هذا [يشير للشريط] — فيه معلومة ما ذكرتها هنا وممكن تغير طريقة تفكيرك."
```

---

## 2. Facebook Video

Facebook Video is optimized for mobile, auto-play muted, and short-to-medium length content. The algorithm prioritizes shares and comments over watch time.

### Format

| Spec | Value |
|---|---|
| Aspect Ratio | 1:1 (square) or 16:9 (horizontal) |
| Resolution | 1080x1080 (square) / 1920x1080 (horizontal) |
| Optimal Length | 1-3 minutes |
| Max Length | 240 minutes |
| Audio | Important but many watch muted — text on screen critical |
| Captions | Always include — auto-play is muted by default |
| Chapters | Not supported |

### Hook Window

- **You have 1-3 seconds** before the user scrolls past.
- Auto-play starts muted — the FIRST FRAME must be visually compelling.
- Text on screen is CRITICAL — most viewers watch without sound.
- Hook question or bold statement works best.

### Script Format Rules

```
STRUCTURE:
HOOK (0-3s) → BODY (segments) → CTA (last 3-5s)

SEGMENT STRUCTURE:
- One clear point per segment
- Use [TEXT ON SCREEN: ...] for EVERY key point (critical for muted viewing)
- Use [B-roll: ...] for visual changes
- Use [PAUSE] for breath beats

RULES:
1. Hook in first 3 seconds — spoken AND text on screen.
2. Total segments: 3-5 for 1min, 5-8 for 3min.
3. CTA must be ONE action: "comment," "share," "save," "link in bio."
4. End strong — the last line should be the most memorable or the CTA.
5. Text on screen for EVERY key point — viewers watch muted.
6. Pattern interrupts every 20-30 seconds (visual change, new angle, data).
7. No long intros — get straight to the point.
```

### Facebook-Specific Requirements

**Thumbnail/Cover:**
- Facebook auto-selects a frame — design the first frame to be compelling.
- Text overlay on the first frame is critical.
- Bright colors and contrast perform better in the feed.

**Title:**
- Keep it under 80 characters.
- Front-load the hook — curiosity or benefit-driven.
- Use numbers and specifics ("5 عادات" > "عادات كثيرة").

**Description:**
- Short and punchy — 1-3 lines max.
- Hook question in the first line.
- Include 3-5 keywords naturally.
- Link to related content if applicable.

**Retention:**
- Biggest drop: first 3 seconds (if you survive, you're in good shape).
- Second biggest drop: when the viewer feels they "got the point."
- Use open loops to keep them watching.
- Place your strongest point in the middle (positions 2-3 of your segments).

### Facebook Word Count Guidelines

| Duration | Minimum Words (Arabic) | Minimum Words (English) |
|---|---|---|
| 1 minute | 150 | 130 |
| 2 minutes | 300 | 260 |
| 3 minutes | 450 | 400 |
| 5 minutes | 750 | 650 |

### Sample Facebook Video Script Structure (Arabic — فصحى)

```
HOOK (0-3s):
[TEXT ON SCREEN: "٣ عادات غيّرت حياتي ١٨٠ درجة"]
"إذا تبي تغير حياتك، ما تحتاج شي معقد. تحتاج ٣ عادات بسيطة تسوّيها كل يوم."

BODY:
[PAUSE]
[TEXT ON SCREEN: العادة ١ — صبّح بكأس ماء]
"العادة الأولى: قبل ما تسوي أي شي، اشرب كأس ماء فاتر مع ليمون. جسمك بعد النوم جاف ٨ ساعات. الماء ينشط الأمعاء، يحسن الهضم، ويعطيك طاقة بدون قهوة. أنا جربتها لمدة أسبوعين — الفرق؟ طاقة ثابتة طول اليوم بدون سقوط الظهر."
[B-roll: كأس ماء مع ليمون، شخص يشرب الصباح]
[PAUSE]
[TEXT ON SCREEN: العادة ٢ — اكتب ٣ أهداف]
"العادة الثانية: كل صبح، اكتب ٣ أهداف بس. مو ١٠، مو ٥. ٣ بس. واختر واحدة هي الأصعب. لما تركز على ٣ أشياء بس، تنصدم من كمية الإنتاجية اللي عندك."
[B-roll: ورقة وقلم، شخص يكتب أهداف الصباح]
[PAUSE]
[TEXT ON SCREEN: العادة ٣ — مشي ١٥ دقيقة]
"العادة الثالثة: مشي ١٥ دقيقة بعد الغداء. مو رياضة. مو جري. مشي بس. الدراسات تقول إن المشي بعد الأكل يخفض السكر في الدم بنسبة ٣٠٪."
[B-roll: شخص يمشي في حديقة، مشاهد طبيعية]
[PAUSE]
[TEXT ON SCREEN: ابدأ من اليوم]
"هالعادات الثلاث بسيطة. بس البساطة هي السر. جربها أسبوع واحد بس وقولي بالكومنتس ايش تغير."

CTA: "احفظ البوست وشاركه مع صديق يحتاج هالنصيحة 👇"
```

---

## Cross-Platform Adaptation Guide

When writing a script that may be published on multiple platforms:

### YouTube → Facebook
- Extract the single strongest point from the YouTube video.
- Rewrite the hook to be faster and more punchy.
- Cut all context — go straight to value.
- Add text on screen for every key point (critical for Facebook muted viewing).
- Reduce CTA to one action (comment/share, not subscribe).
- Target 1-3 minutes total.

### Facebook → YouTube
- Expand the single point into a full narrative.
- Add context, backstory, and evidence.
- Include chapters and timestamps.
- Add pattern interrupts every 60-90 seconds.
- Create a thumbnail and title pair.
- Target 8-12 minutes minimum.

### Platform Feature Comparison

| Feature | YouTube | Facebook |
|---|---|---|
| Max Length | 12 hours | 240 minutes |
| Optimal Length | 8-20 min | 1-3 min |
| Audio Required | Yes | Yes (but many muted) |
| Text Overlay | Helpful | Critical |
| Chapters/Timestamps | Yes | No |
| Description Length | Long (SEO) | Short |
| Hashtag Importance | Low | Medium |
| Thumbnail Control | Full | Limited (auto-select) |
| Loop Playback | No | Yes |
| Link in Description | Yes | Yes |
| Algorithm Signal | Watch time + CTR | Shares + Comments |

---

## Universal Rules (All Platforms)

1. **Hook in 1-3 seconds.** Always. No exceptions.
2. **One core idea per video.** If you can't summarize it in one sentence, split it into multiple videos.
3. **Spoken language only.** Write for the ear. Read every line aloud before finalizing.
4. **Visual-audio alignment.** What the viewer hears must match what they see. If you say "look at this," show "this."
5. **No dead air.** Every second must deliver value or build tension. Silence is only intentional as a [PAUSE] beat.
6. **End strong.** The last thing the viewer hears should be the most memorable line or the clearest CTA.
7. **Platform-native tone.** Don't sound like a TV ad on Facebook. Don't sound like a meme on YouTube.
8. **فصحى for Arabic content.** Write in Modern Standard Arabic (فصحى) unless user explicitly requests a dialect. Don't assume a dialect.
9. **Enforce word counts.** A 3-minute video MUST have 450+ Arabic words. A 10-minute video MUST have 1500+ Arabic words. NEVER output a script shorter than the minimum.
