---
name: reelstyles-setup
description: "Check this computer for ReelStyles: Node.js 22+, ffmpeg and Chrome for HyperFrames. Use when the user says set up ReelStyles or install ReelStyles, or before the first ReelStyles video if setup has not passed."
---

# ReelStyles setup

1. **Check the system.** Find the OS (Windows, macOS, Linux). Check `node -v` (22 or newer), `ffmpeg -version` and `ffprobe -version`.
2. **Check HyperFrames.** Run `npx -y hyperframes@0.8.96 doctor`. It reports Chrome and the other needs. The first run downloads the HyperFrames package from npm.
3. **Install what is missing, only with the user's yes.**
   - List each missing tool and the exact install command for this system.
   - Say clearly when a command uses `sudo`.
   - Run only the commands the user agrees to.
   - If a command needs a password, ask the user to run it in their own terminal.
4. **Check again** until Node.js, ffmpeg and Chrome are all found.
5. **Report plainly.** Say what was already there, what you installed and what is still missing.
6. **Next.** End with "ReelStyles is ready: ask me for a video in any style from STYLES.md". If the user also asked for a film, go on with the `reelstyles` skill.

Notes:

- Nothing here sends data anywhere. Your topics and films stay on your computer.
- This skill adds no files to the user's project.
