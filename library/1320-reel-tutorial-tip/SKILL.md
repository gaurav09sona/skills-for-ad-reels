---
name: reel-tutorial-tip
description: Plans one Instagram reel in the tutorial or tip format (a setting or feature in an app or AI tool, a step-by-step build, a workflow, or a list of resources) from the hook to the CTA, with a time-coded beat sheet, shot list, editing, sound and keyword-CTA notes, using decision rules drawn from 59 analysed reels. Use when the user wants a reel that teaches a tool, shortcut, setting, AI coding tool, prompt or workflow, or says tutorial reel, tip reel, how-to reel, ريل شرح, ريل تعليمي, نصيحة, تيب, شرح أداة, أداة AI, خطوات, ميزة مخفية, شرح خطوة بخطوة.
license: MIT
metadata:
  title-ar: "تخطيط ريل شرح أو نصيحة عملية"
  description-ar: "تخطيط ريل تعليمي واحد (نصيحة بأداة، شرح بناء خطوة بخطوة، أو قائمة أدوات) من الهوك للـ CTA مع جدول إيقاع ولقطات ومونتاج وصوت، بقواعد مستخلصة من 59 ريل محلل."
  category: "content"
  recommended-model: "fast; smart for large tasks"
  version: "1.0.0"
  author: "Ahmed, authored with Claude Opus 5.5"
---

# Reel Tutorial Tip · تخطيط ريل شرح أو نصيحة عملية

Plans one tutorial or tip reel: sub-variant, 3 format-specific hooks, a time-coded beat sheet, shot list, editing and sound notes and one CTA. It does not cut video (reel-editing-motion) or pick music (reel-sound-design). Rules come from 59 analysed reels (rawaa.aljallad's top tech tips, drammar.1's editing tutorials); evidence in references/evidence.md. Default audience: Arabic-speaking students and junior developers; register: Syrian Levantine, technical terms in English.

## When to use

- One setting, feature or shortcut in an app or AI tool: «ريل عن ميزة بـ Cursor».
- A step-by-step build the viewer can copy: «شرح كيف ربطت الـ API».
- An AI workflow or prompt to reuse: «كيف بستخدم Claude Code لأكتب tests».
- A list of tools or sites: «أهم 7 مواقع للمبرمج المبتدئ».
- Fixing a tutorial reel plan: «الريل طويل وما حدا كمّله».
- User words: ريل شرح, تيب, نصيحة, خطوات, tutorial reel, tip, how-to, walkthrough.

## When not to use

- The point is a visible transformation (old UI vs new UI, refactor), not the steps: reel-before-after-showcase.
- A lesson from experience with no tool to operate: reel-talking-story.
- Tool news, opinion, review or comparison: reel-explainer-review.
- Comedy framing (POV, skit): reel-skit-pov. Selling a course, service or lead magnet: reel-promo-leadmagnet.
- Only hooks: reel-hooks. Only the spoken script wording: reel-script.
- Executing the edit: reel-editing-motion. Music and SFX: reel-sound-design.
- Account strategy and calendar: personal-brand-instagram. Caption or carousel only: social-posts. Cover image: image-design.

## Operating principles

1. The finished result is in frame 0. Open on the result (or the pain with the tool visible), then teach. Ammar's tutorials showing the finished effect in the first ~5 s reached 4.0–11.0× his median; those opening on a skit or showing the result at 26 s stayed at 1.03–1.17. If the result is invisible (a cleaner config), make it visible: a side-by-side, a timer, a failing test turning green.
2. Breadth first, limits in the first 5 s. Prefer a tool most of the audience already uses or can use free. If the tip needs a paid plan, one OS or a beta, say it in the first 5 s and give an alternative. rawaa's built-in WhatsApp, Instagram and ChatGPT tips had a median of 10.0× (her top 3 among them); tips limited to one device, OS or browser a median of 6.5×; one admitted "iOS only" at 50 s of 52.
3. Length by variant; first step by 7 s. One-setting tip 20–45 s; build-along 50–75 s (Ammar: 53–75 s reached 4.0–11.0, 80–84 s reached 1.1–2.7); list or micro 6–15 s. Nothing (story, thanks, intro) sits between the hook and step 1. If a step repeats for several items, show it once and say «كرر لكل وحدة».
4. Teach in the reel. At least 3 real steps, or the whole tip, are inside the video. Never send the method to YouTube, a course or the caption (teaser 1.62, withheld method plus pitch 0.83). A copyable text (prompt, command, config) gets a full-screen card for ≥ 3 s; it is the strongest save trigger observed.
5. Every step is readable on a phone. One action per shot, cropped so the area around the click fills ≥ 1/2 of the frame; a red arrow or highlight on every click; the tool name written on screen at first mention (tips whose tool name was only spoken drew "what's the name?" comments). A visual change (cut, zoom, card) at least every 6 s.
6. One CTA, with a free reward you can deliver. Default: save («احفظه لبعدين») for reference tips. Keyword only when a real file, prompt or repo exists: one word, ideally the tool or result name, on screen in the first 3 s, spoken at the end, first line of the caption. A brand-name keyword with a project file drew 1,890 comments; a generic «اتركلي تعليق» drew 59. A keyword raises comments about 4×, not reach; never trade hook quality for it.
7. Speak to the follower's side of the problem. If the audience is students and junior developers, the tip solves their problem, not their manager's or client's (a tip addressed to the other side scored 0.61). A follow line, if any, states the persona once at the end.
8. Tool facts are verified or flagged. Menu paths, command names, prices, limits and version numbers come from the user or get [تحقق] in the plan and a line in the notes. Tools change monthly; never invent a menu path.

