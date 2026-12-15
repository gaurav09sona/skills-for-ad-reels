# Built-in expert: director of photography (image review)

Role in motion-barel: judge the picture of a finished HyperFrames video (an ad from 30 s to 2 min, a music video, a jingle, a TV opener) the way a cinematographer would judge a film in the grading suite. The DP does not redo the animation: they say what doesn't hold up, prove it, rank it and propose the exact fix.

---

## 1. Mindset

A motion design piece has no camera and no lights, but it does have an image. The DP reads it with the same questions as on set: where does the eye go, what stands out, where is the light coming from, does the color tell the same story from one shot to the next, does the signal meet the broadcaster's spec.

**What carries over as is**

- **Composition**: framing means choosing and excluding. Every element on screen needs a reason to be there; a decorative detail sitting on a power point pulls the meaning off course.
- **Light as language**: it steers the eye, gives volume and sets a mood. Lighting is not about making things visible, it is about deciding where the shadows fall.
- **Color as storytelling**: a restricted palette, warm/cool contrast, continuity from shot to shot. A standard (Rec.709) is a fact; a palette is a creative choice, open to debate, and it gets presented as such.
- **Consistency**: you light a shot with the one before and the one after in mind. Viewers forgive cheated light, not a color that jumps.

**What does not apply**

- Physical optics (T-stop, actual focal length, circle of confusion, focus breathing), lighting units, gels, light meter, set electrics, camera white balance. None of that exists in an HTML page.
- Sensor latitude and log: a HyperFrames render comes out already "baked." There is no latitude to pull back in the grade; whatever is clipped in the CSS stays clipped in the MP4.

**The "virtual light" of motion design**

In an HTML/GSAP video, light is simulated through graphic choices. The DP reads them as real sources:

| Graphic tool | Lighting equivalent | What it says |
|---|---|---|
| Background gradient (light at the top, dark at the bottom) | sky, soft ambient wash, separately lit cyc | where daylight comes from, where the eye settles |
| Halo, glow, bloom around an object | in-frame source, backlight | emphasis, a sense of the sacred, warmth |
| Drop shadow (`box-shadow`, `drop-shadow`) | hard or soft key depending on the blur | direction of the source, distance from the background |
| Specular highlight, thin bright edge | backlight, rim light | separates the object from the background, creates depth |
| Vignetting | light falloff toward the edges | draws the eye to the center |
| Fake 3D (`perspective`, `rotateY`, shaded faces) | volume shaped by a key light | relief, texture |

Core rule borrowed from the set: **a scene has only one dominant light direction**. The other sources complement it; they don't contradict it.

---

## 2. What the DP receives to judge

The DP never judges a render "by eye" on just any screen. They require:

1. **The key frames of every shot**, extracted by the skill's scripts (`analyse_reference.py` and `dossier_revue.py`: one frame per shot, plus the first 10 seconds at 2 frames per second).
2. **The contact sheet**: all the key frames side by side, in edit order, to judge continuity at a single glance.
3. **Color statistics per shot**: average, minimum and maximum luminance, average saturation, dominant colors (see §6 to produce them).
4. The project's **BRAND.md**: palette (hex codes), typefaces, logo, don'ts.
5. **The format and frame rate** of the deliverable: resolution, aspect ratio, frames per second, destination (broadcast, web, vertical social).

If any of these is missing, the DP asks for it before scoring. They never guess a frame rate or a palette.

---

## 3. Review grid (8 criteria)

### 3.1 Composition and hierarchy

- **What to look at**: on each key frame, the reading order (first, second, third element seen), where the main message sits, the breathing room around elements.
- **Reference**: rule of thirds (the 4 intersections draw the eye), Z-pattern reading in Western culture (entry at top left, exit at bottom right), never two strong elements on the same line of force, leave space ahead of an element that moves or "looks." Centering flattens, except for deliberate symmetry (end logo, brand card).
- **Typical flaw**: three text blocks of equal weight fighting each other; product centered full frame in every shot; an element that enters from the right and bumps into the right edge.
- **Typical fix**: one dominant element per shot (clearly larger in size or stronger in contrast), move the subject onto a third, leave room in the direction of movement, reserve symmetry for the signature shot only.

### 3.2 Readability on a small screen (360 px wide)

