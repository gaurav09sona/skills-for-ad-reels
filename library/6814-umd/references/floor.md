# The floor card

Use when: read this **immediately before building** and again before delivery. These are the rules agents skip most. Full list in [bans](bans.md).

1. **Records first.** `brand.json` validates (real product), `direction.md` names the centrepiece, one risk and the dealt direction; the storyboard has `mode`, `productLink`, `payoff` per shot.
2. **Determinism.** No CSS animation, timers, `Math.random` or `Date.now`; run `tools/lint-determinism.mjs` before every render.
3. **Fonts and brand.** Confirm the font loaded (`document.fonts.check`), never a fallback; logo and mascot unmodified; no invented taglines or numbers.
4. **One focal point per frame**; text inside the safe area; nothing covers the hero (`tools/analyze-boxes.mjs`).
5. **Every join carries something and has a payoff.** No stock fade, slide or wipe as the only joins.
6. **Smooth settles, not bounce.** Blur on fast moves. Holds drift one way into their exit; a still is declared with a reason. No breathing loops.
7. **2D, 3D or blend per shot, with a reason**; a piece over about 15 s uses two modes.
8. **Low-fi full render first**; render to a new path; never re-encode in place.
9. **Listen.** Open the voice or music track alone; measure loudness (`tools/deliver-check.mjs`); verify cues against the audio image.
10. **Evidence or unverified.** `tools/report.mjs` run on the delivered file and `tools/done-gate.mjs` passing; the final message cites files and frames and lists what was not seen or heard.
