# Film Creator - Usage Examples

## Basic Examples

### Example 1: Simple Concept
```bash
node scripts/create_film.js "A lonely robot discovers the last flower on Earth"
```

**What happens:**
- Analyzes the concept: sci-fi, emotional, hopeful
- Generates 6-scene screenplay:
  1. Desolate cityscape (establishing)
  2. Robot character introduction
  3. Discovery of flower
  4. Robot's emotional reaction
  5. Robot protecting the flower
  6. Hopeful closing image
- Generates video for each scene
- Assembles into 30-second film

**Output:** `generated_film.mp4` (30 seconds, 16:9)

---

### Example 2: With Image Input
```bash
node scripts/create_film.js \
  --image "concept_art.jpg" \
  "Turn this artwork into an epic adventure"
```

**What happens:**
- Analyzes the reference image for colors, mood, composition
- Incorporates visual elements into screenplay
- Generates scenes that reflect the image's aesthetic
- Creates a narrative that matches the image's tone

---

### Example 3: High-Quality Production
```bash
node scripts/create_film.js \
  "A time traveler's final journey home" \
  --model "openai/sora-2-pro" \
  --output "time_traveler.mp4"
```

**What happens:**
- Uses premium Sora 2 Pro model for highest quality
- Takes longer to generate but produces cinematic results
- Better physics, lighting, and temporal consistency

---

## Advanced Examples

### Example 4: Vertical Video for Mobile
```bash
node scripts/create_film.js \
  "A dancer performs in a rain-soaked street at night" \
  --aspect-ratio "9:16" \
  --model "byteplus/seedance-1-0-pro" \
  --output "dance_vertical.mp4"
```

**Why:**
- 9:16 aspect ratio perfect for TikTok, Instagram Stories
- Seedance model supports various aspect ratios
- Vertical framing emphasizes character movement

---

### Example 5: Generate Scenes Without Assembly
```bash
node scripts/create_film.js \
  "An underwater civilization at sunset" \
  --no-assembly
```

**What happens:**
- Generates all 6 scene files: `scene_01.mp4` through `scene_06.mp4`
- Does NOT combine them into final film
- Useful for:
  - Manual editing in video software
  - Regenerating specific scenes
  - Experimenting with different scene orders

**Manual assembly later:**
```bash
node scripts/assemble_film.js \
  scene_01.mp4 scene_02.mp4 scene_03.mp4 \
  scene_04.mp4 scene_05.mp4 scene_06.mp4 \
  --output final.mp4
```

---

### Example 6: Screenplay Only
```bash
node scripts/generate_screenplay.js \
  "A detective solves a mystery through found photographs" \
  --output detective_screenplay.txt
```

**What happens:**
- Generates detailed screenplay text file
- No video generation
- Useful for:
  - Planning before committing to video generation
  - Reviewing story structure
  - Making manual edits before production

---

## Genre-Specific Examples

### Sci-Fi
```bash
node scripts/create_film.js \
  "First contact with an alien intelligence through music" \
  --model "openai/sora-2"
```

**Key elements:**
- Futuristic visuals
- Otherworldly aesthetics
- Advanced technology or alien elements
- Sense of wonder

---

### Horror/Thriller
```bash
node scripts/create_film.js \
  "Something watches from the shadows of an abandoned house" \
  --model "google/veo-3.1-generate-preview"
```

**Key elements:**
- Dark, moody lighting
- Tension building
- Atmospheric shadows
- Unsettling composition

---

### Fantasy
```bash
node scripts/create_film.js \
  "A young sorcerer's spell creates a portal to another realm" \
  --model "openai/sora-2"
```

**Key elements:**
- Magical effects
- Fantastical environments
- Mythical creatures or phenomena
- Enchanting atmosphere

---

### Drama
```bash
node scripts/create_film.js \
  "A father and son reconcile after years apart" \
  --model "google/veo-3.1-generate-preview"
```

