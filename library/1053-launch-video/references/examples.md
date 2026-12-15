# Examples: what strong launch films do

Three films broken down shot by shot, what they share, and the smells that make a video look generated. Use them to judge your own cut.

**A bar, not a template.** Do not remake any of these films, in whole or in part. Never reuse an idea, motif, shot, line of copy, order of scenes or piece of music from them, and none of their footage, logos, characters or text goes into a film. Take how they think: how one idea runs through every shot, how cuts connect, how picture locks to sound. Then find an idea that could only belong to the product you are filming. If a viewer could name the film you borrowed from, start again.

**Reading a film the user gives you.** Read it the same way, sparse first: a contact sheet (`ffmpeg -i <ref.mp4> -vf "fps=2,scale=480:-2,tile=6x5" review/<ref>-%02d.png`), `npx hyperframes audio <ref.mp4> --json` and `npx hyperframes beats <ref.mp4> --json`. Then watch natively only the short ranges you need. Write down its idea, motif, cut logic, type, palette, pacing and sound, and what you take and leave, in `BRIEF.md`.

## 1. "Small dot": a 30 s spec ad for a consumer-tech brand

Measured: 29.8 s, 3840x2160, 60 fps. Music only, 120 BPM, -16.6 LUFS. About 45 shots, one every 0.6 to 0.7 s; most hard cuts land on the beat.

| Time | What happens |
| --- | --- |
| 0-1 s | The brand name types on in gradient letters and settles white. |
| 1-3 s | A wall of the brand's product images rushes in; a red room; a portrait. |
| 3-6 s | "Small dot." The period lifts off as a red dot, hops along an app dock, turns into a Play button, and the camera dives into it until red fills the frame. |
| 6-9 s | "Hit play." on white, with an earbuds case between the words; the buds fly out; a dancer in silhouette; sound rings. |
| 9-12 s | A waveform wraps into activity rings; a ring becomes the "o" of "Move."; sensor lights; a watch reads 62 BPM. |
| 12-15 s | The sensor's dot becomes the center of a camera lens; "Zoom in." with the lens as the "o"; the camera zooms into a cliff photo. |
| 15-18 s | A focus box finds a face; the photo slides into a tablet; a stylus; "Draw." with doodles on the photo. |
| 18-21 s | "Cut." over an editing timeline, and the word splits on the cut; the red room returns and pulls back into a desktop screen; thumbnails arc out. |
| 21-24 s | The thumbnails swirl into a ring that collapses into a pause icon; "Again?"; a rewind icon; headphones change color. |
| 24-27 s | Laptops in colors pass between hands; a triptych; phone cameras; colored rings burst into dots that gather into one red dot. |
| 27-30 s | "Big ideas." The dot flies into the logo and becomes its bite. Logo and domain. |

Why it works:

- One idea, small dot and big ideas, and the dot is in every shot: a period, a Play button, a ring, the center of a lens, the bite of the logo. The ending turns the motif into the brand.
- The copy is verbs, one or two words a screen, each something you do with a product. A letter becomes an object.
- Cuts are graphic matches, circle to circle, on the beat.
- Real product images in almost every shot. In a website's film, its screens, recordings and results do this job.
- Contrast keeps the eye awake: black for words, white for hardware, one saturated color, jumps from a macro lens to a full wall of images.
- The track is a plain 120 BPM. What lands on the beats makes it feel fast, not the tempo.

## 2. "One hero through every world": a 36 s launch film for an AI trading integration

Measured: 36 s, 60 fps. A kick at about 133 BPM for the first 5 s, then half time; -14.1 LUFS. Five hard cuts in 36 s.

- One glossy 3D mascot travels through every scene, so the viewer always knows where to look.
- Objects turn into the next scene: a card fans out and becomes a phone, a coin becomes a chip, a chat bubble opens into the next scene. The camera never stops moving.
- One type system all the way through: two lines of bold sans on the left with one accent word in green, the object on the right.
- Each use case comes with a number on screen.
- Dark green and red scenes alternate with light ones.
- It ends on the two logos and the call-to-action link.

## 3. OpenAI's GPT-6.3 Astra launch film, from OpenAI's write-up

- The best match cut came from the product itself: "the little dot that shows you Codex is working became the decimal point in GPT-6.3."
- Ideas came before building: "Astra came back with 14 ideas in 18 minutes." The director commented on four and asked for the video.
- A motion library made from the team's own earlier films (`motion-library.md`).
- Music chosen by ear: Astra judged which tracks "would fit well to the pacing of the video", matched the effects and the BPM.
- Watching caught what single frames hide: hands moving at 24 fps inside a 60 fps video.
- Time: "In total for all things you have 6.5h", with subagents and Persistent mode.

## What they share

- An idea before a look.
- A motif or a hero that runs through every shot and pays off at the end.
- Real material: products, people, results, numbers.
- Designed cuts: a graphic match, an object that carries on, a camera move through an element, or a hard cut on the beat to a shot whose shape or motion matches. Never a random cut.
- Few words, set big, often verbs, with one accent.
- Picture locked to the music.
- Contrast and changes of scale.

## Template smells

Name each one you find in your cut and fix it. `/hyperframes` references/spec.md keeps a longer "BANNED by default" list.

- The launch story shape filled in like a form (hook, problem, three feature cards, call to action) with no idea behind it.
- "Introducing <product>", a logo spin, or a logo parked in a corner for the whole film.
- A dark void with a glow and small type floating in the middle; everything fading or sliding up into place.
- Full-page screenshots with titles instead of the product doing something.
- Every shot the same length; text typing on letter by letter in every scene.
- Idle floating or pulsing.
- Stock "upbeat corporate" music, music written in code, or an effect on every cut.
- A shot, line or motif a viewer would recognize from one of the examples above.
