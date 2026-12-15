# Loop / hero: site hero, landing loop, opener, sting

A 6–15 s film with no VO that plays muted, inline and forever behind or beside the page's headline. It is a background, not a story: no arc, no turn, no end card. Delivery and the seam matter more than the edit. Checked 2026-12-05; [vendor] = a browser maker's or standards body's own word, [practice] = what the measured sites do, [unverified] = not confirmed at a primary source. Already covered elsewhere, not repeated here: the format line and WCAG summary (`../craft.md` § Accessibility and formats), noise drift and the H.264 + VP9 render and "frame 1 is the finished picture" rule (`../remotion.md` § Premium techniques, § Pitfalls), the social-loop SSIM check (`../social.md` § 4).

## 1. When to use

- A site or landing-page hero background, a product-page hero, a section loop, a 2–5 s sting or opener before a talk or stream.
- Not when the viewer must learn something (Product, with VO and captions), nor for a social loop (`../social.md`). Skip the script and animatic gates (SKILL.md, "short job"); keep the brief (one line: what the page says over it), style frames and review.
- ucast.me: the landing shows the app only through the 3D auditorium animation and text, never a screenshot (owner, `../brand-ucast.md`). A loop for ucast.me is abstract (subtitles, signal, light) or a rebuilt, simplified UI in components; never a capture of the app window. Its landing today already plays a 38 s muted MP4 (`/assets/hall/video/langues-et-machines-listen-wide.mp4`) with a poster and a reduced-motion rule [observed 2026-12-05].

## 2. Motion that loops well

| Pattern | Why it loops | Watch for |
|---|---|---|
| Ambient field: gradient blobs, light, waves sampled on a circle of noise | period-based by construction | banding in dark gradients (add grain only if the budget allows) |
| Marquee: a row moving exactly one tile width per period | position at t = 1 equals t = 0 | speed = tile ÷ period; 8 s over 1920 px is 240 px/s, already brisk |
| Orbit or turntable of one object (a 3D logo, a device) | 360° per period | ease-free constant speed; one turn, not 1.1 |
| Pose → move → same pose (Apple AirPods, Cursor lockup) | ends where it began | the hold at both ends must match to the pixel |
| Montage with a hard cut back to shot 1 (Framer, Spotify) | the seam is a cut, not a loop | allowed only when every cut is a cut; never a fade to black |

Slow beats busy: motion under the headline at 10–30 % opacity, one focal area kept clear behind the text, contrast of the text ≥ 4.5:1 over the brightest frame.

## 3. Measured references (fetched with headless Chrome + CDP, files downloaded, 2026-12-05)

| Site (page) | Tech | File | Length, size | Codec, bitrate | Seam SSIM last→first (vs frame 0→1) | Text and markup |
|---|---|---|---|---|---|---|
| Apple AirPods Pro (apple.com/airpods-pro) | `<video>` | 5.8 MB | 7.5 s, 1800×1050, 30 fps | H.264 High, 6.5 Mbps, moov first | 0.999 (0.9995) seamless: returns to the start pose | h1 HTML below the video; `preload="none"`, plays when in view |
| Framer (framer.com) | `<video>` | 2.3 MB | 21.0 s, 1920×1076, 30 fps | H.264 High, 0.93 Mbps, moov first | 0.33 (0.93): hard cut, montage of rebuilt UI | video in a framed box under the h1; UI text burned in; poster JPEG; `loop muted playsinline` |
| Superhuman (superhuman.com) | `<video>` + 2D canvas | 2.2 MB | 26.6 s, 2490×1866, ~60 fps | VP9, 0.67 Mbps | 0.977 (0.9999) near: small jump | full-bleed sky, h1 HTML on top, canvas "fireflies" over the video; no poster |
| Descript (descript.com) | `<video>` | 2.4 MB | 25.5 s, 1920×1080, 30 fps | VP9 with alpha, 0.77 Mbps | 0.961 (0.995) near | transparent UI animation over the page; poster |
| Spotify Premium (spotify.com/us/premium) | `<video>` | 5.3 MB | 26.5 s, 1920×1080, 25 fps | VP9, 1.68 Mbps | 0.44 (0.89): hard cut, filmed montage | full-bleed, h1 HTML over it; poster |
| Cursor (cursor.com) | `<video>` | 46 KB | 7.9 s, 816×120 | VP9, 48 kbps | 0.998 (0.9996) seamless | logo lockup morph; poster |

