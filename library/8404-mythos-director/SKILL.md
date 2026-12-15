---
name: mythos-director
description: Directs and renders Full HD 2.39:1 IMAX widescreen (1920x804) 12 fps-on-2s animated short films from any story, genre, or idea in Blender EEVEE and Grease Pencil. Dynamically adapts visual style, color script, bespoke sculpted movie title card, volumetric lighting/AO/shadows, 3D multi-plane parallax environments, Kong Skull Island-style slo-mo elevation choreography, 2D Grease Pencil impact FX, Hollywood 3D .cube LUT grading, and -14 LUFS cinematic narration and score to match the story's theme. Use whenever the user asks to create an animated short movie, cinematic trailer, IMAX widescreen 2D+3D Blender Grease Pencil film, or epic elevation scene from any concept or script.
---
# Mythos Director

Directs theatrical Full HD 2.39:1 IMAX widescreen (1920x804, stylized 12 fps animation delivered in a universal 24 fps H.264 Main-profile container) animated short films from any story, genre, language, or concept using Blender EEVEE and Grease Pencil.

Every creative choice (visual style, color script, bespoke title design, lighting mood, atmospheric particles, voice casting, musical instrumentation, and 3D film LUT) is sourced dynamically from the user's story, while the production engine remains a rock-solid, layer-by-layer 2D+3D Blender pipeline.

## Core Integrity Rules (Non-Negotiable)

- Never take cheap shortcuts when hitting a render or pipeline roadblock. Do not fall back to flat 2D Ken-Burns slideshows when a true 3D multi-plane Blender scene is required. Solve the root bottleneck (chunked frame ranges, `CLIP` alpha sorting, localized volume domains) and retry until the intended 3D render succeeds.
- Never apply rubber squash-and-stretch (`scale.x` / `scale.z` warping) to 2D character cels to fake animation. Keep character anatomy rigid and true-to-model; create life through 3D camera choreography, multi-plane parallax, 3D projectiles/particles, rolling smoke/mist, clean pose-to-pose match cuts, and 2D Grease Pencil smear and impact FX.
- Background plates behind a foreground hero cel must be 100% character-free. Never composite a foreground character cutout in front of a background plate that already contains a central figure (prevents double-character ghosting).
- Never use plain system fonts or blind hard cuts for movie title cards. Every film must have a bespoke, theme-unique sculpted title emblem composited with additive transparency over volumetric atmosphere and entered/exited via smooth atmospheric fade transitions.
- Never use fake round glowing spheres as embers, snow, or sparks. Use real Blender EEVEE volumetric lighting, soft shadows, Ambient Occlusion (`use_gtao`), drifting organic smoke/fog layers, and thin directional particles (wind-streaked ash, rain streaks, micro-sparks, dust motes) tailored to the story's world.
- Always visually inspect an extracted QA contact sheet of every scene before committing to full animation rendering, and audit the final LUT-graded MP4 contact sheet before delivery. Fix every visual defect and re-render until spotless.

## When to Use

- Turning any original idea, mythology, historical event, sci-fi concept, thriller, fantasy tale, or biographical moment into a cinematic 2.39:1 IMAX animated short film
- Directing layer-by-layer 2D+3D parallax worlds in Blender EEVEE with real volumetric light, AO, shadows, and Hollywood 3D camera motion
- Building high-impact elevation or trailer-style animated scenes with bespoke movie titles, 2D Grease Pencil emphasis FX, and -14 LUFS sound design

## Workflow

1. **Theme & Creative Bible Discovery (Adapt Everything to the Story)**

   - Derive a unified **Production Bible** directly from the user's idea before generating a single asset:
     - **Art Style**: Lock one cohesive hand-inked 2D style suited to the genre (e.g., 1990s dark seinen anime for mythic/action epics, graphic noir ink for thrillers, painterly chiaroscuro for historical dramas, crisp neo-anime for sci-fi).
     - **3-Tone Color Script**: Define a tight 3-color palette (deep shadow tone, atmospheric midtone, climactic highlight accent) plus a dramatic final-act palette shift for elevation.
     - **Title Emblem Direction**: Design a bespoke movie title aesthetic rooted in the story (engraved antique gold for epics, brushed chrome for sci-fi, weathered stone for historical, neon-etched ink for cyberpunk).
     - **Audio & Voice Direction**: Match narration language, vocal register, BGM instrumentation, and diegetic SFX to the story's culture and mood.

