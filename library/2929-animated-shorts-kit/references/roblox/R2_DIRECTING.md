# Roblox directing — camera and shots
The camera rules from our Ricks Clips videos (`../03_CAMERA_GRAMMAR.md`) carried over almost unchanged and were the best part:
the camera knows where to stand and never flies into the characters' faces. Use them, plus the Roblox numbers below.

## Measured on the big channels
| | Noobified | R6Rants | SensBlox |
|---|---|---|---|
| Shots per video | 75-90 | 85-135 | 25-35 |
| Average shot | 1.8-2.1 s | 1.1-1.6 s | 3.5-4.7 s |
| Camera moving | 25-40 % of frames (static / slow push-in) | mostly static, small push-ins | 75-90 % (drone glides, fly-throughs, one 10 s flight in the hook) |
| Captions | 1 word, white bold, black outline, key words yellow | 2-5 words, thin white | 1 word, small white, centre |
| Look | bright toon, saturated | dark, night blue + ONE danger colour | near-photoreal, soft, golden hour / fog |
Pick ONE channel as the reference and stay with it for the whole video.

## Rules
- One shot per sentence (hard cuts on the phrases) OR a continuous travelling camera — not a mix of everything.
- Hook: the rule object big in the first 2 s; first word on frame 0. A creeping push-in on the danger (truck face, eyes on).
- Key words (rule, price, twist) get a close-up or a push-in (`push: 1.08-1.15`).
- Eye level of the kid for scary things (the monster looks big).
- Every shot has a reason (`why:` in takes.ts). If you can't write it, cut the shot.
- Face light follows the subject into every shot (see R4) — no flat faces, no black faces at night.

## How a shot is written (code/src/engine/camera/takes_api.ts)
`K(time, ['pos:x,y,z,r'], size, azimuth, elevation, fov, {push, move, lead, dur})`
- `pos:x,y,z,r` = the point the camera frames (subject) and its radius; size = 'CU' | 'MS' | 'FS' | 'WS' …
- azimuth 0 = camera on +z looking -z; elevation in degrees; fov vertical.
- A take with 2+ keys = the camera TRAVELS from key to key (`move: 'dolly' | 'arc' | 'pan' | 'whip'`).
- Example: `code/src/videos/02_roblox_midnight/takes.ts` (21 shots, one per phrase, each with a `why`).
- The gates check every frame: camera inside a wall, heads cut, subject hidden (06_CHECKS).

## Build order
1. First 10 s only (03_roblox_10s): two characters on the street, the camera, the light. Fix those first.
2. Then the whole story as a shot list (a director agent writes it from the script, see 05_AGENT_TEAM).
3. Render a preview, watch all of it, then a judge agent scores it with numbers (R7).
