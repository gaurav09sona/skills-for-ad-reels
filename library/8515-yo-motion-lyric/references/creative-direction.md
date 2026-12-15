# Creative Direction: Song-Specific Visuals, Camera Variety & Transitions

Every song has its own story, imagery, and emotional arc. Your role as a **Motion Lyric Creative Director** is to design **original visual worlds, distinct camera movements, and cohesive transitions** that embody the exact meaning of the current song — while keeping motion liquid-smooth at 60fps.

> **CORE ANTI-TEMPLATE RULES:**
> 1. **Never clone a fixed scene lineup across different songs.** Every song must earn its own storyboard from its actual lyrics.
> 2. **Never settle for bare abstract boxes or generic labels.** Translate literal verbs and objects in the lyrics into recognizable, tactile visual storytelling (for example: *crying* → shimmering raindrops/teardrops on glass; *flying above clouds* → airplane cabin window + real 3D clouds; *releasing longing* → sending a heartfelt message + floating golden embers rising into the sunset).
> 3. **Never repeat the exact same camera move or transition back-to-back.** Vary both spatial layout and camera direction across scenes so every section feels fresh.
> 4. **Never add beat-pumping ("jedag-jedug").** Even on upbeat `130+ BPM` tracks or remixes, do NOT pump card scale or camera zoom up and down on every beat. Smooth continuous 3D motion feels far more cinematic and premium.

---

## Step 1: Analyze the Song Before Writing Any Scene Code

Once you have the lyrics, BPM, and duration, lock in 4 creative choices:

1. **Core Theme & Emotional Arc:** How does the feeling evolve from start to finish? (e.g., *quiet midnight longing → tearful nostalgia → weightless flight above the clouds → warm emotional release*).
2. **Literal Visual Imagery in Each Phrase:** Underline concrete nouns, actions, and sensations in every line (e.g., *waiting, crying, memories, flying high, clouds, distance, heartbreak, sunrise, sending a message*).
3. **Custom Color Palette (3–4 colors max):** Build a cohesive palette exclusively for this song:
   - **Midnight Longing / Sky / Golden Release:** Deep midnight `#091020`, azure sky `#38BDF8`, cloud white `#F8FAFC`, sunset gold `#FDE68A`
   - **Intimate Nostalgia / Warm Paper:** Slate charcoal `#16171C`, warm amber `#F59E0B`, ivory linen `#FAF6ED`, crimson ink `#A92B2B`
   - **Heartbreak / Tension / Chaos:** Obsidian `#0E090C`, ice blue `#CFE4FA`, crimson `#E11D48`, crisp white `#FFFFFF`
   - **Warm Romance / Golden Hour:** Plum twilight `#180E24`, rose blush `#F472B6`, sunlit cream `#FFF7ED`, honey gold `#FACC15`
   - **Energetic / Urban / Modern:** Jet black `#09090B`, electric lime `#A3E635` or cobalt `#3B82F6`, stark off-white `#FAFAFA`
4. **Tempo-Matched Motion Feel (Always Smooth — Never Jerky!):**
   - **Slow ballad (`< 95 BPM`):** Unhurried continuous camera drift, gentle 3D angles (`±6°–12°`), wide breathing room, soft focus transitions.
   - **Mid-tempo pop / indie (`95–125 BPM`):** Flowing 3D arcs (`±12°–22°`), layered parallax depth, smooth karaoke sweeps and tactile UI focus pulls.
   - **Upbeat / energetic / remix (`> 125 BPM`):** Higher steady continuous cruising speed, bolder 3D perspective sweeps (`±14°–32°`), expressive spatial transitions, crisp vocal-locked syllable timing — **still using continuous Hermite splines, NEVER repetitive beat-pumping!**

---

## Step 2: Lyric-to-Visual World Catalog (Inspiration — Not a Rigid List!)

Choose **2 to 6 distinct scenes** matching the song's duration and lyrics. Combine tactile UI worlds, atmospheric 3D environments, editorial typography, or completely new custom SVG/CSS worlds invented for the song:

| Lyric Meaning / Imagery | Concrete Visual Storytelling Ideas |
| :--- | :--- |
| **Waiting / missing someone at night** | Late-night lock screen with clock & frosted notifications, midnight vinyl/stereo player, or calm window looking into twilight. |
| **Crying / rain / heartbreak nostalgia** | Tear-streaked dark frosted glass with shimmering falling droplets, rainy window bokeh reflections, misty cool indigo lighting. |
| **Memories / past / yesterday** | 3D Z-corridor of floating Polaroid photos, filmstrip memory viewer, or vintage air-mail postcards on a sunlit linen desk. |
| **Flying / high / clouds / floating** | Sunlit sky weather altitude readout, flight boarding pass gliding through fluffy 3D clouds, airplane cabin window overlooking a golden cloud sea. |
| **Iconic hook / 1-word chorus peak** | 16-layer Z-depth sunlit 3D extruded hero word (`preserve-3d`) orbited smoothly (`-32° → +32°`) above real 3D clouds or a subtle parallax backdrop. |
| **Releasing longing / sending love** | Dark frosted message draft (`To: ...`) with an illuminating Send/Release arrow launching warm glowing embers skyward into a sunset finale. |
| **Confession / secrets / journal** | Tactile notebook/notes page with smooth typing caret, warm desk lighting, and gentle parallax depth. |
| **Conversation / unanswered texts** | Centered chat bubbles emerging smoothly upward from a moving composer bar with proportional tails. |
| **Division / contrast / conflict** | High-contrast diagonal split screen (`polygon(...)`) with opposing palettes and crisp glass seam — **only for division/contrast lyrics**. |
| **Distance / travel / returning home** | Animated SVG route map / constellation flight trail with a gliding plane or location pin connecting waypoints. |
| **Broken / chaos / searching** | Floating browser search modal or minimalist system card with micro glitch accent — **only for chaos/heartbreak lyrics**. |

---

## Step 3: Camera Choreography Variety (Anti-Monotony Rule)

**NEVER use the same layout + camera movement in consecutive scenes** (for example, do not put stacked top/bottom cards with a vertical pan-down in every scene!). Assign each scene a distinct spatial layout and primary movement axis from this palette (or invent a fitting new one):

1. **Continuous Horizontal Tracking Shot (Left → Right or Right → Left):** Place sequential cards side-by-side along a gently curved 3D glass arc so the camera glides steadily sideways without pausing.
2. **True 3D Z-Corridor Fly-Through (`translateZ`):** Stack translucent planes along the Z-axis (e.g., `Z = +20px` foreground glass → `Z = -370px` hero card behind it) and fly the camera continuously forward along `+Z` right through the foreground layer into the next world.
3. **Diagonal Climb / Descent (e.g., Bottom-Left → Top-Right):** Arrange early lyrics lower-left and elevated lyrics upper-right so the camera climbs diagonally like an airplane lifting off through clouds.
4. **Constant-Angular-Velocity 3D Orbital Revolve:** Sweep steadily around a central 3D subject (`rotateY: -32° → +32°`) at near-constant angular velocity (`max/min ratio ~1.0–1.5×`) while background/foreground Z-layers counter-glide in parallax.
5. **Intimate Close-Up Pull-Back & Curved Crane Arc:** Start close (`scale: 1.18–1.24`), then continuously pull back and curve diagonally along a wide sweeping arc into a grand panoramic reveal.

---

## Step 4: Bespoke Physical Transitions (Never Repeat Back-to-Back!)

Avoid using plain identical opacity cross-fades across every scene boundary. Choose **physically motivated transitions** whose geometry, color, and motion connect the outgoing and incoming scenes:

- **3D App-Sheet Slide-Up & Depth Recede:** Outgoing scene recedes backward in 3D (`scale`, `rotateX`, `translateZ`) while the incoming scene glides smoothly upward with rounded top corners (`72px → 0px`) and a luminous top glass rim.
- **3D Z-Flythrough Portal:** Outgoing card zooms forward toward/past the lens as the incoming 3D world flies smoothly forward out of depth (optionally parting foreground clouds or frames left and right).
- **Matched 3D Perspective Carousel Swing:** Outgoing scene swings left (`rotateY: 0° → -28°`) while incoming scene swings cleanly in from the right (`rotateY: +28° → 0°`) over a color-matched stage gradient (zero black triangle corners!).
- **Radial Light / Sun-Iris Bloom:** Circular `clipPath: circle(0% → 145%)` expands smoothly from the focal point with a soft glowing halo ring riding along its expanding rim.
- **Horizon Aperture Curtain Rise:** Incoming scene unveils smoothly upward (`clipPath: inset(100% 0 0 0 round 64px) → inset(0%)`) topped by a warm glowing horizon light bar.
- **Diagonal Split Peel:** Crisp diagonal `clipPath: polygon(...)` wipe matched to the incoming scene's palette (great for energetic or contrast shifts).

---

## Step 5: Present Your Custom Plan With the Preview

When showing the live preview to the user, briefly explain your custom storyboard (visual world + camera movement style + transition for each section) so the user can clearly see how everything was crafted for their song and request refinements easily.
