// controls.js — play / step / scrubber / slider / button controls for stepped or
// animated figures (generalized from node-step.js + shuffle.ts button pattern).
//
//   const player = new StepPlayer(d3, {
//     sel: '#controls', steps: 6, fps: 1.2,
//     onStep: (i) => repaint(i),       // called on every step change
//   });
// Stepper exposes .goto(i) / .next() / .prev() / .play() / .pause() / .current.
//
//   slider(d3, { sel, min, max, value, step, label, onInput });   // labeled range
//   button(d3, { sel, label, onClick });                          // styled button

import { tokens } from './figure-kit.js';

export class StepPlayer {
  // NOTE: by default the player fires onStep(initial) DURING construction — so build
  // your data first, or pass initial:null and call .goto(i) yourself once ready.
  constructor(d3, { sel, steps, fps = 1.5, loop = true, onStep, labels = null,
                    initial = 0 } = {}) {
    this.d3 = d3; this.steps = steps; this.interval = 1000 / fps; this.loop = loop;
    this.onStep = onStep; this.labels = labels; this.current = 0; this.timer = null;

    const root = (typeof sel === 'string' ? d3.select(sel) : sel)
      .append('div').style('display', 'flex').style('align-items', 'center')
      .style('gap', '10px').style('font-family', tokens.font).style('margin', '10px 0');

    this.playBtn = root.append('button').attr('aria-label', 'play / pause')
      .call(styleBtn).text('▶ Play').on('click', () => this.toggle());
    root.append('button').call(styleBtn).text('◀').attr('aria-label', 'previous step')
      .on('click', () => this.prev());
    root.append('button').call(styleBtn).text('▶').attr('aria-label', 'next step')
      .on('click', () => this.next());

    this.range = root.append('input').attr('type', 'range')
      .attr('min', 0).attr('max', steps - 1).attr('value', 0).attr('step', 1)
      .attr('aria-label', 'step')
      .style('flex', '1').style('accent-color', tokens.blue)
      .on('input', (e) => this.goto(+e.target.value, false));

    this.readout = root.append('span').style('color', tokens.inkSoft)
      .style('font-size', '13px').style('min-width', '64px');

    if (initial == null) this._render();   // draw the UI, fire nothing
    else this.goto(initial);
  }
  _render() {
    this.range.property('value', this.current);
    this.readout.text(this.labels ? this.labels[this.current] : `${this.current + 1} / ${this.steps}`);
  }
  goto(i, fromCode = true) {
    this.current = Math.max(0, Math.min(this.steps - 1, i));
    this._render();
    this.onStep && this.onStep(this.current);
    if (!fromCode) this.pause();
    return this;
  }
  next() {
    if (this.current >= this.steps - 1) { if (this.loop) return this.goto(0); this.pause(); return this; }
    return this.goto(this.current + 1);
  }
  prev() { return this.goto(this.current - 1); }
  play() {
    if (this.timer) return this;
    this.playBtn.text('❚❚ Pause');
    this.timer = setInterval(() => this.next(), this.interval);
    return this;
  }
  pause() {
    if (this.timer) { clearInterval(this.timer); this.timer = null; }
    this.playBtn.text('▶ Play');
    return this;
  }
  toggle() { return this.timer ? this.pause() : this.play(); }
}

export function slider(d3, { sel, min = 0, max = 1, value = 0, step = 0.01, label = '', onInput } = {}) {
  const root = (typeof sel === 'string' ? d3.select(sel) : sel)
    .append('label').style('display', 'flex').style('align-items', 'center')
    .style('gap', '8px').style('font-family', tokens.font).style('font-size', '13px')
    .style('color', tokens.ink).style('margin', '6px 0');
  if (label) root.append('span').style('min-width', '90px').text(label);
  const input = root.append('input').attr('type', 'range')
    .attr('min', min).attr('max', max).attr('value', value).attr('step', step)
    .style('accent-color', tokens.blue).style('flex', '1');
  const out = root.append('span').style('min-width', '44px')
    .style('color', tokens.inkSoft).text(value);
  input.on('input', (e) => { out.text(e.target.value); onInput && onInput(+e.target.value); });
  return input;
}

export function button(d3, { sel, label, onClick } = {}) {
  const b = (typeof sel === 'string' ? d3.select(sel) : sel)
    .append('button').call(styleBtn).text(label).on('click', onClick);
  return b;
}

// tabs — switch between representations/views of the same thing (the Distill
// graph-to-tensor idiom: "image | text | graph" showing one object several ways).
//   const t = tabs(d3, { sel:'#tabs', items:['Image','Text','Graph'],
//                        onChange:(i, label) => showPanel(i) });
//   t.set(2);   // switch programmatically
export function tabs(d3, { sel, items = [], active = 0, onChange } = {}) {
  const root = (typeof sel === 'string' ? d3.select(sel) : sel)
    .append('div').attr('role', 'tablist')
    .style('display', 'inline-flex').style('flex-wrap', 'wrap').style('gap', '4px')
    .style('font-family', tokens.font).style('margin', '6px 0')
    .style('border', `1px solid ${tokens.grid}`).style('border-radius', '8px')
    .style('padding', '3px').style('background', '#fff');

  let current = -1;
  const btns = root.selectAll('button').data(items).join('button')
    .attr('role', 'tab').text((d) => d)
    .style('font-family', tokens.font).style('font-size', '13px')
    .style('padding', '5px 14px').style('border', 'none').style('border-radius', '6px')
    .style('cursor', 'pointer').style('white-space', 'nowrap')
    .on('click', (e, d) => api.set(items.indexOf(d)));

  const paint = () => btns
    .attr('aria-selected', (d, i) => i === current)
    .style('background', (d, i) => i === current ? tokens.blue : 'transparent')
    .style('color', (d, i) => i === current ? '#fff' : tokens.ink)
    .style('font-weight', (d, i) => i === current ? 600 : 400);

  const api = {
    set(i, fire = true) {
      if (i === current || i < 0 || i >= items.length) return api;
      current = i; paint();
      if (fire && onChange) onChange(i, items[i]);
      return api;
    },
    get current() { return current; },
  };
  api.set(active);
  return api;
}

function styleBtn(sel) {
  sel.style('font-family', tokens.font).style('font-size', '13px')
    .style('padding', '5px 12px').style('border', `1px solid ${tokens.grid}`)
    .style('border-radius', '6px').style('background', '#fff').style('color', tokens.ink)
    .style('cursor', 'pointer')
    .on('mouseenter', function () { d3sel(this).style('background', tokens.bg).style('border-color', tokens.blue); })
    .on('mouseleave', function () { d3sel(this).style('background', '#fff').style('border-color', tokens.grid); });
}
// minimal selection helper so styleBtn works without importing d3 here
function d3sel(node) {
  return { style(k, v) { node.style[kebab(k)] = v; return this; } };
}
const kebab = (s) => s.replace(/[A-Z]/g, (m) => '-' + m.toLowerCase());
export { styleBtn };
