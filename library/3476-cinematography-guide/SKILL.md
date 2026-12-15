---
name: cinematography-guide
description: "Start here for camera, lens, light and frame decisions. Routes a request to the right cinematography skill and sequences several skills into a workflow for Blender shots, Three.js cameras and lights, and 2D or 2.5D layouts. Use when a user asks how to frame a shot, choose a lens or focal length, light a scene, plan a camera move, fit a title or Reel frame to another aspect ratio, set up a Three.js camera or light, or which cinematography skill to use."
---

# Cinematography guide

Start here. This plugin covers camera, lens, light and frame decisions for Blender, Three.js and
2D or 2.5D layouts. Each row below names one skill. Load only the skills the shot needs.

## Pick the skill

| Situation                                               | Skill                            | Why                                                                |
| ------------------------------------------------------- | -------------------------------- | ------------------------------------------------------------------ |
| Choose how high or how tilted the camera is             | camera-angle                     | height and tilt set mood and power relation                        |
| Choose or describe a camera move                        | camera-movement                  | one move per shot, with a known effect for each move type          |
| Choose a shot size from close-up to wide                | shot-size                        | size says how much of the subject fills the frame                  |
| Choose a focal length or depth of field                 | lens-and-dof                     | focal length sets the feel and the focus target sets what is sharp |
| Set up a named Blender camera for a shot                | blender-camera                   | naming, target empty, framing checks and animated moves            |
| Lay out a frame with a grid and one focal point         | focal-point-thirds               | thirds, hierarchy and negative space for any frame or title        |
| Plan a whole frame with layers and a move               | composition-plan                 | joins focal point, depth, move, entry and safe areas into one plan |
| Assign background, midground and foreground layers      | depth-layers                     | parallax speeds for each layer                                     |
| Decide where elements enter and exit                    | enter-exit-direction             | reading direction and the nearest frame edge                       |
| Fit a layout to 16:9, 9:16, 1:1 or 4:5                  | safe-areas                       | margins per aspect ratio; restack rather than crop                 |
| Choose which light type fits the job                    | light-types                      | sun, area, spot or point by purpose                                |
| Choose a light colour in Kelvin                         | color-temperature                | warm, neutral and cool values and how to mix them                  |
| Build a key, fill and rim rig                           | three-point-lighting             | roles of each light and starting placement                         |
| Make every light look like it has a source              | motivated-light                  | a named source for each light                                      |
| Build tension with dark, single-source light            | low-key-mood                     | high contrast and one visible source                               |
| Light a Blender scene for mood, HDRI or horror          | blender-lighting                 | HDRI, volumetrics, flicker and horror setups                       |
| Light, render or composite a Blender shot               | blender-light-and-render         | value separation, probes, light groups and colour management       |
| Finish the shading of a Blender asset                   | blender-lookdev                  | grey clay pass, neutral rig and screenshot loop                    |
| Keep one action readable and text on screen long enough | staging-one-action               | one action at a time, pauses and reading time                      |
| Turn a screenplay scene into beats and shots            | scene-to-shots                   | shot design that writes to a Genvid governed boundary              |
| Build a Three.js camera rig or handoff                  | threejs-camera-controls-and-rigs | one writer for the camera, framing and reset                       |
| Set focal length, sensor fit or focus in Three.js       | threejs-camera-lenses            | lens selectors, dolly and zoom shots, eye focus                    |
| Set Three.js exposure, tone mapping or LUTs             | threejs-exposure-color-grading   | scene-linear grade and output conversion                           |
| Add Three.js lights, shadows or environment light       | threejs-lighting                 | light types, shadow maps, image-based lighting and probes          |
| Fix a black or washed-out Three.js mesh or shadow acne  | threejs-materials-lighting       | materials and lights under the HDR and tone mapping chain          |

## Workflows

**1. Frame a still or title for two aspect ratios**

1. focal-point-thirds: input is the frame size and the subject. Output is a 12-column grid and one
   focal point on a thirds line.
2. depth-layers: input is the list of layers. Output is a role and a parallax speed for each layer.
3. camera-movement: input is the shot's intent. Output is one eased move with a reason.
4. safe-areas: input is the target aspect ratios. Output is the margins and the vertical restack.
5. composition-plan: combines steps 1 to 4 into one plan that a build or edit step can use.

**2. Blender hero shot, from brief to render**

1. shot-size: input is the story beat. Output is a size, stepped about two sizes from the last shot.
2. camera-angle: output is a height and tilt that match the size and the power relation.
3. lens-and-dof: output is a focal length band, a sensor setting and a focus target.
4. blender-camera: output is a named camera and target empty, checked at the start, middle and end.
5. three-point-lighting, motivated-light and light-types: output is a named key, fill and rim, each
   with a source and a light type.
6. blender-light-and-render: output is a desaturated value check, a verdict and the comp.

**3. Night or horror scene**

1. low-key-mood: sets high contrast and one visible source.
2. motivated-light: names the source of each light and checks shadow direction against it.
3. color-temperature: picks one dominant temperature and uses the other as an accent.
4. blender-lighting: applies the horror setups, flickers one or two fixtures and adds volumetrics.
5. blender-light-and-render: checks an EEVEE interior with a probe report and a sealed-room test.

**4. Asset shading for a portfolio**

1. blender-lookdev: grey clay pass first, then a neutral rig and a screenshot each pass.
2. blender-lighting: supplies the lookdev lights and HDRI choice.
3. blender-light-and-render: final render settings and the compositor finish.

## Pro habits

1. Pick one focal point per frame and rank the hierarchy as size, contrast, colour, then position
   (focal-point-thirds).
2. Give each shot one camera move with one reason, and choose dolly or zoom on purpose
   (camera-movement).
3. Choose the focal length by intent and set the sensor size and aspect before judging the field
   of view (lens-and-dof).
4. Separate the subject by value first: darken the set, then brighten the subject, and check the
   render desaturated (blender-light-and-render).
5. Name the source of every light and keep shadow direction consistent with it (motivated-light).
6. Make a face key a large source and move a light closer instead of adding helpers
   (blender-light-and-render).
7. Change one variable per lookdev pass, screenshot each pass, and stop at a gap list after three to
   five passes (blender-lookdev).
8. Restack a layout for vertical instead of cropping it, and keep critical content inside the
   title-safe margins (safe-areas).

## Amateur tells

- Default 50 mm on every shot. Fix: choose the lens band by intent (lens-and-dof, blender-camera).
- Push, pan and roll at once. Fix: one move per shot (camera-movement).
- Four equal boxes with everything centred. Fix: one focal point on a thirds line (focal-point-thirds).
- A frontal key that looks like a flash photo. Fix: key 30 to 60 degrees off axis and above the eye
  line (blender-light-and-render).
- A rim light on the shadow side. Fix: put the rim on the key side, where it reads as a real source
  (blender-light-and-render, three-point-lighting).
- A 16:9 layout cropped to 9:16. Fix: restack it and keep content in the safe margins (safe-areas).
- A Dutch tilt on every shot. Fix: use the tilt briefly, where it is motivated (camera-angle).
- Brightening the scene by scaling lamps. Fix: set exposure in the view transform
  (blender-light-and-render).

## When not to use this plugin

- Editing a photo, choosing real camera gear or lighting a real room are outside this plugin.
- UI easing belongs to the animation plugin (easing-by-role). Screen direction across cuts belongs to
  the editorial plugin (continuity-180).
- Brand colour choice is not a Kelvin question, so use a design skill instead of color-temperature.
- scene-to-shots writes to a Genvid governed boundary. Without it, use shot-size, camera-angle and
  camera-movement by hand.
