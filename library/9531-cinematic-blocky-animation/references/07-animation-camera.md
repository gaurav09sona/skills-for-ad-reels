# Animation and cinematography
## Action library targets (build incrementally)
Locomotion: idle, walk, jog, run, sprint, turn, stop, jump, land, climb, crawl, sneak, sidestep. Interaction: reach, point, press, grab, carry, push, pull, lift, throw, catch, open door, sit, stand, eat, drink, read. Reaction: glance, double take, recoil, flinch, gasp, cheer, cry, laugh, angry stomp, scared tremble, thinking, shrug. Comedy: slip, stumble, spin, bounce, squash, stretch, exaggerated fall, dizzy recovery, victory pose. Special: fly, hover, float, swim, dive, levitate, scale-grow, scale-shrink. Crowd: gather, scatter, cheer, panic, march. These are target names, not bundled clips.

## Motion rules
Block strong poses first. For each action specify local start/end, target transforms, contact frames, anticipation, peak, recovery, expression, blending and optional root displacement. Use cubic easing or authored Bezier, not uniform linear interpolation for everything. Maintain fixed foot contacts (IK or explicit keys), hand-object contact at interaction frame, center of mass over support when appropriate. For exaggerated actions, preserve silhouette and believable grounding. Use follow-through on hair/accessories, delayed head/arms and settle. Keep camera and body movement readable. Test poses at start, contact, extreme and end; check temporal continuity by playing animatic. Do not claim no clipping from JSON validation alone.

## Camera language
Wide/establishing (environment geography); full body (physical comedy); medium (interaction); close-up (emotion); insert (button/clock); overhead (layout); low angle (scale); high angle (vulnerability). A shot must communicate information. Camera focal length start points for 36mm equivalent: wide 24–35mm, medium 35–55, close 50–85. Avoid wide close-up distortion unless deliberate. For vertical composition keep key face/action in central safe region; inspect actual output. Dolly in/out, tracking, reveal, pan, tilt, orbit only when motivated. Use smooth interpolation and stable look target. Limit shake to impact; no constant jitter. Maintain screen direction (180-degree line) unless an establishing transition resets it. Avoid accidental camera-object intersections.

## Frame math
Global 0-based frame f; time=f/fps; shot interval [start,end); local frame=f-start. Blender frame=f+1. Last global frame N-1, Blender N. Evaluate animation from timeline for every requested frame; reset state or use baked caches for out-of-order rendering. Never base final render on wall-clock delta. Camera cuts use exact boundaries, not crossfade by default. Preserve clip boundaries and handles where transitions need them.


## V3 rescue note
If a camera feels shaky or over-reactive, treat `references/16-cinematic-camera-rescue-v3.md` as authoritative. For quiet moments use locked or softly damped rigs. For action use [adaptive action direction](24-action-direction.md) and stage the path independently of joint noise.
