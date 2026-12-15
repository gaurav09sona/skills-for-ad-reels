// player.js — loads film.js, exposes window.__film for the renderer, and (when opened in a
// normal browser tab via `npm run dev`) gives a scrubber so a human can feel the timing.
import film from '../film.js';

await document.fonts.ready;
const q = new URLSearchParams(location.search);

function frame(t, o = {}) {
  film.setScale(o.scale || 1);
  const c = film.render(t);
  if (o.stamp) {
    const g = c.getContext('2d'); g.save(); g.setTransform(1, 0, 0, 1, 0, 0);
    const fs = Math.max(11, c.height * 0.085); g.font = `bold ${fs}px Consolas, monospace`;
    const label = t.toFixed(2); const w = g.measureText(label).width + 8;
    g.fillStyle = 'rgba(0,0,0,.75)'; g.fillRect(0, 0, w, fs + 4); g.fillStyle = '#ffe14a'; g.fillText(label, 4, fs); g.restore();
  }
  return c;
}

window.__film = {
  info: { W: film.W, H: film.H, fps: film.fps, duration: film.duration },
  cues: () => film.allCues(),
  // a film can load what a frame needs first (e.g. a Blender render for that moment): film.preload(t) -> Promise
  jpeg: async (t, o = {}) => { if (film.preload) await film.preload(t); return frame(t, o).toDataURL('image/jpeg', o.q || 0.95); },
};

if (!q.has('render')) {
  const view = document.getElementById('view'), ui = document.getElementById('ui');
  const scale = Number(q.get('scale') || 0.5);
  const show = document.createElement('canvas'); show.width = film.W * scale; show.height = film.H * scale; view.append(show);
  const sg = show.getContext('2d');
  ui.innerHTML = `<button id=pl>play</button> <input id=sl type=range min=0 max=${film.duration} step=${1 / film.fps} value=0 style="width:70vw"> <span id=tm></span>`;
  const sl = ui.querySelector('#sl'), tm = ui.querySelector('#tm'), pl = ui.querySelector('#pl');
  const audio = new Audio('./out/audio.wav'); let playing = false, t0 = 0;
  const paint = t => { sg.drawImage(frame(t, { scale }), 0, 0); tm.textContent = t.toFixed(2) + 's'; sl.value = t; };
  sl.oninput = () => { playing = false; audio.pause(); paint(Number(sl.value)); };
  pl.onclick = () => {
    playing = !playing;
    if (playing) { const st = Number(sl.value) >= film.duration - 0.05 ? 0 : Number(sl.value); t0 = performance.now() - st * 1000; audio.currentTime = st; audio.play().catch(() => {}); tick(); }
    else audio.pause();
  };
  const tick = () => { if (!playing) return; const t = (performance.now() - t0) / 1000; if (t >= film.duration) { playing = false; return; } paint(t); requestAnimationFrame(tick); };
  paint(Number(q.get('t') || 0));
}
window.__ready = true;
