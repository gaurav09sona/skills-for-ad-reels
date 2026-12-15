// Run with Bun in a checkout with @adcut/composition or @adcut/editor-runtime/document.
import { createHash, randomUUID } from "node:crypto";
import { readFile, writeFile, realpath } from "node:fs/promises";
import { dirname, resolve, basename } from "node:path";
import { execFileSync } from "node:child_process";

const [input, output, runtime = "@adcut/composition"] = process.argv.slice(2);
const { createDocument, channel, packProject, unpackProject } = await import(
  Bun.resolveSync(runtime, process.cwd())
);
const dir = dirname(await realpath(input));
const data = JSON.parse(await readFile(input, "utf8"));
const doc = createDocument(randomUUID(), "edit", "Beat edit");
const comp = doc.compositions.edit;
const { width, height } = data.media;
Object.assign(comp, { width, height, duration: 0 });
const blobs = new Map<string, Blob>();
const ticks = (s: number) => Math.round(s * doc.ticksPerSecond);
function store(bytes: Buffer, mime: string) {
  const sha = createHash("sha256").update(bytes).digest("hex");
  blobs.set(sha, new Blob([new Uint8Array(bytes)], { type: mime }));
  return sha;
}
async function asset(file: string, sha: string) {
  const path = await realpath(resolve(dir, file));
  if (dirname(path) !== dir || basename(path) !== file)
    throw Error("Expected sibling media");
  if (doc.assets[sha]) return doc.assets[sha];
  const mime = Bun.file(path).type;
  if (!mime.startsWith("video/") || store(await readFile(path), mime) !== sha)
    throw Error("Changed media " + file);
  const probe = JSON.parse(
    execFileSync(
      "ffprobe",
      [
        "-v",
        "error",
        "-select_streams",
        "v:0",
        "-show_entries",
        "stream=width,height:format=duration",
        "-of",
        "json",
        path,
      ],
      { encoding: "utf8" },
    ),
  );
  return (doc.assets[sha] = {
    id: sha,
    sha256: sha,
    name: file,
    kind: "video",
    mime,
    width: probe.streams[0].width,
    height: probe.streams[0].height,
    duration: ticks(+probe.format.duration),
  });
}
function add(
  id: string,
  name: string,
  start: number,
  end: number,
  content: object,
  w: number,
  h: number,
  y: number,
  sound = false,
) {
  comp.layers[id] = {
    id,
    name,
    start: ticks(start),
    duration: ticks(end) - ticks(start),
    hidden: false,
    locked: false,
    blend: "normal",
    effects: [],
    audioEnabled: sound,
    content,
    transform: {
      x: channel((width - w) / 2),
      y: channel(y),
      width: channel(w),
      height: channel(h),
      scaleX: channel(1),
      scaleY: channel(1),
      rotation: channel(0),
      opacity: channel(sound ? 0 : 1),
    },
  };
  comp.layerOrder.push(id);
  comp.duration = Math.max(comp.duration, ticks(end));
}
const media = (assetId: string, offset: number) => ({
  kind: "media",
  assetId,
  sourceStart: ticks(offset),
  rate: { numerator: 1, denominator: 1 },
});
await asset(data.source, data.sha256);
for (const span of data.spans) {
  const end = span.start + span.duration;
  const take = await asset(span.video, span.sha256);
  const scale = Math.min(width / take.width, height / take.height);
  if (data.media.audio)
    add(
      "sound-" + span.id,
      "Original sound",
      span.start,
      end,
      media(data.sha256, span.sourceStart),
      width,
      height,
      0,
      true,
    );
  add(
    "shot-" + span.id,
    span.id + " · " + span.video,
    span.start,
    end,
    media(span.sha256, span.offset),
    take.width * scale,
    take.height * scale,
    (height - take.height * scale) / 2,
  );
}
if (data.captions)
  for (const [index, word] of data.words.entries()) {
    if (ticks(word.end) <= ticks(word.start)) continue;
    add(
      "word-" + index,
      word.text,
      word.start,
      word.end,
      {
        kind: "text",
        textMode: "paragraph",
        text: word.text,
        font: "inter-regular",
        size: width * 0.064,
        color: [1, 1, 1, 1],
        align: "center",
        tracking: 0,
        lineHeight: 1.1,
        boxWidth: width,
        boxHeight: height * 0.12,
        textStroke: {
          color: [0, 0, 0, 1],
          width: 2,
          align: "center",
          join: "round",
          order: "fillOverStroke",
        },
      },
      width,
      height * 0.12,
      height * 0.74,
    );
  }
const plan = Buffer.from(JSON.stringify(data.board));
doc.projectFiles = {
  board: {
    id: "board",
    name: "board.json",
    sha256: store(plan, "application/json"),
    mime: "application/json",
    sizeBytes: plan.length,
  },
};
const file = await packProject(
  doc,
  async (hash: string) => blobs.get(hash) ?? null,
);
const check = await unpackProject(file);
if (
  check.document.compositions.edit.layerOrder.length !== comp.layerOrder.length
)
  throw Error("Layer loss");
await writeFile(output, new Uint8Array(await file.arrayBuffer()), {
  flag: "wx",
});
console.log(
  "Reopened",
  comp.layerOrder.length,
  "layers and",
  check.media.size,
  "embedded files",
);
