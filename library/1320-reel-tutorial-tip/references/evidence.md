# Evidence — reel-tutorial-tip

Where every rule in `SKILL.md` comes from. Read this when the user asks "why", when a rule seems
to conflict with the request, or when you need a real example to show. All numbers come from
`/home/ahmed/claude-workspace/reels-analysis/` (analysis notes written per reel, plus measured
cut lists and view counts), queried on 2026-11-11.

## 1. Dataset and how to read it

- Family size: 59 reels in the categories app-tip, ai-tool-showcase, ai-workflow,
  website-recommendation, ae-tutorial, audio-tutorial, illustrator-tutorial, camera-tips,
  resource-list, life-hack-test, social-media-tips, workflow-tip, social-cause-howto.
- Sources: 36 from rawaa.aljallad (Arab tech-tips creator, 4.8M followers; these are her top 50
  reels, so every one is "breakout" against her 1.2M median; compare them by rank, 5.6M to 21.1M
  views), 22 from drammar.1 (Ammar, a doctor who teaches video editing; median 18,400 views over
  101 reels; full spread from weak to breakout), 1 repost without view data.
- `perf_index` = the reel's views ÷ the creator's median views. Tiers: breakout ≥ 3, strong
  1.5–3, normal 0.67–1.5, weak < 0.67.
- Limits: two creators, small groups, observational data. A difference between two reels is a
  lead, not proof. The rules below are kept only when the notes name the same cause in several
  reels, or when two near-identical reels differ in one choice. A new account will have smaller
  numbers; the rules are about relative lift.

## 2. Group comparison (medians)

| Group | n | Duration | Payoff second | Hook ends | Hard cuts per min | Spoken words |
| --- | --- | --- | --- | --- | --- | --- |
| rawaa, perf ≥ 10 (ranks 2–9) | 8 | 49 s | 22 s | 4.5 s | 10 | 143 |
| rawaa, perf 6–10 | 16 | 42 s | 24 s | 4.6 s | 20 | 121 |
| rawaa, perf < 6 (ranks 33–50) | 12 | 38 s | 18 s | 4.5 s | 8 | 101 |
| Ammar, perf ≥ 3 | 7 | 67 s | 49 s | 3.1 s | 9 | 168 |
| Ammar, perf 1.5–3 | 5 | 65 s | 55 s | 2.8 s | 3.7 | 198 |
| Ammar, perf < 1.5 | 10 | 45 s | 26 s | 3.8 s | 4.3 | 129 |

Reading: length and payoff timing alone do not separate rawaa's ranks; topic breadth, a visible
result and access limits do (section 3). In Ammar's narrated tutorials the breakouts are shorter
than the long normals, cut more often, and use fewer words.

Comment effect of the CTA (Ammar, all 83 analysed reels): comment-keyword reels median 157.5
comments and 0.50 comments per like; no CTA 41 comments and 0.10; follow-only 69 and 0.06. Median
perf_index: keyword 1.03, follow 1.77, none 0.89. A keyword multiplies comments; it does not
create reach.

## 3. Rule-by-rule evidence

### R1 — Finished result in frame 0

| Reel | perf | Frame 0 | What differed |
| --- | --- | --- | --- |
| DR2WMWWCU0D | 11.03 | raw card + finished ad card above the presenter's head, "الكل سألني كيف سويت هذا المشهد" | result visible before any step |
| DT8AoUGCLzI | 4.54 | the finished glowing render fills a large card at 0 s | same |
| DZHyUYKIfRz | 4.01 | finished Al Jazeera text effect on screen by 1.9 s | recognisable target look |
| DRr_bLzEXgJ | 4.37 | the Damascus Sword monument bending full-frame, no presenter | famous local landmark doing the "impossible" |
| DYhmHwnonNl | 1.03 | a POV skit, no result; lesson starts at 9.6 s | invisible improvement (easing), no result shown |
| DTfus7GjSVD | 1.17 | big text promise, result first seen at 26.4 s | small payoff (a recoloured icon) shown late |
| DO0fWaekrYy (rawaa, rank 42) | 5.17 | hedged line, no result | notes' fix: open on "a 1-hour lecture turned into a summary and quiz" |

Sheets checked: `out/DR2WMWWCU0D/sheet.jpg` (raw + final cards at 0 s, then pill-mask presenter
over After Effects for the rest), `out/De7Jzl5IEVk/sheet.jpg` (0.58: the design re-animates
after each click, so no frame shows plain vs finished).

### R2 — Broad tool, limits stated in the first 5 s

- Built-in features of WhatsApp, Instagram and ChatGPT (n = 11): median 10.0, including her top 3
  tips: ChatGPT custom instructions (C9ow3GYtr6a, 17.58), WhatsApp companion device (C91jUT5NPxb,
  17.0), an Instagram setting (C7epzB7h5NP, 14.0); also DNsdzdVZOWO (10.5, 25 s). The low ones in
  this group were old or mild (CwpFYCtNlpX 5.17 "features were old to many", DJ_0XUYSIkt 4.67
  "photo quality is a mild pain"), so breadth needs novelty or a real pain too.