- No file: Stripe (WebGL2 wave canvas 1393×761 behind the h1), Raycast (WebGL2 canvas 1200×954 behind the h1), Vercel (2D canvas 1080×720 beside the h1), Linear (product UI built in DOM/CSS, no video, no canvas). Arc's page is now "A farewell to Arc", no hero motion. No probed hero used Lottie.
- None of the files has an audio track; every MP4 has `moov` before `mdat` (faststart). Files are 0.05–5.8 MB, 2–3 MB typical at 1080p, 0.7–1.7 Mbps VP9 [practice]. The two seamless ones are short (7.5–8 s); the long ones (21–27 s) cut.
- Canvas heroes are lighter and endless but are code, not a Remotion render; a Remotion loop is the `<video>` path.

## 4. Seamless loop: tested code

Everything is a function of `phase = 2π · frame / durationInFrames`, so frame N would equal frame 0 and the last frame steps into the first like any other frame. Noise is sampled on a circle (`cos`, `sin` of the phase), never on `frame * k`; a marquee moves exactly one tile per period. Tested in Remotion 4.0.548 with `@remotion/noise` (`npx remotion add @remotion/noise`), 1920×1080, 30 fps, 240 frames:

```tsx
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { noise3D } from "@remotion/noise";
import { loadFont } from "@remotion/google-fonts/Archivo";

const { fontFamily } = loadFont("normal", { weights: ["500"], subsets: ["latin"] });
const BLOBS = [
  { color: "#2a9aa6", size: 0.9, x: 0.3, y: 0.4 },
  { color: "#4cc3cb", size: 0.55, x: 0.7, y: 0.6 },
  { color: "#22363a", size: 1.1, x: 0.5, y: 0.3 },
];
const LINES = ["The translated subtitle, on the big screen.", "A legenda traduzida, no telão.",
  "Le sous-titre traduit, sur grand écran.", "El subtítulo traducido, en la pantalla grande."];
const loopNoise = (seed: string, phase: number, r = 0.6) =>
  noise3D(seed, Math.cos(phase) * r, Math.sin(phase) * r, 0);

export const HeroLoop: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames, width, height } = useVideoConfig();
  const t = frame / durationInFrames;
  const phase = t * Math.PI * 2;
  return (
    <AbsoluteFill style={{ backgroundColor: "#080d0f", overflow: "hidden" }}>
      {BLOBS.map((b, i) => {
        const d = b.size * width;
        return (
          <div key={i} style={{
            position: "absolute", width: d, height: d, borderRadius: "50%", filter: "blur(40px)",
            left: (b.x + loopNoise(`x${i}`, phase) * 0.18) * width - d / 2,
            top: (b.y + loopNoise(`y${i}`, phase) * 0.14) * height - d / 2,
            background: `radial-gradient(circle, ${b.color} 0%, transparent 65%)`,
            opacity: 0.35 + loopNoise(`o${i}`, phase) * 0.1,
          }} />
        );
      })}
      {LINES.map((line, i) => (
        <div key={line} style={{
          position: "absolute", top: height * (0.2 + i * 0.18), display: "flex",
          translate: `${-((t + i * 0.25) % 1) * width}px 0`,
          fontFamily, fontSize: 56, color: "#8ba5a8", opacity: 0.22, whiteSpace: "nowrap",
        }}>
          {[0, 1].map((k) => <span key={k} style={{ width, flexShrink: 0 }}>{line}</span>)}
        </div>
      ))}
    </AbsoluteFill>
  );
};
```

Register it as `<Composition id="HeroLoop" component={HeroLoop} fps={30} width={1920} height={1080} durationInFrames={240} />`. Result: seam (frame 239 → 0) SSIM 0.9325, PSNR 33.65 dB; an ordinary step (frame 0 → 1) SSIM 0.9323, PSNR 33.65 dB; the seam is indistinguishable from any other frame. The text drifts slowly because it is background: the page's headline stays HTML.

Other ways to close a loop: a pose loop ends on its first pose (hold ≥ 6 frames at both ends); a scene that cannot close renders 1 s longer and crossfades its tail into its head (`ffmpeg -i in.mp4 -filter_complex "[0]trim=0:1,setpts=PTS-STARTPTS[h];[0]trim=8:9,setpts=PTS-STARTPTS[t];[t][h]xfade=fade:duration=1:offset=0[x];[0]trim=1:8,setpts=PTS-STARTPTS[b];[b][x]concat" out.mp4` for a 9 s render → 8 s loop) [practice]; tested on the 8 s render cut to a 7 s loop: seam SSIM 0.934 vs step 0.937.

**Discrete states (subtitles, cards, words).** Split the period into N equal segments (`seg = durationInFrames / N`, a whole number). Shift the clock half a segment so frame 0 is mid-hold: `shifted = (frame + seg/2) % durationInFrames; index = floor(shifted / seg); local = shifted % seg`. Never leave the slot empty: hand over in one move, old leaving and new entering together in a masked box over the last 12–16 frames of the segment (`p = interpolate(local, [seg-16, seg-2], [0,1], {easing})`, old at `translateY(-p·110 %)`, new at `(1-p)·110 %`). A follower (a phone after the screen) hands over a few frames later; shift the leader earlier rather than the follower past `seg`. Tested: 14-frame handover per 2 s segment reads well (run 03).

