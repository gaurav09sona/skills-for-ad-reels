// M1 stage E — the narrated final: manifest + EDL + audio plan -> one render
// per declared output, mastered to the declared loudness target and QC'd by
// stage D. Everything product-specific arrives as config; nothing about any
// one project lives in this file.
//
// What it encodes, all of it measured on the engine parity build:
//   - audio is native to the engine (<audio class="clip">) and sample-accurate;
//   - element volume is clamped to [0,1], so a music gain > 1 is applied by
//     pre-amplifying the asset with ffmpeg and scaling the envelope down;
//   - ducking is a GSAP-driven volume envelope, computed here as piecewise
//     linear breakpoints from the plan's duck shape;
//   - loudness mastering stays a one-line ffmpeg post-step;
//   - fonts are the reproducibility long pole: pin file + optical size +
//     tracking, never a bare family name;
//   - GSAP and font files are vendored so a render needs no network.
//
// Usage:  node scripts/render-final.mjs --manifest <m.yaml> --edl <e.yaml>
//                --output-id <id[,id...]> --out <dir> [--audio-plan <a.yaml>] ...
// Exit:   0 = every output rendered and QC-passed, 1 = failure, 2 = usage.
import { mkdirSync, writeFileSync, copyFileSync, existsSync } from 'node:fs';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';
import {
  captionFor, loadValidated, brandColors, brandFonts, cssFamily,
  maskRegionsFor, maskMarkup, maskStyleCss, rgba, NEUTRAL_BRAND, normaliseFont,
  edlSemanticProblems, unplacedMaskProblems,
} from './contracts.mjs';
import { md5OfFile, probeMedia } from './probe-media.mjs';
import { extractClips } from './edl-tools.mjs';
import { qcCheck } from './qc-video.mjs';

const execFileP = promisify(execFile);
const root = path.dirname(path.dirname(fileURLToPath(import.meta.url)));

const ENGINE = 'hyperframes@0.7.107'; // pinned: the validated engine version
const DESIGN_WIDTH = 1080; // px sizes below are authored against this width and scale
const DUCK_DEFAULTS = { lead_in_s: 0.5, attack_s: 0.2, release_lead_s: 0.1, release_s: 0.6 };
const EDGE_DEFAULTS = { in_s: 0.8, out_s: 2.0 };
const ENVELOPE_STEP_S = 0.02; // finer than the engine's 30 Hz volume sampling
const ENVELOPE_EPSILON = 0.004; // Douglas-Peucker tolerance in linear gain
// The slow drift zoom every scene's footage gets — the standard hybrid
// treatment (references/editorial-grammars.md). Applied to the container the
// masks share, so cover and content move together.
const DRIFT_ZOOM = { scale_from: 1.0, scale_to: 1.035 };

const HELP = `render-final — manifest + EDL + audio plan -> mastered, QC'd outputs

Usage:
  node scripts/render-final.mjs --manifest <manifest.yaml> --edl <edl.yaml>
                                --output-id <id[,id,...]> --out <dir>
                                [--audio-plan <audio-plan.yaml>] [--source <path>]
                                [--caption-lang <tag>] [--open-card-s <s>] [--close-card-s <s>]
                                [--no-render] [--keep-raw] [--json]

Renders one file per --output-id, each at that output's own geometry: opening
card, one scene per EDL clip (footage in a brand-radius card sized to the
FOOTAGE aspect — never a recrop — with its caption
pill and any mask regions the EDL declares, both inside the same transform
container so the drift zoom cannot expose masked content), closing card.
Narration and the ducked music bed come from the audio plan; the mix is
mastered to the plan's loudness target with ffmpeg loudnorm and then checked
by qc-video.

  --audio-plan    required unless the output declares audio: silent. The plan
                  must supply exactly the stems the policy names.
  --source        recording path override (example manifests carry sanitized
                  paths); the MD5 must still match the EDL's binding hash.
  --caption-lang  BCP-47 tag selecting from per-language caption maps.
  --open-card-s / --close-card-s / --close-sub
                  OVERRIDES for the EDL's bookends field (open_s, close_s,
                  closing_line), which is the reviewed home for bookend timing
                  and the closing card's sub line — a standard configuration
                  renders with no flags at all (durations default 2.5/2.0 when
                  neither speaks; the closing line defaults to nothing: the
                  card then carries only product name + value proposition).
                  Cards + clips must sum to the output's declared
                  duration_seconds — a mismatch is an error, not a silent trim.
  --no-render     stop after writing the composition.

Refusals, stated up front: story.style other than hybrid (the only grammar
this script implements) and outputs[].subtitles other than none (subtitle
rendering is not implemented in M1) are errors, never silent downgrades.
  --keep-raw      keep the pre-master render next to the mastered file.

Writes <out>/<output-id>/ with composition/, renders/, qc-report.json, and
final-report.json (binding hashes, timeline, envelope, mask coverage, QC).

Exit codes: 0 rendered + QC passed, 1 failure or QC FAIL, 2 usage.`;

const fail = (msg, code = 1) => { console.error(`render-final: ${msg}`); process.exit(code); };

const parseArgs = (argv) => {
  const args = {};
  for (let i = 0; i < argv.length; i += 1) {
    const a = argv[i];
    if (!a.startsWith('--')) fail(`unexpected argument "${a}"`, 2);
    const key = a.slice(2);
    if (['json', 'help', 'no-render', 'keep-raw'].includes(key)) { args[key] = true; continue; }
    const val = argv[i + 1];
    if (val === undefined || val.startsWith('--')) fail(`--${key} needs a value`, 2);
    args[key] = val;
    i += 1;
  }
  return args;
};

const loadContract = (schemaFile, docPath) => {
  try {
    return loadValidated(schemaFile, docPath);
  } catch (err) {
    return fail(err.message);
  }
};

