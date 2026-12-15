# Explaining clearly

Use this file when the `viewer` key says the viewer does not know the product yet: unaware, problem-aware or solution-aware. If the viewer already knows the product, a hero or mood film is fine, and these rules are optional. A polished look is allowed in both cases. These rules work inside any look.

1. **Show the mechanism.** Each beat answers "who does what, and what comes out". Show the real steps in order: what the user types → what the product does → the result. ✔✔ (agency briefs, Schwartz awareness)
2. **Introduce the parts first.** Before the walkthrough, name the 2–4 parts it uses, e.g. AI → product → browser. (Mayer pre-training, d≈0.75, Mayer's own median)
3. **One action per segment.** One state change at a time, then a short still beat before the next one. (segmenting, meta-analysis d≈0.36)
4. **Point at the active element.** Highlight it, ring it or dim the rest before the narration talks about it. Short step tags like "01 บอก AI" show where the viewer is. (signaling, d≈0.38)
5. **Label beside the thing.** Put each callout on or next to the element it names, never in a separate caption zone. (spatial contiguity, d≈0.85)
6. **Narration and action on the same frame.** The spoken word lands when the matching UI change happens. (temporal contiguity, d≈0.87)
7. **Keywords, not sentences.** On-screen text gives the step name or key term. It never repeats the full narration line. (redundancy)
8. **Cut decoration that explains nothing.** Ambient blobs, floating cards and busy backgrounds compete with the step. Keep the background calm behind the focal element. (coherence, independent g≈0.37)
9. **Motion only for real change.** Use slow, simple moves. A push-in of about 8–15 % is enough. Do one zoom per step, then return to the wide view. Hold the camera still while text is on screen. (Tversky 2002, tutorial craft guides)
10. **Show the system working.** A progress ring, stepper or working log tells the viewer what happens while they wait. Callouts say what the step achieves, not the button name.
11. **Length.** Launch films run 30–90 s. Explainers run 1–5 min, with the key "how it works" in the first half. Business-video completion is 66 % under 1 min and 56 % at 1–2 min (Vidyard 2022).

## Timing from the word map

Use `start_ms` and `end_ms` from `word-map.json` (see `director/brief.md`). Human Thai speech is untested for these times, so check the first cues by eye on a real voice.

12. **Pop-up and call-out.** Start it at the word's `start_ms`, minus a lead of 1 to 2 frames. A call-out that lands after the word reads as late. One that lands more than 3 frames before it reads as a guess.
13. **Keyword call-out.** Show the key term on its own `start_ms`. Hold it until the next key term starts, or at least the hold time in `director/thai.md` §4. Never cut it short at `end_ms`.
14. **Subtitles.** Switch the line on the `start_ms` of its first word. Remove it on the `end_ms` of its last word plus the hold from `director/thai.md` §4. Break lines at word edges, never inside a Thai word. Keep line breaks from `director/thai.md` §4.
15. **Do not trust a flagged word.** For a word in `look_at` of the `.qa.json` file, check the time by eye before building a pop-up on it.
16. **Prove it.** Run `scripts/check-word-sync.mjs` on the built page. A caption more than 70 ms off its word fails.

Evidence notes: the d values come from meta-analyses in learning research. Mayer's own medians run higher than independent estimates. Rules 9–10 come from craft guides, which are weaker sources. There is no sourced Thai reading-speed figure yet, so use the Thai hold times in `director/thai.md` §4.

## Rules before steps
If a step depends on a rule, say the rule in the voice before the step. A label on screen does not replace it.
Open a how-it-works film with a challenge the viewer can try, then pay it off on screen.
Write these lines before voice generation. Later voice fixes cost credit.