**Continuous ticker.** Set it in the mono face and compute the tile from the characters: `tile = text.length × fontSize × (0.6 + letterSpacingEm)` (JetBrains Mono advance 0.6 em), `white-space: pre`, 3 copies, `translate(-t·tile)`; a proportional face leaves an uneven gap at the join.

**Rings.** `p = (t·k + i/n) % 1`, radius from p, opacity `sin(πp)` so each ring is invisible at its wrap; k whole cycles per loop; tie the rings to the state changes (one ring per new language) so they move for a reason.

A label that names the state (a language code) moves in the same masked box as its line, never switching before the old line has left.

## 5. Web delivery: a near-lossless master, web encodes from it

```bash
npx remotion render HeroLoop out/master.mp4 --crf=12 --image-format=png --pixel-format=yuv420p --color-space=bt709 --muted
ffmpeg -i out/master.mp4 -an -c:v libsvtav1 -crf 40 -preset 6 -pix_fmt yuv420p -movflags +faststart out/hero-av1.mp4
ffmpeg -i out/master.mp4 -an -c:v libvpx-vp9 -crf 38 -b:v 0 -row-mt 1 -deadline good -cpu-used 2 out/hero.webm
ffmpeg -i out/master.mp4 -an -c:v libx264 -crf 28 -preset slow -pix_fmt yuv420p -movflags +faststart out/hero.mp4
ffmpeg -i out/master.mp4 -frames:v 1 -q:v 4 out/poster.jpg    # or cwebp -q 70 for a 12 KB WebP
```

Measured on the 8 s test loop: AV1 164 KB (SSIM 0.997 vs master), VP9 154 KB (0.985), H.264 1080p 796 KB (0.996), H.264 720p (`-vf scale=1280:-2`) 351 KB, poster 32 KB JPEG / 12 KB WebP. H.264 needs ~5× the bytes of VP9/AV1 for soft gradients. web.dev's GIF-to-video guide uses CRF 25 (x264) and CRF 41 (VP9) as starting points (web.dev/articles/replace-gifs-with-videos) [vendor]. Budgets [practice]: ≤ 1 MB for the source a phone loads, ≤ 2.5 MB desktop at 1080p, 6–10 s. The measured heroes sit at 2–6 MB; seamless ones are short. LCP counts a `<video>` at "the poster image load time or first frame presentation time, whichever is earlier", and good LCP is ≤ 2.5 s (web.dev/articles/lcp) [vendor]: the poster is the LCP element, so make it small, the same picture as frame 0, and preload it if the video is above the fold.

```html
<video class="hero" muted loop playsinline preload="none" poster="/hero/poster.webp"
       aria-hidden="true" width="1920" height="1080">
  <source src="/hero/hero-av1.mp4" type='video/mp4; codecs="av01.0.08M.08"'>
  <source src="/hero/hero.webm" type='video/webm; codecs="vp9"'>
  <source src="/hero/hero.mp4" type="video/mp4">
</video>
<button class="hero-toggle">Pause background</button>
<script>
  const v = document.querySelector(".hero"), b = document.querySelector(".hero-toggle");
  const show = () => { b.textContent = v.paused ? "Play background" : "Pause background"; };
  v.onplay = v.onpause = show; show();
  if (!matchMedia("(prefers-reduced-motion: reduce)").matches) v.play().catch(() => {});
  b.onclick = () => (v.paused ? v.play() : v.pause());
</script>
```

- No `autoplay` attribute: the script starts it only without reduced motion, so the reduced-motion and no-JS user sees the poster. `muted` is what lets it start: "Muted autoplay is always allowed" in Chrome (developer.chrome.com/blog/autoplay) [vendor]; iOS allows muted or audio-less `<video>` to autoplay, plays it only when visible, pauses it offscreen, and needs `playsinline` or the iPhone goes fullscreen (webkit.org/blog/6784, 25 Jul 2016) [vendor]. iOS Low Power Mode blocks autoplay [unverified]: the poster must stand alone.
- Order AV1 → VP9 → H.264; a browser skips a `<source>` whose `type` it cannot play (MDN `<source>`) [vendor]. Safari plays AV1 only on hardware decoders, e.g. iPhone 15 Pro (webkit.org/blog/14445, Safari 17) [vendor], so H.264 stays as the last source. `media` on `<video><source>` for a phone-size file is in MDN but cross-browser support is [unverified]; serve 720p by JS if needed.
- No audio track (`-an`, `--muted`): it wastes bytes, and iOS autoplays a video with no audio track even before `muted` is applied (webkit.org/blog/6784) [vendor]. The text is HTML over the video, never burned in (SEO, translation, crispness). Alpha video needs VP9 alpha (Chrome, Firefox) plus HEVC alpha for Safari [unverified]; prefer no alpha.