2. **Multi-Act Cinema Storyboard & Audio-First Pacing (45-150s, 12 fps)**

   - Structure the film into motivated theatrical acts:
     - **Act I (World Scale & Hero Intro)**: Establishing wide 3D parallax fly-in -> intimate hero introduction.
     - **Cinematic Title Elevation Card**: Timed to the exact spoken beat of the hero's name or film title, entering and exiting via smooth smoke/atmosphere fades.
     - **Act II (Escalation & Crisis)**: Dynamic multi-plane action with 3D projectiles/elements crossing in front of and behind the hero -> antagonist or obstacle reveal via lateral 3D trucking.
     - **The Silence Void (0.8-1.2s)**: Dip-to-black + total BGM blackout (`-28 dB`) + isolated diegetic heartbeat/sound + extreme macro eye or detail shot.
     - **Act III (Speed-Ramp & Slo-Mo Elevation Climax)**: Fast kinetic pre-climax beat -> 2-frame 2D Grease Pencil impact burst synced to the sub-bass drop -> **Kong: Skull Island-style speed-ramp into hypnotic ultra-slow-motion** silhouette elevation with rising light, rolling smoke, and a monumental low-angle 3D camera crane-up.
   - Keep the screen completely free of cluttered subtitles or karaoke captions; let pure cinema and the bespoke title card carry the frame.

3. **Generate Style-Locked 2D Depth Layers & Character-Free Backdrops**

   - Generate the hero portrait first and pass it as a visual reference for all subsequent character cels so face, hair, costume, and linework stay 100% consistent.
   - Generate separate depth layers isolated on pure flat white (`#FFFFFF`):
     - **Foreground Framing Layer** (rocks, architecture, foliage, weapons strictly on the far left 20% and right 20%, center 100% open).
     - **Midground World/Crowd Strip** (silhouetted armies, buildings, trees, or structures along the lower 55%, top 45% pure white).
     - **Rigid Full-Body Hero & Antagonist Cels** (distinct action poses with zero ground shadow).
   - Generate 21:9 far-background sky/world plates strictly **100% empty of people, characters, or central silhouettes**.
   - Generate the bespoke 21:9 sculpted movie title emblem centered on pure pitch-black (`#000000`).
   - Key pure-white backgrounds with connected-component alpha cutout (preserving tiny interior highlights like eyes/teeth), 1px edge erosion + darkened anti-aliased fringe, and inpainting of any corner marks.

4. **Construct the Volumetric Multi-Plane 3D Blender EEVEE World**

   - Configure `BLENDER_EEVEE` at `960x402` or `1280x536` (exact 2.39:1 ratio, upscaled cleanly to Full HD `1920x804` Lanczos in post), `12 fps`, `taa_render_samples = 2-4`, `use_gtao = True`, `use_soft_shadows = True`, `use_volumetric_lights = True` (`volumetric_tile_size = '16'`, `volumetric_samples = 8`), subtle `use_bloom = True` (`bloom_threshold = 1.15`, `bloom_intensity = 0.09`), and `Filmic` + `Medium High Contrast`.
   - Add a localized `Principled Volume` haze cube (`Density = 0.015-0.022`, `Anisotropy = 0.62`) lit by a real 3D key volumetric spotlight and subtle ground bounce fill so god-rays, soft shadows, and ambient occlusion unify the 2D and 3D planes.
   - Stage every scene across real 3D Y-depth planes (`Y = -3.0m` foreground framing, `Y = -1.6m..+2.6m` 3D animated projectiles & directional ash/rain/spark flecks, `Y = 0m` rigid hero cel, `Y = +4.2m` organic bell-curve drifting smoke, `Y = +7.5m..+9.0m` midground strip, `Y = +15m..+19m` character-free sky/world backdrop).
   - Set RGBA hero and midground layers to `blend_method = 'CLIP'` (`alpha_threshold = 0.45`) with `Principled BSDF` (`Emission Strength = 0.72`) so they catch real 3D lighting, soft shadows, and AO with clean Z-sorting.
   - Composite the black-background title emblem via `ShaderNodeAddShader` (`Transparent BSDF + Emission`) so it floats seamlessly inside volumetric smoke with zero visible rectangle edges.
   - Build drifting smoke/fog planes with a B-spline bell-curve vertical alpha fade (`0.06 -> 0`, `0.45 -> 1`, `0.94 -> 0`) so no horizontal plane seam ever appears.

