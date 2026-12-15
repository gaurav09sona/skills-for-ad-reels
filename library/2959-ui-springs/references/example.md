# Worked example: ui-springs

Measured with the Verified UI engine 1.2.0 on 2026-12-12. The before page is what an agent wrote for the request without this skill. The after page is the same request with the skill applied. Both are full pages you can open: [before](https://github.com/Dragoon0x/verified-ui/blob/main/site/stories/ui-springs/before.html) · [after](https://github.com/Dragoon0x/verified-ui/blob/main/site/stories/ui-springs/after.html) · [side by side on the site](https://verified-ui.vercel.app/#ui-springs).

## The request

> make the filter panel open with a spring

## What the engine caught on the before page (15/17)

| Check | Rule | First finding |
|---|---|---|
| raw-color | No raw color literals outside token files | index.html:10 `#ffffff` |
| motion | Durations 100 to 400 ms, no layout properties animated, no transition: all | /: html > body > div.p > div.panel: layout property animated (drop: top) |

## What the skill changed

| What | Before | After |
|---|---|---|
| Property | Keyframes on top: layout recalculated every frame | transform and opacity only |
| Duration | 900 ms with a hand-made 30 px overshoot | 320 ms |
| Curve | Three keyframes guessing at bounce | linear() spring: peaks at 1.03, settles by 62% |
| Distance | Drops in from 200 px above the page | Starts 8 px up at 98% scale |
| Replay | Reload the page | An Open again button that restarts it |

## The code that changed

Both pages share one stylesheet of tokens and components (`story.css`), so the diff shows only what the skill decided.

```diff
--- before.html
+++ after.html
@@ -1,17 +1,23 @@
 <!doctype html>
-<html lang="en">
+<html lang="en" class="motion-safe">
 <head>
 <meta charset="utf-8">
 <meta name="viewport" content="width=device-width, initial-scale=1">
 <title>Filters</title>
 <link rel="stylesheet" href="../story.css">
 <style>
-  .p { max-width: 640px; margin: 0 auto; padding: 24px 16px; position: relative; min-height: 360px; }
-  .panel { position: absolute; left: 16px; right: 16px; top: 80px; padding: 20px; border-radius: 12px; background: #ffffff; box-shadow: 0 12px 40px rgba(0, 0, 0, 0.18); animation: drop 900ms ease-out; }
-  @keyframes drop { 0% { top: -200px; } 60% { top: 110px; } 80% { top: 70px; } 100% { top: 80px; } }
+  .panel { margin-top: 16px; padding: 24px; border-radius: var(--r-lg); background: var(--paper); box-shadow: var(--shadow-3); transform-origin: top center; }
+  .panel.in { animation: open 320ms linear(0, 0.42 12%, 0.82 28%, 1.03 46%, 1.01 62%, 1); }
+  @keyframes open { from { opacity: 0; transform: translateY(-8px) scale(0.98); } to { opacity: 1; transform: none; } }
 </style>
 </head>
 <body>
-  <div class="p"><h1>Invoices</h1><div class="panel"><strong>Filters</strong><p>Status, customer and date range.</p></div></div>
+  <main class="page" style="max-width: 640px">
+    <div class="row between"><h1>Invoices</h1><button class="btn" type="button" id="again">Open again</button></div>
+    <section class="panel in" id="panel" aria-labelledby="fh"><h2 id="fh">Filters</h2><p class="muted">Status, customer and date range.</p></section>
+  </main>
+  <script>
+    document.getElementById('again').addEventListener('click', () => { const p = document.getElementById('panel'); p.classList.remove('in'); void p.offsetWidth; p.classList.add('in'); });
+  </script>
 </body>
 </html>
```

## Result

Automated checks: **15/17 → 17/17**.

## Reproduce

The numbers above come from one command in the Verified UI repo. It copies each page into its own folder with the shared stylesheet and runs the same engine you use.

```bash
git clone https://github.com/Dragoon0x/verified-ui && cd verified-ui
npm i -D playwright axe-core && npx playwright install chromium
node site/stories/measure.mjs --only ui-springs
```
