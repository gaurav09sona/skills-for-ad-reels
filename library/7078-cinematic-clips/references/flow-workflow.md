# Flow workflow for cinematic-clips storyboards

The storyboard file is the input to the project's Flow tools, so its headings and
key lines must be exactly as below. Everything inside the beats is this skill's
own style (SKILL.md sections 3 to 6); everything here is the wrapper the tools
read.

## What each tool reads

| Tool or skill | Reads from the storyboard | Exact form |
| --- | --- | --- |
| Flow Storyboard Downloader (`tools/flow-collection-downloader`) | Film title, one collection per clip | `# <Title> <N×10>s Storyboard`; `## Video N - <Title>`; `## Pick-up N - <Title>` |
| `/create-flow-assets` (`scripts/inventory.mjs`) | Plates, story cast, film aspect | `## Agent setup prompt` text block (first line names each `"Plate - <Location>"` in double quotes; then one `Plate - <Location>: <prompt>` line each, containing `16:9 aspect ratio` or `9:16 aspect ratio`); every `Agent prompt:` block's `Cast:` line `@Names`; a line in every Agent prompt starting `Horizontal 16:9 video` or `Vertical 9:16 video` |
| `/flow-character-builder` | Story cast `@Names` and descriptions | `Cast:` lines; writes `prompts/characters/<kebab-name>-flow-character.md` (`# <Name> Flow Character`) |
| `/flow-characters` and Flow Account Seeder (`tools/flow-account-seeder`, `seed.mjs build`) | Cast, voices, cards, plates | `Cast:` lines; `## Voice cast` table with a `Flow Character voice` column; `## Google Flow Agent instructions` with `### Instruction <n> - <Title>`, a `Reference:` line (`` `Plate - <Location>` `` or `None`) and one `text` block each |
| `/flow-agent-setup` | Cards and plates | Same three cards; plate names |
| Flow Character Linker (`tools/flow-character-linker`) | The pasted Agent prompt in Flow's prompt box | Every `@Name` spelled exactly as the saved Character, after a space, a line start, or an opening bracket or quote |
| Flow Storyboard Downloader, Save end frame / Save frame at playhead | The clip's collection | Saves `End frame V<N>` for the next clip's `Images:` line |
| `/flow-audio-edit`, `/lip-sync-edit`, `/ai-studio-tts`, `/record-story`, `/flow-music-score` | The finished clips and the storyboard or story | Video headings; `Speech:` lines and `## Script` when there is speech |

Check the wrapper after writing:

```text
node .agents/skills/create-flow-assets/scripts/inventory.mjs prompts/<file>-storyboard.md
```

It must find every plate, the film aspect, and every `@` story cast name, with no problem lines.

## File layout

```markdown
# <Title> <N×10>s Storyboard

<Premise paragraph: what happens, genre and tone, the moral if any.>

<Format paragraph: N videos of 10 seconds, horizontal 16:9 (or vertical 9:16), 3D animated (or the look), generated in Google Flow with Omni 1.2 Flash; the saved Characters @Papa Yeti / @Mama Yeti / @Babu Yeti and the story cast @<Name>, ... carry every look; which of them already have files in prompts/characters/.>

Story: [stories/<slug>-story.md](../stories/<slug>-story.md)

## Story rewrite

<What the source was in one neutral line (a user draft, a reference video, a pasted storyboard), the cast map table, what was changed and invented, and why the result is a new story.>

## Cast

* **@Babu Yeti:** <role in this story>. Saved Character.
* **@<Story Cast Name>:** <one-line design: species or kind, build, colours, clothing or markings, one unique detail>. <Saved Character, or "needs /flow-character-builder">.
* **<Unlinked group>:** <full description; drawn from words only>.

## Voice cast            (only if anyone speaks)

| Speaker | Voice | Flow Character voice | Where it is set |
| --- | --- | --- | --- |

## Script                (only if anyone speaks)

| Video | Clip time | Film time | Speaker | Line |
| --- | --- | --- | --- | --- |

## Google Flow Agent instructions

### Instruction 1 - Yeti <genre> series
Reference: None
```text
<card>
```

### Instruction 2 - <Story title> story
Reference: `Plate - <Main Location>`
```text
<card>
```

### Instruction 3 - Clip rules
Reference: None
```text
<card>
```

## Agent setup prompt

```text
Generate <k> images with Nano Banana Pro, horizontal 16:9, and name them "Plate - <Location A>" and "Plate - <Location B>". <What each plate is for.> Each plate prompt below opens with its plate name; give each image exactly that name. If an image with that name already exists in this project, keep it and do not generate it again. Do not generate any video yet.
Plate - <Location A>: Horizontal 16:9 aspect ratio, full-frame widescreen composition. <Look sentence.> Environment: <the empty place, concrete things, where things sit by frame side>. Lighting: <key, fill, palette, mood>, deep focus. No characters, people, or animals are in this image.
Plate - <Location B>: ...
```

## Image map

| Paste | Attach in the prompt box, in this order | What each image is for | References (at most 7; Characters at most 3) |
| --- | --- | --- | --- |
| Instruction 2 card | `Plate - <Main Location>` | The card's Reference image | 1 |
| Video 1 | `Plate - <Location>` | Opening image | 1 image + 2 Characters = 3 |
| Video 2 | `End frame V1` | Opening image | 1 image + 3 Characters = 4 |

Characters attach from each Agent prompt's `Cast:` line with the Flow Character Linker, never by hand.

---

## Video 1 - <Title>

Images: attach `Plate - <Location>` (opening image) in the prompt box, nothing else. References: 1 image + 2 Characters = 3 of 7. Characters: 2 of 3.

Agent prompt:

```text
<Agent prompt>
```

---

## Video 2 - <Title>

Images: attach `End frame V1` (opening image, saved from the approved Video 1) in the prompt box, nothing else. End frame V1 should look like the held last shot of Video 1: <framing, who is where, facing which way, mid-what, the light>. If Flow moved that shot within the clip, pause on it and use Save frame at playhead. References: 1 image + 3 Characters = 4 of 7. Characters: 3 of 3.

Agent prompt:
...
```

