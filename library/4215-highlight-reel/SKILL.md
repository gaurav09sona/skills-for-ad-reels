---
name: highlight-reel
description: "Capture a finished scroll/WebGL/cinematic site as a short autoplay loop video for a portfolio card, then encode and embed it. Use when the user says loop video, portfolio card video, capture the site as a video, record the scroll animation, autoplay preview, showreel card, add it to the cinematic band, or when a depth-charge or one-take build reaches its ship step and needs the loop captured. Pipeline: scripted-scroll drive in headed Chromium (WebGL is black in headless), Playwright recording, ffmpeg encode to a silent yuv420p faststart mp4 plus webm plus poster near 1MB, the autoplay muted loop playsinline embed with IntersectionObserver, LiteSpeed webm MIME fix, live verify. NOT for building the site itself: depth-charge owns 3D-hero landing pages, one-take owns one-continuous-film sites. Video ads go to ugc-ad-pipeline, raw AI video to higgsfield-generate."
---

# Loop Video Capture

Turn a finished scroll/WebGL site into a 6-12s silent autoplay loop for a portfolio card. Screenshots undersell cinematic work; a sub-1MB muted loop shows the actual motion, autoplays everywhere without a tap, and costs almost no bandwidth. This is a shipped play from a live agency portfolio's cinematic band.

Boundary recap: depth-charge and one-take BUILD the sites and their ship steps say "capture a loop for the portfolio". That capture is this skill. It works on any client site.

Deliverable per site: `<name>.mp4` + `<name>.webm` + `<name>-poster.jpg` in the portfolio site's assets, plus the embed markup, verified playing live.

## Phase 0: confirm the RIGHT source build

The single most expensive mistake is recording the wrong site. Live streetsofpunk.com is the client's OLD site; the cinematic build we sell ("More Than a Videographer", REC film-slate intro, 3D RED camera hero) lives locally in that project's `dist/`. Before recording anything:

1. Decide the source: live URL, or a local production build. Never a dev server if a `dist/` exists (dev overlays and HMR toasts leak into frames).
2. Open it and eyeball 2-3 distinctive elements against what you are supposed to showcase. If any doubt, extract a frame later and compare again before deploying.
3. Serving a local Vite `dist/` has a base-path trap: a build with `base: '/NuggetNation/'` requests `/NuggetNation/assets/...`, which 404s if you serve `dist/` directly, and serving the Vite *source* root gives unstyled HTML (JS never transpiles). Fix with the symlink trick:

```bash
mkdir -p /tmp/looproot && ln -sfn /path/to/project/dist /tmp/looproot/NuggetNation
cd /tmp/looproot && python3 -m http.server 8000
# record http://localhost:8000/NuggetNation/
```

4. If the project needs a rebuild first: never `npm install`/build inside `~/Desktop` (iCloud corrupts and hangs node_modules). Build in the session scratchpad, then rsync the dist back WITHOUT `--delete` (macOS ships rsync 2.6.9: use `--stats`, there is no `--info=stats2`).

## Phase 1: DRIVE + CAPTURE (one recording pass)

Run the bundled recorder:

```bash
python3 scripts/capture-scroll.py "http://localhost:8000/NuggetNation/" --outdir /tmp/looprec
```

What it encodes, and why each part matters:

- **Headed Chromium, GPU flags.** WebGL renders BLACK in headless (no GPU). Launch `headless=False` with `--ignore-gpu-blocklist --enable-webgl --use-gl=angle --enable-gpu-rasterization` so the real macOS GPU renders. Do not fight headless; you will waste an hour on black frames.
- **Scripted scroll: ~95 small `window.scrollTo` steps at ~110ms** (about 10.5s of motion). Small steps are the point: Lenis and ScrollTrigger-scrub sites interpolate toward the target, so one instant jump snaps or skips the whole animation. Small increments let the smoother catch up and the recording reads like a confident human scroll. If the site hijacks native scroll entirely, pass `--lenis` (drives `window.lenis.scrollTo`) or fall back to wheel events (see references).
- **Playwright context recording** via `record_video_dir` + `record_video_size` (1280x960 default, bigger than the 720 output so the encode downsamples, never upsamples). `ctx.close()` is what flushes the video file.
- **`networkidle` never fires on WebGL sites** (they hold sockets open), so `goto` times out at the limit. That is expected and harmless: recording is already rolling. Consequence: the recording = timeout wait + dwell + scroll, so **the motion you want is at the END. Trim from the tail, never the head.**

## Phase 2: ENCODE

Run the bundled encoder (it has dependency checks, budget warnings, and prints eyeball frames):

```bash
scripts/encode-loop.sh -i /tmp/looprec/<recording>.webm -o assets/shots/nuggetnation -T 10
```

