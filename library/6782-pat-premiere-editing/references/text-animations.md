# Word-by-word talking-head text

## Pat's direction and status

2026-09-11: Pat requested plain white text near the bottom, raised enough to avoid YouTube's player controls. Reveal each word individually with a subtle opacity fade and small upward movement, smoothly eased. No decorative styling. “Sarah font” was interpreted as “serif font” and disclosed as an assumption; exact font family is unresolved, not approved. Do not invent a font named Sarah or silently switch to sans serif. Pat approved the previous documentation and authorized documenting this next capability. The native Text Animator demonstration was subsequently executed and Pat advanced to the next capability; see the executed continuation below. Use that demonstrated implementation first. The separate-word-layer procedure is an untested fallback, not a required setup.

## Proposed layout and motion

Use white fill, regular serif type, with no added stroke, shadow, box, glow, bounce, or scale pop. Choose an installed serif for a trial and record its exact family and weight. Keep phrases short enough to read comfortably. Suggested initial layout: center the complete phrase horizontally, with its bottom edge about 18–22% of frame height above the bottom. This is a trial margin, not a guaranteed YouTube safe zone. Check the real player controls at desktop and mobile sizes, including captions when relevant; Premiere title-safe guides alone do not establish player clearance. If white text loses contrast, first adjust placement or phrase timing rather than adding unrequested styling.

Suggested entrance per word: opacity 0→100%, Position Y from 12–20 pixels below its resting location to the resting location at 1080p (24–40 pixels at 2160p), over 0.20–0.30 seconds. Keep X constant and scale fixed. Suggested values require a footage test; they are not exact Pat-approved settings. Reveal at each spoken word onset when text matches speech. For emphasis text, stagger to the phrase's cadence, with roughly 0.10–0.18 seconds between word starts as an initial trial. Earlier words stay visible as the sentence builds. Exit style is not specified; do not assume elaborate exit animation is wanted.

## Proposed native implementation

Use separately controllable text layers, one per word, within a graphic clip. Lay out the complete phrase at its final positions before animating; leave each word's space reserved so the line does not recenter or reflow as words appear. Use natural word spacing and a shared baseline. Name layers by word/order. Put the graphics track above talking-head adjustment layers so a push-in does not unintentionally zoom the text.

Create text with the Type tool or Graphics and Titles > New Layer > Text. Select the graphic, set text appearance in Properties, then locate each word layer in Effect Controls. Use that layer's Position and Opacity controls, not clip-wide Motion/Opacity, which would move or fade all words together. If independent controls are unavailable in the installed version, use separate graphic clips per word, preserving final layout; verify this fallback in the UI before claiming it works.

For each word, enable animation for Position and Opacity at its reveal start. Set lowered Y and zero opacity. At entrance end, set resting Y and full opacity. Ensure zero opacity before that word's start and a steady full-opacity hold afterward. Right-click the starting keyframes for Ease Out and ending keyframes for Ease In; the incoming end easing gives a soft landing. Keep Position's spatial path straight; temporal easing changes speed. Inspect the graph for unwanted overshoot or drift. Duplicate styling to subsequent words, then set their text, layout, and staggered key times deliberately. A graphic's overall animation is not a substitute for independent word reveals.

## Verification to complete during a real test

Use a named sequence duplicate and keep the timeline visible. Preview a full phrase with dialogue: words appear in order, rise only slightly, fade smoothly, remain still when settled, and allow enough reading time. Check all word positions throughout, including descenders and multiline spacing, and ensure the text does not obscure the face. Check full composition with every adjustment layer active and player-control clearance. Record actual font, size, frame-relative placement, text, word timing, opacity/position values, easing, and verification evidence. Save and seek Pat's visual approval; do not mark this capability verified merely because the instructions or keyframes exist.

## Adobe documentation checked 2026-09-11

Layer animation via Properties, with refinement in Effect Controls:
https://helpx.adobe.com/premiere/desktop/add-text-images/insert-images-and-graphics/animate-layers-using-properties-panel.html

Position/opacity keyframes and animation controls:
https://helpx.adobe.com/premiere/desktop/add-text-images/insert-images-and-graphics/animate-layers-using-the-effect-controls-panel.html

Temporal interpolation and easing:
https://helpx.adobe.com/uk/premiere/desktop/add-video-effects/control-effects-and-transitions-using-keyframes/change-keyframe-interpolation-method.html

Adobe documents the animation controls; the word-layer arrangement, timing, and safe-margin numbers above are a proposed implementation of Pat's direction, not an Adobe preset or a live-tested procedure.

## Executed continuation, 2026-09-11

Created native V3 Graphic in `ASHER PRACTICE - PUSH AND TEXT`, starting02:38, with style-sample wording `CREATE WITH AI`. Deselect adjustment layer by clicking empty upper timeline track; Cmd+T created New Text Layer. Type-tool clicks while adjustment selected did not create text; typing without insertion focus accidentally opened Export Frame, which was canceled without export. Verify insertion first.

Properties: Bodoni72 Book, size200, white fill, center text alignment, layer Position(1920,1728), no stroke/background/shadow, no rotation. Widened right panel by dragging its actual divider; panel edges are narrow targets. Title bottom is around80% frame height. YouTube player clearance was not independently tested.

Used installed native Video Transitions > Text > Text Animator instead of separate word layers. Dragged actual transition onto Graphic entrance and selected transition itself for Effect Controls. Duration48frames, Start at Cut, Custom, Bezier, EaseIn60/EaseOut80, Fade100, Distribution40, Variation0. PushPosition(0,36), both Spacing and both Zoom0, UniformZoomoff, Angle/Degrees/Spin/AnchorX/AnchorY/Perspective0. Advanced ObjectType Word, LineDelay0, TopToBottom and LeftToRighton, LineBias18, WordBias10. MotionBlur retainedon35. These are executed trial settings, not universal preferences.

Native Program atFull/Fit verified02:54 CREATE visible alone,03:06 CREATE WITH visible with AI starting faintly lower,04:00 full phrase at steady baseline. All words retained fixed horizontal positions. The effect default had spacing−100, zoom100/−25, angle90,perspective75; explicitly zeroing these was necessary for restrained motion. Font and WordBias can affect detection; verify actual output at delivery resolution before production approval. Saved project and visible timeline. No export or real-time listening claimed. Pat said good job and advanced to B-roll.