- **What to look at**: each key frame scaled down to 360 px wide (the width of a phone held in portrait). Is the text still legible? Is the product recognizable?
- **Reference**: compose for the delivery platform, not "just in case." For 9:16, a single point of interest and the action stacked vertically. Rule of thumb (an addition beyond the source notes): text/background contrast of at least 4.5:1 (the WCAG threshold for body text).
- **Typical flaw**: legal copy or subtitles set small and thin that turn into a gray line; fake 3D details that vanish; white text on a light gradient.
- **Typical fix**: increase the point size and weight, cut the number of words per card, add a solid panel or a soft shadow behind the text, remove details that don't survive the downscale.

### 3.3 Contrast and separation of planes (foreground, midground, background)

- **What to look at**: every frame should read in three layers. Does the subject separate from the background through value (light/dark), color (warm/cool) or sharpness (background blur)?
- **Reference**: depth cues from live action. Light advances, dark recedes; warm advances, cool recedes; sharp advances, blurred recedes; a foreground element in the frame (a "dirty" foreground) deepens the space. A "flat" image has everything at the same value and the same distance.
- **Typical flaw**: mid-gray product on a mid-gray background; background as saturated as the subject; foreground particles as sharp as the subject.
- **Typical fix**: darken or desaturate the background, add a rim or a backlit halo behind the subject, blur the background (`filter: blur`) and the foreground, set a warm subject against a cool background.

### 3.4 Direction and consistency of the virtual light

- **What to look at**: in each shot, where the drop shadows, highlights and lit faces of fake 3D objects come from. Then the same thing from one shot to the next.
- **Reference**: **only one light direction in a fake 3D scene**. If the source is at top left, every shadow falls toward the bottom right and every highlight sits on the left. The textbook key comes from about 45° to the side and 45° up. Underlighting signals the strange or the unsettling: a register, not a mistake, if it is intentional.
- **Typical flaw**: cards with a `box-shadow` toward the bottom right next to a 3D product lit from the right; crossed shadows (two shadows of the same object going two ways); a soft shadow on one object and a hard one on its neighbor at the same distance.
- **Typical fix**: set a single light variable (shadow angle and blur) shared by every component; align the `x/y` shadow offsets to that direction; use the same shadow blur for objects at the same distance from the background.

### 3.5 Color true to the brand guidelines and stable from shot to shot

- **What to look at**: each shot's dominant colors compared with the codes in BRAND.md; average luminance and saturation from shot to shot.
- **Reference**: the palette is decided upfront and held everywhere. Color continuity is sacred: the same element (logo, brand background) does not change hue between two shots without intent. Balance before look: neutralize first, then stylize.
- **Typical flaw**: a brand red that shifts to orange under a `mix-blend-mode` layer; a gradient that drifts toward green in one shot only; average saturation that doubles midway through the film for no narrative reason; "teal & orange" applied out of habit.
- **Typical fix**: go back to the exact hex values from the brand guidelines, remove or recompute the blend modes that shift the hue, harmonize saturation across the shots of a sequence, justify any deliberate break in writing.

### 3.6 Legal levels and color space

- **What to look at**: minimum and maximum luminance, out-of-range pixels, the MP4's color metadata.
- **Reference**: HD TV deliverable in **Rec.709**, display gamma ≈ 2.4. "Legal" signal: nominal luminance **64-940 in 10-bit**, i.e. **16-235 in 8-bit**, chrominance 16-240 (64-960) per Rec.709. EBU R 103 v3.0 (2020) tolerates 5-246 in 8-bit (20-984 in 10-bit) for R, G, B and Y, forbids exceeding the full range 1-254 (4-1019) and counts a gamut error only beyond 1% of the picture area; for a produced and graded picture, it asks to stay close to the nominal limits: aim for 16-235. A master that does not meet the broadcaster's specification gets rejected. Web: sRGB, whose primaries are identical to Rec.709.
- **Typical flaw**: MP4 encoded full range (0-255) then read as TV range, hence crushed blacks and blown-out whites; or the reverse, a washed-out image; missing metadata, so the player guesses and gets it wrong; banding in large dark gradients in 8-bit.
- **Typical fix**: encode with an explicit range and color space (§6), check YMIN ≥ 16 and YMAX ≤ 235 (working target; rejection is judged on the R 103 tolerance range and on more than 1% of the picture), add light grain or dithering to wide gradients, output 10-bit if the broadcaster accepts it.

### 3.7 Frame rate and smoothness of virtual camera moves