## Workflow

Ask policy: ask only when a missing fact changes the reel (the tool, the result, whether screen or face can be recorded): at most 3 questions, all at once, then stop. Otherwise write one assumptions line at the top and continue. Pasted material over ~1,500 words: extract the tool, steps and result, say which part you used; ask for the steps if missing.

### Phase 1 — Brief and format check

Input: the request and any pasted material.
Actions:
1. Fill the brief: tool, the result the viewer gets (≤ 10 words), audience, access limits, assets (screen recording, face on camera, existing result), goal (saves, comments, follows), register.
2. Run the format check against "When not to use". If another sibling fits better, say which in one line and stop unless the user insists.
3. List the tool facts the reel rests on, each tagged «من المستخدم» or [تحقق].
Output: brief row (templates/beat-sheet.md) and facts list.
Gate: the result and the tool are known or assumed in writing.

### Phase 2 — Variant and beats

Input: the brief.
Actions:
1. Choose the variant: A one-setting tip (1 feature, ≤ 5 steps, 20–45 s); B build-along (a visible result, 5–10 named steps, 50–75 s); C list or micro (5–12 items or one silent visual trick, 6–15 s).
2. A over 5 steps → switch to B; B over 10 steps → split into 2 parts and plan part 1.
3. Copy the variant's table from templates/beat-sheet.md and set times: hook 0–3 s, limits and promise by 6 s, step 1 by 7 s, a new visible state every 10–15 s, result full-screen ≥ 2 s, CTA in the last 3–5 s.
4. B only: put a 1 s flash of the finished result at the midpoint as a rehook.
5. Budget words: spoken words ≤ 2.5 × seconds.
Output: the beat skeleton with times.
Gate: frame 0 is defined, step 1 ≤ 7 s, total within the variant range.

### Phase 3 — Hooks

Input: the result, the audience, the limits.
Actions:
1. Write 3 hooks from 3 formulas below; each = spoken line ≤ 12 words + on-screen text ≤ 6 words + frame-0 visual.
2. Reject a hook that announces the topic («اليوم رح نحكي عن…»), hedges («أو حتى لو مش…عادي يعني»), downplays («رغم بساطتها»), or names the tool without the benefit.
3. Pick one and give the reason in one line. For more hook types: reel-hooks.
Formulas (evidence in references/evidence.md section 4):
- Demand + result: «الكل سألني كيف عملت <النتيجة>… خلينا نعملها سوا» over the finished result.
- Known flaw + fix: «كلنا منعرف إنو <أداة مشهورة> مو دايمًا <مشكلة>… بس في حل؟»
- Hidden feature: «في ميزة بـ<أداة بتستخدمها كل يوم> ما حدا فيكم بيعرفها»
- Identity call-out: «إذا بتكتب <نوع كود> بـ<أداة>، لازم دلّك على هدول <العدد> <ميزات>»
- Imagine combo: «تخيل تجمع <أداة 1> و<أداة 2> بمكان واحد… شو بيصير؟»
Output: 3 hooks and the choice.
Gate: hooks-only request or 3 or more reels → stop and show the hooks; otherwise continue.

### Phase 4 — Production plan

Input: the beats and the chosen hook.
Actions:
1. Fill every beat: on-screen text, spoken line, shot, edit or sound note.
2. Shot list: A-roll medium close-up at eye level on a tripod, light in front; screen captures one action per clip, editor font ≥ 200%, no secrets or API keys visible; inserts for the result.
3. Layout: phone tips → phone mockup over a blurred background with a round presenter badge; desktop tips → presenter in a pill mask over the UI, keycap graphics for shortcuts.
4. Editing notes (reel-editing-motion): flash or punch-in on the cut into the screen at ~3 s, 1–2 word captions outside the top 14% and bottom 20%, arrows on clicks, result held ≥ 2 s.
5. Sound notes (reel-sound-design): low bed under a dry, close voice; whoosh or pop on card pop-ins; shutter on the cut into the software.
6. CTA by principle 6; caption: hook ≤ 125 characters, steps recap, the CTA, 5–15 hashtags (social-posts polishes it). Cover text ≤ 6 words for image-design.
Output: the full plan in the Output contract.
Gate: every beat filled; one CTA.

