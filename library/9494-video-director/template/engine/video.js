// video.js — real filmed footage inside a deterministic film.
// A frame still depends only on T: before each frame the film is drawn once in "collect" mode, which
// records which clip is needed at which source time; every clip is then seeked to exactly that time,
// and only then is the frame drawn for real. Wire it up with film.preload = bank.preloader(film).
//   const bank = await videoBank({ v1: './assets/video/v1.mp4' });
//   film.preload = bank.preloader(film);
//   const el = bank.at('v1', srcSeconds);   // inside draw(): returns the <video> to drawImage
// Encode clips with a short GOP (ffmpeg -g 6) so seeking is fast; clips load as blobs so any
// static server can seek them.
export async function videoBank(srcs) {
  const V = {};
  await Promise.all(Object.entries(srcs).map(async ([id, url]) => {
    const blob = await (await fetch(url)).blob();
    const el = document.createElement('video'); el.muted = true; el.playsInline = true; el.preload = 'auto';
    el.src = URL.createObjectURL(blob);
    await new Promise((res, rej) => { el.onloadeddata = res; el.onerror = () => rej(new Error('video ' + url)); });
    V[id] = { el, want: null, dur: el.duration };
  }));
  let collecting = false;
  const seek = (v, t) => new Promise(res => {
    if (Math.abs(v.el.currentTime - t) < 1e-4 && v.el.readyState >= 2) return res();
    const done = () => { v.el.removeEventListener('seeked', done); res(); };
    v.el.addEventListener('seeked', done); v.el.currentTime = t;
  });
  return {
    V,
    get collecting() { return collecting; },
    duration: id => V[id].dur,
    // source time is clamped inside the clip; half a frame in, so the decoder lands on the intended frame
    at(id, t) { const v = V[id]; const st = Math.min(Math.max(0, t), v.dur - 0.05) + 0.016; if (collecting) (v.wants ||= new Set()).add(st); else v.want = st; return v.el; },
    preloader(film) {
      return async T => {
        collecting = true; for (const k in V) V[k].wants = null;
        try { film.render(T); } finally { collecting = false; for (const sc of film.scenes) sc._T = null; }
        // a clip asked for at two times in one frame (rare): the last request wins
        await Promise.all(Object.values(V).filter(v => v.wants).map(v => seek(v, [...v.wants].pop())));
      };
    },
  };
}