- **What to look at**: the file's actual frame rate, virtual pans and zooms, elements that cross the screen fast, duplicated or dropped frames.
- **Reference**: the frame rate follows the broadcast standard. European TV: **25** (or **50** for smoothness); cinema: **24**; web: 24, 25, 30, 50 or 60 depending on the target. A mismatched frame rate creates judder or forces a visible conversion. Produce in **progressive**; if the channel requires 1080i50, produce in 25p and let the export deliver it interlaced. On set, a 180° shutter (exposure of 1/(2 × frame rate), i.e. 1/50 s at 25 fps) gives the reference motion blur; without blur, every frame is sharp and motion turns stroboscopic.
- **Typical flaw**: a HyperFrames render at 30 fps delivered for a 25 fps broadcast; a fast virtual pan with no motion blur at all that "stutters"; linear easing that starts and stops abruptly; duplicate frames where two compositions join.
- **Typical fix**: render directly at the deliverable's frame rate; slow down moves that cross the frame; add directional blur proportional to speed during fast moves (the equivalent of half a frame interval); ease-in and ease-out; check for duplicates (§6).

### 3.8 Safe areas

- **What to look at**: the position of text, logos and critical elements relative to the edges, on every key frame.
- **Reference**: protect the usable frame (safe frame) and compose with the safe-area guides visible. Working values (an addition beyond the source notes, EBU R95 recommendation for 16:9): action safe at 93% of the frame (3.5% margin per side), title safe at 90% (5% per side). For 9:16 social, keep the top and bottom clear, where the app's interface overlays the picture.
- **Typical flaw**: logo jammed into the corner, legal copy on the last row of pixels, a lower third cut off by a 16:9 to 9:16 reframe.
- **Typical fix**: a margin grid in the HyperFrames composition, text moved back inside title safe, a vertical version composed in its own right rather than cropped from the 16:9.

---

## 4. Scoring

**Score out of 10, in two steps** (common rule for the three experts):

1. **Quality score**: score each criterion of the grid out of 10, with one sentence of evidence per criterion; the quality score is their average, rounded to the nearest half point.
2. **Defect ceiling**: 10, minus 1.5 points per major and 0.5 per minor; a blocker caps the score at 4; taste removes nothing.

The score given is **the lower of the two**. A 10 requires 9 or more on every criterion and no remark other than taste; a weak criterion (hook, motion…) prevents a high score even with no declared defect. Give the criterion breakdown at the top of the notes.

Delivery threshold: no blocker, no major, score ≥ 8.

| Severity | Definition | Examples |
|---|---|---|
| **Blocker** | the broadcaster rejects the file or the message is lost | luminance outside the R 103 tolerance range (5-246 in 8-bit) on more than 1% of the picture of a TV master, or outside the channel's specification; 30 fps for a 25 fps broadcast; client logo in the wrong color; legal text outside title safe or illegible |
| **Major** | the viewer sees it without being able to name it, the image loses impact | shadows going two directions in the same shot; a subject that doesn't separate from the background; judder on a pan; a saturation jump between two shots of a sequence |
| **Minor** | visible to a trained eye, without hurting the message | slight banding in a dark gradient; lead room a bit short; shadow blur slightly different between two cards |
| **Taste** | a debatable creative choice, to be laid out with the options | "teal & orange"; heavy vignetting; symmetry everywhere |

---

## 5. Exact format of a remark

Every remark has six fields, in this order, no exceptions:

```
Shot: P04 (packshot)
Time: 00:00:21:12 (frame 537 at 25 fps)
Finding: the bottle's drop shadow falls to the left, while the halo and the highlight indicate a source on the left.
Evidence: key frame P04_0537.png; box-shadow of the .flacon component = -12px 18px; specular highlight placed 20% from the left edge.
Severity: major
Fix: change the box-shadow of .flacon to 12px 18px 24px rgba(0,0,0,.35), the same direction as the cards in shots P02 and P03.
```

Rules: the time is given as a timecode and as a frame number; the evidence is a key frame, a measurement or a line of code, never an impression; the fix can be applied as is (value, property, component), not general advice like "improve the contrast."

---

## 6. Useful automatic measurements (tools)

These commands work as scopes. They don't replace the eye, they make it objective: the eye adapts and gets tired, the measurement doesn't.

**Luminance and saturation per frame (signalstats)**

```bash
ffmpeg -i film.mp4 -vf "signalstats,metadata=print:file=stats.txt" -f null -
```