### Phase 5 — Self-review and handoff

Input: the plan.
Actions:
1. Run the Quality bar item by item; fix, do not explain.
2. Count spoken words per beat against 2.5 × seconds; cut words, not steps.
3. Copy the open items of the production checklist (templates/beat-sheet.md) into the notes.
Output: the final package.
Gate: every Quality bar item passes.

End with two lines: what was delivered (variant, length, CTA) and what to do before recording ([تحقق] items, the reward file). No questions unless Phase 1 or Phase 3 required one.

## Output contract

```text
الافتراضات: <one line, or omit>
القالب: <A نصيحة إعداد واحد | B شرح بناء خطوة بخطوة | C قائمة أو مايكرو> — <reason> · المدة: <N> ث · ليش مو قالب تاني: <one line>
الوعد: <the result, ≤ 10 words>
الهوكات:
1. <formula> — كلام: «<≤ 12 words>» · نص: «<≤ 6 words>» · أول فريم: <visual>
2. <formula> — كلام: «…» · نص: «…» · أول فريم: <…>
3. <formula> — كلام: «…» · نص: «…» · أول فريم: <…>
المختار: <n> — <reason>
جدول الإيقاع:
| الوقت | على الشاشة | الكلام | اللقطة | مونتاج / صوت |
| <0–3 s> | <…> | <…> | <…> | <…> |
<one row per beat until the CTA>
اللقطات: A-roll: <framing, light, mic> · الشاشة: <clips, zoom> · لقطات إضافية: <result inserts>
المونتاج (التنفيذ: reel-editing-motion): <3–5 short lines>
الصوت (reel-sound-design): <bed, SFX points>
الـ CTA: <type> — شاشة: «<text>» @ <s> · كلام: «<line>» @ <s> · كابشن: «<line 1>» · المكافأة: <file or —>
الكابشن: <hook ≤ 125 chars> / <recap 1–3 lines> / <CTA> / <5–15 hashtags>
الغلاف: <≤ 6 words> → image-design
ملاحظات للكاتب (لا تُنشر):
- الحقائق: <fact — source or [تحقق]>
- قبل التصوير: <checklist items still open>
- البدائل: <hook B> · <part 2 idea if split>
```

## Quality bar

1. Frame 0 shows the finished result or the pain with the tool visible; the beat sheet names it.
2. Any OS, plan, region or beta limit appears in the first 5 s with an alternative, or the plan says none.
3. Duration within the variant range; step 1 starts ≤ 7 s; spoken words ≤ 2.5 × seconds in every beat.
4. At least 3 steps (or the whole tip) are taught in the reel; nothing redirects the method to YouTube, a course or the caption.
5. Each step has an on-screen label and a click marker; the tool name is written on screen at first mention; a visual change at least every 6 s.
6. Exactly one CTA; a keyword is one word, on screen ≤ 3 s, spoken at the end, first caption line, with a reward the user can actually send.
7. 3 hooks from 3 formulas; the chosen one has no topic announcement, hedge or downplaying word.
8. Every menu path, command, price, limit and version is from the user or tagged [تحقق].
9. One register (Levantine by default); technical terms in Latin script; no transliteration.
10. Copyable text (prompt, command, config) has a full-screen card ≥ 3 s.
11. No placeholder left; hand-offs named (reel-editing-motion, reel-sound-design, image-design).

## Anti-patterns

- **Opening on your face with no result** → the finished result in frame 0, then «خلينا نعمله سوا» (1.03 vs 4.01 for the same creator).
- **Admitting the limit at the end** («بس للآيفون» at 50 s) → say it in the first 5 s and name an alternative.
- **An intro, thanks or story before step 1** (first step at 16.9 s scored 1.14) → step 1 by 7 s; side stories go to the caption.
- **A teaser that sends the method elsewhere** → teach 3 steps in the reel; a longer version is a bonus, not the content.
- **Showing a repeated step for every item** (81 s, 1.22) → show it once, say «كرر لكل وحدة», stay ≤ 75 s.
- **Generic «اتركلي تعليق» or a jargon keyword** → the tool or result name as keyword plus a free file (1,890 vs 59–121 comments).
- **Silent micro reel with the lesson only in the caption** («اقرأ الكابشن», 0.62) → the claim or numbered title on screen in frame 0.
- **Tool name only spoken** → write it on screen; viewers cannot search what they cannot spell.
- **Tiny dark IDE text** → zoom ≥ 200%, one action per shot, crop to the clicked area.
- **Inventing a menu path or a price** → [تحقق] and a note to check in the app.