const r3 = (n) => Math.round(n * 1000) / 1000;
const even = (n) => { const v = Math.round(n); return v % 2 === 0 ? v : v + 1; };
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

const ffmpeg = async (fargs) => {
  try {
    await execFileP('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-nostdin', '-y', ...fargs], { maxBuffer: 32 * 1024 * 1024 });
  } catch (err) {
    throw new Error(`ffmpeg failed: ${String(err.stderr || err.message).slice(-1500)}`);
  }
};

// ------------------------------------------------------------ typography --
// Per-style CSS: optical size follows the element's own px size when the role
// asks for "size" (what CoreText does implicitly and webfonts do not).
const fontStyle = (font, px) => {
  const bits = [`font-family: ${cssFamily(font.family, 'sans-serif')}`, `font-size: ${px}px`];
  if (font.opsz !== null) bits.push(`font-variation-settings: "opsz" ${font.opsz === 'size' ? px : font.opsz}`);
  if (font.letter_spacing_em !== null) bits.push(`letter-spacing: ${r3(font.letter_spacing_em * px)}px`);
  return bits.join('; ');
};

// ---------------------------------------------------------------- audio ---
// The duck envelope: 1 = music at full `gain`, 0 = music at `duck_gain`.
// Mirrors the shape the Route mix used (lead-in / attack / release-lead /
// release around every narration segment), combined with min() so overlapping
// segments never un-duck between them, times an edge fade at both ends.
export const buildEnvelope = ({ segments, total, duck, edge, gain, duckGain, preamp }) => {
  const shaped = segments.map((s) => ({
    a: s.start_s - duck.lead_in_s,
    b: s.start_s + duck.attack_s,
    c: s.end_s - duck.release_lead_s,
    d: s.end_s + duck.release_s,
  }));
  const at = (t) => {
    const fadeIn = edge.in_s > 0 ? Math.min(1, Math.max(0, t / edge.in_s)) : 1;
    const fadeOut = edge.out_s > 0 ? Math.min(1, Math.max(0, (total - t) / edge.out_s)) : 1;
    let outside = 1;
    for (const s of shaped) {
      let e = 1;
      if (t <= s.a || t >= s.d) e = 1;
      else if (t < s.b) e = s.b > s.a ? 1 - (t - s.a) / (s.b - s.a) : 0;
      else if (t <= s.c) e = 0;
      else e = s.d > s.c ? (t - s.c) / (s.d - s.c) : 1;
      outside = Math.min(outside, e);
    }
    const level = fadeIn * fadeOut * (duckGain + (gain - duckGain) * outside);
    return Math.min(1, level / preamp);
  };

  // Sample densely, then simplify: min() crossings between two segments are
  // corners that no breakpoint set derived from the segments alone contains.
  const points = [];
  for (let t = 0; t < total; t = r3(t + ENVELOPE_STEP_S)) points.push([r3(t), at(t)]);
  points.push([r3(total), at(total)]);
  return simplify(points, ENVELOPE_EPSILON);
};

// Douglas-Peucker over (t, level) — the same simplification the engine applies
// to sampled volume automation.
const simplify = (points, epsilon) => {
  if (points.length < 3) return points;
  const [x0, y0] = points[0];
  const [x1, y1] = points.at(-1);
  const dx = x1 - x0;
  const dy = y1 - y0;
  const norm = Math.hypot(dx, dy) || 1;
  let maxDist = 0;
  let index = 0;
  for (let i = 1; i < points.length - 1; i += 1) {
    const [x, y] = points[i];
    const dist = Math.abs(dy * x - dx * y + x1 * y0 - y1 * x0) / norm;
    if (dist > maxDist) { maxDist = dist; index = i; }
  }
  if (maxDist <= epsilon) return [points[0], points.at(-1)];
  return [
    ...simplify(points.slice(0, index + 1), epsilon),
    ...simplify(points.slice(index), epsilon).slice(1),
  ];
};

