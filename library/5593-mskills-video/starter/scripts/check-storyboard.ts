import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import type * as Storyboard from "../src/storyboard";
import type { Scene, VideoProps } from "../src/storyboard";

const options = parseArgs(process.argv.slice(2));

function parseArgs(args: string[]): Map<string, string> {
  const found = new Map<string, string>();
  for (let i = 0; i < args.length; i++) {
    const eq = args[i].indexOf("=");
    const flag = eq < 0 ? args[i] : args[i].slice(0, eq);
    if (flag === "--board" || flag === "--pace") {
      const value = eq < 0 ? args[++i] : args[i].slice(eq + 1);
      if (!value) refuse(`${flag} needs a value`);
      found.set(flag, value);
    } else if (args[i] === "--one-take" || args[i] === "--json") found.set(args[i], "");
    else refuse(`unknown argument ${args[i]}`);
  }
  return found;
}

function refuse(problem: string): never {
  console.error(`FAIL check-storyboard: ${problem}; it takes --board <export>, --pace <name>, --one-take and --json`);
  process.exit(2);
}

try {
  JSON.parse(readFileSync(join(dirname(process.argv[1]), "../src/vo.json"), "utf8"));
} catch {
  console.log("FAIL src/vo.json is empty or not JSON: rerun scripts/vo-check.sh --json public/vo/*.wav > src/vo.json once every take is fixed");
  process.exit(1);
}
import("../src/storyboard").then(run);

