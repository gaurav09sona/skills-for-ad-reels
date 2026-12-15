# Maintaining Xyzin's R6 Animation skill

How to keep improving the public skill and ship new versions. This repo is the source of truth for the public skill. Your own private setup (your notes, rig copies, rating board, reference dumps) stays outside it.

## One-time setup
1. Create an empty public repo on GitHub (no README, .gitignore or license: this folder has its own) and push this folder to it. Easiest: add the empty repo to a Claude chat and ask Claude to push it. Commits made that way are signed "Claude", not with your name.
2. Make a release on GitHub (tag `v1.0.0`) and attach `dist/xyzin-r6-animation-1.0.0.skill` (`python build_skill.py` makes it).

Optional, only if you push from your own PC: git signs those commits with the `user.name` in your git settings. If that's your real name, run `git config user.name "<your handle>"` in this folder once. You can also put words that must never ship (real name, private repo names) in a `.private-patterns` file (git-ignored, one per line), and `build_skill.py` will block them.

## The upgrade loop
1. **Prove it privately first.** New moves and rules come from your own work: a clip rated Ship, a new critique turned into a rule, a fixed bug.
2. **Port it here, generalized:**
   - A lesson or number → the matching `references/` file, with its source (a measured clip, a doc, a rating), in plain words. No names of private places, people, paths or boards.
   - A new critique → the next U number in `references/house-style.md` (the animator's words, without personal details) **and** its gate in `references/review-and-qa.md`.
   - A proven generator → `scripts/gen/`. It must build with no reference data: from an empty folder, `python <repo>/scripts/gen/export_bl.py <module> out.json`. A module that reads keyframe dumps at build time stays private: copy its numbers into the text instead.
   - A selftest section that builds the new move and checks the gates it was approved on, and a row in the example table in `SKILL.md`.
3. **Check:** from an empty folder `python <repo>/scripts/selftest.py` → ALL GOOD, then `python build_skill.py --check` → checks passed.
4. **Release:** add an entry at the top of `CHANGELOG.md` with the new version, run `python build_skill.py`, commit, push, tag `vX.Y.Z`, and attach the new `.skill` to a GitHub release.

Asking Claude to do it works too: "Port <the lesson / gen module / rule> from my private animation work into my public R6 Animation skill repo, following MAINTAINING.md." Claude should run both checks before calling it done.

## What the build checks for you
- File contents and file names against the generic patterns and your `.private-patterns`.
- Metadata: the only binary that ships (`.rbxanim`) is opened and every key and string in it is scanned; any other binary is refused, because images, video, audio, `.blend`, `.fbx` and office files carry hidden metadata (camera and GPS EXIF, author, software, absolute file paths). The `.skill` zip gets one fixed date, plain permissions and no owner IDs.
- Git: your `user.name` and `user.email`, and every author and committer already in the history, must not match `.private-patterns` (so put your real name in it). A separate email you don't mind sharing is fine.
- Not covered: what you type on GitHub itself (release notes, issues, your profile). Read those before posting.
- If you ever want previews or a rig in the repo, strip them first (video: `ffmpeg -i in.mp4 -map_metadata -1 -fflags +bitexact -c copy out.mp4`; images: re-export without metadata) and keep them out of the `.skill`.

## Never ship
- Other creators' keyframes or clips (Studio dumps, pack files), Mixamo FBX or sampled Mixamo data. Numbers measured from them are fine, credited by pack name.
- Your paths, usernames, place IDs, private repo names, rating-board links, notes-vault paths.
- Clips or names tied to someone else's IP (film or game spell names, a choreographer's dance). Keep the technique, drop the names.
- Anything you wouldn't upload to Roblox yourself under its Terms of Use.

## Your private skill alongside this one
If the public skill and your private one are both installed in the same Claude account, both will trigger on animation requests. Keep only one active there, or slim your private skill down to the private parts (paths, rating board, notes vault, your games) and have it say "follow xyzin-r6-animation for everything else".

## Taking contributions
Pull requests run the selftest and the package checks on GitHub. Technique fixes (measurements, API facts, bugs) can merge on a green check. Changes to `house-style.md` change the taste for everyone: merge only the ones you agree with, and point other people to "Make it yours" for their own taste.

## Version numbers
x.y.z: z for fixes and wording, y for new moves, rules or scripts, x when something people rely on changes (a renamed script, renumbered rules).
