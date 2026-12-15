// M1 stage C — silent draft cut: manifest + EDL -> HyperFrames composition
// -> rendered, verified draft. This is the "silent rough cut" surface from
// SKILL.md made mechanical: opening card, one footage scene per clip with
// its caption pill and its privacy-mask regions, hard cuts, closing card.
// It renders exactly what the EDL says — selection, verification, and
// privacy judgment happened before this script and are recorded in the EDL,
// not here. Masks are rendered here because the draft is already a leakable
// artifact (SKILL.md non-negotiable 5): a draft may never show what the
// final must cover.
//
// Usage:  node scripts/render-draft.mjs --manifest <m.yaml> --edl <e.yaml> --out <dir>
//                                       [--source <path>] [--caption-lang <tag>]
//                                       [--no-render] [--json]
// Exit:   0 = rendered and verified, 1 = failure (incl. failed verification),
//         2 = usage.
import { mkdirSync, writeFileSync, copyFileSync } from 'node:fs';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';
import {
  captionFor, loadValidated, brandColors, brandFonts, cssFamily,
  maskRegionsFor, maskMarkup, maskStyleCss, rgba, edlSemanticProblems,
  unplacedMaskProblems,
} from './contracts.mjs';
import { md5OfFile, probeMedia } from './probe-media.mjs';
import { extractClips } from './edl-tools.mjs';

const execFileP = promisify(execFile);
const root = path.dirname(path.dirname(fileURLToPath(import.meta.url)));

const ENGINE = 'hyperframes@0.7.107'; // pinned: the version every spike validated
const DRAFT = { width: 1920, height: 1080, fps: 30, open_card_s: 2.5, close_card_s: 2.0 };

const HELP = `render-draft — manifest + EDL -> silent draft cut (HyperFrames)

Usage:
  node scripts/render-draft.mjs --manifest <manifest.yaml> --edl <edl.yaml> --out <dir>
                                [--source <path>] [--caption-lang <tag>]
                                [--no-render] [--json]

Validates both files against schema/, checks the source file's MD5 against
the binding hashes, and emits a composition: opening card (product name
as the title), one scene per clip — footage at its own aspect,
centered, with the EDL's mask regions rendered INSIDE the footage box and
its caption as a bottom-CENTER lower-third pill — hard cuts, closing card.
Draft geometry is fixed at ${DRAFT.width}x${DRAFT.height}@${DRAFT.fps} with ${DRAFT.open_card_s}s/${DRAFT.close_card_s}s cards — the
validated draft grammar; deliverable geometry belongs to outputs[], not the
draft. Colors/typography come from the manifest's brand tokens when present
(a pinned typography role contributes its family; neutral fallbacks
otherwise). Masks are validated (declared id, non-zero area, inside the
frame) before any frame exists.

  --source        use this recording path instead of the manifest's (for
                  manifests whose example paths are sanitized); its MD5 must
                  still match the recorded binding hash.
  --caption-lang  BCP-47 tag selecting from per-language caption maps in the
                  EDL. Plain-string captions render as written. A caption map
                  without this flag is an error — caption language is a
                  manifest decision, never inferred (Revision 7).
  --no-render     stop after writing the composition (no subclip extraction,
                  no engine run, no verification, no draft-report.json).

After rendering, the draft is verified with ffprobe (zero audio streams;
duration == cards + clips) and draft-report.json is written next to it.

Exit codes: 0 rendered+verified, 1 failure or failed verification, 2 usage.`;

const fail = (msg, code = 1) => { console.error(`render-draft: ${msg}`); process.exit(code); };

