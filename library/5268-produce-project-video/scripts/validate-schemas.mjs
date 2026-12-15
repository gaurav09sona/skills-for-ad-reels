// Contract validator (born M0-thin, grown with M1's contracts). Compiles
// every schema under schema/, validates the worked examples, and runs the
// cross-file checks JSON Schema cannot express (id linkage, hash equality,
// clip and mask sanity, gate cross-checks, bookend arithmetic). Exit code
// 0 = everything holds.
import { readFileSync, readdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import Ajv2020 from 'ajv/dist/2020.js';
import addFormats from 'ajv-formats';
import YAML from 'yaml';

const root = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const schemaDir = path.join(root, 'schema');
const examplesDir = path.join(schemaDir, 'examples');

// strictRequired is a lint opinion, not a spec rule: it dislikes `required`
// inside if/then branches whose properties are declared on the parent. The
// manifest's video-output conditional is exactly that pattern, so it is off.
const ajv = new Ajv2020.default({ allErrors: true, strict: true, strictRequired: false });
addFormats.default(ajv);

let failures = 0;
const fail = (msg) => { failures += 1; console.error(`  FAIL  ${msg}`); };
const ok = (msg) => console.log(`  ok    ${msg}`);

// 1. Every schema must compile under draft 2020-12 strict mode.
const validators = {};
for (const file of readdirSync(schemaDir).filter((f) => f.endsWith('.schema.json'))) {
  const schema = JSON.parse(readFileSync(path.join(schemaDir, file), 'utf8'));
  try {
    validators[file] = ajv.compile(schema);
    ok(`compiles: schema/${file}`);
  } catch (err) {
    fail(`schema/${file} does not compile: ${err.message}`);
  }
}

const loadYaml = (name) => YAML.parse(readFileSync(path.join(examplesDir, name), 'utf8'));
const validate = (schemaFile, doc, docName) => {
  const v = validators[schemaFile];
  if (!v) return fail(`${docName}: no compiled validator for ${schemaFile}`);
  if (v(doc)) return ok(`valid: schema/examples/${docName} vs ${schemaFile}`);
  for (const e of v.errors) fail(`${docName} ${e.instancePath || '/'}: ${e.message}`);
};

// 2. Examples must validate against their schemas.
const manifest = loadYaml('route.manifest.yaml');
const edl = loadYaml('route.edl.yaml');
const finalEdl = loadYaml('route-final.edl.yaml');
const audioPlan = loadYaml('route-final.audio-plan.yaml');
validate('project-manifest.schema.json', manifest, 'route.manifest.yaml');
validate('edl.schema.json', edl, 'route.edl.yaml');
validate('edl.schema.json', finalEdl, 'route-final.edl.yaml');
validate('audio-plan.schema.json', audioPlan, 'route-final.audio-plan.yaml');

// 3. Cross-file checks the schemas cannot express.
const maskIds = new Set((manifest.privacy?.masks ?? []).map((m) => m.id));

// Every declared privacy mask must apply to a recording that exists: a
// mask pointing at a phantom recording would never match any EDL's
// source.recording_id, so nothing would ever check its coverage.
{
  const recordingIds = new Set(manifest.sources.recordings.map((r) => r.id));
  const orphans = (manifest.privacy?.masks ?? []).filter((m) => !recordingIds.has(m.applies_to));
  if (orphans.length) {
    for (const m of orphans) fail(`route.manifest.yaml privacy mask "${m.id}": applies_to "${m.applies_to}" is not a declared recording id`);
  } else ok('route.manifest.yaml: every privacy mask applies_to a declared recording');
}

const checkEdl = (doc, name) => {
  if (doc.project_id !== manifest.project.id) {
    fail(`${name}: project_id (${doc.project_id}) != manifest project.id (${manifest.project.id})`);
  } else ok(`${name}: project_id matches manifest project.id`);

  const recording = manifest.sources.recordings.find((r) => r.id === doc.source.recording_id);
  if (!recording) {
    fail(`${name}: source.recording_id (${doc.source.recording_id}) not found in manifest recordings`);
  } else if (recording.content_md5 !== doc.source.content_md5) {
    fail(`${name}: source.content_md5 does not match the manifest recording content_md5`);
  } else ok(`${name}: source hash matches the manifest recording`);

  const orders = new Set();
  let footage = 0;
  let faceDuration = 0;
  for (const clip of doc.clips) {
    if (clip.end_s <= clip.start_s) fail(`${name} clip ${clip.id}: end_s (${clip.end_s}) must exceed start_s (${clip.start_s})`);
    if (recording?.duration_seconds && clip.end_s > recording.duration_seconds) {
      fail(`${name} clip ${clip.id}: end_s (${clip.end_s}) exceeds recording duration (${recording.duration_seconds})`);
    }
    if (orders.has(clip.order)) fail(`${name} clip ${clip.id}: duplicate order ${clip.order}`);
    orders.add(clip.order);
    for (const mask of clip.masks ?? []) {
      if (!maskIds.has(mask.mask_id)) fail(`${name} clip ${clip.id}: mask_id "${mask.mask_id}" is not declared in manifest privacy.masks`);
      if (!(mask.w > 0) || !(mask.h > 0)) fail(`${name} clip ${clip.id}: mask "${mask.mask_id}" has zero area (w=${mask.w}, h=${mask.h}) — it covers nothing`);
      if (mask.x + mask.w > 1.0001 || mask.y + mask.h > 1.0001) fail(`${name} clip ${clip.id}: mask "${mask.mask_id}" extends past the frame`);
    }
    footage += clip.end_s - clip.start_s;
    faceDuration += (clip.end_s - clip.start_s) + (clip.freeze_extension_s ?? 0);
  }
  if (orders.size === doc.clips.length) ok(`${name}: clip orders unique, in/out points sane, mask regions inside declared masks`);

  if (doc.total_footage_seconds !== undefined) {
    const delta = Math.abs(footage - doc.total_footage_seconds);
    if (delta > 0.75) fail(`${name}: total_footage_seconds (${doc.total_footage_seconds}) vs computed (${footage.toFixed(1)}) differs by ${delta.toFixed(2)}s`);
    else ok(`${name}: total_footage_seconds consistent (computed ${footage.toFixed(1)}s)`);
  }
  return faceDuration;
};

checkEdl(edl, 'route.edl.yaml');
const finalFace = checkEdl(finalEdl, 'route-final.edl.yaml');

// The narrated-final example exists to rebuild one declared output, so its
// footage plus bookends has to add up to that output's declared duration.
const linkedin = manifest.outputs.find((o) => o.id === 'linkedin');
if (linkedin) {
  const face = Math.round(finalFace * 1000) / 1000;
  if (finalEdl.bookends?.open_s !== undefined && finalEdl.bookends?.close_s !== undefined) {
    // The EDL declares its bookend timing: open + footage + close must equal
    // the output's declared duration exactly (render-final refuses otherwise).
    const total = Math.round((finalEdl.bookends.open_s + finalFace + finalEdl.bookends.close_s) * 1000) / 1000;
    if (Math.abs(total - linkedin.duration_seconds) > 0.05) {
      fail(`route-final.edl.yaml: bookends ${finalEdl.bookends.open_s}s + ${face}s footage + ${finalEdl.bookends.close_s}s = ${total}s, but the linkedin output declares ${linkedin.duration_seconds}s`);
    } else ok(`route-final.edl.yaml: bookends ${finalEdl.bookends.open_s}s + ${face}s footage + ${finalEdl.bookends.close_s}s = the ${linkedin.duration_seconds}s linkedin output`);
  } else {
    const bookends = Math.round((linkedin.duration_seconds - finalFace) * 1000) / 1000;
    if (bookends <= 0) fail(`route-final.edl.yaml: ${face}s of footage does not fit in the ${linkedin.duration_seconds}s linkedin output`);
    else ok(`route-final.edl.yaml: ${face}s footage + ${bookends}s of bookend cards = the ${linkedin.duration_seconds}s linkedin output`);
  }
}

// 4. Audio plan against the manifest and the timeline it plays over.
if (audioPlan.project_id !== manifest.project.id) {
  fail(`route-final.audio-plan.yaml: project_id (${audioPlan.project_id}) != manifest project.id`);
} else ok('route-final.audio-plan.yaml: project_id matches manifest project.id');

if (audioPlan.narration?.language && manifest.narration?.language
  && audioPlan.narration.language !== manifest.narration.language) {
  fail(`route-final.audio-plan.yaml: narration language (${audioPlan.narration.language}) != manifest narration.language (${manifest.narration.language})`);
} else ok('route-final.audio-plan.yaml: narration language agrees with the manifest');

if (audioPlan.narration) {
  const ids = audioPlan.narration.segments.map((s) => s.id);
  const dupIds = ids.filter((id, i) => ids.indexOf(id) !== i);
  if (dupIds.length) fail(`audio plan: duplicate narration segment id(s): ${[...new Set(dupIds)].join(', ')}`);
  else ok(`audio plan: ${ids.length} narration segment ids all unique`);

  if (!manifest.narration || typeof manifest.narration.voice !== 'string' || manifest.narration.voice.trim() === '') {
    fail('audio plan carries narration but manifest narration.voice records no selection (null, empty, or blank) — the VOICE_APPROVED gate has recorded no selection');
  } else ok(`audio plan narration is backed by manifest narration.voice (${manifest.narration.voice})`);

  const segments = [...audioPlan.narration.segments].sort((a, b) => a.start_s - b.start_s);
  let overlaps = 0;
  let past = 0;
  for (const [i, seg] of segments.entries()) {
    const end = seg.start_s + (seg.duration_s ?? 0);
    const next = segments[i + 1];
    if (next && next.start_s < end) { overlaps += 1; fail(`audio plan: segments "${seg.id}" and "${next.id}" overlap (${end}s > ${next.start_s}s)`); }
    if (linkedin && end > linkedin.duration_seconds + 0.001) { past += 1; fail(`audio plan: segment "${seg.id}" ends at ${end}s, past the ${linkedin.duration_seconds}s output`); }
  }
  if (overlaps === 0 && past === 0) ok(`audio plan: ${segments.length} narration segments, no overlaps, all inside the declared output duration`);
}
if (audioPlan.music && audioPlan.music.duck_gain > audioPlan.music.gain) {
  fail(`audio plan: duck_gain (${audioPlan.music.duck_gain}) exceeds gain (${audioPlan.music.gain}) — that is a swell, not a duck`);
} else if (audioPlan.music) ok(`audio plan: music ducks from ${audioPlan.music.gain}x to ${audioPlan.music.duck_gain}x`);
if (audioPlan.music && !manifest.music?.rights_record) {
  fail('audio plan carries a music bed but the manifest declares no music.rights_record — unlicensed music must not reach a render');
} else if (audioPlan.music) ok(`audio plan music is backed by manifest music.rights_record (${manifest.music.rights_record.kind})`);

console.log(failures === 0 ? '\nAll checks passed.' : `\n${failures} check(s) FAILED.`);
process.exit(failures === 0 ? 0 : 1);