- **Phones:** the page crops a 16:9 hero with `object-fit: cover` to about a third of its width at 390×844. Ship a 4:5 or 9:16 version for small screens (`<source media=…>` or JS), or show only the poster there; never let burned-in text or the subject fall outside the crop.

## 6. Accessibility

- WCAG 2.2.2 (A): moving content that starts automatically, lasts > 5 s and sits beside other content needs "a mechanism for the user to pause, stop, or hide it"; there is no decorative exemption (w3.org/WAI/WCAG22/Understanding/pause-stop-hide) [vendor]. Every hero loop gets a visible pause button (≥ 44 px, keyboard reachable). A sting ≤ 5 s that stops needs none.
- WCAG 2.3.1 (A): nothing flashes more than 3 times in any second, unless below the general and red flash thresholds (a flash is a ≥ 10 % luminance swing with the darker state below 0.80) (w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold) [vendor]. No strobes, no saturated red pulses.
- `prefers-reduced-motion: reduce`: show the poster, do not play. 6 of the 10 sites in § 3 ship a reduced-motion CSS rule; Stripe, Framer, Superhuman and Spotify do not [observed]. `aria-hidden="true"` on a purely decorative video; if it carries meaning, the HTML around it says the same thing.

## 7. Never do, and review checks

Run `sh scripts/check-mp4.sh out/hero.mp4 --loop` (a loop has no end hold); deliver with `sh scripts/deliver.sh out/raw.mp4 out/hero.mp4 --loop`, which skips check-storyboard and arc-check.
Phone crop: compute the 390×844 cover crop (`ffmpeg -i out/hero.mp4 -vf "crop=ih*390/844:ih,scale=390:-2" -frames:v 1 mobile.png` on the busiest frame) and look at it; burned-in text cut by the crop or a lost subject is a P1.
Headline over the loop: a headless browser screenshot of a looping `<video>` hangs, so mock the page in Remotion: a `HeroPreview` composition renders `<HeroLoop />` plus the h1 and subline as absolutely positioned divs at their CSS sizes; `npx remotion still HeroPreview out/page-mock.png --frame=<busiest>`. Measure the brightest pixel in the headline zone over every frame: `ffmpeg -i out/master.mp4 -vf "crop=<w>:<h>:<x>:<y>,signalstats,metadata=print:key=lavfi.signalstats.YMAX" -f null - 2>&1 | grep -o 'YMAX=[0-9]*' | sort -t= -k2 -n | tail -1` (Y ≤ 70 in limited range keeps a near-white headline above 9:1).
Tail/head strip: `ffmpeg -i out/master.mp4 -vf "select='gte(n\,N-6)',tile=6x1" -frames:v 1 tail.png`, the same with `lt(n\,6)` for head.png, then `ffmpeg -i tail.png -i head.png -filter_complex vstack seam-strip.png`.


Never: a VO or a sound the page relies on; the headline or the CTA burned into the video (rebuilt UI text is fine); a fade to black at the seam; a loop that visibly jumps (seam SSIM well below the frame step); `Math.random()` or noise on `frame * k` in a loop (no period); motion under the headline's letters; a flash > 3/s; a file > 2.5 MB at 1080p; autoplay without `muted` and `playsinline`; a loop with no pause control; for ucast.me, a screenshot or capture of the app.

Review (`../review.md` plus):

```bash
f=out/hero.mp4; n=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $f)
ffmpeg -v error -y -i $f -vf "select='eq(n\,0)+eq(n\,1)+eq(n\,$((n-1)))'" -fps_mode passthrough /tmp/seam%d.png
ssim(){ ffmpeg -i $1 -i $2 -lavfi ssim -f null - 2>&1 | grep -o 'All:[0-9.]*'; }
echo "seam $(ssim /tmp/seam3.png /tmp/seam1.png)  step $(ssim /tmp/seam1.png /tmp/seam2.png)"   # seam ≥ step − 0.01
ffprobe -v error -show_entries stream=codec_type -of csv=p=0 $f      # only "video"
ffprobe -v trace $f 2>&1 | grep -oE "type:'(moov|mdat)'" | head -1   # moov = faststart
```

- Watch it loop 3 times at 1× in a browser `<video loop>`; the eye catches a seam the metric passes. Poster = frame 0, ≤ 50 KB; the headline over the brightest frame has ≥ 4.5:1 contrast; sizes of every source listed in the report; reduced motion and the pause button tried by hand.
