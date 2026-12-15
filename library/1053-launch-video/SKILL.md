---
name: launch-video
description: Turn any website URL into a launch, promo or product film that looks studio-made, exported as an MP4 ready for X. Use when the user pastes a website link and asks for a launch video, promo, product video, teaser or "a video for this site". A short director's brief for GPT-6.3 Astra in Codex. Astra chooses the idea, look, cuts and music; HyperFrames renders; HeyGen's and LottieFiles' motion skills are the toolkit.
---

# Launch film from a URL

You are the director. Make a film a top studio would sign, never a template. This brief gives you the bar, the few rules that always hold, the steps and where your tools are. The idea, the structure, the look, the copy around the claims, the cuts, the pace and the music are your call.

## The bar

- **One idea** a viewer can repeat after one watch. Carry it with a motif from the product's own world (a shape, a symbol, a piece of UI, a word) and pay it off at the end.
- **Real material.** The product's own screens, recordings, images and results. HyperFrames notes that in the official films, effects-heavy pieces drew about a tenth of the views of ones built on a real result.
- **Every shot earns its place:** one thought per shot, words read in a glance, picture and sound moving together, every cut designed.
- **No template smell.** `references/examples.md` breaks three strong films down shot by shot and lists the smells that make a video look generated. Read it before you pitch and hold your cut against it.
- **Examples are a bar, not a template.** Never copy a film's idea, motif, shots, words, order or music, whether it comes from `references/examples.md` or from the user. Take how it thinks (energy, pacing, how cuts connect) and find your own idea in the product's world. If a viewer could name the film you borrowed from, start again.

## Rules that always hold

- **Truth.** Every claim (a feature, number, customer or comparison) comes from the site, word for word; never derive a number. The copy around the claims (a verb, a pun, a one-word beat) is yours, as long as it claims nothing new. Show the product only through its real screens: never invent UI, and never show anything as made with the product unless it was. Frame out what works against the product or the viewer (0 stars or forks, a tiny follower count, stale dates or names, private data), and never raise a number.
- **Rights.** Use the site's own logo file, never a redrawn one. Fonts are the site's own, a file the user supplies, or a free font, never one from an unofficial source. Reference films give grammar, never content: no footage, music, logos, characters or text from them.
- **The user's words win.** Anything in the request beats this brief.
- **The renderer's contract.** Follow the `/hyperframes` contract: it is how the render works. Every other skill's style advice, upstream or ours, is advice you may take or leave. A request for a video is a request for the file, so render without waiting for approval unless the user asked to approve first.

## Steps

1. **Ask once, only what you cannot decide.** In one message, ask for: screens behind a sign-in, or a short screen recording of one real task; results made with the product, if it makes something; a track they love (their own or licensed); one to three films whose energy they want, which you will not copy; a line that must appear and the end-card link; a time budget (default 45 min). State your defaults in one line: length 15-30 s, one format (the one they name, or else 1080x1350 for the X feed). Add the usage note `/hyperframes` requires. If the user said "just make it", ask nothing.
2. **Set up and capture.** Follow `references/toolbox.md` "Setup", then capture the site into `launch-video/<site-slug>/capture-01` with the hard stops in "Capture". Work only inside `launch-video/<site-slug>/`, plus the user's motion library if they have one.
3. **Gather the material.** Look at the capture's screenshots first, then its copy, colors, fonts, logos, images and videos. Put the user's screens, recordings, results and font files in `assets/`. Read each film the user gave the way `references/examples.md` reads its three. Write a short `BRIEF.md`: the product in the site's words, the claims verbatim, colors, fonts, the logo path, what to frame out, and what you take from each film (and what you leave).
4. **Find the idea.** Write ten concepts, one line each, as different from each other and from the examples as you can make them. Build the strongest and name the runners-up in your report. If the user wants to choose, show the top three (the first two seconds, the motif, the payoff) and wait.
5. **Pick the music early.** The user's track comes first. Otherwise choose by ear from HeyGen's catalog (free sign-in) to fit the idea; describe genre, energy and tempo, never "corporate". Cut the picture to it, and add effects only where something visible happens. Never write music in code; with no source at all, deliver silent and say how to add music. Commands: `references/toolbox.md` "Sound".
6. **Build.** Use whatever serves the idea (`references/toolbox.md`): the user's motion library first if `~/astra-motion-library/LIBRARY.md` exists, HyperFrames' registry of about 450 blocks, HeyGen's motion skills, LottieFiles' motion-design, real 3D with Three.js, Lottie, and generated textures or objects. Work on stills and short draft renders until each shot holds.
7. **Watch it like a viewer.** Watch and listen to the whole render, then hold it against the bar, the examples and the user's films. Name every template smell, every defect and anything that looks copied, fix it, and render again while the budget allows. Checks: `references/finish.md`.
8. **Deliver.** Check and export the MP4 for X and report as `references/finish.md` says: the file, the project folder, the preview URL, one line per shot, the runners-up and what you would do with more time.

## Working mode

- **Time.** Plan to the budget and reserve time for rendering and watching. Finish a complete film first, then polish. If time runs short, deliver the best finished version, never a half-made one.
- **Persistent mode** (Codex model picker) is the user's choice. It suits long runs and takes steering mid-run, and it can use much more of the plan's limit. You cannot see the plan's remaining usage: say so if asked.
- **Subagents** only when the user allows them, in the words OpenAI's director used: "You can use subagents to divide and conquer. In total for all things you have <budget>." One scene per subagent, each in its own folder; the lead keeps the idea, the music, the assembly and the final watch.
- **Steering.** Take the user's notes mid-run, such as "at 0:07 the logo lands too early".

## Sources

Upstream: HeyGen HyperFrames (Apache-2.0), including its motion skills `motion-doctrine`, `cut-the-curve` and `seam-craft`; LottieFiles `motion-design` (MIT). Method: OpenAI, "What it's like to direct a launch video with GPT-6.3 Astra" (December 2026). Every command, with its upstream file and line: `docs/SOURCES.md`.