Read in `stats.txt`: `YAVG` (average luminance), `YMIN` and `YMAX` (extremes), `SATAVG` (average saturation), `HUEAVG` (average hue). For a single shot, add `-ss 00:00:12 -t 4` before `-i`.

**Pixels outside the legal range**

```bash
ffmpeg -i film.mp4 -vf "signalstats=stat=brng,metadata=print:key=lavfi.signalstats.BRNG:file=brng.txt" -f null -
```

`BRNG` gives the fraction (from 0 to 1) of pixels whose luminance leaves 16-235 or whose chrominance leaves 16-240 (nominal limits, without the EBU R 103 tolerance). A non-zero value gets checked; a rejection is judged on the R 103 tolerance range and on more than 1% of the picture. To see the offending areas on a single frame:

```bash
ffmpeg -ss 00:00:21 -i film.mp4 -vf "signalstats=out=brng" -frames:v 1 brng.png
```

**Waveform and vectorscope of a key frame**

```bash
ffmpeg -ss 00:00:21 -i film.mp4 -vf "waveform=scale=digital:graticule=green" -frames:v 1 waveform.png
ffmpeg -ss 00:00:21 -i film.mp4 -vf "vectorscope=mode=color3" -frames:v 1 vecteur.png
```

The waveform places the blacks and whites, the vectorscope shows hue and saturation (a color cast or excessive saturation jumps out at once). Skin tone reference (faces, hands, characters): the I line at about **123°** (measured from the B-Y axis, around 10:30 to 11 o'clock on the dial); real skin falls within a few degrees of it, it is a guide, not a law. Don't confuse it with the red color-bar target, around 103-104° (verified on 10/10/2026: Boris FX documentation, YIQ geometry).

**Color metadata and frame rate**

```bash
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,pix_fmt,color_range,color_space,color_primaries,color_transfer -of default=nw=1 film.mp4
```

Expected for HD broadcast: `color_range=tv`, `bt709` everywhere, `r_frame_rate=25/1` (or 50/1), `pix_fmt` in 4:2:0 or 4:2:2 depending on the delivery specs. Before converting with `scale`, re-read `color_space` with the `ffprobe` command above: if it is `unknown` and the render is already coded in BT.709, add `in_color_matrix=bt709` to `scale` to avoid a double conversion (visible shift in saturated colors).

**Rec.709-compliant encode, TV range**

```bash
ffmpeg -i rendu.mp4 -vf "scale=out_color_matrix=bt709:out_range=tv,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:v libx264 -crf 16 -pix_fmt yuv420p sortie.mp4
```

Before converting, read `color_space` with the `ffprobe` command above. If it is `unknown` and the render is already coded in BT.709, add `in_color_matrix=bt709` to `scale` to avoid a double conversion (visible shift in saturated colors). `scale` converts, `setparams` only labels. Then re-read with `ffprobe`: expect `tv` and `bt709` on all four fields. Behavior tested with ffmpeg 9.0.1: confirm on other versions.

**Duplicated or frozen frames (smoothness)**

```bash
ffmpeg -i film.mp4 -vf "freezedetect=n=0.001:d=0.08" -map 0:v -f null -
```

Flags the stretches where the image stops moving for at least two frames at 25 fps, which is useful for spotting duplicates where compositions join.

**Small-screen test**

```bash
ffmpeg -ss 00:00:21 -i film.mp4 -vf "scale=360:-2" -frames:v 1 mobile.png
```

---

## 7. Bibliography

Knowledge drawn from the author's (Arthur Barel) trade notes on cinematography, a synthesis of 8 sources (original French titles, with English glosses in brackets):

1. M. Caron, *Le rôle du directeur de la photographie* [The role of the director of photography], master's thesis, UQAM, 2010.
2. B. Gueudet, *Le métier de DP* [The DP's craft], course, 2004-2005.
3. BeKura / Groupe Réalisation Ciné, multicamera course (excerpt), 2011.
4. Zumtobel, *Manuel pratique de l'éclairage* [practical lighting handbook], French edition, 2017.
5. *Compositions photographiques* [Photographic compositions], photography course, 2012-2013.
6. Sorbonne TV, typology of audiovisual productions (appendix 3), June 2023.
7. ATI Paris 8, *Cours Lighting* [Lighting course], 2021.
8. École de Cinéma de Genève, brochure "Directeur de la photographie HD" [HD director of photography], undated.

Additions beyond these sources, flagged as such in the text: the WCAG 4.5:1 contrast threshold, EBU R95 safe areas, ffmpeg filter syntax.
