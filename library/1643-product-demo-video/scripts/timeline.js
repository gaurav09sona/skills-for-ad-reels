// @template — placeholder; init.mjs replaces it from storyboard.json + scan.json.
// One clock for the picture (demo.html) and the score (audio.html). Seconds of film.
// Loads after clips.js. Edit the SCENES / CAPTIONS / CUES blocks; the bottom block is derived.
window.TL = (() => {
  const END = 13.0
  const M = (take) => (window.CLIPS[take] || { marks: {} }).marks
  // Where the cursor is in a take at takeSec, as [fx, fy] of the app frame — aim the camera at the action.
  const aim = (take, src) => {
    const T = window.CLIPS[take]
    if (!T) return [0.5, 0.5]
    const p = T.cursor.findLast((q) => q[0] <= src) || T.cursor[0]
    return p ? [+(p[1] / T.vw).toFixed(3), +(p[2] / T.vh).toFixed(3)] : [0.5, 0.5]
  }

  // ---------------------------------------------------------------- SCENES
  // `at` is where the scene's wipe starts. Clip scenes map scene time l → take seconds:
  // src = off + l * speed (speed 1–1.25 tightens a take; above ~1.3 the UI motion looks rushed).
  // cam: [takeSec, scale, focusX, focusY] keys, focus as a fraction of the app frame, eased between.
  const f = M('feature')
  const SCENES = [
    {
      id: 'hook', kind: 'hook', at: 0,
      lines: ['One line that', 'makes them <mk>stay</mk>.'],
      sub: 'A short supporting line.',
      sprites: [], // names from BRAND.sprites that bob in around the headline
    },
    {
      id: 'load', kind: 'clip', at: 2.35, take: 'load', off: -0.4, speed: 1, bg: 0, noCursor: true,
      cam: [[0, 1.4, 0.36, 0.12], [0.6, 1.4, 0.36, 0.12], [1.3, 1, 0.5, 0.5]],
    },
    {
      id: 'feature', kind: 'clip', at: 5.6, take: 'feature', off: 0, speed: 1.1, bg: 1,
      // Push in on the press and hold there while the result plays; one move, not a zoom dance.
      cam: [[0, 1, 0.5, 0.5], [(f.press ?? 1) - 0.55, 1.5, ...aim('feature', f.press ?? 1)], [9, 1.5, ...aim('feature', f.press ?? 1)]],
      wipeFrom: [1500, 300], // where the rings open from: near the action that follows
      // Optional per-scene overrides of BRAND.direction.motion (maxx mode):
      // wipe: 'glide'|'circle'|'slide'|'diag'|'drop', wipeD: sec, glideDir: 'left'|'right'|'up'|'down', bgMotion: 'drift'|'still',
      // frame: 'window'|'tilt'|'bleed'; hook scenes take style: 'rise'|'mask'|'fade'
    },
    {
      id: 'end', kind: 'end', at: 9.6,
      tagline: 'The product, <mk>in motion</mk>.',
      small: 'product.com',
    },
  ]

  // ---------------------------------------------------------------- CAPTIONS
  // [from, to, html, sprite?] — ≤6 words, one <mk>word</mk>, held ≥2.2s (≤4 words) or ≥2.8s.
  // `film(sceneId, takeSec)` turns a moment in a take (e.g. a mark) into film time.
  const CAPTIONS = (film) => [
    [2.35 + 0.45, 5.6 - 0.15, 'Everything <mk>arrives</mk> in order.'],
    [film('feature', f.press ?? 1) - 0.3, 9.6 - 0.15, 'One tap does <mk>this</mk>.'],
  ]

  // ---------------------------------------------------------------- SOUND CUES
  // Extra sound on product moments: [filmSec, kind, ...args]. Kinds in audio.html:
  // 'ticks' (n, gapSec), 'boing' (hz), 'run' (rising notes), 'ding', 'pop' (hz), 'whoosh'.
  const CUES = (film) => [
    [2.35 + 1.1, 'ticks', 7, 0.05], // e.g. cards being dealt in
  ]

  // ---------------------------------------------------------------- derived (don't edit)
  SCENES.forEach((s, i) => { s.to = SCENES[i + 1] ? SCENES[i + 1].at + 0.6 : END })
  const byId = Object.fromEntries(SCENES.map((s) => [s.id, s]))
  // Scene seconds → take seconds: linear (off + l * speed), or piecewise for a scene with a remap
  // [[sceneSec, takeSec], …] (fast through still holds, ≤1.15× through motion); film() is its inverse.
  const seg = (R, v, k) => { let i = 1; while (i < R.length - 1 && v > R[i][k]) i++; return [R[i - 1], R[i]] }
  const srcAt = (s, l) => { if (!s.remap) return s.off + l * s.speed; const [[a0, b0], [a1, b1]] = seg(s.remap, l, 0); return b0 + ((l - a0) * (b1 - b0)) / (a1 - a0) }
  const film = (id, src) => { const s = byId[id]; if (!s.remap) return s.at + (src - s.off) / s.speed; const [[a0, b0], [a1, b1]] = seg(s.remap, src, 1); return s.at + a0 + ((src - b0) * (a1 - a0)) / (b1 - b0) }
  const tokens = (line) => line.replace(/<mk>(.*?)<\/mk>/g, (_, w) => `<mk>${w.replace(/ /g, ' ')}</mk>`).split(' ')
  // Every hook-style card (the opening hook, and e.g. a staccato line before the end card). Times in a
  // card are scene seconds; words / mark / subAt / exit may be set by hand (exit in scene seconds).
  for (const hook of SCENES.filter((s) => s.kind === 'hook')) {
    const next = SCENES[SCENES.indexOf(hook) + 1]
    const n = hook.lines.flatMap(tokens).length
    const exitAt = (next?.at ?? END) - hook.at - 0.5
    hook.words = hook.words || Array.from({ length: n }, (_, i) => 0.12 + i * 0.18)
    const mi = hook.lines.flatMap(tokens).findIndex((w) => w.includes('<mk>'))
    hook.mark = hook.mark || (mi >= 0 ? [hook.words[mi] + 0.14, hook.words[mi] + 0.4] : null)
    hook.subAt = hook.subAt ?? hook.words.at(-1) + 0.45
    hook.exit = (hook.exit || [exitAt, exitAt + 0.55]).map((x) => x + hook.at) // → film seconds
  }
  const end = SCENES.find((s) => s.kind === 'end')
  if (end) Object.assign(end, { logoAt: end.at + 0.32, reveal: [end.at + 0.45, end.at + 0.95], tagAt: end.at + 0.82, spritesAt: end.at + 0.45, smallAt: end.at + 1.25 })
  // Every press inside the takes, on the film's clock (for click sounds).
  const clicks = []
  for (const s of SCENES.filter((s) => s.kind === 'clip')) {
    const cur = (window.CLIPS[s.take] || { cursor: [] }).cursor
    cur.forEach((p, i) => {
      if (!p[3] || (cur[i - 1] || [])[3]) return
      const t = film(s.id, p[0])
      if (t > s.at && t < s.to - 0.6) clicks.push(t)
    })
  }
  // Music arrangement (audio.html): the scene marked \`lift: true\` (default: the longest clip) gets the
  // full groove, a riser and an impact; the bar before it breaks down. Set it on the differentiator.
  return { END, scenes: SCENES, byId, film, srcAt, tokens, captions: CAPTIONS(film), cues: CUES(film), clicks, wipes: SCENES.slice(1).map((s) => s.at),
    frameOn: typeof frameOn === 'function' ? frameOn : undefined, spotOf: typeof spotOf === 'function' ? spotOf : undefined }
})()