// ---------------------------------------------------------- composition ---
const composition = ({ output, brand, colors, fonts, scenes, cards, audio, cardW, cardH, total }) => {
  const W = output.width;
  const H = output.height;
  const u = W / DESIGN_WIDTH; // px sizes are authored at 1080 wide
  const px = (n) => r3(n * u);
  const { ink, paper, accent } = colors;
  const display = fonts.display ?? fonts.sans;
  const sans = fonts.sans ?? fonts.display;
  const mono = fonts.mono ?? sans;
  const radius = px(brand.radii?.footage_card ?? 28);

  const faces = Object.values(fonts)
    .filter((f, i, all) => f.file && all.findIndex((g) => g.family === f.family) === i)
    .map((f) => `      @font-face { font-family: ${JSON.stringify(f.family)}; src: url("./assets/fonts/${path.basename(f.file)}"); }`)
    .join('\n');

  // One stem, one lane: music on track 0, narration on track 3 (video scenes
  // hold 1 and 2). The engine's own lint flags overlapping <audio> clips on a
  // shared track — music under narration is exactly that overlap.
  const audioHtml = [
    audio.music ? `      <audio id="music" class="clip" src="./assets/${audio.music.file}" data-start="${audio.music.start_s}" data-duration="${audio.music.duration_s}" data-track-index="0" data-volume="1"></audio>` : '',
    ...audio.narration.map((n) => `      <audio id="${n.dom_id}" class="clip" src="./assets/narration/${n.file}" data-start="${n.start_s}" data-duration="${n.duration_s}" data-track-index="3" data-volume="1"></audio>`),
  ].filter(Boolean).join('\n');

  const sceneHtml = scenes.map((s) => `
      <!-- ${s.order} · ${esc(s.id)}: ${s.start}-${s.end} s -->
      <div id="s${s.n}" class="clip scene" data-start="${s.start}" data-duration="${s.duration}" data-track-index="1">
        <div class="stage">
          <div class="card" id="card${s.n}">
            <div class="zoomwrap" id="zoom${s.n}">
              <video id="v${s.n}" class="clip" src="./assets/${s.file}" data-start="${s.start}" data-duration="${s.duration}" data-track-index="2" muted playsinline></video>${s.masks.length ? `
              ${maskMarkup(s.masks, `m${s.n}`)}` : ''}
            </div>
          </div>${s.caption === null ? '' : `
          <div class="capwrap"><div class="cap anim" id="cap${s.n}"><span>${esc(s.caption)}</span></div></div>`}
        </div>
      </div>`).join('\n');

  return `<!doctype html>
<html lang="${cards.lang}">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=${W}, height=${H}" />
    <script src="./assets/vendor/gsap.min.js"></script>
    <style>
${faces}
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { width: ${W}px; height: ${H}px; overflow: hidden; background: ${ink}; }

      .scene { position: absolute; inset: 0; width: ${W}px; height: ${H}px; overflow: hidden; background: ${paper}; }
      .stage { position: absolute; inset: 0; display: flex; flex-direction: column;
               align-items: center; justify-content: center; gap: ${px(28)}px; }

      .card { position: relative; width: ${cardW}px; height: ${cardH}px;
              border-radius: ${radius}px; overflow: hidden; background: #000;
              box-shadow: 0 ${px(18)}px ${px(48)}px ${rgba(ink, 0.18)}; }
      /* Footage and its privacy masks share this container: the drift zoom
         scales the CONTAINER, so cover and content always move together —
         a mask outside it would sit still while the footage drifts and
         expose exactly what it must hide. */
      .zoomwrap { position: absolute; inset: 0; }
      .zoomwrap video { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }

      ${maskStyleCss({ ink, radiusPx: px(8), blurPx: px(22) })}

      .capwrap { display: flex; justify-content: center; width: 100%; }
      .cap { display: inline-flex; align-items: center; background: ${rgba(ink, 0.92)};
             border: 1px solid ${rgba('#ffffff', 0.14)}; border-radius: 999px;
             padding: ${px(16)}px ${px(32)}px; max-width: ${px(940)}px; }
      .cap span { ${fontStyle(sans, px(28))}; font-weight: 600; color: #fff; }

      .cardbg { position: absolute; inset: 0; width: ${W}px; height: ${H}px; background: ${ink};
                display: flex; flex-direction: column; justify-content: center; padding: ${px(96)}px; }
      .wordmark { height: ${px(46)}px; width: auto; margin-bottom: ${px(56)}px; }
      .kicker { ${fontStyle(mono, px(22))}; color: ${accent}; letter-spacing: ${px(3)}px; text-transform: uppercase; }
      .headline { ${fontStyle(display, px(76))}; color: #fff; line-height: 1.08; margin-top: ${px(28)}px; }
      .sub { ${fontStyle(sans, px(30))}; color: #c9d5dd; line-height: 1.4; margin-top: ${px(34)}px; max-width: ${px(860)}px; }
      .rule { height: 2px; width: ${px(760)}px; margin-top: ${px(46)}px;
              background: linear-gradient(90deg, ${accent}, ${rgba('#ffffff', 0.05)}); transform-origin: left center; }
      .anim { opacity: 0; transform: translateY(${px(18)}px); }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="${total}"
         data-fps="${output.fps}" data-width="${W}" data-height="${H}">

${audioHtml ? `      <!-- audio: music lane 0, narration lane 3 (one stem per lane) -->\n${audioHtml}\n` : ''}
      <!-- opening card: 0-${cards.open_s} -->
      <div id="open" class="clip cardbg" data-start="0" data-duration="${cards.open_s}" data-track-index="1">
${cards.wordmark ? `        <img id="open-mark" class="wordmark anim" src="./assets/${cards.wordmark}" alt="" />` : ''}
        <div id="open-kicker" class="kicker anim">${esc(cards.open_kicker)}</div>
        <div id="open-title" class="headline anim">${esc(cards.open_title)}</div>
        <div id="open-rule" class="rule"></div>
        <div id="open-sub" class="sub anim">${esc(cards.open_sub)}</div>
      </div>
${sceneHtml}

      <!-- closing card: ${r3(total - cards.close_s)}-${total} -->
      <div id="close" class="clip cardbg" data-start="${r3(total - cards.close_s)}" data-duration="${cards.close_s}" data-track-index="1">
${cards.wordmark ? `        <img id="close-mark" class="wordmark anim" src="./assets/${cards.wordmark}" alt="" />` : ''}
        <div id="close-kicker" class="kicker anim">${esc(cards.close_kicker)}</div>
        <div id="close-title" class="headline anim">${esc(cards.close_title)}</div>
        <div id="close-rule" class="rule"></div>
        <div id="close-sub" class="sub anim">${esc(cards.close_sub)}</div>
      </div>
    </div>

    <script>
      window.__timelines = window.__timelines || {};
      const tl = gsap.timeline({ paused: true });
      // Entrances are .to() from CSS-authored hidden states: seek-based
      // multi-worker capture reproduces them exactly (parity build Q4/Q6).
      const rise = (sel, at, d) => { if (document.querySelector(sel)) tl.to(sel, { opacity: 1, y: 0, duration: d ?? 0.55, ease: "power3.out" }, at); };
      const CLOSE_AT = ${r3(total - cards.close_s)};

      rise("#open-mark", 0.1);
      rise("#open-kicker", 0.3);
      rise("#open-title", 0.45);
      tl.fromTo("#open-rule", { scaleX: 0 }, { scaleX: 1, duration: 0.9, ease: "power2.out", immediateRender: false }, 0.7);
      rise("#open-sub", 0.85);

      document.querySelectorAll(".cap").forEach((el) => {
        const scene = el.closest(".scene");
        tl.to(el, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out" }, Number(scene.dataset.start) + 0.15);
      });
      document.querySelectorAll(".card .zoomwrap").forEach((z) => {
        // Slow drift zoom: the grammar the shipped promos used to keep a held
        // frame alive. Scales the wrap that holds footage AND masks, so the
        // cover moves with the content — never the video alone.
        const scene = z.closest(".scene");
        tl.fromTo(z, { scale: ${DRIFT_ZOOM.scale_from} }, { scale: ${DRIFT_ZOOM.scale_to}, duration: Number(scene.dataset.duration), ease: "power1.inOut", immediateRender: false }, Number(scene.dataset.start));
      });

      rise("#close-mark", CLOSE_AT + 0.1);
      rise("#close-kicker", CLOSE_AT + 0.3);
      rise("#close-title", CLOSE_AT + 0.45);
      tl.fromTo("#close-rule", { scaleX: 0 }, { scaleX: 1, duration: 0.9, ease: "power2.out", immediateRender: false }, CLOSE_AT + 0.7);
      rise("#close-sub", CLOSE_AT + 0.85);
${audio.envelope.length ? `
      /* Music ducking envelope: piecewise-linear breakpoints computed from the
         audio plan's duck shape, scaled by the ${audio.music?.preamp ?? 1}x pre-amplification
         (the engine clamps element volume to [0,1]). */
      const MUSIC_ENV = ${JSON.stringify(audio.envelope)};
      const music = document.getElementById("music");
      tl.set(music, { volume: MUSIC_ENV[0][1] }, 0);
      for (let i = 0; i < MUSIC_ENV.length - 1; i++) {
        const [t0, v0] = MUSIC_ENV[i];
        const [t1, v1] = MUSIC_ENV[i + 1];
        if (v0 === v1 || t1 <= t0) continue;
        tl.fromTo(music, { volume: v0 }, { volume: v1, duration: t1 - t0, ease: "none", immediateRender: false }, t0);
      }` : ''}

      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
`;
};

