# Visual generation

## Reference-first production

Generate character, costume, prop, and location references first. Use image-to-video for shots where identity consistency matters. Use omni-reference only when the provider reliably supports multiple references and the shot needs coordinated characters or complex environments.

## Still prompt

Describe subject identity, action frozen at the intended first frame, environment, composition, depth layers, lighting, palette, medium/style, and aspect ratio. Avoid contradictory camera terms.

## Motion prompt

Describe only changes over time: subject action, secondary motion, camera path, focus behavior, rhythm, and end state. State what must remain stable. Keep one dominant camera move per short clip.

## Negative constraints

Exclude text, subtitles, watermarks, extra fingers/limbs, identity drift, costume changes, face warping, duplicate people, uncontrolled zoom, frame interpolation artifacts, flicker, and sudden exposure shifts.

## Provider record

Log provider, model, mode, duration, resolution, prompt, references, task ID, credits, output path, and retry reason. Do not guess pricing; verify current provider information before estimating.
