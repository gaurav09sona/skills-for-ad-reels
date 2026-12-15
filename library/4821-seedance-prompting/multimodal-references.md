# Multi-Modal @ Reference System — Complete Guide

## How the @ System Works

1. **Upload your assets** — images, videos, or audio files
2. **They get auto-labeled** — `@Image1`, `@Image2`, `@Video1`, `@Audio1`, etc.
3. **Reference them in your prompt** — tell the model exactly how each file should be used
4. **Generate** — Seedance combines everything according to your direction

The critical principle: **every uploaded file needs an explicitly assigned role.** Don't just upload and hope — tell the model whether a file is the character source, the camera reference, the first frame, the style guide, the audio track, or something else.

## Core Reference Patterns

### First Frame / Last Frame Lock
Lock the opening frame to an uploaded image so the video starts from exactly that visual.

```
@Image1 as the first frame. [Then describe the action that unfolds from there.]
```

### Character Appearance from Image
Use an uploaded image as the character's visual identity.

```
Reference @Image1 for the man's appearance. He walks through a corridor...
```

### Camera Movement from Video
Extract and replicate a reference video's camera techniques.

```
Reference @Video1's camera movements. [Then describe your scene.]
```

### Choreography / Action from Video
Extract physical movements — fight scenes, dance, action sequences — from a reference.

```
@Image1 as the first frame, reference @Video1's fighting choreography.
```

### Style / Effects from Video
Copy visual style, particle effects, transition effects, or editing rhythm.

```
Reference @Video1's particle effects and materials. [Describe your scene.]
```

### Audio from Video (No Separate Audio Needed)
Extract background music or sound effects directly from a reference video.

```
Reference @Video1's background music and sound effects.
```

### Voice Timbre from Video
Use a person's voice quality from a reference video for new dialogue.

```
The narrator's voice timbre references @Video1.
```

## Multi-Asset Patterns

### Image for Character + Video for Motion
The "pro move" — combine custom character appearance with reference motion.

```
@Image1 performs the dance from @Video1.
```

### Multiple Images for Multi-Scene References
Assign different images to different parts of a scene.

```
Set @Image1 as the first frame. First-person perspective. Reference @Video1 for camera movement. Upper scene references @Image2, left scene references @Image3, right scene references @Image4.
```

### Multiple Character References
Define distinct characters from separate images.

```
Reference @Image1 and @Image2 for the spear-wielding character. @Image3 and @Image4 for the dual-blade character. Replicate @Video1's choreography. They fight in @Image5's maple leaf forest.
```

### Product + Material + Angle References
For commercial/product work, separate references for different product attributes.

```
Perform a commercial-grade showcase of the handbag in @Image2. The side view references @Image1. The surface material references @Image3.
```

## Video Extension Patterns

When extending a video, set your generation duration to match the **new portion only** (extending by 5s = set generation length to 5s).

### Forward Extension
```
Extend @Video1 by 10 seconds. [Describe what happens next.]
```

### Backward Extension (Prequel)
```
Extend backward by 10 seconds. [Describe what happened before the video starts.]
```

### Insert Between Two Videos
```
I want to add a scene between @Video1 and @Video2. The content is [description].
```

## Continuous Action Chains
String multiple images as keyframes for fluid continuous motion.

```
The character transitions from a jump directly into a roll, maintaining fluid and coherent motion. @Image1 @Image2 @Image3...
```

## Critical Rules

1. **Double-check every @ label** when using multiple assets. Mixing up image/video numbers is the #1 cause of unexpected results.
2. **State what to extract** from each reference — don't just mention the file. Say "camera movement," "choreography," "rhythm," "effects," "voice timbre," etc.
3. **Don't mix up reference vs. edit intent.** Referencing a video for style is different from editing that video directly.
4. **Use high-quality source material.** Blurry inputs produce blurry outputs. Aim for 2K+ resolution on reference images.
5. **Reference videos have a 15s total duration cap** across up to 6 videos. Plan your references within this budget.