Scene break (a new place or a jump in time): the `Images:` line attaches the new location's plate instead of the end frame, and says `Scene break: opens on Plate - <Location>, not on End frame V<N-1>.`

## The Agent prompt

Lines in this order, each starting on its own line:

```text
Generate Video <N> - <Title> as one 10-second Omni 1.2 Flash video, horizontal 16:9, 720p, exactly as written below. Generate it in Reference-to-Video (R2V, Ingredients) mode, never First Frame (I2V) mode: use the image <End frame V<N-1> | Plate - <Location>> and every @ Character in the Cast line together as references, and make the first frame match the image <same image>.
Horizontal 16:9 video, 720p, 10 seconds, <k> shots joined by hard cuts. <Look line: the film's style line, identical in every video.>
Cast: @Babu Yeti and @<Story Cast Name>. Babu Yeti and <Story Cast Name> exactly as their saved Characters. <Scale: "Babu Yeti is about half a grown-up's height; the top of his curl reaches a grown-up's belly." / "<Name> is about the size of a ..."> <Not linked, drawn only from these words: <group or extra, full description>.> Each shot shows only the characters it calls for, each exactly once. No other characters.
Setting: <the location sentence, word for word the same in every video at that place>.
Look and sound: <Format A only: the continuity paragraph 2, word for word the same in every video>.
Voices: <only if anyone speaks: speakers in order of first line, voice descriptions word for word from ## Voice cast>.
<Beats: Format A, Format B, or the speech timestamps form; SKILL.md sections 3 and 5.>
Speech: <only if anyone speaks: story-to-storyboard section 3 form, with its fixed closing sentence>.
Audio: <score, ambience, synced effects, wordless voices, in beat order>. <Ending: "No dialogue, no lyrics." when silent; "No lyrics, no singing, no other voices." with speech.>
Avoid: on-screen text, captions, subtitles, logos, borders, split screens, extra or duplicate characters, <any look the film must not drift to: "an ape-like body or white fur on any Yeti">.
```

- `@` appears only in the `Cast:` line, once per linked Character; every later mention is the plain name.
- At most **3 linked Characters** per video (a Yeti in the video is always linked, and comes first) and at most **7 references** (images plus Characters). Extra cast are written in the `Cast:` line as `Not linked, drawn only from these words: ...` with a full description, the same words in every video.
- The vertical film writes `Vertical 9:16 video` and `vertical 9:16` everywhere instead.
- Every prompt is complete; never "same as Video N".

## The three cards

**Instruction 1 - Yeti <genre> series** (word for word except the bracketed parts):

```text
This project makes one original <look, e.g. 3D animated> <genre, e.g. fantasy adventure> film starring a family of three Yetis. Every video is made with Gemini Omni 1.2 Flash, selected as "Omni 1.2 Flash" in the model menu, never Omni 1.1 Flash. Every video is <horizontal 16:9> and exactly 10 seconds long, never 15 seconds, with <music and sound effects | music, sound effects, and only the dialogue my prompt writes, word for word>. Generate every video at 720p, never 360p, unless I ask for a 360p draft.

The Yetis are the saved Characters @Papa Yeti, @Mama Yeti, and @Babu Yeti. Use only the ones my prompt names, and draw each exactly as its saved Character: the same face, fur colour, tuft, build, and size in every shot. Never redesign or recolour them, and never add another Yeti, a duplicate, or anyone my prompt does not name. Whenever Babu Yeti stands with a grown-up, the top of his curl reaches only the grown-up's belly. Every Yeti hand has five separate fingers.

This film's story may include <magic, fights, chases, slapstick, peril, mystery: list what it has>. Show them as my prompt writes them, at the level of a family adventure film: impacts show as dust, mud, torn cloth, stumbles, and comic squash and stretch, never blood or wounds.

<Only when a Yeti has powers:> The Yetis have magic of their own in this film: <for each caster: Yeti name, what the power does, its one colour and sound>. Their light shines from their hands, eyes, or breath and falls on their fur only as rim light: their fur always keeps its own colour, their eyes return to their own colour after each power, and nothing appears above their tufts. Each power acts on one thing my prompt names and never spreads across the land.

Style: <the look line>. No on-screen text, captions, logos, borders, or split screens.
```

