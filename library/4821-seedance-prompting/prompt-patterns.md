# Prompt Patterns by Generation Mode

## Table of Contents
1. [Text-to-Video (No References)](#text-to-video)
2. [Character Consistency](#character-consistency)
3. [Camera & Motion Replication](#camera--motion-replication)
4. [Template & Effects Replication](#template--effects-replication)
5. [AI Creativity & Story Completion](#ai-creativity--story-completion)
6. [Video Extension & Continuation](#video-extension)
7. [Audio, Voice & Lip Sync](#audio-voice--lip-sync)
8. [One-Take Continuity](#one-take-continuity)
9. [Video Editing](#video-editing)
10. [Beat-Synced Editing](#beat-synced-editing)
11. [Emotion Performance](#emotion-performance)
12. [Multi-Shot Storytelling](#multi-shot-storytelling)
13. [Commercial & Product Showcases](#commercial--product-showcases)

---

## Text-to-Video

Even without reference files, Seedance produces realistic results from detailed text prompts. The key is describing **multi-step actions in natural language** with specific motion, camera, and setting details.

### Pattern
```
[Character description] + [specific sequential actions] + [setting/environment] + [camera direction] + [quality keywords]
```

### Example — Everyday Realism
```
A girl elegantly hanging clothes to dry. After hanging one piece, she reaches into the bucket for another, gives it a vigorous shake, and hangs it up.
```

### Example — Period Drama
```
Camera slowly pulls out and follows the female lead. Wind blows her skirt as she walks along a 19th-century London street. A steam-powered car speeds past from the right side, its wind lifting her skirt — she gasps in shock and quickly presses her skirt down with both hands. Background audio: footsteps, crowd chatter, vehicle sounds.
```

### Example — Action Sequence
```
Camera follows a man in black sprinting in a desperate escape, a crowd chasing behind. Camera shifts to a side tracking shot. He panics, crashes into a roadside fruit stand, scrambles up, and keeps running. Sounds of a chaotic crowd.
```

### Example — Commercial Concept (Painting Comes Alive)
```
The person in the painting looks nervous, eyes darting left and right, then peeks out from the frame. They quickly reach out of the painting to grab a cola, take a sip, and show a satisfied expression. Footsteps approach — the person hurriedly puts the cola back. A cowboy walks up and takes the cola, then leaves. The camera pushes in as the screen gradually fades to black with only a top light illuminating a can of cola. Artistic subtitles appear at the bottom: "Yikou Cola — a taste you can't miss!"
```

**Key insight:** Describe actions as a continuous sequence with cause and effect. The model excels at multi-step narratives when each action logically flows to the next.

---

## Character Consistency

Seedance maintains face identity, clothing, logos, text details, and visual style across the entire generation. To maximize consistency, always include constraint keywords.

### Constraint Keywords (Include in Every Prompt)
```
Clear facial features, stable face, no distortion, no deformation. Normal body proportions, natural structure, no stiffness. Same character, consistent clothing, unchanged hairstyle.
```

### Example — Multi-Scene Family Reunion
```
The man (@Image1) tiredly walks down a hallway after work, his steps slowing. He stops at the front door. Close-up on his face — he takes a deep breath, adjusts his emotions. Close-up of him finding his keys, inserting into the lock. After entering, his young daughter and a pet dog joyfully run over to greet him with hugs. The interior is warm and cozy. Natural dialogue throughout.
```

### Example — Style Transfer with Character Preservation
```
Replace the girl in @Video1 with a Chinese opera huadan. The scene is an ornate stage. Reference @Video1's camera work and transitions. Use the camera to match the character's movements. Ultimate stage aesthetics with enhanced visual impact.
```

---

## Camera & Motion Replication

Upload a reference video and Seedance extracts camera techniques, choreography, editing rhythm, and specific movements — Hitchcock zooms, orbit shots, mechanical arm tracking, whip pans, dolly moves.

### Pattern
```
Reference @Image[N] for character appearance. [Setting from @Image[N]]. Fully replicate @Video1's [camera movements / choreography / facial expressions]. [Additional camera direction]. [Scene description].
```

### Example — Hitchcock Zoom + Mechanical Arm Tracking
```
Reference @Image1 for the man's appearance. He's in @Image2's elevator. Fully replicate @Video1's camera movements and the protagonist's facial expressions. Hitchcock zoom when startled, then several orbit shots showcasing the elevator interior. Elevator doors open — tracking shot follows him out. The exterior scene references @Image3.
```

### Example — Product Showcase with Cinematic Camera
```
The tablet from @Image1 as the main subject. Camera work references @Video1 — push in to a screen close-up, camera rotates as the tablet flips to reveal its full form. Data streams on screen constantly change. The surrounding environment gradually transforms into a sci-fi data space.
```

### Example — Dance with Synchronized Camera Rhythm
```
The female star from @Image1 as the main subject. Reference @Video1's camera techniques for rhythmic push-pull-pan movements. The star's movements also reference the dance choreography from @Video1's dancer — performing energetically on stage.
```

### Example — Commercial Car Showcase
```
Reference @Video1's camera work, frame transitions, and rhythm. Replicate using the red supercar from @Image1.
```

---

## Template & Effects Replication

Find a video style you love — an ad format, a transition effect, complex editing — and generate new content in that exact format. You don't need professional terminology. Just clearly state what to reference.

### Pattern
```
Reference @Video1's [rhythm / camera work / effects / transitions / ad concept]. Replace [subject] with @Image1. [Additional creative direction].
```

### Example — VR Scene Transitions
```
Replace @Video1's subject with @Image1. @Image1 as the first frame. The character puts on a virtual sci-fi headset. Reference @Video1's camera work. From third-person view to the character's subjective POV. Through the AI headset, arrive at @Image2's deep blue universe. Several spaceships appear, flying into the distance. Camera follows the ships, transitioning to @Image3's pixel world.
```

### Example — Ink-Wash Style with Effects Transfer
```
Black-and-white ink-wash style. The character from @Image1 references @Video1's effects and movements — performing an ink-wash tai chi martial arts sequence.
```

### Example — Particle/Texture Effects Transfer
```
Starting from black. Reference @Video1's particle effects and materials. Gold-gilded sand drifts in from the left side of the frame, covering rightward. Reference @Video1's particle dispersion effect. The text from @Image1 gradually appears at the center of the frame.
```

### Example — Advertisement Recreation
```
Reference the video's ad concept. Using the provided down jacket image, reference the goose feather image and swan image. Pair with this ad copy: "This is goose down. This is a warm swan. This is a wearable arctic swan-down jacket." Generate a new down jacket advertisement.
```

---

## AI Creativity & Story Completion

Give Seedance a starting premise and it fills in drama, emotion, and narrative flow creatively.

### Example — Comic Panel to Animation
```
Animate @Image1 as a comic strip, reading left-to-right, top-to-bottom. Keep the characters' dialogue consistent with what's written in the image. Add special sound effects for scene transitions and key story moments. The overall style should be humorous and playful. Reference @Video1 for the animation style.
```

### Example — Storyboard to Cinematic Intro
```
Reference @Image1's storyboard — follow its shot breakdowns, framing, camera movements, visuals, and copy. Create a 15-second healing-style opening for a piece about "Childhood Through the Four Seasons."
```

---

## Video Extension

Extend clips forward or backward with shot-to-shot continuity. Set generation duration to match the **new portion only**.

### Example — Forward Extension with Ad Sequence (15s)
```
Extend the video by 15 seconds. Reference @Image1 and @Image2's character.
Scene 1: Side fixed shot — character bursts out of a fence on a motorcycle, nearby chickens are startled.
Scene 2: Character does donuts on sand. Close-up of motorcycle tire, then aerial overhead shot of spinning stunts, kicking up dust.
Scene 3: Snowy mountain backdrop — character flies over a hillside on the motorcycle. Ad text appears through a masking effect as the motorcycle flies past.
```

### Example — Backward Extension (Prequel, 10s)
```
Extend backward by 10 seconds. In warm afternoon light, the camera starts from awnings fluttering in the breeze at a street corner, slowly tilting down to small flowers at the base of a wall. The protagonist's red sneakers appear — he's crouching at a flower stand, smiling as he gathers sunflowers. He turns to step onto his skateboard, the flower stand owner laughs and calls out. He waves back, then starts skating.
```

### Example — Coffee Commercial Extension (15s)
```
Extend @Video1 by 15 seconds.
1–5s: Light and shadow slowly slide across a wooden table and cup through venetian blinds, with branches gently swaying.
6–10s: A single coffee bean gently drifts down from above. Camera pushes into the bean until the screen goes black.
11–15s: Text fades in — first line: "Lucky Coffee", second line: "Breakfast", third line: "AM 7:00–10:00".
```

---

## Audio, Voice & Lip Sync

Seedance's sound engine generates lip-sync matched to mouth movements, works in multiple languages (Mandarin, English, Spanish, Korean, etc.), creates environmental sounds, produces matched sound effects, and generates background music following visual rhythm.

### Pattern — Dialogue
Write character dialogue naturally in quotes. The model generates lip-synced speech.

```
The cat host (licking paw, eye-roll): "Folks, who even understands? This guy next to me does nothing but wag his tail and destroy the couch."
The dog host (head tilted, tail wagging): "You're one to talk! You sleep 18 hours a day..."
```

### Pattern — Voice Timbre Reference
Reference a specific voice quality from an uploaded video.

```
The narrator's voice timbre references @Video1. [Scene description with narration.]
```

### Pattern — Environmental Sound
Describe the sounds you want as part of the scene description.

```
Background audio: footsteps, crowd chatter, vehicle sounds.
```

### Example — Real Estate Documentary with Voiceover
```
Based on the provided office building photos, generate a 15-second cinematic documentary in realistic style. 2.35:1 widescreen, 24fps, with delicate visuals. The narrator's voice timbre references @Video1. Capture "the ecosystem of the office building" — showing different companies operating inside, with narration explaining how the building has become a vibrant commercial ecosystem.
```

### Example — Morning Scene with Voice Reference
```
0–3s: An alarm clock rings. A blurry image of Scene 1 fades in.
3–10s: Quick camera pan to the man's face in close-up. He tiredly calls the girl to wake up — his voice and timbre reference @Video1.
10–12s: The girl pouts and dives under the covers.
12–15s: Cut to full body shot of the man. He sighs and says: "I really can't do anything with you!"
```

---

## One-Take Continuity

Long, unbroken shots with consistent motion, scene transitions, and character persistence — no cuts.

### Pattern
```
@Image1 as the first frame. One continuous take. [Describe scene progression through spaces]. No cuts throughout.
```

### Example — Urban Tracking Shot
```
@Image1 through @Image5 — one continuous tracking shot following a runner up stairs, through corridors, onto the roof, ending with an overhead view of the city.
```

### Example — Spy Thriller Continuous Tracking
```
Spy-thriller style. @Image1 as the first frame. Camera tracks in front of a female spy in a red trench coat walking forward. Full tracking shot — passersby repeatedly obscure her. She reaches a corner (building references @Image2). Fixed camera — she exits frame around the corner. A masked girl (appearance references @Image3) lurks at the corner, glaring menacingly after her. Camera pans forward toward the spy — she walks into a mansion (@Image4) and vanishes. No cuts throughout — one continuous take.
```

### Example — Cozy Cabin POV One-Take
```
Starting from @Image1's exterior, first-person subjective POV with a fast push-in to the interior of the cabin. A deer (@Image2) and a sheep (@Image3) sit by the fireplace drinking tea and chatting. Camera pushes in for a close-up — the teacup's design references @Image4.
```

---

## Video Editing

Make targeted edits to existing video — swap characters, change elements, flip narratives — while preserving everything else.

### Example — Character Swap
```
Replace the female lead singer in @Video1 with the male vocalist from @Image1. All actions should exactly replicate the original video. No cuts. Band performance music throughout.
```

### Example — Element Addition
```
Change the woman's hairstyle in @Video1 to long red hair. The great white shark from @Image1 slowly surfaces behind her, half its head visible.
```

### Example — Narrative Reversal
```
Subvert @Video1's entire storyline.
0–3s: A man in a suit sits at a bar, calm, swirling his glass. He whispers: "This deal... it's big."
3–6s: The woman behind him looks tense: "How big?" He looks up: "Very big." Camera cuts to hand close-up.
6–9s: Suddenly he pulls out an absurdly oversized snack gift pack, slamming it on the table.
9–12s: The woman's expression softens. The entire mood shifts to playful.
13–15s: Wide shot. Image goes transparent — subtitle: "No matter how busy, remember to have a snack~"
```

---

## Beat-Synced Editing

Music video content that hits the beats. Upload a reference video with music and the model matches the rhythm.

### Pattern
```
@Image1 through @Image[N] synced to @Video1's rhythm and beats. [Style direction]. [Transition direction].
```

### Example — Fashion Beat-Sync
```
The girl in the poster keeps changing outfits. Clothing styles reference @Image1 and @Image2. She holds the bag from @Image3. Video rhythm and beat references @Video1.
```

### Example — Landscape Rhythm Montage
```
@Image1 through @Image6 scenic landscape images. Reference @Video1's visual rhythm. Transitions between scenes should match the style and musical beat for perfect sync.
```

### Example — Anime Combat with Precise Timing
```
8-second intense strategic battle anime clip with a revenge theme.
0–3s: The female lead from storyboard 1 turns and sits. Cut — she places a chess piece, saying "You lose." Reference storyboard 2.
3–4s: Quick pan to the opposing man's face close-up (storyboard 3). He grits his teeth, furious.
4–6s: Cut to overhead shot. She plays a piece — onlookers gasp (storyboard 4).
6–8s: Camera whips down. Screen goes black, then fades in — dim interior — she gazes out at moonlight and quietly says "We'll see about that" (storyboard 5).
```

---

## Emotion Performance

Characters convey nuanced feelings through facial expressions, body language, and voice.

### Example — Emotional Breakdown
```
The woman from @Image1 walks to a mirror. She looks at her reflection — pose references @Image2. She pauses in thought, then suddenly breaks down screaming. Her grabbing-the-mirror action and breakdown expression fully reference @Video1.
```

### Example — Comedic Transformation
```
@Image1 as the first frame. Camera rotates and pushes in. The character suddenly looks up — facial appearance references @Image2 — and begins roaring loudly. Intense with comedic flair — expression and demeanor reference @Image3. Then the character's body transforms into a bear — reference @Image4.
```

### Example — Commercial with Contrasting Emotions
```
This is a range-hood advertisement. @Image1 as the first frame — a woman elegantly cooking, no smoke. Camera quickly pans right to @Image2 — a man sweating profusely, face flushed, cooking in heavy smoke. Camera pans left and pushes in on a range hood — the hood references @Image4 — frantically sucking up all the smoke.
```

---

## Multi-Shot Storytelling

Describe shots in order and Seedance generates multi-camera narrative flow with synced audio, consistent characters, and smooth transitions.

### Pattern
```
Shot 1: [wide/establishing]. Shot 2: [character close-up from @Image1]. Shot 3: [over-the-shoulder tracking as they walk into the building].
```

### Natural Transition Pattern
```
Opens with a close-up of the face, slowly pulls out to a wide shot, character walks slowly, camera follows steadily, ends on a freeze-frame smile.
```

---

## Commercial & Product Showcases

### Product Demo with Cinematic Camera
```
Reference @Video1's camera work and transitions. Replace the product with @Image1. Smooth tracking shot, close-up of product details, cinematic lighting, 4K ultra-HD, professional commercial quality.
```

### Multi-Language Commercial with Brand Elements
```
0–2s: Rapid four-frame flash cuts — products displayed in sequence. Close-ups of material and brand text.
3–6s: Close-up of product mechanism in action — showcasing texture and convenience.
7–12s: Quick cuts of wearing/usage scenarios across different styles.
13–15s: All products displayed side by side with brand name.
```

### Template-Based Ad Scaling
```
Reference @Video1's ad concept and rhythm. Replace the product with @Image1. Maintain the same camera work, transitions, and pacing.
```

## Real-World Workflow Recipes

These are tested workflows you can direct:

1. **Fashion runway swap** — Runway video + clothing image → "Replace the clothing in @Video1 with @Image1"
2. **Element addition/removal** — Video → "Add a glowing neon sign in the background" or "Remove the car"
3. **Character replacement** — Video + character image → "Replace the lead in @Video1 with @Image1, replicate all original actions"
4. **Video continuation** — Video → "Extend @Video1 by 10 seconds with a dramatic reveal"
5. **Narrative reversal** — Video → "Subvert @Video1's storyline — turn the dramatic scene into comedy"
6. **Style transfer** — Video + style reference → "Recreate @Video1 in black-and-white ink-wash style"
7. **Commercial recreation** — Trending ad + your product → "Reference @Video1's ad concept. Replace the product with @Image1"
8. **Multi-character swap** — Fight video + 2 character images → "Replace the 2 characters with @Image1 and @Image2"
9. **Music video from stills** — Photos + music video → "Sync @Image1–@Image6 to @Video1's rhythm and beats"