const HYPERFRAMES_JSON = {
  $schema: 'https://hyperframes.heygen.com/schema/hyperframes.json',
  registry: 'https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry',
  paths: { blocks: 'compositions', components: 'compositions/components', assets: 'assets' },
  media: { autoProxy: true },
};

// ----------------------------------------------------------- one output ---
const renderOutput = async ({ args, manifest, edl, plan, planDir, output, src, outRoot }) => {
  const warnings = [];
  const outDir = path.join(outRoot, output.id);
  const compDir = path.join(outDir, 'composition');
  const assetsDir = path.join(compDir, 'assets');
  mkdirSync(path.join(assetsDir, 'vendor'), { recursive: true });

  // 1. Audio policy vs the plan it was handed.
  const policy = output.audio;
  const wantsNarration = policy === 'narration-and-music' || policy === 'narration-only';
  const wantsMusic = policy === 'narration-and-music' || policy === 'music-only';
  if (policy === 'silent' && plan) throw new Error(`output "${output.id}" declares audio: silent — an audio plan cannot apply to it (render-draft is the silent path)`);
  if (policy !== 'silent' && !plan) throw new Error(`output "${output.id}" declares audio: ${policy} — --audio-plan is required`);
  if (wantsNarration && !plan?.narration) throw new Error(`output "${output.id}" declares ${policy} but the audio plan has no narration segments`);
  if (!wantsNarration && plan?.narration) throw new Error(`output "${output.id}" declares ${policy} but the audio plan carries narration`);
  if (wantsMusic && !plan?.music) throw new Error(`output "${output.id}" declares ${policy} but the audio plan has no music bed`);
  if (!wantsMusic && plan?.music) throw new Error(`output "${output.id}" declares ${policy} but the audio plan carries a music bed`);
  if (plan?.narration?.language && manifest.narration?.language && plan.narration.language !== manifest.narration.language) {
    throw new Error(`audio plan narration language (${plan.narration.language}) != manifest narration.language (${manifest.narration.language})`);
  }

  // 2. Captions and mask regions, validated before any probe/ffmpeg/render
  //    time is spent — an invalid privacy plan must fail before any frame
  //    could exist.
  const ordered = [...edl.clips].sort((a, b) => a.order - b.order);
  const captions = new Map(ordered.map((c) => [c.id, captionFor(c, args['caption-lang'])]));
  const masksByClip = new Map(ordered.map((c) => [c.id, maskRegionsFor(c, manifest)]));

  // 3. Footage geometry: the card takes the FOOTAGE aspect and is inset into
  //    the output frame. Never a recrop of the source.
  const sourceProbe = await probeMedia(src);
  if (sourceProbe.md5 !== edl.source.content_md5) {
    throw new Error(`source hash mismatch: ${src} is ${sourceProbe.md5}, but the EDL is bound to ${edl.source.content_md5} — wrong file, or the recording changed and every approval on this EDL is stale`);
  }
  const sv = sourceProbe.streams.find((s) => s.type === 'video');
  if (!sv) throw new Error(`${src} has no video stream`);
  const aspect = sv.width / sv.height;
  const u = output.width / DESIGN_WIDTH;
  const chromeHeight = (96 + 28) * u * 2; // caption block + breathing room
  const cardW = even(Math.min(output.width * 0.92, (output.height - chromeHeight) * aspect));
  const cardH = even(cardW / aspect);

  // 4. Timebase: cards + clips, and it must equal what the output declared.
  //    Bookend durations belong to the reviewed EDL (bookends field); the CLI
  //    flags only override, so a standard configuration needs no flags.
  const openS = args['open-card-s'] !== undefined ? Number(args['open-card-s']) : edl.bookends?.open_s ?? 2.5;
  const closeS = args['close-card-s'] !== undefined ? Number(args['close-card-s']) : edl.bookends?.close_s ?? 2.0;
  const usedMasks = new Set();
  let cursor = openS;
  const scenes = ordered.map((clip, i) => {
    const masks = masksByClip.get(clip.id);
    for (const m of masks) usedMasks.add(m.mask_id);
    const duration = r3((clip.end_s - clip.start_s) + (clip.freeze_extension_s ?? 0));
    const scene = {
      n: String(i + 1).padStart(2, '0'),
      id: clip.id,
      order: clip.order,
      file: `c${String(i + 1).padStart(2, '0')}.mp4`,
      start: r3(cursor),
      duration,
      end: r3(cursor + duration),
      caption: captions.get(clip.id),
      masks,
      source_in_s: clip.start_s,
      source_out_s: clip.end_s,
      freeze_extension_s: clip.freeze_extension_s ?? 0,
    };
    cursor = r3(cursor + duration);
    return scene;
  });
  const total = r3(cursor + closeS);
  if (output.duration_seconds !== undefined && Math.abs(total - output.duration_seconds) > 0.05) {
    throw new Error(`timeline sums to ${total}s (${openS}s card + ${r3(total - openS - closeS)}s footage + ${closeS}s card) but output "${output.id}" declares ${output.duration_seconds}s — re-time the EDL or the cards; this script will not silently trim`);
  }
  const declaredMasks = new Map((manifest.privacy?.masks ?? []).map((m) => [m.id, m]));

  // 5. Audio assets and the duck envelope.
  const audio = { narration: [], music: null, envelope: [] };
  const resolveAsset = (p) => (path.isAbsolute(p) ? p : path.resolve(planDir, p));
  if (plan?.narration) {
    mkdirSync(path.join(assetsDir, 'narration'), { recursive: true });
    for (const [i, seg] of plan.narration.segments.entries()) {
      const abs = resolveAsset(seg.path);
      if (!existsSync(abs)) throw new Error(`narration segment "${seg.id}": no such file ${abs}`);
      const probe = await probeMedia(abs);
      if (seg.duration_s !== undefined && Math.abs(probe.duration_seconds - seg.duration_s) > 0.05) {
        throw new Error(`narration segment "${seg.id}" declares ${seg.duration_s}s but ${abs} is ${probe.duration_seconds}s`);
      }
      // Positional prefix: even if a duplicate id ever slipped past the
      // uniqueness gate, no asset or DOM node could silently overwrite
      // another segment's.
      const nn = String(i + 1).padStart(2, '0');
      const file = `${nn}-${seg.id}${path.extname(abs)}`;
      copyFileSync(abs, path.join(assetsDir, 'narration', file));
      audio.narration.push({
        id: seg.id, dom_id: `n-${nn}-${seg.id}`, file, path: abs, md5: probe.md5,
        start_s: seg.start_s,
        duration_s: seg.duration_s ?? probe.duration_seconds,
        end_s: r3(seg.start_s + (seg.duration_s ?? probe.duration_seconds)),
        text: seg.text ?? null,
      });
    }
    audio.narration.sort((a, b) => a.start_s - b.start_s);
    for (const [i, seg] of audio.narration.entries()) {
      if (seg.end_s > total + 0.001) throw new Error(`narration segment "${seg.id}" ends at ${seg.end_s}s, past the ${total}s timeline`);
      const next = audio.narration[i + 1];
      if (next && next.start_s < seg.end_s) throw new Error(`narration segments "${seg.id}" and "${next.id}" overlap (${seg.end_s}s > ${next.start_s}s)`);
    }
  }
  if (plan?.music) {
    const abs = resolveAsset(plan.music.path);
    if (!existsSync(abs)) throw new Error(`music bed: no such file ${abs}`);
    if (plan.music.duck_gain > plan.music.gain) throw new Error(`music duck_gain (${plan.music.duck_gain}) exceeds gain (${plan.music.gain}) — that is a swell, not a duck`);
    const musicProbe = await probeMedia(abs);
    // The rights record binds to BYTES, exactly as EDLs bind to recordings.
    // The second review swapped the plan's music path to a narration file
    // and rendered with rc=0: the rights_record gate had checked that a
    // record exists, never that it describes the file entering the mix.
    const declaredMusicMd5 = manifest.music?.source?.content_md5 ?? null;
    if (!declaredMusicMd5) {
      throw new Error('the audio plan carries a music bed but manifest music.source declares no content_md5 — the rights record is bound to no bytes at all; record the authorised file\'s MD5 (probe-media prints it)');
    }
    if (musicProbe.md5 !== declaredMusicMd5) {
      throw new Error(`music bed ${abs} hashes to ${musicProbe.md5}, but manifest music.source.content_md5 is ${declaredMusicMd5} — the rights record is bound to a different file than the one entering the mix; refusing to render`);
    }
    const preamp = Math.max(1, plan.music.gain, plan.music.duck_gain);
    const file = `music${path.extname(abs)}`;
    if (preamp > 1) {
      // The engine clamps element volume to [0,1], so gain > 1 is baked in.
      await ffmpeg(['-i', abs, '-af', `volume=${preamp}`, path.join(assetsDir, file)]);
      const { stderr } = await execFileP('ffmpeg', ['-hide_banner', '-nostdin', '-i', path.join(assetsDir, file), '-af', 'volumedetect', '-f', 'null', '-'], { maxBuffer: 8 * 1024 * 1024 });
      const peak = Number(stderr.match(/max_volume:\s*(-?[\d.]+) dB/)?.[1] ?? NaN);
      if (Number.isFinite(peak) && peak >= -0.1) {
        warnings.push(`pre-amplifying the music ${preamp}x clips it (max_volume ${peak} dB) — lower music.gain or supply a hotter bed`);
      }
    } else {
      copyFileSync(abs, path.join(assetsDir, file));
    }
    const musicStart = plan.music.start_s ?? 0;
    if (musicStart >= total) {
      throw new Error(`music start_s (${musicStart}s) is at or past the ${total}s timeline — the bed would have zero or negative duration; fix the plan`);
    }
    audio.music = {
      file, path: abs, md5: musicProbe.md5, preamp,
      start_s: musicStart,
      duration_s: r3(Math.min(musicProbe.duration_seconds, total - musicStart)),
      source_duration_s: musicProbe.duration_seconds,
    };
    if (musicProbe.duration_seconds + musicStart < total - 0.05) {
      warnings.push(`the music bed runs out at ${r3(musicStart + musicProbe.duration_seconds)}s, before the ${total}s timeline ends`);
    }
    audio.envelope = buildEnvelope({
      segments: audio.narration,
      total,
      duck: { ...DUCK_DEFAULTS, ...(plan.music.duck ?? {}) },
      edge: { ...EDGE_DEFAULTS, ...(plan.music.edge_fade ?? {}) },
      gain: plan.music.gain,
      duckGain: plan.music.duck_gain,
      preamp,
    });
  }

  // 6. Fonts and logo.
  const fonts = brandFonts(manifest);
  for (const font of Object.values(fonts)) {
    if (font.file) {
      if (!existsSync(font.file)) throw new Error(`brand.typography.${font.role} pins ${font.file}, which does not exist`);
      mkdirSync(path.join(assetsDir, 'fonts'), { recursive: true });
      copyFileSync(font.file, path.join(assetsDir, 'fonts', path.basename(font.file)));
    } else {
      warnings.push(`brand.typography.${font.role} ("${font.family}") declares no file — the engine resolves the family from the system, so this render is not reproducible on another machine.`);
    }
    if (!font.metrics_pinned) {
      warnings.push(`brand.typography.${font.role} ("${font.family}") does not pin both metrics (opsz: ${font.opsz ?? 'unset'}, letter_spacing_em: ${font.letter_spacing_em ?? 'unset'}) — set BOTH; the parity build's ~8% width drift between CoreText and the same family as a webfont needed file + opsz + tracking, all three, to close.`);
    }
  }
  if (!fonts.sans && !fonts.display) {
    fonts.sans = normaliseFont('sans', NEUTRAL_BRAND.sans);
    warnings.push(`brand.typography declares no display or sans role — falling back to ${NEUTRAL_BRAND.sans}, which every machine resolves to a different face; this render is not reproducible elsewhere.`);
  }
  let wordmark = null;
  const logo = manifest.brand?.logos?.[0];
  if (logo) {
    if (existsSync(logo.path)) {
      wordmark = `logo-${path.basename(logo.path)}`;
      copyFileSync(logo.path, path.join(assetsDir, wordmark));
    } else {
      warnings.push(`brand logo "${logo.id}" is declared at ${logo.path}, which does not exist — cards render without it`);
    }
  }

  // 7. Composition.
  copyFileSync(path.join(root, 'node_modules', 'gsap', 'dist', 'gsap.min.js'), path.join(assetsDir, 'vendor', 'gsap.min.js'));
  const cards = {
    lang: plan?.narration?.language ?? manifest.narration?.language ?? 'en',
    open_s: openS,
    close_s: closeS,
    wordmark,
    open_kicker: manifest.story.kind,
    open_title: manifest.project.product_name,
    open_sub: manifest.project.value_proposition,
    close_kicker: manifest.project.product_name,
    close_title: manifest.project.value_proposition,
    // The closing line is an editorial decision made in the EDL (or overridden
    // on the CLI) — never auto-picked from approved_claims. Absent, the card
    // carries only the product name and value proposition: neutral manifest
    // facts, not a claim this script chose.
    close_sub: args['close-sub'] ?? edl.bookends?.closing_line ?? '',
  };
  const colors = brandColors(manifest.brand);
  const html = composition({ output, brand: manifest.brand ?? {}, colors, fonts, scenes, cards, audio, cardW, cardH, total });
  writeFileSync(path.join(compDir, 'index.html'), html);
  writeFileSync(path.join(compDir, 'hyperframes.json'), `${JSON.stringify(HYPERFRAMES_JSON, null, 2)}\n`);
  console.log(`  composition: ${compDir} (${scenes.length} scenes, ${total}s, ${output.width}x${output.height}@${output.fps})`);

  const report = {
    generated_at: new Date().toISOString(),
    engine: ENGINE,
    output,
    inputs: {
      manifest: { path: path.resolve(args.manifest), md5: await md5OfFile(args.manifest) },
      edl: { path: path.resolve(args.edl), md5: await md5OfFile(args.edl) },
      audio_plan: plan ? { path: path.resolve(args['audio-plan']), md5: await md5OfFile(args['audio-plan']) } : null,
      source: { path: path.resolve(src), content_md5: edl.source.content_md5 },
      caption_lang: args['caption-lang'] ?? null,
    },
    composition_dir: compDir,
    typography: Object.values(fonts).map((f) => ({
      role: f.role, family: f.family, file: f.file, opsz: f.opsz, letter_spacing_em: f.letter_spacing_em,
      file_pinned: f.file_pinned, metrics_pinned: f.metrics_pinned, reproducible: f.reproducible,
    })),
    timeline: {
      open_card: { start_s: 0, duration_s: openS },
      footage_card: { width: cardW, height: cardH, source_aspect: r3(aspect) },
      drift_zoom: { ...DRIFT_ZOOM, note: 'standard hybrid treatment (references/editorial-grammars.md); applied to the container footage and masks share' },
      clips: scenes.map((s) => ({
        id: s.id, order: s.order, subclip: path.join('composition', 'assets', s.file),
        source_in_s: s.source_in_s, source_out_s: s.source_out_s, freeze_extension_s: s.freeze_extension_s,
        comp_start_s: s.start, comp_duration_s: s.duration, caption: s.caption,
        masks: s.masks.map((m) => ({ mask_id: m.mask_id, style: m.style, style_source: m.style_defaulted ? 'defaulted to solid (EDL omitted style)' : 'edl', x: m.x, y: m.y, w: m.w, h: m.h })),
      })),
      close_card: { start_s: r3(total - closeS), duration_s: closeS },
      total_s: total,
    },
    audio: plan ? {
      policy,
      narration: audio.narration.map((n) => ({ id: n.id, path: n.path, md5: n.md5, start_s: n.start_s, duration_s: n.duration_s, text: n.text })),
      music: audio.music ? { path: audio.music.path, md5: audio.music.md5, pre_amplified: audio.music.preamp, envelope_breakpoints: audio.envelope.length } : null,
      envelope: audio.envelope,
      master: plan.master,
    } : { policy },
    privacy: {
      declared_masks: [...declaredMasks.keys()],
      masks_with_regions: [...usedMasks],
      regions_rendered: scenes.reduce((n, s) => n + s.masks.length, 0),
    },
    warnings,
  };

  if (args['no-render']) {
    writeFileSync(path.join(outDir, 'final-report.json'), `${JSON.stringify(report, null, 2)}\n`);
    return { report, qc: null, rendered: null };
  }

  // 8. Cut the subclips the composition references (physical freeze tails,
  //    card geometry), then render and master to the declared loudness target.
  await extractClips({ src, edl, outDir: assetsDir, scale: `${cardW}:${cardH}`, fps: output.fps });
  const rawPath = path.join(outDir, 'renders', `${output.id}.raw.mp4`);
  const finalPath = path.join(outDir, 'renders', `${output.id}.mp4`);
  mkdirSync(path.dirname(rawPath), { recursive: true });
  console.log(`  rendering via npx ${ENGINE} (minutes, not seconds)...`);
  try {
    await execFileP('npx', ['--yes', ENGINE, 'render', '-c', 'index.html', '--video-frame-format', 'png', '-o', rawPath], {
      cwd: compDir,
      env: { ...process.env, HYPERFRAMES_SKIP_SKILLS: '1' },
      maxBuffer: 64 * 1024 * 1024,
    });
  } catch (err) {
    throw new Error(`render failed: ${String(err.stderr || err.message).slice(-2000)}`);
  }
  if (plan) {
    const m = plan.master;
    await ffmpeg(['-i', rawPath, '-c:v', 'copy',
      '-af', `loudnorm=I=${m.target_lufs}:TP=${m.max_true_peak_dbtp}:LRA=${m.loudness_range_lu ?? 7}`,
      '-c:a', 'aac', '-b:a', '192k', finalPath]);
    report.master = { applied: `loudnorm I=${m.target_lufs} TP=${m.max_true_peak_dbtp} LRA=${m.loudness_range_lu ?? 7}`, raw_render: args['keep-raw'] ? rawPath : null };
  } else {
    copyFileSync(rawPath, finalPath);
    report.master = { applied: 'none (silent output)', raw_render: args['keep-raw'] ? rawPath : null };
  }
  if (!args['keep-raw']) await execFileP('rm', ['-f', rawPath]);

  // 9. QC is stage D's job — the same checks any other file gets.
  const qc = await qcCheck({
    file: finalPath,
    manifest: { path: path.resolve(args.manifest), doc: manifest },
    output,
    durationTolerance: 0.25,
    targetLufs: plan ? plan.master.target_lufs : null,
    maxTruePeak: plan ? plan.master.max_true_peak_dbtp : null,
  });
  const qcPath = path.join(outDir, 'qc-report.json');
  qc.report_path = qcPath;
  writeFileSync(qcPath, `${JSON.stringify(qc, null, 2)}\n`);
  report.render = { path: finalPath, md5: qc.subject.md5, size_bytes: qc.subject.size_bytes, duration_seconds: qc.subject.duration_seconds };
  report.qc = { report: qcPath, verdict: qc.summary.verdict, failed: qc.checks.filter((c) => c.status === 'fail').map((c) => c.id) };
  writeFileSync(path.join(outDir, 'final-report.json'), `${JSON.stringify(report, null, 2)}\n`);
  return { report, qc, rendered: finalPath };
};

