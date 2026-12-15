# Contributing

Thanks for considering a contribution. This project is intentionally small —
the core is a ~70-line `record.mjs` plus a couple of templates.

## Ways to help

- **New examples.** Drop a self-contained project under `examples/` that shows
  off a pattern people will reuse (e.g. a map animation, a receipt mockup, a
  stock ticker). Include a short `README.md` in the example folder.
- **Bug fixes and docs.** PRs welcome. Smaller is better.
- **New presets in `overlay_slogan.py`.** If you've tuned a font / color / layout
  combo that works well for a common use case, add a new `make_*_png` function
  and wire it up via `--style`.

## Ground rules

- **No real brands, clients, or proprietary assets.** Use placeholder names
  (`Alice` / `Bob` / `Acme Corp`) and public-domain or self-authored assets.
- **Stay on the stack.** Playwright + ffmpeg + Pillow. No extra video editors,
  no frameworks, no build steps. The value of this project is that it's tiny
  and runs locally.
- **Each example must be self-contained.** `cd examples/my-example && npm install
  && node record.mjs` should produce a working MP4 with no other setup.

## PR checklist

- [ ] `node record.mjs` runs cleanly and produces a playable MP4
- [ ] No binary blobs checked in except fonts / icons you authored or have
      rights to
- [ ] Example folder has a `README.md` describing what it does and the
      dimensions / duration
- [ ] `.gitignore` covers `node_modules/`, `out/`, `*.webm`

## Code style

Match what's already there. Short comments, English, no semicolon wars. If you
touch `record.mjs`, keep it dependency-free beyond `playwright`.