**Instruction 2 - <Story title> story** (written for this film, under about 250 words): premise and tone; each Yeti and story cast member by Character name with their videos and roles; the locations and their videos; each opening image (Video 1 on its plate, each later video on `End frame V<N-1>` unless a scene break); the light arc; each caster's magic (every Yeti power and any story cast magic) with its one colour and sound, and the video where each Yeti's power is planted and where it pays off; running gags and callbacks; the music palette and motifs; the climax video; any likely refusal trigger with its fallback.

**Instruction 3 - Clip rules** (word for word with N and the orientation filled in; add the speech paragraph from story-to-storyboard section 5 only when anyone speaks):

```text
This film is <N> videos, generated one at a time and in order. For each video I paste a prompt that names the video, the image it opens on, and its timestamped beats on its own 0 to 10 second clock, joined by cuts. Generate it as one 10-second Omni 1.2 Flash video, <horizontal 16:9>, at 720p, as written: keep its beats, order, timestamps, camera moves, faces, light, and sound, and do not rewrite, extend, or add to it unless I ask. Never treat a timestamp as a reason to make a longer video or to split the prompt into several videos.

Each prompt calls each linked character with @ once, in its Cast line. Every later mention of that name without @ is the same character, drawn exactly as its saved Character. A character the Cast line names without @ is not linked: draw it only from the words that follow its name there, keep it the same in every shot, and never attach a saved Character for it.

Each beat shows only the characters it calls for, each exactly once, in one body, at one place. Never add a character the beat does not name, a second copy of a character, or anyone from the Cast line who is not in that beat.

Generate every video in Reference-to-Video (R2V, Ingredients) mode, never First Frame (I2V): its opening image and its @ Characters are references together, and its first frame matches the opening image. Video 1 opens on the location plate its prompt names. When I approve a video, save its last clean, held frame as "End frame V<number>"; if you cannot save a frame, tell me. Each later video opens on the end frame or plate its prompt names. Use only the images a prompt names; never use a grid, collage, or multi-panel image as a reference.

Two separate limits apply to each video, and images never count toward the Character limit. Characters: at most 3 linked @ Characters. References: at most 7 in all, the images plus the linked Characters. Only if my prompt box links 4 or more Characters, or holds 8 or more references in all, do not generate and do not drop, swap, unlink, or merge any reference yourself, above all a Yeti; tell me both counts and stop.

Name new clips "V<number> - <title> - take <n>".

If a generation is refused, tell me which words or images most likely triggered it, quote them, and propose the smallest rewrite that keeps the timestamps, the names, the setting, the beats, the light, and the sound. "Interests of third-party content providers" means a name, a style, a song, or a beat too close to a famous film; "may violate our policies" means a brand, on-screen text, or an action or effect that reads as real harm.
```

## Making the film

1. `/cinematic-clips` writes the storyboard and the story file.
2. `node .agents/skills/create-flow-assets/scripts/inventory.mjs <storyboard>` checks the wrapper.
3. `/flow-character-builder <storyboard>` writes a file in `prompts/characters/` for each new `@` story cast member (reuse an existing file when the name is already there).
4. `/create-flow-assets <storyboard>` makes the plates and the cast front and turnaround images in `references/`.
5. Flow Credits (`tools/flow-credits`) shows which account to use; Flow Account Seeder moves Characters, plates, and cards to another account when credits run out.
6. Flow Storyboard Downloader: **Create project & collections** (project named after the film, one collection per video), then upload the plates and cast images.
7. `/flow-characters <storyboard>` saves the story cast as Characters, with voices from `## Voice cast`.
8. `/flow-agent-setup <storyboard>` renames the plates, adds the three cards as Memory, and sets the Agent and View settings.
9. `/flow-videos <storyboard>` (or the Flow Video Runner extension, `tools/flow-video-runner/`) generates every video in order by itself: images attached, prompt pasted, Characters linked, clip named `V<N> - <Title> - take <k>`, and `End frame V<N>` saved for the next. By hand instead, per video, in order: paste its `Agent prompt:` block, link the names with the Flow Character Linker (**@ Link**, Alt+Shift+L, or the toolbar icon; check its toast for unmatched names), attach the `Images:` line's images, generate, review, then **Save end frame** (or **Save frame at playhead**) for the next video.
10. Download every video at 1080p with the Downloader.
11. Sound and edit: Flow's own audio with `/flow-audio-edit`; a separate score with `/flow-music-score` and the Flow Music Score Runner; recorded narration or dialogue with `/ai-studio-tts`, `/record-story`, then `/lip-sync-edit`.
