# Build your own world on top of this base (the method we used)

```
build a simple version → look at it next to a reference → one agent per problem → improve → keep the version → repeat
```

1. **Build simple first.** 10 seconds, or one room, or one shop. Cheap is fine. (Our v1 was a few cubes on a white screen.)
2. **Look carefully, right next to a reference.** Put 10-20 frames of the channel you want to match next to yours.
   Ask Claude to MEASURE, not to give an opinion: proportions, brightness, shadow colour, saturation, shot length, words per second.
3. **For every problem, bring in an agent.** One agent per job, each on its own copy of the files, then merge:
   - Characters (proportions, joints, hair, fabric, walk) · Light · Materials (wood, dirt, reflections, curtains) ·
     Details / spaces (fill the street and rooms with objects) · Motion (feet don't slide, hands really land on the ears).
   - Three agents can work through the night; in the morning you merge.
4. **A judge agent** grabs ~80 frames and scores everything /10 (characters, faces, world, light, camera, logic, story) with reasons and
   a top-10 list of fixes. Our v2 scored 4.8/10, faces 3/10 — it found what we had stopped seeing. Fix the top of the list, score again.
5. **Keep every version.** v4 was loved; a "near-final polish" v5 was worse (a character walked through glass, two camera shots broke).
   We went back to v4 in one click. Never delete anything; number every render.

## Prompts we used (copy, adapt)
- Judge: "Answer in English only. Grab about 80 frames of out/<video>.mp4 (every ~0.4 s) and 20 frames of the reference. Score characters,
  faces, world, light, camera, logic and story from 1 to 10 against the reference, with one reason each, and list the 10 fixes that would
  raise the score most, biggest first. Don't fix anything."
- Light: "Measure our frames vs the reference: shadow colour, sun colour, sky fill, brightness, saturation. Give a table, find the cause of the
  biggest difference (not just a fix), then change only engine/look/look.ts."
- Materials / house / new place: "Make <place> look like the reference: real materials, small objects, no flat single colours. Work only in
  engine/kits/<kit>/ on your own copy. Render stills of 4 angles before and after."
- Motion: "List every frame where a foot slides, a hand misses its target, or a character goes through something. Fix the staging and
  the gait numbers (walk = distance / stepLen)."

Agents cost tokens (100-180k per round). Simple jobs → a lighter model, precise jobs → the strongest model.
