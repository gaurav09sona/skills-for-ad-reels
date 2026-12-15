# Story, script & storyboard

## Script / treatment

1. **Write the treatment before any drawing.** It holds the logline, 3 structures, the chosen one with reasons, the beat sheet, cue map, sound table and titles.
2. **Beat sheet columns** (one table): bar · time · beat · picture · what moves / what stays still · carrier · copy fragment · sound · technique.
3. **Hook.** Something changes in the first second. The problem is felt by 1 s and the hook lands by 1.5–3 s. Never open on a logo. Write it from the pain: `director/strategy.md` §1.
4. **Energy skeleton.** Draw a 0–10 curve: open ~10 %, single hero ~13 %, climb ~60 %, peak ~15 %. Place the dense burst near 30–60 %. Put the densest information shot 2–3 positions before the finale.
5. **Copy as fragments.** Use 1–4 words per fragment. Show at most 8 words per screen. A short reel also keeps the copy budget in `methods/short-reel.md`. Copy covers ≤ 65 % of the runtime. Leave 1.5 s text-free in every 10 s. Use build chains or replace chains.
6. **Reading time.** Thai holds and line breaks: `director/thai.md` §3–§4 (they win). English: hold each line 1 s plus about ⅓ s per word.
7. **Show the mechanism, not a catalogue.** Every move explains something: gather, split, align or reveal. Put meaning inside the artwork, not in overlays.
8. **Ban stock phrases** such as seamless, unlock and AI-powered, and their Thai equivalents.

## Story rules

1. Write the story in 1–2 sentences before scripting. ✔✔
2. Customer = hero, brand = guide for sales films. Founder/purpose story only if audience cares. (o)
3. Early surprise spike, then joy that rises fast. Speed of rise beats level. (Teixeira JMR, m)
4. Curiosity gap: show a visible missing piece. Give some context first. Pay the first gap before 60 % of the runtime, then open the next one; a new question every 15–25 s (`director/strategy.md` §2). ✔✔
5. Every beat states "buys: the viewer ___", else cut. Every scene ends in a different state. ✔✔ (McKee)
6. Importance budget: ≤25% of beats are the point. Endings smaller. (mmx)
7. Show the real user flow (entry → action → result) before marketing claims. (brag)
8. Humour only if the viewer can resolve it fast. Match type to goal: competence vs warmth. (Alden, Hoang, m)
9. Ending: show the change, mirror the opening, end on action or brand mark. ✔✔ In `resolve` mode the last picture answers the opening question and holds ≥ 1.5 s with no ask (`director/strategy.md` §4).
10. Long runtime → cut information, never speed up VO. (Rodero, m)
Open: skeleton and beat count per length (15/30/60 s) not found in any source.

## Structure per length

- (m) More cuts → lower recall and persuasion (1993, 30 s spots). Default to fewer, longer shots. A camera move inside a shot is not a new shot.
- (m) 15 s gives ~80% of 30 s recall. Brand ID is equal. (Newstead & Romaniuk 2010) (v) Kantar 2026: 15 s matched 30 s on brand impact.
- 6 s = one thing only (one joke, feature or price). Build it fresh, never trim a 30 s. (Google)
- One message at every length. ✔ (Google + vendors, o)
- Starting table (inferred, test with the user):
  | Length | Messages | Shots | Brand |
  |---|---|---|---|
  | 6 s | 1 | 2–3 | frame 1 |
  | 15 s | 1 | 4–6 | ≤3 s + last 2 s |
  | 30 s | 1 + beats | 8–12 | ≤3 s + pulses + end |
  | 60 s | 1 in an arc | 15–25 | ≤3 s + pulses + end |

## Launch film patterns

- Teaser 35–45 s: one claim line → one proof → date/CTA. (Mac mini, Raycast, Framer, iPhone)
- Feature film 90–230 s: hook line → claim → multi-step proof. (Notion, MacBook)
- Long launch: one feature per chapter. The biggest feature gets the live demo.
- Proof types: show the result (not the UI), a live demo, or a short numeric spec list.
- Premium cues: real product UI, no stock, no abstract filler 3D. Cuts hidden behind screens or architecture, match cuts on product or light, effects kept rare.

## Storyboard & transitions

1. **One SHOTS table is the single source of truth.** Subtitles, SFX and transitions are offsets from it. A shift moves everything together.
2. **4 poster stills:** hook, hero, densest frame and end card. Each must work as a poster. Build the hero shot first at final quality.
3. **Frame 0 already holds the subject.** It is the lived scene and hook text from `frame0` in `strategy.json`, not a title card or a grid that is already full. Never open on a blank frame. Text on frame 0 is at full opacity: never fade it in.
   - **Frame 0 teases, the payoff answers.** Beat 1 never draws the payoff state or the finished answer layout: no total or result line (not a blank one either), no chart with all its bars. The pieces of the conflict land on the beat and the answer stays absent until its beat (`frame0.withholds`, `director/strategy.md` §1.6).
   - **A label lives as long as its object.** A label that names a bar, line or part stays on screen until that object leaves; tie it with `data-label-for="<object id>"` so the check can see it.
   - **The last stack is settled.** Every line of the closing headline is fully in at least 1.2 s before the end, and stacked Thai lines keep a row pitch of 1.25x the type size or more.
4. **Every cut is carried or on the beat.** If it is neither, it needs a reason. Seam lengths: `director/rhythm-cutting.md` §1.4. No 3 beats in a row share a layout and camera distance.
5. **Transitions.** Use 6–8 types, and use none more than twice. Add one signature transition. Never cross-fade two copies of one object. Morph it instead.
6. **Wide + detail.** A long narration line covers a wide shot, then a detail cut-in.
7. **Reserve holds and lean slow.** First drafts always run too fast.
8. **Transition grammar (research-backed):**
   - **Hard cut is the default.** Use a dissolve only to black or inside a montage.
   - **Every transition has a written reason.** Each one is labelled graphic, movement or audio match, and links two story beats. Decorative ones are removed.
   - **Keep the eye still across a cut.** The shared shape or focal point stays at the same x/y, and motion direction continues. Tune the cut in frame steps.
   - **Cut on the peak velocity of the outgoing element.** About ¼–⅓ of cuts in motion are missed, so key information lands after the motion settles, never on the cut frame.
   - **New section only if meaning changes.** The goal, place, actor or cause changes. A size-only cut or a transition alone is not a new section.
   - **Allow one flourish per beat at most.** Save the strongest for the key moment. Use a smash cut once per film, at the reveal, with a hard audio change. No preset packs, and one vocabulary per film.
   - **Shape morph.** Peak speed sits in the middle frames, with ease at both ends, as one short gesture. Mirror symmetric halves. A wipe edge rides a moving object, and its direction follows the outgoing motion. Shape wipes (star, iris) are only for retro or playful tones.
   - **Sound on every transition.** Choose J (sound leads) or L (sound carries over). A hit lands on the exact frame. Drop the music only for a reveal.

Default cut density is medium (~2.5 s per shot): 6 s = 3 shots, 15 s = 6, 30 s = 10, 60 s = 20. The user can change it per job.