function run(boards: typeof Storyboard) {
  const { END_STILL_FROM, FPS, frames, sceneStarts, totalFrames, TRANSITION_FRAMES, visibleCut, VO_DELAY, voSeconds } = boards;

  const PACES: Record<string, [number, number]> = { default: [2.1, 2.9], brand: [1.1, 1.9], news: [2.6, 3.5], short: [2.1, 3.2], lesson: [1.4, 2.4] };
  const PACE = options.get("--pace") ?? "default";
  if (!PACES[PACE]) throw new Error(`--pace must be one of ${Object.keys(PACES).join(", ")}`);
  const [MIN_WPS, MAX_WPS] = PACES[PACE];
  const END_STILL_SECONDS = 2;
  const END_CARD_MIN = END_STILL_FROM / FPS + END_STILL_SECONDS;
  const VO_TAIL = 0.5;
  const problems: string[] = [];
  const warnings: string[] = [];
  const words = (t = "") => t.split(/\s+/).filter(Boolean).length;
  const boardName = options.get("--board") ?? "demo";
  const board = (boards as unknown as Record<string, VideoProps | undefined>)[boardName];
  if (!board?.scenes) throw new Error(`no storyboard export named ${boardName} in src/storyboard.ts`);
  const scenes: Scene[] = board.scenes;
  const ONE_TAKE = options.has("--one-take");
  const starts = sceneStarts(scenes);
  const total = totalFrames(scenes);
  const cuts = scenes.map((s, i) => (i === 0 ? 0 : visibleCut(s, starts[i])));
  const ends = scenes.map((s, i) => (i + 1 < scenes.length ? cuts[i + 1] : total));

  if (options.has("--json")) {
    console.log(JSON.stringify({ fps: FPS, total: total / FPS, cuts: cuts.slice(1).map((f) => f / FPS) }));
    process.exit(0);
  }

  scenes.forEach((s, i) => {
    const w = words(s.vo);
    const speech = Math.max(s.seconds - 1, 1 / FPS);
    if (s.vo && w / speech > MAX_WPS) problems.push(`${s.id}: ${w} words in ${s.seconds}s, over ${MAX_WPS} words/s; cut words or lengthen`);
    if (s.vo && /(^|[^A-Za-z])\d/.test(s.vo)) problems.push(`${s.id}: a number in digits in VO; write it as words (names like M5 or v2 are fine)`);
    if (i === 0 && s.vo && words(s.vo.split(/[.!?](?=\s|$)/)[0]) > 8) problems.push(`${s.id}: first sentence over 8 words`);
    const voStart = (s.voAt ?? VO_DELAY) / FPS;
    const take = voSeconds[s.id];
    if (take && voStart + take + VO_TAIL > s.seconds) problems.push(`${s.id}: VO take of ${take}s from ${voStart}s runs past the ${s.seconds}s scene; trim the line or lengthen the scene`);
    const seamsIn = [i > 0 && s.seam !== "cut", i + 1 < scenes.length && scenes[i + 1].seam !== "cut"].filter(Boolean).length;
    if (frames(s) < seamsIn * TRANSITION_FRAMES)
      problems.push(`${s.id}: ${frames(s)} frames is shorter than the ${seamsIn * TRANSITION_FRAMES} frames its ${seamsIn > 1 ? "two seams need so they never overlap" : "seam needs"}; lengthen it or use cut`);
    if (scenes.findIndex((o) => o.id === s.id) < i) problems.push(`${s.id}: scene id used twice; ids name the VO takes and must be unique`);
    if (frames(s) > 4 * FPS && !s.vo && !s.text && !s.caption && s.kind !== "end") problems.push(`${s.id}: over 4 s with no VO or on-screen text; check something new happens`);
  });
  const end = scenes[scenes.length - 1];
  if (!end || (end.kind !== "end" && !end.endHold) || end.seconds < 2.5) problems.push("end card missing or under 2.5 s (a short may end on its last shot with endHold: true and the name on it)");
  else if (end.kind === "end" && end.seconds < END_CARD_MIN) problems.push(`end card under ${END_CARD_MIN} s: it settles at ${END_STILL_FROM / FPS} s and check-mp4 needs a ${END_STILL_SECONDS} s still after that`);
  const vo = scenes.reduce((a, s) => a + words(s.vo), 0);
  if (vo && vo / (total / FPS) < MIN_WPS) warnings.push(`${(vo / (total / FPS)).toFixed(2)} words/s overall is under ${MIN_WPS} for pace ${PACE}; add VO or shorten the film`);
  const seams = scenes.slice(1).map((s) => s.seam ?? "left");
  const lateral = new Set(seams.filter((s) => s !== "push" && s !== "pull" && s !== "cut"));
  const commonest = Math.max(0, ...[...new Set(seams)].map((k) => seams.filter((s) => s === k).length));
  if (!ONE_TAKE && seams.length >= 5 && commonest / seams.length > 0.6) problems.push(`${commonest} of ${seams.length} seams are the same kind; mix hard cuts on the beat with one or two moves that mean something`);
  if (!ONE_TAKE && lateral.size > 1) problems.push(`seams change direction (${[...lateral].join(", ")}); keep one main direction, save others for meaning`);
  for (let i = 2; i < scenes.length && !ONE_TAKE; i++)
    {
      const size = (s: (typeof scenes)[number]) => s.shot ?? s.kind;
      if (size(scenes[i]) === size(scenes[i - 1]) && size(scenes[i]) === size(scenes[i - 2])) problems.push(`${scenes[i].id}: three ${size(scenes[i])} shots in a row; vary the shot size`);
    }

  const meanShot = (from: number, to: number) => {
    const lengths = scenes.map((_, i) => ends[i] - cuts[i]).filter((_, i) => (cuts[i] + ends[i]) / 2 >= from * total && (cuts[i] + ends[i]) / 2 < to * total);
    return lengths.length ? lengths.reduce((a, b) => a + b, 0) / lengths.length / FPS : null;
  };
  const build = meanShot(0.2, 0.6);
  const runUp = meanShot(0.7, 0.85);
  if (build !== null && runUp !== null && runUp >= build)
    warnings.push(`run-up (70-85 %) mean shot ${runUp.toFixed(1)} s is not shorter than the build (20-60 %) ${build.toFixed(1)} s; shorten shots toward the turn (Cutting et al. 2010)`);
  if (build === null || runUp === null) warnings.push("pacing not checked: no shot is centred in the build (20-60 %) or the run-up (70-85 %)");

  const enters = scenes.filter((s) => s.kind !== "end").map((s) => s.enter ?? "enter");
  if (enters.length >= 4 && enters.filter((e) => e === "enter").length / enters.length > 0.5) problems.push(`${enters.filter((e) => e === "enter").length} of ${enters.length} scenes bring their text in the same way; set enter: append, swap or hold where the line continues across the cut`);
  const turn = scenes.findIndex((s) => s.turn);
  if (turn >= 0 && !scenes[turn].cause) problems.push(`${scenes[turn].id}: the turn has no cause; write what is readable or audible on screen just before the reaction (the punchline, the subtitle, the sound), so the viewer gets it before the character reacts`);
  if (turn >= 0 && !scenes[turn].payoff) problems.push(`${scenes[turn].id}: the turn has no payoff; write the visible action that shows the change (a face, a hand, a behaviour that is different), not a caption`);
  if (turn < 0) warnings.push("no scene has turn: true; the music swell and the arc check need one");
  if (turn === 0) warnings.push(`${scenes[0].id}: the turn is the first scene; it gets no music swell and the arc check needs a setup before it, so set up the change first`);
  else {
    const share = cuts[turn] / total;
    if (PACE === "lesson" && (share < 0.35 || share > 0.65)) warnings.push(`turn starts at ${(share * 100).toFixed(0)} %; a lesson turns at 40-60 % so the practice and the viewer turn fit after it`);
    else if (PACE !== "lesson" && total / FPS >= 30 && (share < 0.55 || share > 0.8)) warnings.push(`turn starts at ${(share * 100).toFixed(0)} % of the film; aim for 65-75 %`);
    if (total / FPS < 30 && share > 0.8) warnings.push(`turn starts at ${(share * 100).toFixed(0)} %; under 30 s the payoff can land early, but leave room to see it`);
    console.log(`turn window ${(cuts[turn] / FPS).toFixed(2)} ${(ends[turn] / FPS).toFixed(2)} (pass to scripts/arc-check.sh)`);
  }

  console.log(`${scenes.length} scenes, ${(total / FPS).toFixed(1)} s, ${vo} VO words (${(vo / (total / FPS)).toFixed(2)} words/s overall, target ${MIN_WPS}-${MAX_WPS}, pace ${PACE})`);
  if (warnings.length) console.log(warnings.map((w) => `WARN ${w}`).join("\n"));
  console.log(problems.length ? problems.map((p) => `FAIL ${p}`).join("\n") : "ok");
  process.exit(problems.length ? 1 : 0);
}
