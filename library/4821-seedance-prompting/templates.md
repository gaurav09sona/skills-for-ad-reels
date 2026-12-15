# Ready-to-Use Prompt Templates

Copy, customize, and generate. Each template follows the Seedance 2.0 prompt formula: Subject + Action + Setting + Lighting + Camera + Style + Quality + Constraints.

---

## Template 1: Cinematic Portrait Video
**Use case:** Beauty, fashion, lifestyle content

```
A young woman walking slowly through a forest, gentle breeze lightly sweeping her hair, natural smile, warm sunlight, medium shot, slow push-in, smooth and stable footage, 4K HD, cinematic feel, clear face without deformation, normal body structure, rich details.
```

---

## Template 2: Atmospheric Landscape
**Use case:** Travel, mood, ambient content

```
Seaside sunset, waves gently lapping the shore, camera slowly panning horizontally, warm orange tones, calming and fresh, silky smooth footage, 4K ultra-high definition, no flickering, no ghosting.
```

---

## Template 3: Image-to-Video (First Frame Lock)
**Use case:** Animate a still image with consistent character

```
Based on the reference image, maintain consistent character appearance and clothing, slow hand-raise and turn, natural and fluid, no stiffness or deformation, stable camera movement, high-definition details, cinematic quality.
```

**Setup:** Upload your image. It becomes @Image1. Add `@Image1 as the first frame.` before the prompt.

---

## Template 4: Product Showcase Ad
**Use case:** E-commerce, brand content, product demos

```
Reference @Video1's camera work and transitions. Replace the product with @Image1. Smooth tracking shot, close-up of product details, cinematic lighting, 4K ultra-HD, professional commercial quality.
```

**Setup:** Upload a reference ad video (@Video1) and your product image (@Image1).

---

## Template 5: Character Dance Transfer
**Use case:** Social content, music videos, entertainment

```
@Image1 performs the dance from @Video1. Maintain character face consistency, fluid motion matching the reference choreography, medium shot, slight orbit, 4K cinematic quality, natural lighting.
```

**Setup:** Upload character photo (@Image1) and dance reference video (@Video1).

---

## Template 6: Multi-Scene Narrative with Audio
**Use case:** Short films, emotional storytelling, brand stories

```
The man from @Image1 walks through the corridor. Close-up: he takes a deep breath at the door, adjusts his expression. He unlocks the door and enters — his daughter and pet dog run to greet him with hugs. Warm interior. Natural dialogue throughout with ambient home sounds.
```

**Setup:** Upload character reference (@Image1). Optionally add environment references.

---

## Template 7: One-Take Transition Sequence
**Use case:** Creative content, immersive experiences, brand intros

```
@Image1 as the first frame. One continuous take. Camera pushes through the doorway into the first room (@Image2), pans left to reveal the corridor (@Image3), follows the character walking to the window (@Image4), camera pushes through the window into the exterior (@Image5). No cuts. Smooth continuous motion throughout.
```

**Setup:** Upload 5 images as sequential environment references.

---

## Template 8: Video Extension with Brand Ending
**Use case:** Extending existing content with branded outro

```
Extend @Video1 by 10 seconds. Camera slowly pushes in as the scene fades to a clean background. Product appears center-frame with spotlight lighting. Brand text fades in below: "[Your Brand] — [Your Tagline]." Background music crescendos to a satisfying close.
```

**Setup:** Upload your existing video (@Video1). Set generation duration to 10s.

---

## Template 9: Beat-Synced Photo Montage
**Use case:** Music videos, social reels, event recaps

```
@Image1 through @Image6 synced to @Video1's rhythm and beats. Each image transitions on the beat. Characters are dynamic with strong visual tension. Dreamlike visual style. Adjust framing per scene as needed. Add dramatic lighting shifts between beats.
```

**Setup:** Upload 6 photos and a music/rhythm reference video.

---

## Template 10: Emotion-Driven Character Scene
**Use case:** Drama, storytelling, performance content

```
@Image1 as the first frame. The character slowly looks up — expression shifts from calm to intense. Camera rotates and pushes in during the emotional peak. Reference @Video1 for the emotional intensity and expression changes. Cinematic lighting, 4K quality, no deformation.
```

**Setup:** Upload character image (@Image1) and emotion reference video (@Video1).

---

## Template 11: Time-Segmented Commercial (15s)
**Use case:** Structured ads, product launches, brand campaigns

```
0–3s: Close-up of [product] with dramatic spotlight. Camera slowly orbits.
4–8s: Quick cuts of [product] in use across 3 scenarios. Each cut synced to music beat.
9–12s: Hero shot — [product] center frame, camera pulls back to reveal lifestyle context.
13–15s: Clean frame. Brand logo fades in. Tagline appears below: "[Your Copy]."
4K ultra-HD, professional commercial quality, cinematic lighting, stable footage.
```

---

## Template 12: Lip-Synced Character Dialogue
**Use case:** Explainer videos, social content, entertainment

```
Fixed camera, medium shot. [Character description] looks into the camera and says: "[Your dialogue here]." Expression is [warm/energetic/serious/playful]. Natural head movement and gestures while speaking. Clear facial features, no deformation. Background: [setting]. Ambient sound: [environment audio].
```

---

## Template 13: Style Transfer Recreation
**Use case:** Creative reinterpretation, artistic content

```
Recreate @Video1 in [target style: ink-wash / watercolor / neon-cyberpunk / vintage film grain / anime]. Maintain all original camera movements and character actions. The visual treatment should be [style-specific details]. 4K quality, smooth motion, no flickering.
```

**Setup:** Upload source video (@Video1).

---

## Template 14: First-Person POV Experience
**Use case:** Immersive content, VR-style, gaming trailers

```
First-person subjective POV. Starting from @Image1. Camera moves forward through [environment description]. Hands occasionally visible at frame edges. Camera reacts to events — flinches, looks around, speeds up. Environmental audio matches the space. Smooth continuous motion, no cuts, cinematic quality.
```

---

## Customization Guide

When adapting these templates:

1. **Replace bracketed text** with your specifics
2. **Always keep quality keywords** at the end (4K, stable, no deformation, etc.)
3. **Always keep constraint keywords** for character shots (clear face, no distortion, consistent clothing)
4. **Add time segments** for any video over 8 seconds to maintain precise control
5. **Stack references** — you can combine character from @Image1, camera from @Video1, and audio from @Video2 in a single prompt
6. **Iterate** — change one element at a time rather than rewriting the whole prompt
