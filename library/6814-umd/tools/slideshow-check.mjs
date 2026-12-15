// The "slideshow check": the main guard against agents defaulting to flat, same-grammar 2D shots.
const LONG_PIECE_SEC = 15; // spec section 6; starting threshold, tune after dogfood
// Transition vocabulary. A label is "carried" when something is handed across the join
// (camera, object, shape, type, sound, match); "basic" when it is a stock fade, slide or wipe with no handoff.
const CARRIED = /through|match|morph|carry|carried|handoff|hand-off|scale|zoom|whip|object|mask|portal|bridge|camera|shared|baton|sound|j-cut|l-cut|speed-ramp|focus/;
const BASIC = /^(fade|crossfade|cross-fade|dissolve|fade-through|fade-to|dip|slide|slide-in|slide-out|wipe|push|swipe|page|flip)\b/;
const MIN_TRANSITIONS = 3;
const BASIC_SHARE = 0.6; // unverified starting value

export function slideshowCheck(shots) {
  const findings = [];
  const add = (id, severity, message, evidence) => findings.push({ id, severity, message, evidence });
  if (!shots.length) return findings;

  const total = Math.max(...shots.map((s) => s.endSec)) - Math.min(...shots.map((s) => s.startSec));
  const modes = new Set(shots.map((s) => s.mode));
  if (total > LONG_PIECE_SEC && modes.size < 2 && !modes.has('footage')) {
    add('single-mode', 3, `${total.toFixed(0)} s piece uses only ${[...modes][0]}; use at least two modes unless the brief or brand says otherwise (record why)`, 'storyboard shots');
  }

  const key = (s) => `${s.layout}|${s.camera}|${s.transitionOut}`;
  let i = 0;
  while (i < shots.length) {
    let j = i;
    while (j + 1 < shots.length && key(shots[j + 1]) === key(shots[i])) j++;
    if (j - i + 1 >= 3) add('slideshow-run', 3, `shots ${shots[i].id} to ${shots[j].id} share the same layout, camera and transition (${j - i + 1} in a row)`, `storyboard shots ${shots[i].id}..${shots[j].id}`);
    i = j + 1;
  }

  const pushes = shots.filter((s) => /push[- ]?in|zoom[- ]?in|dolly[- ]?in/.test(String(s.camera ?? '').toLowerCase()));
  if (pushes.length >= 3 && pushes.length / shots.length > 0.6) add('push-in-habit', 2, `${pushes.length} of ${shots.length} shots push in; give the move to the one shot that needs it`, 'storyboard shots camera');

  const joins = shots.slice(0, -1).map((s) => String(s.transitionOut ?? '').toLowerCase().trim());
  const carried = joins.filter((l) => CARRIED.test(l)).length;
  const basic = joins.filter((l) => BASIC.test(l) && !CARRIED.test(l)).length;
  if (joins.length >= MIN_TRANSITIONS && carried === 0 && basic / joins.length > BASIC_SHARE) {
    add('basic-transitions', 3, `${basic} of ${joins.length} transitions are stock fades, slides or wipes and nothing is carried across a join (camera, object, shape, type, match or sound); see references/transitions.md`, 'storyboard shots transitionOut');
  }

  for (const s of shots) {
    if (s.mode !== 'footage' && !String(s.productLink ?? '').trim()) add('no-product-link', 3, `shot ${s.id} does not say how its motion relates to the product; decoration that is not the product's own motion is noise`, `storyboard shot ${s.id}`);
  }
  shots.slice(0, -1).forEach((s) => {
    if (!String(s.payoff ?? '').trim()) add('join-without-payoff', 3, `the join out of shot ${s.id} names no payoff; if removing it (a hard cut) would not make the piece worse, it does not earn its place`, `storyboard shot ${s.id}`);
  });

  for (const s of shots) {
    if ((s.mode === '3D' || s.mode === 'blend') && (!String(s.claim ?? '').trim() || !String(s.modeReason ?? '').trim())) {
      add('3d-without-claim', 3, `shot ${s.id} is ${s.mode} but has no claim or no reason for the mode`, `storyboard shot ${s.id}`);
    }
  }
  return findings;
}