- Tips limited to one device, OS or browser (n = 9): median 6.5. Android-only app stated at 14 s
  (DUc1Q-UDeSO, 4.75), only certain new Samsung models (DaupXVptnOR, 5.0), AirPods + iPhone
  (C3rnkb2LzVe, 4.83), iPhone-only (CoXS3IQouee 6.58), desktop Chrome only (Cq8pydlAt-S 6.5).
  The two iPhone tips that ranked high carried a money or loss fear (DHwXly0NOqn 10.33 "was my
  iPhone really new", DVEiPXLk55b 9.58 "find a lost phone on silent").
- Plan or account friction: paywall fear on a third-party app (C3nZQ-Jtl1T, 4.83), account + 10
  free uses a month (DO0fWaekrYy, 5.17), a freemium limit revealed at the end (DKw8Ul7SQW2, named
  as the reason it deflated).
- Late disclosure: Arc Search is iOS-only, admitted at 50 s of 52 (C3DQr_oJTAr, 6.25); the notes'
  fix is "say لجماعة الآيفون in the first sentence". DaupXVptnOR: "state which models are needed
  in the first 5 s".

### R3 — Length caps and a fast first step

- Ammar's After Effects walkthroughs with the same opener: 53–75 s reached 4.0–4.5
  (DZHyUYKIfRz 53 s, DT8AoUGCLzI 61 s, DZpflLSIsCw 75 s) and 11.03 (DR2WMWWCU0D 75 s); 80–84 s
  reached 1.14–2.73 (DS7yhsICOhW 80 s 2.73, DaX9RLcBtYz 81 s 1.22, DSnT7s8CBZp 84 s 1.14).
- DaX9RLcBtYz repeats "parent + rotate 45°" card by card from 34 to 58 s; fix: say "repeat for
  each card" once and cut to ~55 s.
- DSnT7s8CBZp puts a 9 s tribute between the hook and step 1 (first step at 16.9 s); DS7yhsICOhW
  starts teaching at 2.8 s.
- rawaa: every tip over 60 s is flagged "long" in its notes (DHwXly0NOqn 78 s, DOoWiIhEoSe 84 s,
  DVEiPXLk55b 95 s with the payoff at 79 s, DYNLKJWtrSd 83 s); DNsdzdVZOWO (25 s) has the highest
  views per second of its batch.

### R4 — Teach in the reel

- DaFqRzFhxTU (1.62): opener copied from the breakouts, but after one line it redirects to
  YouTube, so there is nothing to save; notes: "teach 2–3 real steps before pointing to YouTube".
- DfFchrYIeeb (0.83, 108 s): the method is withheld ("in the course"), the last 30 s are a course
  pitch; fix: show the actual prompt for 3–4 s, cut to ~60 s.
- Save trigger in the best tip: C9ow3GYtr6a shows the copy-paste instruction on a full-screen card
  for ~8 s (29–38 s); 795K likes, the highest like count of rawaa's batch.

### R5 — Readable screen work

- Small dark UI text is named as a cause in DZHyUYKIfRz, DT8AoUGCLzI, DfFchrYIeeb, DfR6aLGypN4,
  DO0fWaekrYy, DS2gVu3EmUJ, DYNLKJWtrSd, DVyS2znDRVb.
- What the best phone tips do (C9ow3GYtr6a sheet): presenter medium close-up → phone mockup of the
  screen recording over a blurred room, presenter in a round badge at the phone's corner, a red
  arrow on every tap, a pink highlight on the selected row, 1–2 word captions.
- Tool name only spoken: Co2PRPvA7ya ("tome" misheard), Cq8pydlAt-S, CopR5xxgBFK, DBMOUz1tvdt;
  viewers had to ask in comments.

### R6 — One CTA with a free, concrete reward

| Reel | Keyword | Reward | Where | Comments |
| --- | --- | --- | --- | --- |
| DZHyUYKIfRz | الجزيرة (brand the effect imitates) | project + 3 samples | spoken, on screen, caption | 1,890 on 2,006 likes |
| DT8AoUGCLzI | Saber (plugin name) | full project + plugin | caption only | 377 |
| DaFqRzFhxTU | اختفاء | episode link + project | caption + spoken | 594 |
| DYxBg7ayVKo | any comment | the 12 links | on screen from 4 s | 595 on 1,081 likes |
| DYhmHwnonNl | انسيابية (technical term) | project | spoken, on screen, caption | 121 |
| DaX9RLcBtYz | none ("any comment" in caption) | project | caption only | 59 |
| DR2WMWWCU0D | none (follow only) | — | spoken at the end | 124 on 5,273 likes |

Same video, two postings: DR2WMWWCU0D (11.03, follow CTA) and its re-upload DZpflLSIsCw (4.5,
first-frame keyword sticker). The first posting got the reach; the keyword got comments. Do not
read the keyword as the cause of reach.

### R7 — Speak to the follower's side

- DfR6aLGypN4 (0.61): a tip that teaches clients how to send notes to their editor, posted to an
  audience of editors; notes' fix: "إذا عميلك بيبعتلك 9995 تعديل عالواتس… ابعتله هالريل".

### R8 — Micro reels need a claim on screen

- Silent micro reels without a stated claim: DSDktvXCLQe (0.62, "اقرأ الكابشن" sticker, lesson only
  in the caption), De7Jzl5IEVk (0.58), DVoWUYhCBQL (0.91).
- With a numbered title and gated links: DYxBg7ayVKo (2.32, 5.9 s, "أهم 12 موقع يساعدوك بالمونتاج").

### R9 — Timing and first posting

- DR2WMWWCU0D (11.03) explained a scene from an ad posted two days earlier; DRhmpb7EvzU (4.63)
  followed the showcase of the same effect two days later. Their re-uploads reached 4.5 and 1.22.

## 4. Hook formulas observed

| Formula (Levantine) | Reel | perf |
| --- | --- | --- |
| الكل سألني كيف عملت هـ[النتيجة]… خلينا نعملها سوا (+ result on screen) | DR2WMWWCU0D, DT8AoUGCLzI, DZpflLSIsCw | 11.03, 4.54, 4.5 |
| كلنا منعرف إنو [أداة مشهورة] مو دايمًا [مشكلة]… بس في حل؟ | C9ow3GYtr6a | 17.58 |
| أظن اكتشفت ميزة بـ[تطبيق الكل بيستخدمه] ما حدا فيكم بيعرفها | C91jUT5NPxb | 17.0 |
| هاد واحد من أهم الأسباب اللي [نتيجة سلبية بتهم جمهورك] | C7epzB7h5NP | 14.0 |
| تخيلوا تجمعوا [أداة 1] و[2] و[3] بمكان واحد… شو بيصير؟ | DKw8Ul7SQW2 | 10.92 |
| إذا بتعمل [نشاط]، لازم دلّك على هدول [العدد] [الميزات] | DR2FDUBkt1W | 10.58 |
| كيف بتعرف إذا [الشي اللي اشتريته] عن جد [أصلي] ولا ضحكوا عليك؟ | DHwXly0NOqn | 10.33 |
| [معلم مشهور] عم يعمل [شي مستحيل] بلا كلام → هالحركة مو سحر… خلينا نعملها | DRr_bLzEXgJ | 4.37 |

Weak openings: "إذا إنت طالب أو حتى لو مش طالب عادي يعني" (DO0fWaekrYy, rank 42), "هالحركة رغم
بساطتها" (DSnT7s8CBZp 1.14, lowers perceived value), "تعرف إنك بتقدر…؟" is softer than "ما حدا فيكم
بيعرفها" (DID_gqfSeKy 9.25 vs C91jUT5NPxb 17.0, same app).

## 5. Production patterns of the best tutorials

- Camera: medium close-up at eye level on a tripod, soft key light, coloured practicals behind;
  lav or podcast mic close to the mouth (all breakouts in this family).
- Layout A (phone tips): face → phone mockup over a blurred copy of the room + round presenter
  badge; red arrows; full-screen text card for anything to copy.
- Layout B (desktop walkthroughs): presenter cut out in a pill or oval mask at the bottom over the
  software UI; keycap graphics ("Ctrl + C") for shortcuts; flash or film-burn on the cut into the
  software at ~3 s with a shutter SFX.
- Captions: rawaa 1–2 words, white bold rounded font with dark outline, centred; Ammar's
  desktop walkthroughs often have no running captions, only label boxes for key messages.
- Sound: a low music bed under the voice in nearly every reel (music in 90–100% of 10 s windows);
  whoosh or pop on card pop-ins, shutter on the cut into the software; voice dry and close.
- Speech rate: 144–200 words per minute across the family; plan 2.5 spoken words per second.

## 6. Looking up a cited reel

With a file tool (Claude Code, Goose, Continue): `notes/<id>.json` holds the full analysis
(hook, beats, editing, sound, performance), `out/<id>/sheet.jpg` 16 frames with timestamps,
`out/<id>/perf.json` the views and index; all under `/home/ahmed/claude-workspace/reels-analysis/`.
Read only; never edit that folder.

## 7. Working defaults that are not measured in the dataset

These numbers in `SKILL.md` are production defaults, not findings; change them when the user's own
results disagree.

- Editor font zoom ≥ 200% and "the area around the click fills ≥ 1/2 of the frame": derived from
  the repeated "small UI text" failures (section 3, R5), not measured.
- Caption safe zone (outside the top 14% and bottom 20%): approximate Instagram UI overlay, as
  used by the sibling skill social-posts.
- 2.5 spoken words per second: the slow end of the observed 144–200 words per minute, chosen so a
  beginner on camera does not rush.
- Reply to keyword comments within 24 hours: practice, not data; the dataset holds no reply times.
