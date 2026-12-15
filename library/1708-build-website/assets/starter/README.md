# [Brand] website

A plain static site: HTML, CSS and vanilla JavaScript. No framework and nothing to install.
The only tool is a small Python script that assembles the pages.

```
build.py            assembles src/ and public/ into dist/
site.json           brand name, live URL, contact email, tagline
src/partials/       layout, header, footer, cta (shared by every page)
src/pages/          one file per page (content only)
public/assets/      css/site.css (look), css/motion.css + js/motion.js (animation), js/site.js (menu, forms)
dist/               the built site. Upload this folder to any static host.
```

## Build and preview

```bash
python3 build.py
```

```bash
python3 -m http.server 4500 --directory dist
```

Then open http://localhost:4500. Run `build.py` again after any change in `src/` or `public/`.
The build lists every `[bracketed placeholder]` still on the site.

## Animations

Every animation is switched on with a `data-` attribute in the HTML and explained in a comment
above its block in `public/assets/css/motion.css` and `public/assets/js/motion.js`.
They all stop under the visitor's reduced-motion setting, pause when off screen and can be
paused with the "Pause animations" control in the footer.

## Before going live

- Fill every `[bracketed placeholder]` (the build prints the list).
- Set `url` in `site.json` to the live domain (used for canonical links, sitemap and robots.txt).
- Connect each form: set `data-endpoint` on `<form data-lead-form>` to a form service URL.
- Add a share image (`og:image`) in `src/partials/layout.html`.
- Have legal pages reviewed by a legal adviser.
