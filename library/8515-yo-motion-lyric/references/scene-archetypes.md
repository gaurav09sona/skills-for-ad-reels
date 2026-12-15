# Optional Reference UI Archetypes & Flexible Duration Guide

> **Read `creative-direction.md` FIRST!**
> The 5 UI components in `examples/scenes/` are **optional craft references**, NOT a fixed template to copy blindly onto every song. Only pick or adapt an archetype below when its visual metaphor genuinely matches the song's actual lyrics — otherwise build bespoke atmospheric/editorial/SVG scenes tailored directly to the song's imagery and color palette!

## Flexible Duration Planning

Split the song at natural musical phrase/lyric boundaries (from `timing.json` + vocal onset check) using `buildSceneTimeline()` in `src/styles/theme.ts`:

| Audio Duration | Recommended Scenes | Typical Scene Length | Pacing Notes |
| :--- | :--- | :--- | :--- |
| **8–16s** (teaser / short hook) | **2 scenes** | 4–8s each | Strong opening visual + emotional peak/hook scene |
| **16–26s** (short Reel / TikTok) | **3 scenes** | 5–9s each | Setup → visual metaphor build → climax release |
| **26–36s** (standard Reel) | **4–5 scenes** | 5–9s each | Full visual narrative arc tailored to each lyric stanza |
| **36–60s+** (extended verse + chorus) | **5–8 scenes** | 6–10s each | Contrasting custom scenes + callbacks to earlier color/visual motifs |

**Zero trailing blank screen rule:** The final scene's `durationInFrames` MUST reach `TOTAL_FRAMES` (handled automatically by `buildSceneTimeline`), and its final lyric/stretched vowel or camera drift should carry cleanly all the way to the end of the audio.

**Unrecognized track rule (`timing.recognized === false`):** For extreme remixes, mashups, unreleased originals, or offline runs where title/artist could not be reliably identified, **omit song title and artist text completely** across all scenes (never render filenames like `contohlagu` or `"Unknown Artist"`):
- **Music Player:** Open directly on the lyrics with clean controls/scrubber and no title/artist header.
- **CoverArtwork:** Pass `title={null}` so it shows the clean glowing orb with zero text.
- **Editorial / Search Cards:** Display the sung lyric phrase itself instead of a track title or artist name.

---

## Optional UI Craft Reference Patterns (`examples/scenes/`)

Whenever you adapt any of these patterns, **customize the palette, transitions, and UI copy** so they fit the current song's meaning — and skip any pattern that conflicts with the lyrics!

### 1. Spotify Lyric Player (`SceneSpotify`)
- **Best for:** Opening verse / establishing mood (0s onward). Open **directly on the lyrics** from frame 0 (no app-icon splash screen unless explicitly requested).
- **Layout:** Dark charcoal radial canvas (`#1B1B1D` with `inset: -2400` bleed + matching `backdropColor="#1B1B1D"` so deep vertical camera pans never reveal a bottom seam), album cover + player controls above, and 3–4 stacked syllable-synced karaoke lines below (`fontSize: 84`, `Plus Jakarta Sans` 800).
- **Signature motion:**
  - Active line stays razor-sharp (`opacity: 1`, `scale: 1.04`); inactive lines soften via optical DOF (`blur(3px)`, `opacity: 0.34`).
  - Stretched vowels bloom horizontally (`maxWidth: stretchP * 0.72em`, `overflow: 'visible'`) as the camera glides smoothly rightward beside them.
  - **Optional ad-lib / echo beat:** If the verse has a spoken/backing interjection, pop ONE centered iOS dark notification (`rgba(38, 41, 48, 0.96)`, `borderRadius: 34`) with foreground DOF rack focus (`blur(12px)` on Spotify behind it), then recede it back behind Spotify when the next lyric line starts.
- **Exit transition → next scene:** Upward camera whip + rising dark frosted glass sheet (`#262626`, rounded top corners, glowing sky-blue `#38BDF8` top border) on final 14 frames.

