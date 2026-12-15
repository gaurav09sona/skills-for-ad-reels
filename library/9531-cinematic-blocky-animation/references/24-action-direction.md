# Direct action by beat

Choose energy per beat, including silent ones. **Still** gives an expression, decision or reveal time to land. **Drive** follows continuous travel. **Burst** compresses anticipation, acceleration, contact and recoil, then hands the audience a clear result. Use all three when useful. A request for "satset", dynamic action or rapid transitions should visibly change blocking, timing, lens position and editing.

## Block before moving the lens

For every action name the cause, important object, active support, release frame, destination, contact frame, reaction and sound. Stage the path in world space, then frame it. Direct gaze toward the next point before the torso turns. Rotate shoulders and hips in sequence. Preserve planted feet and center of gravity, release the back heel, brake into a wider stance and let the clothing settle. Vary lengths by effort and weight. Keep skilled and agile movement available to every body type.

For carried props, attach at the grip, solve the other hand to a second socket if necessary. On release preserve world transform and velocity, follow a continuous arc under scene gravity or a justified driving force. For a timed throw with duration T use v0=(destination-start-0.5*g*T*T)/T. Sample moving destinations at arrival. In Python use `from action_camera import flight` and `points=flight(release_xyz, catch_xyz, catch_frame-release_frame, fps=30)` for meter-scale Blender units. Both endpoints are included. Set gravity explicitly for other unit scales. Use those same world points for the prop and the camera inputs. Match orientation at catch, absorb momentum through the elbows, then parent to the new grip in world space. Test swept clearance including frames between poses for fast objects. A heavy object accelerates late, brakes early and settles once. A springy one can rebound with diminishing travel. Avoid continuous rocking, identical hand cycles and objects that drift through palms.

## Direct the viewer's eye

- For a chase, establish screen direction, lead the subject from a low three-quarter rail, widen before a turn and let the destination enter first. A crossing foreground object can motivate a wipe. Show a neutral angle or the actual turn before reversing direction.
- For a throw, lift or discovery, start on intent, transfer focus to the prop as it becomes important, open up to include the receiving zone, brake at contact, then show the consequence. A short stable insert works when the detail is too small. Keep the whole grip in view. Give the eyes space in the next close-up.
- For a leap or fall, show the edge and destination. Tilt or crane along the arc, let the camera briefly trail, recover the landing before impact. Cut on matching velocity. Use a high angle to reveal distance, a low angle to reveal height.
- For a burst, try 4–8 frames of loading, 3–6 of acceleration, 2–4 of readable contact and 6–12 of recovery at 30 fps. Scale with fps, mass and speech. Animate adjacent actors with distinct offsets. Use a single short recoil only when motivated. Keep face, grip and collision readable at full speed.
- Pick one transition per handoff. Match an object's screen position, carry direction through a whip pan, pass behind a real occluder, or zoom through a shared shape and open onto its consequence. Use directional blur along optical flow during peak speed only, normally 2–4 frames at 30 fps. Protect the contact, the first clear incoming frame, text and faces. A hard cut can be the fastest bridge. Re-establish geography after a change of axis.
- Tie contact sound to the first touching frame. Lead motion with fabric, footsteps or a rising motor. Pan the pass, layer a material transient and short environmental tail, then leave room for reaction and voice. Track glow, streaks and graphic accents in perspective with occlusion. Effects follow visible events.

## Bake moving shots

Use camera.mode "action-track" for a moving action anchor. Keep normal project fields (target is a valid project ID, framing and motion are strings). Add anchor_target such as "flightArc" and handoff such as "open to catch at 86, settle on receiver". Use a regular mode for a still reaction.

Run `python -B scripts/action_camera.py shot.json path.json` or import `bake` from that script. Supply one shot at a time. Example input for two consecutive samples follows.

```json
{"fps":30,"aspect":0.5625,"vfov":48,"safe":0.86,"rows":[
 {"frame":85,"focus":[0,0,1.3],"keep":[[[0,0,1.3],0.2],[[0.7,0,1],0.65]],"yaw":12,"pitch":8,"lead":0.3,"distance":3},
 {"frame":86,"focus":[0.3,0,1.2],"keep":[[[0.3,0,1.2],0.2],[[0.7,0,1],0.65]],"yaw":13,"pitch":8,"lead":0,"distance":3}
]}
```

Use evaluated Z-up world coordinates. Focus is a designed point on the action path. Blend outgoing and incoming anchors with smoothstep across the transfer, or split at a cut. Keep is an array of [center,radius] spheres enclosing required details. Use multiple tight spheres for tall actors. Include the destination early and ease coverage changes across several frames to avoid distance pops. Set lead between 0 and 1, taper before the hold. Distance is a minimum dolly distance. Author smooth yaw and pitch in degrees, yaw zero looking along +Y, positive pitch looking down. Use a consistent vertical FOV in degrees, aspect width/height and safe fraction of each dimension.

Key position and look_at per frame. Blender uses frame+1, local -Z forward and Y up, vertical sensor fit and matching vertical FOV. Three.js uses (x,z,-y) for both vectors and a matching perspective camera. The bake constrains projected bounds at sample times. Check near clip, foreground occlusion, subtitles, unwanted scale jumps and motion blur separately. When the camera would cross a wall or back too far away, change angle, blocking or cut to another shot. Keep the attention target large enough to read.

## Review

Inspect the last clear outgoing frame, fastest frame, first incoming frame, contact and reaction at the delivery crop and in playback with sound. Scrub handles at half speed. Reject slipping grips, abrupt scale jumps, unexplained direction changes, hidden contacts, obscured eyes or stale poses. In the flying reference around 1:48–1:51 attention moves from danger to a panicked pair to their contact. Use that cause-and-reaction logic with original designs and staging. Recompose the 3:4 benchmark for a narrower 9:16 frame.