const parseArgs = (argv) => {
  const args = {};
  for (let i = 0; i < argv.length; i += 1) {
    const a = argv[i];
    if (!a.startsWith('--')) fail(`unexpected argument "${a}"`, 2);
    const key = a.slice(2);
    if (['json', 'help', 'no-render'].includes(key)) { args[key] = true; continue; }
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

const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const r3 = (n) => Math.round(n * 1000) / 1000;
const even = (n) => { const v = Math.round(n); return v % 2 === 0 ? v : v + 1; };

// Composition template. All entrances are .to() tweens from CSS-authored
// hidden states so multi-worker seek capture is deterministic (the pattern
// the gate-test draft validated). Caption pills are bottom-CENTER: the gate
// test flagged bottom-left pills overlapping app sidebars. Footage sits in a
// centered box at its OWN aspect; masks live inside that box, so their
// normalised coordinates are fractions of the footage frame, exactly as the
// EDL defines them.
const composition = ({ colors, fonts, box, openTitle, openSub, closeTitle, closeSub, scenes, total }) => {
  const ink = colors.ink;
  const sansCss = cssFamily(fonts.sans?.family ?? fonts.display?.family, 'PingFang SC', 'sans-serif');
  const monoCss = cssFamily(fonts.mono?.family, 'monospace');
  const sceneHtml = scenes.map((s) => `
      <!-- ${s.order} · ${esc(s.id)}: ${s.start} - ${s.end} -->
      <div id="s${s.n}" class="clip scene" data-start="${s.start}" data-duration="${s.duration}" data-track-index="1">
        <div class="footage">
          <video id="v${s.n}" class="clip" src="./assets/${s.file}" data-start="${s.start}" data-duration="${s.duration}" data-track-index="2" muted playsinline></video>${s.masks.length ? `
          ${maskMarkup(s.masks, `m${s.n}`)}` : ''}
        </div>${s.caption === null ? '' : `
        <div class="caption-wrap"><div class="caption cap" data-cap-start="${s.start}"><span>${esc(s.caption)}</span></div></div>`}
      </div>`).join('\n');

  return `<!doctype html>
<html lang="zh">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=${DRAFT.width}, height=${DRAFT.height}" />
    <script src="./assets/vendor/gsap.min.js"></script>
    <style>
      :root {
        --ink: ${ink};
        --sans: ${sansCss};
        --mono: ${monoCss};
      }
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { width: ${DRAFT.width}px; height: ${DRAFT.height}px; overflow: hidden; background: #000; }

      .scene { position: absolute; inset: 0; width: ${DRAFT.width}px; height: ${DRAFT.height}px; overflow: hidden; }

      /* Footage box at the SOURCE aspect, centered. Masks are % of this box
         (fractions of the footage frame) and share its transform container,
         so any future motion moves footage and cover together. */
      .footage { position: absolute; left: ${box.left}px; top: ${box.top}px;
                 width: ${box.width}px; height: ${box.height}px; overflow: hidden; background: #000; }
      .footage video { position: absolute; inset: 0; width: 100%; height: 100%; }
      ${maskStyleCss({ ink, radiusPx: 8, blurPx: 22 })}

      .cardbg { background: var(--ink); display: flex; align-items: center; justify-content: center; }
      .card-inner { text-align: center; max-width: 1500px; }
      .card-title {
        font-family: var(--sans); font-weight: 700; color: #ffffff;
        font-size: 76px; letter-spacing: 0.5px; line-height: 1.25;
      }
      .card-sub {
        font-family: var(--mono); color: #a9b4bc; font-size: 26px;
        letter-spacing: 3px; margin-top: 34px; text-transform: lowercase;
      }

      /* Bottom-center lower third: the wrapper centers, the pill animates. */
      .caption-wrap {
        position: absolute; left: 0; right: 0; bottom: 56px; z-index: 3;
        display: flex; justify-content: center;
      }
      .caption {
        display: inline-flex; align-items: center;
        background: ${rgba(ink, 0.88)};
        border: 1px solid rgba(255, 255, 255, 0.14);
        border-radius: 999px; padding: 18px 34px;
        opacity: 0; transform: translateY(14px);
      }
      .caption span {
        font-family: var(--sans); font-weight: 600; color: #ffffff;
        font-size: 30px; letter-spacing: 0.3px; white-space: nowrap;
      }
      .anim-in { opacity: 0; transform: translateY(20px); }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="${total}"
         data-fps="${DRAFT.fps}" data-width="${DRAFT.width}" data-height="${DRAFT.height}">

      <!-- Opening card: 0 - ${DRAFT.open_card_s} -->
      <div id="open" class="clip scene cardbg" data-start="0" data-duration="${DRAFT.open_card_s}" data-track-index="1">
        <div class="card-inner">
          <div id="open-title" class="card-title anim-in">${openTitle}</div>
          <div id="open-sub" class="card-sub anim-in">${openSub}</div>
        </div>
      </div>
${sceneHtml}

      <!-- Closing card: ${total - DRAFT.close_card_s} - ${total} -->
      <div id="close" class="clip scene cardbg" data-start="${total - DRAFT.close_card_s}" data-duration="${DRAFT.close_card_s}" data-track-index="1">
        <div class="card-inner">
          <div id="close-title" class="card-title anim-in" style="font-size: 58px;">${closeTitle}</div>
          <div id="close-sub" class="card-sub anim-in">${closeSub}</div>
        </div>
      </div>
    </div>

    <script>
      window.__timelines = window.__timelines || {};
      const tl = gsap.timeline({ paused: true });

      tl.to("#open-title", { opacity: 1, y: 0, duration: 0.55, ease: "power3.out" }, 0.1);
      tl.to("#open-sub", { opacity: 1, y: 0, duration: 0.5, ease: "power3.out" }, 0.4);

      document.querySelectorAll(".cap").forEach((el) => {
        const at = Number(el.dataset.capStart) + 0.15;
        tl.to(el, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out" }, at);
      });

      tl.to("#close-title", { opacity: 1, y: 0, duration: 0.5, ease: "power3.out" }, ${total - DRAFT.close_card_s} + 0.1);
      tl.to("#close-sub", { opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }, ${total - DRAFT.close_card_s} + 0.35);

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

const main = async () => {
  const args = parseArgs(process.argv.slice(2));
  if (args.help) { console.log(HELP); process.exit(0); }
  for (const req of ['manifest', 'edl', 'out']) {
    if (!args[req]) { console.error(HELP); fail(`--${req} is required`, 2); }
  }

  // 1. Contracts hold, individually and against each other.
  const manifest = loadContract('project-manifest.schema.json', args.manifest);
  const edl = loadContract('edl.schema.json', args.edl);
  if (edl.project_id !== manifest.project.id) {
    fail(`edl.project_id (${edl.project_id}) != manifest project.id (${manifest.project.id})`);
  }
  const recording = manifest.sources.recordings.find((r) => r.id === edl.source.recording_id);
  if (!recording) fail(`edl.source.recording_id (${edl.source.recording_id}) not found in the manifest`);
  if (recording.content_md5 !== edl.source.content_md5) {
    fail('edl.source.content_md5 does not match the manifest recording — stale EDL');
  }
  // Shared EDL semantics (contracts.mjs), BEFORE any early return: a plan
  // this function refuses must never become a composition, --no-render
  // included.
  const edlProblems = edlSemanticProblems(edl);
  if (edlProblems.length) {
    fail(`${args.edl} fails EDL semantic checks — refusing before any composition exists\n${edlProblems.map((p) => `  FAIL  ${p}`).join('\n')}`);
  }
  // A declared privacy mask with no region anywhere in this EDL is a
  // refusal, not a warning — the draft is already a leakable artifact
  // (SKILL.md non-negotiable 5), and its bar never sits below the final's.
  const maskProblems = unplacedMaskProblems(manifest, edl);
  if (maskProblems.length) {
    fail(`refusing to render an unmasked draft\n${maskProblems.map((p) => `  FAIL  ${p}`).join('\n')}\nPlace the regions in the EDL (agent privacy-scan work); a renderer never infers them.`);
  }
  const src = args.source ?? recording.path;

  // 2. Resolve captions AND validate every mask region before spending any
  // probe/ffmpeg/render time — an invalid privacy plan must fail before any
  // frame could exist.
  const ordered = [...edl.clips].sort((a, b) => a.order - b.order);
  let captions;
  let masksByClip;
  try {
    captions = new Map(ordered.map((c) => [c.id, captionFor(c, args['caption-lang'])]));
    masksByClip = new Map(ordered.map((c) => [c.id, maskRegionsFor(c, manifest)]));
  } catch (err) {
    fail(err.message);
  }

  // 3. The actual file is the authorized one, and its geometry sizes the
  // footage box (masks are fractions of the FOOTAGE frame, so the box must
  // be at the source aspect — never a stretch or a pad the masks don't know
  // about). extractClips re-checks the hash before cutting; --source gets no
  // exemption.
  const sourceProbe = await probeMedia(src).catch((err) => fail(`cannot probe source ${src}: ${err.message}`));
  if (sourceProbe.md5 !== edl.source.content_md5) {
    fail(`source hash mismatch: ${src} is ${sourceProbe.md5}, but the EDL is bound to ${edl.source.content_md5} — wrong file, or the recording changed and every approval on this EDL is stale`);
  }
  const sv = sourceProbe.streams.find((s) => s.type === 'video');
  if (!sv) fail(`${src} has no video stream`);
  const aspect = sv.width / sv.height;
  const boxW = even(Math.min(DRAFT.width, DRAFT.height * aspect));
  const boxH = even(boxW / aspect);
  const box = { width: boxW, height: boxH, left: Math.round((DRAFT.width - boxW) / 2), top: Math.round((DRAFT.height - boxH) / 2) };

  // 4. Timebase: open card, hard-cut scenes at face duration (clip + freeze),
  // close card. Rounded per step so the composition sums exactly. Everything
  // comes from the EDL, so the composition can be authored before any
  // subclip is cut.
  let cursor = DRAFT.open_card_s;
  const scenes = ordered.map((clip, i) => {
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
      masks: masksByClip.get(clip.id),
      source_in_s: clip.start_s,
      source_out_s: clip.end_s,
      freeze_extension_s: clip.freeze_extension_s ?? 0,
    };
    cursor = r3(cursor + duration);
    return scene;
  });
  const total = r3(cursor + DRAFT.close_card_s);

  // 5. Composition files. Vendored GSAP keeps renders offline-deterministic.
  const outDir = path.resolve(args.out);
  const compDir = path.join(outDir, 'composition');
  const assetsDir = path.join(compDir, 'assets');
  mkdirSync(path.join(assetsDir, 'vendor'), { recursive: true });
  copyFileSync(path.join(root, 'node_modules', 'gsap', 'dist', 'gsap.min.js'),
    path.join(assetsDir, 'vendor', 'gsap.min.js'));
  const html = composition({
    colors: brandColors(manifest.brand),
    fonts: brandFonts(manifest),
    box,
    openTitle: esc(manifest.project.product_name),
    openSub: 'selection preview &middot; silent cut',
    closeTitle: esc(manifest.project.product_name),
    closeSub: `silent cut &middot; ${scenes.length} segments &middot; selection preview`,
    scenes,
    total,
  });
  writeFileSync(path.join(compDir, 'index.html'), html);
  writeFileSync(path.join(compDir, 'hyperframes.json'), `${JSON.stringify(HYPERFRAMES_JSON, null, 2)}\n`);
  const regionCount = scenes.reduce((n, s) => n + s.masks.length, 0);
  console.log(`composition: ${compDir} (${scenes.length} scenes, ${regionCount} mask region(s), ${total}s expected)`);

  if (args['no-render']) return;

  // 6. Cut the subclips the composition references (physical freeze tails,
  // footage-box geometry so mask fractions land exactly).
  try {
    await extractClips({
      src, edl, outDir: assetsDir,
      scale: `${box.width}:${box.height}`, fps: DRAFT.fps,
    });
  } catch (err) {
    fail(err.message);
  }

  // 7. Render with the pinned engine.
  const renderPath = path.join(outDir, 'renders', 'draft.mp4');
  mkdirSync(path.dirname(renderPath), { recursive: true });
  console.log(`rendering via npx ${ENGINE} (minutes, not seconds)...`);
  try {
    await execFileP('npx', ['--yes', ENGINE, 'render', '-c', 'index.html',
      '--video-frame-format', 'png', '-o', renderPath], {
      cwd: compDir,
      env: { ...process.env, HYPERFRAMES_SKIP_SKILLS: '1' },
      maxBuffer: 64 * 1024 * 1024,
    });
  } catch (err) {
    fail(`render failed: ${err.stderr?.slice(-2000) || err.message}`);
  }

  // 8. Verify the two facts a silent draft must get right, then write the
  // report the review surfaces hang off.
  const probe = await probeMedia(renderPath);
  const audioStreams = probe.streams.filter((s) => s.type === 'audio').length;
  const durationDelta = Math.abs((probe.duration_seconds ?? 0) - total);
  const verification = {
    silent: { audio_streams: audioStreams, pass: audioStreams === 0 },
    duration: { expected_s: total, actual_s: probe.duration_seconds, delta_s: r3(durationDelta), pass: durationDelta <= 0.25 },
  };
  const report = {
    generated_at: new Date().toISOString(),
    engine: ENGINE,
    draft_geometry: { width: DRAFT.width, height: DRAFT.height, fps: DRAFT.fps },
    footage_box: { ...box, source_aspect: r3(aspect) },
    inputs: {
      manifest: { path: path.resolve(args.manifest), md5: await md5OfFile(args.manifest) },
      edl: { path: path.resolve(args.edl), md5: await md5OfFile(args.edl) },
      source: { path: path.resolve(src), content_md5: edl.source.content_md5 },
      caption_lang: args['caption-lang'] ?? null,
    },
    composition_dir: compDir,
    render: { path: renderPath, md5: probe.md5, size_bytes: probe.size_bytes },
    timeline: {
      open_card: { start_s: 0, duration_s: DRAFT.open_card_s },
      clips: scenes.map((s) => ({
        id: s.id, order: s.order, subclip: path.join('composition', 'assets', s.file),
        source_in_s: s.source_in_s, source_out_s: s.source_out_s,
        freeze_extension_s: s.freeze_extension_s,
        comp_start_s: s.start, comp_duration_s: s.duration,
        caption: s.caption,
        masks: s.masks.map((m) => ({ mask_id: m.mask_id, style: m.style, style_source: m.style_defaulted ? 'defaulted to solid (EDL omitted style)' : 'edl', x: m.x, y: m.y, w: m.w, h: m.h })),
      })),
      close_card: { start_s: r3(total - DRAFT.close_card_s), duration_s: DRAFT.close_card_s },
      total_s: total,
    },
    privacy: {
      declared_masks: (manifest.privacy?.masks ?? []).map((m) => m.id),
      regions_rendered: regionCount,
    },
    verification,
  };
  const reportPath = path.join(outDir, 'draft-report.json');
  writeFileSync(reportPath, `${JSON.stringify(report, null, 2)}\n`);

  const pass = verification.silent.pass && verification.duration.pass;
  if (args.json) console.log(JSON.stringify(report, null, 2));
  else {
    console.log(`render: ${renderPath} (${probe.duration_seconds}s, ${(probe.size_bytes / 1e6).toFixed(1)} MB)`);
    console.log(`  silent   ${verification.silent.pass ? 'ok' : 'FAIL'}  audio streams: ${audioStreams}`);
    console.log(`  duration ${verification.duration.pass ? 'ok' : 'FAIL'}  expected ${total}s, actual ${probe.duration_seconds}s`);
    console.log(`report: ${reportPath}`);
  }
  if (!pass) fail('draft verification FAILED — see draft-report.json');
};

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  await main();
}