### 2. iMessage Chat Stack + Diagonal Split (`SceneChatSplit`)
- **Best for:** Conversational / emotional escalation phrases, especially with a dramatic two-part contrast word at the end (e.g., *"terbelah / jadi dua"*, *"stay / or go"*).
- **Layout (Centered Mid-Screen!):**
  - Place BOTH the active chat bubble (`bottom: 635`) and the `[+] [ iMessage 🎤 ]` composer bar (`bottom: 495`, exact `58px` gap) **inside `<CameraRig>`** so the bar tilts, zooms, drifts, and recoils organically together with every chat bubble (never static/frozen!).
  - Use `solvePhysicsCamera(keyframes, localFrame, fps)` to apply C² spring-locked horizontal parallax (`barTrackX = clamp(-camPose.x * 0.78, -140, 310)`) so the bar stays visible beneath long stretched-vowel bubbles while still flying off on exit whip.
  - Add a `#262626` bottom shield (`bottom: -600`, `height: 600 + 495 + 75`) directly beneath the bar so each new chat bubble emerges smoothly UP out of the bar and pushes older bubbles smoothly upward (`-195px` per step + progressive DOF blur `4.2px → 7.4px`).
  - Use the seamless proportional Apple iMessage tail SVG (see `motion-and-sync-rules.md`).
  - **Optional Diagonal Split finale:** Cut diagonally (`polygon(0 0, 56% 0, 44% 100%, 0 100%)` ice-blue `#CFE4FA` vs crimson-black `#1E070F`) with `-550px` oversized bleed backdrops and a razor white/dark diagonal seam line.
- **Exit transition → next scene:** Diagonal cream/accent curtain peel (`clipPath: polygon(...)`, `EXPO_IN`) on final 14 frames.

### 3. macOS Desktop Workspace (`SceneMacDesktop`)
- **Best for:** Rhythmic build-up / mid-verse lyrics with a playful punchy phrase transitioning into a long sustained line.
- **Layout:** Warm off-white macOS workspace (`#FAF9F6`, `2400×2000` bleed canvas) with a thin left sidebar, staggered-entrance ambient cards, floating white Finder window with blue macOS folders (each popping with `BACK_OUT` & active/muted DOF), and a bottom white AI/prompt box.
- **Signature motion:**
  - Words pop under Finder folders while camera glides smoothly folder-to-folder.
  - Next phrase types cleanly inside the prompt box with a blinking coral caret (`#D96B4F`).
  - Final long phrase morphs the square coral submit button `[↑]` into a wide pill (`width: max-content`, `overflow: visible`) that stretches boldly past the right edge of the prompt card while the camera tracks rightward!
- **Exit transition → next scene:** Expanding rounded slate-blue portal card (`clipPath: inset(...) round ...`, `#6B7D96` with coral-to-blue accent bar) on final 13 frames.

### 4. 3-Beat Kinetic Typography + 3D Orbiting Parallax Wall (`SceneKineticType`)
- **Best for:** Emotional chorus / pre-climax sustained hook.
- **3 Connected Beats:**
  - **Beat A (Editorial Poster Card):** Slate-blue `#6B7D96` canvas + crisp `#F5F6F8` editorial card (`VERSE / CHORUS` label, bold `126px` kinetic title, bottom `#5887E8` banner) ending in a tilted zoom whip + golden radial flare.
  - **Beat B (True 3D Orbit + Parallax Text Wall):** Dead-center unclipped word (5–8 letters max so it never clips during orbit!) built with 16 true Z-depth solid gold extrusion layers (`translateZ(-layer * 5.8px)`) inside `preserve-3d`, orbited smoothly by the camera (`rotateY: -26° → 0° → +26°`). Behind it at `translateZ(-170px) scale(1.24)`, render a 5-row alternating left/right dimmed marquee wall (`opacity: 0.08–0.13`, `blur(1.8px)`) for genuine 3D parallax!
  - **Beat C (Dark Continuation Wall):** Zoom smoothly into the final vowel of Beat B into a dark `#242424` 5-row repeating marquee wall of that held vowel with a glowing cyan (`#38BDF8`) center ribbon streaming letter-by-letter (`smoothGrow`).
- **Exit transition → next scene:** Rounded browser window aperture (`clipPath: inset(...) round ...`, `#F3F5F8`) with a 4-color Google gradient rim sweep on final 12 frames.

### 5. Floating Chrome + Google Search Climax (`SceneGoogleClimax`)
- **Best for:** Peak climax / final emotional punchline.
- **2 Phases:**
  - **Phase 1 (Google Homepage):** Floating macOS Chrome window with a 4-color top loading bar sweep, playful `BACK_OUT` Google wordmark, and syllable-synced typing inside the search bar (`caretColor: '#4285F4'`). Clicking `"Google Search"` triggers an expanding `#4285F4` circular ripple.
  - **Phase 2 (Search Results + Per-Word Climax Zoom):** Results page slides up with a featured video card (`CoverArtwork`, `overflow: visible`). A left-anchored white floating stage card reveals each climax syllable/word (`word1 → word2 → STRETCHED_FINAL`) with progressive per-word DOF softening on earlier words, micro impact shake (`glitchX/Y`) + crimson flash (`#E11D48`), and dense stretched vowels breaking boldly past the right edge of the card as the camera tracks rightward to the final frame!
- **Ending:** Hold or gently rack out on the final 8–10 frames only if fading to black cleanly at `TOTAL_FRAMES` — never leave a blank screen before the audio ends.