// ----------------------------------------------------------------- main ---
const main = async () => {
  const args = parseArgs(process.argv.slice(2));
  if (args.help) { console.log(HELP); process.exit(0); }
  for (const req of ['manifest', 'edl', 'output-id', 'out']) {
    if (!args[req]) { console.error(HELP); fail(`--${req} is required`, 2); }
  }

  // Bookend overrides are validated before ANY work. Number("nope") is NaN
  // and every NaN comparison is false, which is exactly how a "nope" slid
  // past the duration-mismatch check and became a null-duration composition;
  // "-5" became a negative opening card the same way (second review,
  // blocker 5). A flag that is not a finite, non-negative number of seconds
  // is a usage error, not an input to arithmetic.
  for (const flag of ['open-card-s', 'close-card-s']) {
    if (args[flag] !== undefined) {
      const n = Number(args[flag]);
      if (!Number.isFinite(n) || n < 0) {
        fail(`--${flag} must be a finite, non-negative number of seconds, got "${args[flag]}"`, 2);
      }
    }
  }

  const manifest = loadContract('project-manifest.schema.json', args.manifest);
  const edl = loadContract('edl.schema.json', args.edl);
  const plan = args['audio-plan'] ? loadContract('audio-plan.schema.json', args['audio-plan']) : null;
  const planDir = args['audio-plan'] ? path.dirname(path.resolve(args['audio-plan'])) : process.cwd();

  if (edl.project_id !== manifest.project.id) fail(`edl.project_id (${edl.project_id}) != manifest project.id (${manifest.project.id})`);
  if (plan && plan.project_id !== manifest.project.id) fail(`audio plan project_id (${plan.project_id}) != manifest project.id (${manifest.project.id})`);
  const recording = manifest.sources.recordings.find((r) => r.id === edl.source.recording_id);
  if (!recording) fail(`edl.source.recording_id (${edl.source.recording_id}) not found in the manifest`);
  if (recording.content_md5 !== edl.source.content_md5) fail('edl.source.content_md5 does not match the manifest recording — stale EDL');
  // Shared EDL semantics (contracts.mjs), BEFORE any early return: a plan
  // this function refuses must never become a composition, --no-render
  // included.
  const edlProblems = edlSemanticProblems(edl);
  if (edlProblems.length) {
    fail(`${args.edl} fails EDL semantic checks — refusing before any composition exists\n${edlProblems.map((p) => `  FAIL  ${p}`).join('\n')}`);
  }
  // A declared privacy mask with no region anywhere in this EDL is a
  // refusal, not a warning — a warning was measured to stop nothing, and an
  // uncovered declared mask is a privacy hole, not a footnote.
  const maskProblems = unplacedMaskProblems(manifest, edl);
  if (maskProblems.length) {
    fail(`refusing to render with an unplaced privacy mask\n${maskProblems.map((p) => `  FAIL  ${p}`).join('\n')}\nPlace the regions in the EDL (agent privacy-scan work); a renderer never infers them.`);
  }
  const src = args.source ?? recording.path;

  // Governance gates the manifest/plan pair must clear before ANY output
  // work. These are refusals, not warnings: a warning was measured to stop
  // nothing.
  if (plan?.narration) {
    const seen = new Set();
    for (const seg of plan.narration.segments) {
      if (seen.has(seg.id)) fail(`audio plan: narration segment id "${seg.id}" appears more than once — ids are identities, and a duplicate would replace another segment's audio`);
      seen.add(seg.id);
    }
    // Trimmed-non-empty, not merely non-null: the second review rendered
    // narration with voice: "" — an empty string is every bit as much "no
    // recorded selection" as null is.
    if (!manifest.narration || typeof manifest.narration.voice !== 'string' || manifest.narration.voice.trim() === '') {
      fail('the audio plan carries narration but manifest narration.voice records no selection (null, empty, or blank) — the VOICE_APPROVED gate has recorded no selection, and no narration renders before it does (SKILL.md Surface 2)');
    }
  }
  if (plan?.music && !manifest.music?.rights_record) {
    fail('the audio plan carries a music bed but the manifest declares no music.rights_record — the gate is authorisation, not source type; refusing to render music without a rights record');
  }

  // This script implements exactly ONE grammar: hybrid (narration owns the
  // timebase, designed bookends wrap footage). The other styles need their
  // own renderers — rendering them "approximately as hybrid" would be a
  // silent creative decision, which the skill forbids.
  if (manifest.story.style !== 'hybrid') {
    fail(`story.style is "${manifest.story.style}" — render-final implements only the hybrid grammar. recording-cut and designed-scenes renderers do not exist yet; refusing rather than silently rendering hybrid`);
  }

  const ids = String(args['output-id']).split(',').map((s) => s.trim()).filter(Boolean);
  const outputs = ids.map((id) => {
    const output = manifest.outputs.find((o) => o.id === id);
    if (!output) fail(`--output-id "${id}" is not in the manifest (have: ${manifest.outputs.map((o) => o.id).join(', ')})`);
    if (output.type !== 'video') fail(`output "${id}" is type ${output.type}; render-final renders video outputs`);
    if (output.subtitles && output.subtitles !== 'none') {
      fail(`output "${id}" declares subtitles: ${output.subtitles} — subtitle rendering (burned-in or sidecar) is NOT implemented in M1; it is deferred to a later milestone. Rendering anyway would ship the output missing a declared deliverable, so this is a refusal, not a warning`);
    }
    return output;
  });

  const results = [];
  for (const output of outputs) {
    console.log(`output ${output.id}:`);
    try {
      results.push(await renderOutput({ args, manifest, edl, plan, planDir, output, src, outRoot: path.resolve(args.out) }));
    } catch (err) {
      fail(`output "${output.id}": ${err.message}`);
    }
  }

  if (args.json) {
    console.log(JSON.stringify(results.map((r) => r.report), null, 2));
  } else {
    for (const { report, qc, rendered } of results) {
      for (const w of report.warnings) console.log(`  WARN  ${w}`);
      if (!rendered) { console.log(`  ${report.output.id}: composition only (--no-render)`); continue; }
      console.log(`  render: ${rendered} (${report.render.duration_seconds}s, ${(report.render.size_bytes / 1e6).toFixed(1)} MB)`);
      for (const c of qc.checks) {
        console.log(`    ${{ pass: 'ok   ', fail: 'FAIL ', warn: 'warn ', skipped: 'skip ' }[c.status]} ${c.id.padEnd(18)} ${c.actual}`);
      }
      console.log(`  qc: ${qc.summary.verdict} -> ${report.qc.report}`);
      console.log(`  report: ${path.join(path.dirname(rendered), '..', 'final-report.json')}`);
    }
  }
  if (results.some((r) => r.qc && r.qc.summary.verdict !== 'PASS')) fail('at least one output FAILED QC — see its qc-report.json');
};

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  await main();
}