**Key elements:**
- Emotional character moments
- Realistic settings
- Natural lighting
- Focus on human connection

---

### Action
```bash
node scripts/create_film.js \
  "A parkour chase through a neon-lit cyberpunk city" \
  --model "openai/sora-2-pro"
```

**Key elements:**
- Dynamic camera movement
- Fast-paced action
- Dramatic angles
- High energy

---

## Style-Specific Examples

### Studio Ghibli Style
```bash
node scripts/create_film.js \
  "A child befriends a forest spirit, Studio Ghibli animation style" \
  --model "google/veo-3.1-generate-preview"
```

---

### Film Noir
```bash
node scripts/create_film.js \
  "A detective gets a mysterious case in 1940s noir style, black and white" \
  --model "openai/sora-2"
```

---

### Wes Anderson Style
```bash
node scripts/create_film.js \
  "A symmetrical, pastel-colored story about a peculiar hotel guest, Wes Anderson style" \
  --model "openai/sora-2-pro"
```

---

### Documentary Style
```bash
node scripts/create_film.js \
  "The daily life of a street vendor, documentary style with natural lighting" \
  --model "google/veo-3.1-generate-preview"
```

---

## Complex Prompt Examples

### Example with Specific Visual Details
```bash
node scripts/create_film.js \
  "A story of hope: Golden hour lighting, warm color palette, shallow depth of field. \
  A young painter discovers their art can change reality. Cinematic, emotional, inspiring." \
  --model "openai/sora-2-pro"
```

---

### Example with Camera Direction
```bash
node scripts/create_film.js \
  "Aerial drone shot descending into a mystical forest where time moves differently. \
  Slow motion, ethereal atmosphere, dappled light through trees." \
  --model "google/veo-3.1-generate-preview"
```

---

### Example with Mood and Tone
```bash
node scripts/create_film.js \
  "Bittersweet and contemplative: An elderly astronomer's last night observing the stars. \
  Cool blue tones, quiet atmosphere, sense of wonder and acceptance." \
  --model "openai/sora-2"
```

---

## Troubleshooting Examples

### If a Scene Fails to Generate
```bash
# Generate individual scene
node scripts/generate_scene.js \
  "Your scene description here" \
  --duration 5 \
  --output scene_03.mp4

# Then reassemble
node scripts/assemble_film.js \
  scene_01.mp4 scene_02.mp4 scene_03.mp4 \
  scene_04.mp4 scene_05.mp4 scene_06.mp4 \
  --output final.mp4
```

---

### Testing with Fast Model
```bash
# Use fast model for quick testing
node scripts/create_film.js \
  "Test concept" \
  --model "google/veo-3.1-fast-generate-preview"
```

---

## Tips for Best Results

1. **Be Specific**: Include visual details, lighting, mood
2. **Reference Styles**: Mention film styles or directors for consistency
3. **Choose Right Model**:
   - Google Veo for reliability
   - Sora 2 Pro for highest quality
   - Fast models for testing
4. **Use Image References**: Provide concept art for visual consistency
5. **Plan Scene Flow**: Think about how scenes connect narratively
6. **Test First**: Generate screenplay first to review structure
7. **Iterate**: Regenerate individual scenes if needed

---

## Real-World Use Cases

### Marketing Video
```bash
node scripts/create_film.js \
  "Product launch teaser: sleek technology revealed in dramatic lighting" \
  --aspect-ratio "9:16"
```

### Social Media Content
```bash
node scripts/create_film.js \
  "30-second motivational story about overcoming challenges" \
  --aspect-ratio "1:1" \
  --model "byteplus/seedance-1-0-pro"
```

### Film Festival Submission
```bash
node scripts/create_film.js \
  "Experimental art film exploring the passage of time through abstract visuals" \
  --model "openai/sora-2-pro"
```

### Concept Visualization
```bash
node scripts/create_film.js \
  "Proof of concept for a feature film: opening sequence establishing the dystopian world" \
  --no-assembly
```
