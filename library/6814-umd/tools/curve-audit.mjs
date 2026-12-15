// Static audit of the motion tokens (style.json) against how the motion score (score.json) uses them.
// Pure function, route-neutral. Thresholds are starting values flagged unverified.
const DOMINANCE = 0.7; // Tier 1.3: one token on more than 70% of elements (unverified)
const DOMINANCE_MIN = 5; // ... only meaningful with at least this many elements
const SIMULTANEOUS = 0.6; // Tier 1.5: more than 60% of a scene starting on one frame (unverified)
const SIMULTANEOUS_MIN = 3;

export function auditCurves({ style, score }) {
  const findings = [];
  const add = (id, severity, message, evidence) => findings.push({ id, severity, message, evidence });
  const tokens = new Map((style?.tokens ?? []).map((t) => [t.id, t]));

  for (const t of tokens.values()) {
    if (t.kind === 'spring') {
      if (t.damping === 10 && !t.character) add('default-spring', 3, `spring "${t.id}" uses the library default (damping 10, bounces) with no recorded character`, `style.json token ${t.id}`);
      if (t.settleFrames == null) add('spring-unmeasured', 2, `spring "${t.id}" has no settleFrames (measure it, e.g. measureSpring)`, `style.json token ${t.id}`);
    }
  }

  const els = score?.elements ?? [];
  for (const e of els) {
    const t = tokens.get(e.token);
    if (!t) { add('undeclared-token', 3, `element "${e.id}" uses undeclared token "${e.token}"`, `score.json element ${e.id}`); continue; }
    if (t.kind === 'ease' && (t.curve === 'linear' || /linear/i.test(t.id)) && e.role !== 'constant') {
      add('linear-ease', 3, `element "${e.id}" (role ${e.role}) uses linear easing; linear is only for constant-rate motion`, `score.json element ${e.id}`);
    }
  }

  if (els.length >= DOMINANCE_MIN) {
    const counts = new Map();
    for (const e of els) counts.set(e.token, (counts.get(e.token) ?? 0) + 1);
    for (const [tok, n] of counts) {
      if (n / els.length > DOMINANCE) add('token-dominance', 2, `token "${tok}" is on ${n} of ${els.length} elements; scenes will feel identical`, `score.json token ${tok}`);
    }
  }

  const byScene = new Map();
  for (const e of els) {
    const k = e.scene ?? '_';
    if (!byScene.has(k)) byScene.set(k, []);
    byScene.get(k).push(e);
  }
  for (const [scene, list] of byScene) {
    if (list.length < SIMULTANEOUS_MIN) continue;
    const starts = new Map();
    for (const e of list) starts.set(e.startFrame, (starts.get(e.startFrame) ?? 0) + 1);
    const [frame, n] = [...starts.entries()].sort((a, b) => b[1] - a[1])[0];
    if (n / list.length > SIMULTANEOUS) add('simultaneous-start', 3, `${n} of ${list.length} elements in scene "${scene}" start on frame ${frame}; stagger or overlap them`, `score.json scene ${scene}`);
  }
  return findings;
}
