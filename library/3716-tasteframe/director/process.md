# Process, gates & delivery

## User gates

| Gate | What the user sees | Source |
|---|---|---|
| G1 Brief | pre-filled brief + taste dials, one batch of questions | shot, hm |
| G2 Direction | 3 directions as stills/cards, with references side by side | hm, hd, vox bake-off |
| G3 Treatment | beat map + 4 poster stills, approved before any media cost | vox, hm |
| G4 Preview | low-res full preview | 1t, lemo |
| Deliver | final files + a draft post. The agent never posts. | hm, cin |

- **Approval covers only that step.** Settled questions are not reopened.
- **"Just make it"** → the agent picks A and gives one line of reasons. B and C are offered as one-liners.
- **Assets** need source and licence before download (PD/CC0/CC BY or owned).

## Process & versioning

1. Stage order: brief → script + VO lock → style frames → storyboard → animatic → rough animation → final → delivery. ✔✔
2. Brief has one problem, proof, audience insight, mandatories, deliverables, timing. (IPA Better Briefs)
3. Lock script and VO before design. Late VO changes shift all timing.
4. Animatic = timed low-res video at final speed, synced to VO/music. It is the gate for pacing and transitions. The locked animatic is the timing reference. ✔✔
5. Notes by stage: idea/story at script, look at style frames, timing at animatic, polish at rough. (inferred from stage gates)
6. Revision rounds: 2 per stage by default. State it up front. ✔ (contracts, o)
7. Feedback: one combined note list per round, from one person, each note with timecode + concrete change + severity. ✔
8. Previews low-res. Full quality only after final approval.
9. Cutdowns: keep the most memorable moment and the end thought. Reserve ~2 s for the close. Build 6 s fresh.
10. Vertical: build 9:16 from the start. Key content in the middle 70–80% of height.
11. Loudness at delivery:
    | Target | Integrated | True peak |
    |---|---|---|
    | Social / YouTube | ≈ −14 LUFS (community) | −1 dBTP |
    | EU/UK TV | −23 LUFS | −1 dBTP |
    | US TV | −24 LKFS | −2 dBTP |
12. Delivery package (inferred, no standard found): master + each cutdown + each ratio, captions file, loudness report, NOTE.md.
13. Builder briefs (Booster Pack): start each brief with `node scripts/brief-pack.mjs <tags> --root <project>`. It pastes the project's matching DEFECTS.md rows, the newest LESSONS.md rules and `director/brief-craft-3d.md`, so each new defect or lesson reaches the next build. Add a DEFECTS.md row and a LESSONS.md line the same turn a new defect appears. Put the job-specific text after the pack.
14. A 3D build brief covers six blocks, not camera alone. The paste-in list is `director/brief-craft-3d.md`; the rules behind it:
    - Light: one key:fill number per scene, key-first build order, a motivated practical, matte or clay material, dark ground (`director/camera-light.md` Light 2–4, 6, 7, 13).
    - Set: lit-object budget, negative space, no tangents (`director/visual.md` "Set dressing & negative space").
    - Motion: one act per beat, a breath between acts (`director/camera-light.md` "Character motion").
    - Camera: one authored continuous move per shot, hard cuts (`director/camera-light.md` Camera 15–16).
    - Type: two tiers, texture text in frame, no dropped meaning words (`director/visual.md` "Type in 3D films").
    - Checks: `scripts/check-seek-page.mjs` (Booster Pack), caption vs 3D screens, board match at each approved hero time, cut continuity, full-size review that includes every hit (`director/qa.md` Control & QA additions 12–16).
15. Principles from references, motifs from the brand. A brief never tells the builder to match a reference's set-up literally: no reuse of its practical objects, shadow pattern, set material or palette. Check: before a look test, list each reference's signature motifs and confirm none appear in ours.
