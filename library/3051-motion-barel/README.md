# Motion-Barel

> By **Arthur Barel**, Togolese engineer: sound, picture, electronics and AV integration, over twenty years in the trade. See [About the author](#about-the-author).

*Version française : see the `fr` edition.*

**A complete motion design studio inside Claude Code.** You say "make an ad", Motion-Barel asks its questions in a single message, shows you a costed plan, then runs the project up to the finished, mixed and checked video, stopping only for three choices: the text, the voice and music, the final video. It works in your language: questions, voice-over and on-screen text follow the language you and your audience use.

## Why it quickly becomes a must-have

Most AI video tools produce a first idea, pretty and interchangeable. Motion-Barel does the opposite: it starts from **your** reference, **your** brand guidelines and **your** real figures, and it refuses to make anything up. The result looks like your brand, not like a demo.

- **Four project types**: ads and motion design (30 s to 2 min), short launch video (15 to 25 s), music video, jingle and TV opener.
- **A real studio method**: brief, research and moodboard, timed script, storyboard, graphic design, animation, sound, finishing. Each stage has a deliverable and a pass criterion.
- **It studies your references**: share a link to an ad you like, the skill breaks it down shot by shot with its own script (frames, pacing, sound, voice) and reuses its grammar, never its content.
- **It follows your brand guidelines**: colors, fonts, logo, tone and restrictions come first.
- **101 visual themes and 24 narrative transitions** so no two films look alike.
- **Studio-grade sound**: calm, natural voice-over, generated in blocks of ideas so the intonation never breaks from one line to the next; three ways to lay the voice over the music, your choice: non-airy (the voice talks from start to finish), airy without intro, or airy with intro (2 s of music, 1 to 1.5 s breaths between ideas, music-only ending); sound effects that never mask a word; loudness at the skill's web target (-16 LUFS) or the broadcast standard (EBU R 128, -23 LUFS).
- **Review by three built-in experts, on request**: a director of photography, a sound engineer and a director judge the rendered video, back every note with evidence (timecode, frame, measurement), then the skill fixes it shot by shot with your approval. A cross-check agent discards false defects before any fix. Recommended before a public release, unnecessary for a test.
- **Ready to ship**: web master, light WhatsApp version (under 30 MB: a cap chosen by the skill, not an official WhatsApp limit), vertical version, broadcast master, poster frame, share text.
- **Original music library included**: 34 tracks by Arthur Barel (institutional, corporate, tech, social media, voice bed, emotion, trailer, openers, sonic logo, radio ident, transitions, sports, finance) and 14 short cuts, each with its cue sheet (tempo, bars, peak moment, edit points).

## Kickoff: one message, then a plan

Nothing is generated before you approve.

1. **A single message of questions**, each with its default answer: project type, length and format; reference (a video, website or images, optional); brand guidelines and special requests; brand or client; tools (voice-over, generated visuals, music, sound effects) with their cost. Reply "defaults" or change a number.
2. **The work plan**: shots, theme and palette, tone, spot breathing, cost in dollars, time per stage, deliverables. You approve.

The skill then works on its own and only stops for the three choices that matter: the text and shot order, the voice and music, the final video. At each stop it offers its recommended choice plus one or two alternatives. Say "carry on" and it finishes on its own.

## Requirements

| Item | Purpose | Required |
|---|---|---|
| Claude Code | Runs the skill and its subagents | Yes |
| Node.js 22 or later and HyperFrames (`npx -y hyperframes@0.8.143`, no global install) | Animation and render engine | Yes |
| The HyperFrames skills listed in `SKILL.md` (`hyperframes`, `hyperframes-core`, `media-use`, `product-launch-video`...) | Build pipeline | Yes |
| ffmpeg and ffprobe (on the PATH) | Audio, reference video analysis, loudness measurement, delivery versions | Yes |
| Python 3 with numpy (`pip install numpy`) | Analysis, mixing and delivery scripts | Yes |
| yt-dlp (`pip install yt-dlp`) | Downloading a reference video given as a link | Only for a link (a local file works without it) |
| Whisper (OpenAI key `OPENAI_API_KEY`, in the environment or in `~/.config/motion-barel/.env`) | Reference voice track (only with the `--whisper` option of `analyse_reference.py`), voice-over check (`verif_voix.py`) | No, optional; nothing is sent without an explicit request |
| fal account (`fal-ai` MCP) | Generated voice-over and images | No, depends on chosen tools |
| `watch` skill | Add-on to the reference analysis (caption-based transcript, detailed report) | No, never required |

## Installation

1. Copy the `motion-barel` folder into the Claude Code skills folder: `~/.claude/skills/` (macOS, Linux) or `%USERPROFILE%\.claude\skills\` (Windows). For a single project: `.claude/skills/` at the project root.
2. Install the HyperFrames skills following their repository documentation (heygen-com), then check `npx -y hyperframes@0.8.143 --help`.
3. Check `ffmpeg -version` and `python -c "import numpy"`. To analyze a reference given as a link: `pip install yt-dlp`.
4. Optional: fill in `profile/README.md` (your brand guidelines, preferred voice, SFX library path, music credits). Otherwise the skill asks you at kickoff.

## Example

```
/motion-barel Make a 60-second ad for my architecture firm's website.
```

The skill replies with a single message of numbered questions (type, reference, guidelines, brand, tools), each with its default answer; reply "defaults" or change a number, then it presents the plan. Once you approve the plan, it reads your whole website, writes the brief, script and storyboard, builds one shot per subagent, generates and mixes the sound, renders the video, offers you a review by its three experts, applies the fixes you approve, and hands you:

- the master video and its versions (WhatsApp, vertical, broadcast on request);
- the poster frame and a share text;
- the readable storyboard, the voice-over script and the contact sheet;
- `EXPERT-NOTES.md` if you asked for the review (scores, fixes made, open points);
- the list of points to confirm before release.

## Credits

- **Author**: Arthur Barel, with Claude (see [About the author](#about-the-author)).
- **Engine**: HyperFrames (Apache-2.0, heygen-com), used unmodified.
- **Reference analysis**: the skill's own code (`scripts/analyse_reference.py`), inspired by the `watch` skill (MIT, Bradley Bonanno), which can still be used as an optional add-on.
- **Content reused with attribution**: saas-motion-kit (MIT, contributors) for themes, transitions and variety rules; claude-motion-design (MIT, Raphaël Aubry, Howseen AI) for cinema techniques. License texts in `LICENSES/`, with the OFL notices for the saas-motion-kit fonts. The fonts downloaded by `polices_locales.py` (Montserrat, Inter and JetBrains Mono by default) are normally under the SIL OFL 1.1: if you hand over a project folder with its font files, include their copyright notice and the license text (other Google fonts may carry another license: check each font you add). The rendered video is not affected.
- **Music**: the library in `assets/music/` (including "Proud Groove"), composition, arrangement and orchestration by Arthur Barel, licensed CC BY 4.0. Keep this credit in any video that uses it: "Original music: composition, arrangement and orchestration by Arthur Barel".

## License

MIT License (see `LICENSE`) for the skill (texts and scripts). Arthur Barel's music (`assets/music/`) is licensed under Creative Commons Attribution 4.0 (CC BY 4.0): free to use, including commercially, with the credit "Original music: composition, arrangement and orchestration by Arthur Barel". Third-party components keep their own licenses (see `LICENSES/` and the credits above).

## About the author

Arthur Barel is a Togolese engineer based in Lomé. He learned sound hands-on, first as a DJ, then as a sound engineer, and spent some twenty years in radio and television, both recording and on air, where a mistake is heard live. A trained camera operator and director, he worked behind the camera for over ten years. An industrial electronics engineer, he ran a telecommunications network at an industrial site for eleven years. He integrates audiovisual and multimedia systems for major international institutions and state-owned companies. He also writes his own broadcast, live-production and monitoring software. These skills are his trade, put into writing.