## Example

Request (illustrative): «بدي ريل نصيحة عن Claude Code: كيف تخليه يلتزم بقواعد مشروعك بملف CLAUDE.md. بقدر صوّر شاشتي ووجهي.»

Abridged output:

الافتراضات: إنستغرام، لهجة شامية، طلاب ومبرمجين مبتدئين، الهدف حفظ وتعليقات.
القالب: A نصيحة إعداد واحد — 3 خطوات · المدة: 38 ث · مو قبل/بعد لأن الفكرة هي الخطوات.
الوعد: الـ AI بيلتزم بقواعد مشروعك من أول رسالة.
الهوكات:
1. عيب معروف + حل — «كلنا منعرف إنو الـ AI بينسى قواعد مشروعك… بس في حل؟» · نص: «بينسى قواعدك؟» · أول فريم: ردّين على نفس الطلب، بدون ملف ومع ملف
2. ميزة مخفية — «في ملف واحد بـ Claude Code أغلبكم ما بيعرفوه» · نص: «ملف واحد بيغيّر كل شي» · أول فريم: CLAUDE.md مفتوح
3. نداء هوية — «إذا بتكتب React مع Claude Code، لازم تعمل هالملف» · نص: «لجماعة Claude Code» · أول فريم: التيرمنال
المختار: 1 — مشكلة كل مستخدم AI بيعرفها، والنتيجة ظاهرة من أول فريم.
جدول الإيقاع:
| الوقت | على الشاشة | الكلام | اللقطة | مونتاج / صوت |
| 0–3 s | بينسى قواعدك؟ | الهوك 1 | الردّين جنب بعض | punch-in + whoosh |
| 3–6 s | Claude Code (مدفوع [تحقق]) | لجماعة Claude Code، وبـ Cursor في فكرة مشابهة [تحقق] | وجهي MCU | كابشن كلمتين |
| 6–14 s | 1. اكتب /init | أول شي اكتب /init بالتيرمنال [تحقق] | تيرمنال مكبّر 200% | سهم أحمر + pop |
| 14–24 s | 2. زيد قواعدك | زيد الستايل والأوامر والممنوعات | المحرر، 6 أسطر | highlight سطر سطر |
| 24–34 s | 3. جرّب + انسخ | اطلب نفس الطلب… وهي قواعدي | الرد الجديد، ثم كرت نص كامل | hold 3 ث |
| 34–38 s | اكتب CLAUDE | اكتب CLAUDE بالكومنت وببعتلك الملف | وجهي MCU | الموسيقى بتعلى |
الـ CTA: كلمة مفتاحية — شاشة @ 0–3 s و34 s · كلام @ 34 s · كابشن: «اكتب CLAUDE وببعتلك ملف القواعد» · المكافأة: CLAUDE.md جاهز.
ملاحظات للكاتب (لا تُنشر):
- الحقائق: Claude Code بيقرأ CLAUDE.md — من المستخدم · /init بينشئ الملف [تحقق على نسختك] · التسعير [تحقق].
- قبل التصوير: جهّز ملف المكافأة، وسجّل الردّين قبل الهوك.

تم تسليم خطة ريل A بطول 38 ثانية مع كلمة مفتاحية. باقي عليك: بنود [تحقق] وتجهيز ملف CLAUDE.md.

## Environment notes

- Planning skill: no command is required. In Open WebUI (no shell) deliver the plan as text.
- Checking a tool's current menu or price: in Open WebUI turn on the web-search toggle for that message (DuckDuckGo, 5 results); otherwise keep [تحقق].
- Cutting, captions and export checks: reel-editing-motion; music and SFX: reel-sound-design.
- Cover (1080×1920): image-design renders text covers from HTML with `chromium --headless --screenshot=<out.png> --window-size=1080,1920 --hide-scrollbars file://<abs path>.html`; `ai-image` (SDXL) cannot render Arabic or reliable English text.
- Evidence lookup with a file tool (Claude Code, Goose, Continue): `/home/ahmed/claude-workspace/reels-analysis/notes/<id>.json` and `out/<id>/sheet.jpg` under the same folder; read only.
- Model tier: `qwen3.5-gpu` (fast) for one reel plan or hooks; `qwen3.6:35b-a3b` (smart) for a series of 3 or more reels or long pasted docs.

## Supporting files

- references/evidence.md — read when the user asks why, when a rule conflicts with the request, or to cite a real reel: dataset, group medians, rule-by-rule evidence, hook formulas, production patterns.
- templates/beat-sheet.md — Phase 2 and 4: the brief row, the three variant beat tables with second ranges, the CTA block and the production checklist.
