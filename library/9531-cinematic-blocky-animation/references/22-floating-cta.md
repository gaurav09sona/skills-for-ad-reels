# Floating 2D neon CTA

Cue the invitation on its spoken verb. Use the narration language and a short label such as “Komentar” or “Follow MindPop Pedia”.

## Look and placement

Draw one flat rounded pill on transparency. Following the visual reference, start with translucent midnight blue, a thin ice-blue contour and a soft cyan halo fading to transparent. Put a crisp light label in the centre. Blur a copy of the contour underneath the sharp artwork and leave enough transparent padding for the falloff. Let some background detail show through the fill. On bright footage, deepen the blue under the lettering.

Project a stable landmark such as a tray corner or shoulder to screen XY each frame. Offset the pill into open space beside the action. Animate its curved travel, hover, opacity and scale in screen space. Keep it at the same resting screen size and fixed compositing depth through camera moves. The graphic has zero thickness at every angle. Modelled sides, specular bevels, cast shadows, scene light spill and Z travel are outside this treatment.

## Choreography

For a two-second invitation at 30 fps, let a fine neon dash appear near the anchor. Over the first eight frames, expand it into the pill and glide it upward on a short screen-space arc. Let the scale briefly reach about 105%, then settle. A single light sweep along the outline gives the landing emphasis. Hold the label face-on with a slight vertical drift while the viewer reads.

Reserve perspective for the rotation of the complete flat graphic. For two consecutive cues, turn the pill about its local Y axis to edge-on, switch the label there, then unfold toward the viewer on the next verb. The text and halo rotate together. Hold the new label face-on before fading the pill into a streak. Shorten the entrance or exit to fit the narration.

## Implementation and review

- Three.js: project the anchor with the shot camera and render the RGBA artwork on one unlit plane in a separate overlay pass. Keep the plane centre at fixed depth. Keyframe only its rotation in 3D.
- Remotion: use an XY-positioned wrapper for tracking and 2D pop scale. Give its child a perspective rotateY or rotateX transform around the centre. Put the artwork and glow in that child.
- Blender: render the art and halo together on one emission/alpha plane with a transparent background in a separate pass. Rotate around its centre. Composite the pass at the projected anchor with XY offset and scale.

Review the entry, edge-on swap and reading hold at phone size. At the swap the graphic should narrow to a line. At rest the rim should be sharp inside the diffuse halo, with the label, actor's expression and subtitles readable together.
