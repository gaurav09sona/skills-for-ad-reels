# Generators: how to make the pictures, clips and voice

The user names the tools in the run request ("use Google Flow", "use Higgsfield", "use the Veo API", "use Fish Audio
for the voice"). Use what they name. If they name nothing, use the defaults below. The prompts are the same whatever
tool is used; only the clicking or calling differs.

## Default: Google Flow in the browser (Claude Code desktop)
Flow is Google's AI filmmaking tool (labs.google/fx/tools/flow). It makes images (for the character references and the
thumbnail) and Veo video clips, including "Ingredients to video" with reference images.

Before the first browser step, load the browser skill that matches the tools you have (Claude in Chrome or the
built-in browser) and follow it. The user must already be signed in to Flow with their Google account.
If they are not signed in, stop and say so in one line. Never type passwords.

Flow's layout changes over time. Read the page and adapt; the steps below describe what to do, not where every
button is.

### Project
- Open Flow and create a new project named after the video slug. Set the aspect ratio to **16:9 (landscape)** for
  images and videos.

### Character references
For each character in `plan/characters.json`:
1. Choose image generation, paste the character prompt, generate.
2. Pick the take that best matches the style bible (single full-body figure, round white head, plain light-grey
   background, nothing extra).
3. Download it and save it as `characters/<NAME>.png`.

### Clips
For each clip in `plan/clips.json`, in order:
1. Choose **Ingredients to video** (video from reference images). Use the best Veo model available on the user's plan,
   at 8 seconds, 16:9.
2. Add the reference images listed in the clip's `references` (max 3). For clips with no references, use
   Text to video.
3. Paste the clip's `prompt` and generate. If Flow offers a number of outputs, choose 2.
4. Download the better take as `clips/clipNN.mp4` (NN = two-digit clip id).
5. Update `plan/progress.json` after each clip so a stopped run can resume where it left off.

You can queue several clips at once if Flow allows it, then download them as they finish.

### Thumbnail
Image generation with the thumbnail prompt, uploading the main character's reference image if Flow accepts an image
input. Save as `thumbnail/thumbnail.png`.

### Credits and limits
Flow uses the user's credits. Never buy credits, upgrade plans or change account settings. If credits run out or a
daily limit is hit, stop generating, run the assembly with what exists (missing clips become placeholders), and report
exactly which clips are left.

## Other video tools (when the user names them)
- **Veo API (Gemini API key):** call the current Veo model through the Gemini API with the clip prompt, 16:9, 8 s,
  passing the clip's character images as reference images. Check the current Gemini API docs for the model name and
  the reference-image parameter before the first call. The key comes from the `GEMINI_API_KEY` environment variable;
  never print it.
- **Higgsfield, Artlist, Topview or another connected tool:** pick its Veo model (or the closest model that accepts
  reference images), 16:9, 8 s, and pass the same prompt and references.

## Voiceover
Use, in this order:
1. The voice tool the user named.
2. Any connected text-to-speech tool (for example Fish Audio, ElevenLabs, Higgsfield, Artlist).
3. Google AI Studio's speech generation in the same browser (Gemini text-to-speech, single speaker).
4. If none works: finish everything else, deliver the silent cut, and leave `plan/voiceover.txt` for the user to voice.

Generate the **whole voiceover in one take** from `plan/voiceover.txt` (the clean copy, no clip labels) so the
delivery flows. Voice direction: calm, warm, curious documentary narrator, neutral accent, medium-low pitch, about
150 words per minute, natural pauses after short lines. Use the same voice for every video on the channel.
Save it as `audio/voiceover.wav` (or .mp3).
