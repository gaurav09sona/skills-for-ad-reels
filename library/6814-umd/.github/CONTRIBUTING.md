# Contributing

Thanks for helping. The most useful contributions are evidence and fixes, more than new rules.

## Good places to start
- **A failure you can show.** The brief, the frame or time, and what the skill told the agent to do.
- **A bug in a tool**, with the input that triggers it.
- **A new recipe** for a move that `library/joins.json` describes but has no component for.
- **A measurement** that replaces a number marked unverified.

Open an issue before a large change, so nobody builds the wrong thing.

## Set up
```bash
git clone https://github.com/Phantom-Con-Artist/unparalleled-motion-design.git
cd unparalleled-motion-design
node scripts/validate-skill.mjs    # structure, links and size limits
```
You need Node 20 or newer and `ffmpeg`. The tools have no npm dependencies; please keep it that way.

## Rules for each kind of change
**Guides** (`commands/`, `references/`, `routes/`)
- At most 900 words a file. The validator enforces it. To add something, cut something.
- Write plainly. Replace adjectives with a number and a way to check it.
- Say where a claim comes from: `[D]` docs, `[P]` paper, `[V]` vendor, `[B]` blog, `[O]` observed, `[I]` inference.

**Library** (`library/*.json`)
- A direction names what it disagrees with. A join names its payoff.
- Describe a technique in general terms. Do not reproduce a particular film, its artwork or its wording.

**Recipes** (`library/recipes/`)
- Every value is a function of the frame: no timers, CSS animation or unseeded randomness.
- Import only the kit, React, Remotion and three.
- Attach a strip of frames from a real render, and list the recipe in its README.

**Tools** (`tools/`)
- Plain Node modules that take paths as arguments and work when those paths contain spaces.
- A check that cannot run must say so. Never skip it silently.
- Never open a desktop app, overwrite a source file or send data over the network.

## Pull requests
1. One topic per pull request.
2. `node scripts/validate-skill.mjs` passes.
3. Say what you tested, what you saw, and **what you did not check**.
4. Include only media you have the right to share. No third-party logos, music or film frames.

The automated tests live in the maintainer's development repository and are run before a merge. If you change a tool, describe the cases you tried.

By contributing, you agree that your work is released under the [MIT License](../LICENSE).
