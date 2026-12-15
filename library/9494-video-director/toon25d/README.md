# toon25d

2.5D cartoon films: flat cast cards acting in a lit 3D room. Style rules: `reference.md`.

## Start a new film

```bash
cd toon25d/engine   # inside this skill; run npm install once
cp -r src/films/told-everyone src/films/<new-id>
sed -i 's/"told-everyone/"<new-id>/g' src/films/<new-id>/index.ts
bash ../tools/still.sh <new-id> 120 /tmp/check.png 0.5
```

Then rewrite `story.ts` (times, lines, beats, camera moves, gestures) and `Scene.ts` (the set and who does what).
`Film.tsx` usually only needs its overlays changed. Render the whole film with
`bash ../tools/render.sh <new-id> out.mp4`.

## Layout

- `engine/src/kit/` — shared: toon (drawing), cast (the cast bible), actor, acting, camera, bubble, room, stage, ink,
  lens blur, grade.
- `engine/src/films/<id>/` — one film each; `index.ts` exports the compositions (the film and its Shorts).
- `tools/` — still, render, silhouette check.