5. **Direct Hollywood 3D Camera Motion & 2D Grease Pencil Emphasis FX**

   - Drive `CAM_IMAX_Master` via `TRACK_TO` on `EMPTY_CamTarget`, setting `CONSTANT` interpolation on the final frame of each scene so cameras never drift across cuts.
   - Choreograph motivated moves: sweeping crane-in for scale, slow dolly-in for intimacy, lateral trucking for multi-plane parallax, handheld tremor for combat, and a **speed-ramp deceleration into 4x slo-mo** low-angle crane-up and orbital sweep for the climax.
   - Parent a 2D Grease Pencil `GP_ActionFX` object to the camera for 1-3 frame curved smear arcs on fast motions and a 2-frame high-contrast anime impact burst (radial speed-lines + expanding shockwave ring) synced to the climax audio drop.

6. **Produce Cinematic Voiceover, Theme Score & -14 LUFS Audio Master**

   - Generate voiceover in act segments so silence blackouts and climax drop beats align to the exact frame.
   - Apply trailer-grade vocal DSP (`highpass=f=55`, chest warmth at `110 Hz`, mud cut at `320 Hz`, presence at `3.2 kHz`, `4:1` compression, optional subtle pitch weight and climax reverb).
   - Arrange a 3-stem dynamic score (atmospheric intro -> percussive/tension build -> `-28 dB` Silence Void with heartbeat/riser -> climax explosion) layered with sub-bass braam drops and frequency-selective ducking (`>120 Hz`), mastered to `-14 LUFS, -1 dBTP`.

7. **Visual QA Gate, Chunked Render, Hollywood 3D LUT & Full HD Delivery**

   - Render 1 QA frame per scene into a contact sheet and inspect with `view_file`. Verify zero double characters, zero title box edges, zero mist seams, clean headroom inside an 88% vertical safe box, and realistic atmosphere.
   - Render all 12 fps frames in chunked ranges (`~160-170` frames per chunk) via `xvfb-run -a blender -b master.blend -s <start> -e <end> -a`, cleaning old scratch frame folders between builds.
   - Generate a 33x33x33 theme-matched Hollywood film print `.cube` LUT (filmic S-curve, split-tone shadows/highlights, soft highlight roll-off) and encode via FFmpeg to **Full HD `1920x804`, `24 fps` container (preserving 12 fps anime motion on 2s), H.264 Main Profile Level 4.0, `+faststart`**, using `split` + `trim` + `fade` + `concat` for seamless transitions around the title card and Silence Void.
   - Visually inspect a final 8-frame contact sheet from the encoded MP4 before delivering or uploading.

## Gotchas

- Never chain `fade=t=out` followed by `fade=t=in` on a single FFmpeg stream (it blacks out the entire video); always `split`, `trim`, fade each act independently, and `concat`.
- Use `CLIP` alpha (`alpha_threshold = 0.45`) instead of `HASHED` on opaque 2D cutout planes in software EEVEE for ~10x faster renders and clean Z-sorting.
- Keep `ShaderNodeAddShader` (`Transparent + Emission`) on black-background title emblems so volumetric haze blends seamlessly behind the letters with zero dark border.
