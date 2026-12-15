# Capture deep-dive: serving, driving, fallbacks, worked examples

Read this when the capture misbehaves (black frames, unstyled page, scroll not animating, no recording file), when you need the serving detail, or to follow a worked example end to end. The happy path lives in SKILL.md and `scripts/capture-scroll.py`.

## Serving the source correctly

Three cases, in order of preference:

1. **Live production URL.** Simplest, but check for host chrome first: promo bars (GoDaddy injected a 48px top bar on live streetsofpunk.com), cookie banners, chat bubbles. Crop bars at encode time (`-c 1280:912:0:48` cut that one from a 1280x960 recording). Dismiss cookie banners in the capture script with a `page.click` before the dwell, or they sit in every frame.
2. **Local production build (Vite `dist/`).** The base-path trap: a build with `base: '/NuggetNation/'` writes absolute asset URLs like `/NuggetNation/assets/index-abc.js`. Serve `dist/` directly and every asset 404s: you get markup with no JS, no WebGL, nothing to record. Fix by recreating the base path with a symlink:

   ```bash
   mkdir -p /tmp/looproot
   ln -sfn "/path/to/project/dist" /tmp/looproot/NuggetNation
   cd /tmp/looproot && python3 -m http.server 8000
   # record http://localhost:8000/NuggetNation/
   ```

   Find the base with `grep -m1 '"base"\|base:' vite.config.*` or by reading a built asset URL in `dist/index.html`.
3. **Never the Vite source root, never the dev server if avoidable.** Serving the source root gives unstyled HTML (nothing transpiles). Dev servers leak HMR toasts and error overlays into frames. If no `dist/` exists, build one: in the session scratchpad, never inside `~/Desktop` (iCloud), then rsync back without `--delete`.

## Why the recording looks the way it does

Timeline of a `capture-scroll.py` run at defaults:

```
0s ........ goto starts, recording starts
~25s ...... goto times out (networkidle never fires on WebGL sites; expected)
+3s ....... dwell (hero/WebGL settles)
+10.5s .... 95 scroll steps x 110ms (the footage you want)
+0.8s ..... settle, then ctx.close() flushes the file
```

So a ~39s recording holds ~11s of usable motion at the tail. That is why `encode-loop.sh -T 10` (keep the last 10s) is the default, and why trimming from the head throws away the wrong end. If `goto` returns fast (a static-ish site), the tail rule still works.

## Scroll-driving decision tree

- **Default: `window.scrollTo` in ~95 small steps.** Works on native scroll, Lenis-on-native, and ScrollTrigger scrub sites, because each small step gives the smoother a nearby target to interpolate to. One big jump = the scrub snaps and the film skips.
- **Site hijacks scrollTo (some Lenis configs ignore it):** run with `--lenis` (drives `window.lenis.scrollTo(y)`). Confirm the instance name first: `page.evaluate("!!window.lenis")`. Some builds store it elsewhere (`window.__lenis`, an app namespace): grep the site's JS.
- **Pinned-canvas sites where the body barely scrolls** (one-continuous-film builds): scrollHeight may be huge or tiny. If `scrollHeight - innerHeight` is ~0 but the site clearly scrubs, drive wheel events instead:

  ```python
  for _ in range(140):
      page.mouse.wheel(0, 260)
      page.wait_for_timeout(90)
  ```

  Wheel events feed Lenis/virtual-scroll libraries directly, so this works when programmatic scrollTo does nothing.
- **Tune length to the site.** 95 steps suits a 5-8 screen site. A very long film site needs more steps or larger increments; keep step delay near 100ms so motion stays smooth on camera.

## If frames come out black or wrong

- **All black:** you are headless, or GPU flags missing. Must be `headless=False` with `--ignore-gpu-blocklist --enable-webgl --use-gl=angle --enable-gpu-rasterization`. Headed uses the real macOS GPU; there is no reliable headless WebGL on this setup.
- **Unstyled/naked HTML:** you served the Vite source root or broke the base path. Reread "Serving" above.
- **Right site, wrong build:** extract a frame and compare against the build you were asked to showcase before deploying anything. Streets of Punk scar tissue: the LIVE domain was the client's old site; OUR sellable build (REC film-slate intro, 3D RED camera hero, "Flicks" clapperboard) existed only in the local project `dist/` (vite base `/streetsofpunk/`). Recording the live domain would have shipped the wrong site to the portfolio.
- **No recording file:** the context was not closed. `ctx.close()` is what flushes the video; killing the process loses it.

## Fallback: record the screen instead of Playwright

When Playwright is unavailable or a site fights automation, screen-record a real Chrome window and feed that to `encode-loop.sh` (same encode, same rules):

```bash
ffmpeg -f avfoundation -list_devices true -i ""        # find the screen index
ffmpeg -f avfoundation -framerate 30 -i "3:none" -t 45 /tmp/screenrec.mov
```

Drive the scroll by hand, slow and steady, or via a DevTools console loop. Crop the browser chrome at encode time. QuickTime's screen recording works too. Downsides: manual timing, retina files are heavy, and you must crop precisely, so prefer Playwright.

## Worked example 1: Nugget Nation (local Vite dist)

1. Build already existed at the project's `dist/` with base `/NuggetNation/`.
2. Symlink-served as above, verified `http://localhost:8000/NuggetNation/` rendered the styled 3D site.
3. `python3 scripts/capture-scroll.py "http://localhost:8000/NuggetNation/"` (defaults).
4. `scripts/encode-loop.sh -i /tmp/looprec/<rec>.webm -o redesign-gso/assets/shots/nuggetnation -T 10`.
5. Shipped: mp4 782KB, webm 1.22MB, poster 37KB. Embedded on the `#cinematic` band with the IntersectionObserver.

## Worked example 2: Streets of Punk (wrong-source trap + black intro)

1. Phase 0 caught it: the live domain was still serving the client's OLD site. Recorded our local rebuild's `dist/` (vite base `/streetsofpunk/`), symlink-served.
2. The build opens with ~3s of black REC film-slate intro. A tail-trim alone would still open the loop mid-scroll, so the encode used an explicit start past the intro (`-s` on the usable segment) so the card loop opens on the camera-hero reveal, poster ~0.4s after.
3. An earlier live-domain capture needed `-c 1280:912:0:48` to crop the GoDaddy promo bar; the local dist capture did not.
4. Shipped: mp4 577KB, webm 751KB, poster 32KB.
5. Frames extracted and eyeballed to confirm the REC intro build (not the client's old site) before deploying.

## Deploy reminders (detail for SKILL.md Phase 4)

- rsync assets up WITHOUT `--delete`; macOS rsync 2.6.9 has no `--info=stats2`, use `--stats`.
- LiteSpeed served `.webm` as `text/plain` until `.htaccess` got the `AddType video/webm .webm` block; then `wp litespeed-purge all && wp cache flush`, and `curl -sI` on both files to confirm `video/webm` / `video/mp4` before declaring done.
