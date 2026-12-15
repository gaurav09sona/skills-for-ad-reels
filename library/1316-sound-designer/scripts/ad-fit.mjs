// Does each audio-description cue fit the gap it is placed in? Gaps come
// from ffmpeg silencedetect on the dialogue stem; a cue is {id, start,
// words}. Speech rate and lead-in are [judgment] starting points: set them
// from the voice you will really use, by timing one recorded line.
const DEFAULTS = { wordsPerSecond: 2.6, leadIn: 0.3, tail: 0.2 };

export function cueSeconds(words, o = DEFAULTS) {
  if (!(words > 0)) throw new Error("words must be positive");
  return words / o.wordsPerSecond;
}

export function adFit(gaps, cues, o = {}) {
  const opt = { ...DEFAULTS, ...o };
  return cues.map((c) => {
    const need = cueSeconds(c.words, opt) + opt.leadIn + opt.tail;
    const gap = gaps.find((g) => c.start >= g.start && c.start < g.end);
    if (!gap) return { id: c.id, verdict: "no gap", need: +need.toFixed(2) };
    const room = gap.end - c.start;
    const verdict = need <= room ? "fits" : "extended";
    return { id: c.id, verdict, need: +need.toFixed(2),
      room: +room.toFixed(2) };
  });
}

export function parseSilence(log) {
  const s = [...log.matchAll(/silence_start: ([\d.]+)/g)].map((m) => +m[1]);
  const e = [...log.matchAll(/silence_end: ([\d.]+)/g)].map((m) => +m[1]);
  return s.map((start, i) => ({ start, end: e[i] ?? Infinity }));
}