- `-T 10` keeps the LAST 10 seconds (the tail-trim rule above). Target loop length 6-12s: under 6s the loop feels like a GIF tic, over 12s the file blows the budget and nobody watches a card that long.
- The recipe inside: mp4 `libx264 -crf 28 -pix_fmt yuv420p -movflags +faststart -an`, webm `libvpx-vp9 -crf 35 -b:v 0 -an`, both `scale=720:-2`, poster jpg ~0.4s after loop start. Why each flag: `-an` strips audio (an audio track can silently kill autoplay), `yuv420p` is the only pixel format Safari/iOS reliably decode, `+faststart` moves the moov atom up front so playback starts before the file finishes downloading, 720w is plenty for a card and keeps mp4s near 0.6-0.8MB (the shipped cards).
- Recording a LIVE site with a hosting promo bar (live streetsofpunk.com had a GoDaddy top bar): crop it BEFORE scaling with `-c 1280:912:0:48`.
- Site opens on a black or slow intro (Streets of Punk's ~3s REC slate): use `-s <sec>` instead of `-T` so the loop opens on the reveal, and the poster lands after it.

## Phase 3: EMBED

The exact shipped markup (webm first, mp4 fallback, poster always):

```html
<video data-cine muted loop playsinline preload="metadata" poster="assets/shots/nuggetnation-poster.jpg">
  <source src="assets/shots/nuggetnation.webm" type="video/webm">
  <source src="assets/shots/nuggetnation.mp4" type="video/mp4">
</video>
```

Every attribute is load-bearing: `muted` is what makes autoplay legal, `playsinline` stops iOS going fullscreen, `preload="metadata"` avoids downloading off-screen videos, `poster` paints instantly and covers the metadata gap.

Play policy, two cases:

- **A grid or band of several videos** (like the homepage `#cinematic` band): do NOT put `autoplay` on the tag. Use an IntersectionObserver so each video plays only while ~25% visible (saves CPU, battery, data), with an autoplay fallback for old browsers:

```html
<script>
var cines=document.querySelectorAll('video[data-cine]');
if(cines.length){
  if('IntersectionObserver' in window){
    var vio=new IntersectionObserver(function(ents){ents.forEach(function(en){
      var v=en.target;
      if(en.isIntersecting){var pr=v.play();if(pr&&pr.catch)pr.catch(function(){});}
      else{v.pause();}
    });},{threshold:0.25});
    cines.forEach(function(v){vio.observe(v);});
  } else { cines.forEach(function(v){v.setAttribute('autoplay','');v.play&&v.play();}); }
}
</script>
```

- **One or two videos on a page** (like `/work/`): skip the observer, just add the `autoplay` attribute to the tag.

If you also write card copy around the video: no em dashes anywhere in it (house rule), restructure with commas, periods, colons.

## Phase 4: DEPLOY + the LiteSpeed webm trap

1. Upload assets with rsync, no `--delete` (server dirs hold files that are not in your local tree).
2. **LiteSpeed/Apache hosts often serve `.webm` as `text/plain`, which silently breaks playback** (browser skips to mp4 at best, black card at worst). Add to `.htaccess`:

```apache
<IfModule mod_mime.c>
  AddType video/webm .webm
  AddType video/mp4 .mp4
</IfModule>
```

3. On a LiteSpeed + WordPress host, flush caches or the old MIME sticks: `wp litespeed-purge all && wp cache flush`.

## Phase 5: VERIFY (eyes on, before declaring done)

Run every check with real tools; do not eyeball-skip. This is a visual deliverable, so the check IS looking at it.

1. **Probe the files**: `encode-loop.sh` already warns, but confirm: mp4 is h264 + `yuv420p`, zero audio streams, duration 6-12s, sizes near budget (shipped: mp4 0.6-0.8MB, webm 0.7-1.3MB, poster 30-40KB).
2. **Read the eyeball frames** the encoder printed (4 stills across the loop): right build, right moment, no black frames, no promo bar, no dev overlay. This catches the wrong-source mistake before it goes live.
3. **Loop seam**: compare frame 0 and the last frame. A scroll loop restarts as a cut, that is fine, but both endpoints must be calm, composed frames (no mid-transition smear). If the seam glitches, shift `-s`/`-T` a second and re-encode.
4. **Play it in a real tab**: serve the portfolio page locally, open it, confirm the video autoplays muted, loops, and (if using the observer) pauses when scrolled away. Preview tools or a real browser, not assumptions.
5. **Live content-type** (after deploy): `curl -sI https://site/assets/shots/name.webm | grep -i content-type` must say `video/webm` (and mp4 `video/mp4`). If it says `text/plain`, redo Phase 4 step 2-3.
6. **Maker is not checker**: have a fresh-context agent (or the user) look at the live card and grade "would this make you click?". You graded your own crop and seam; a fresh eye catches what you normalized.

## Worked example: a live portfolio's cinematic band

Two cards, live on the portfolio homepage (video markup ~line 432, observer script ~line 722):

| file | size | notes |
|---|---|---|
| nuggetnation.mp4 | 782KB | local Vite dist, symlink-served, base `/NuggetNation/` |
| nuggetnation.webm | 1.22MB | vp9 sometimes beats mp4, sometimes not; ship both |
| streetsofpunk.mp4 | 577KB | OUR local dist (live domain = client's old site), `-ss 3.0` past the REC intro |
| streetsofpunk.webm | 751KB | live-capture variant needed `crop=1280:912:0:48` for the GoDaddy bar |
| both posters | 32-38KB | ~0.4s after loop start |

## Files in this skill

- `scripts/capture-scroll.py`: the DRIVE+CAPTURE recorder (Playwright, headed, scripted scroll). Run it for Phase 1.
- `scripts/encode-loop.sh`: the ENCODE step with dependency checks, tail-trim, budget warnings, eyeball frames, and a ready-to-paste embed tag. Run it for Phase 2.
- `references/capture-playwright.md`: read when the capture misbehaves (black frames, unstyled page, scroll not animating, no recording file), when you need the serving/symlink detail, wheel-event and screen-record fallbacks, or the two worked examples end to end.
