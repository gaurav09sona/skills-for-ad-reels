#!/usr/bin/env node
import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { openAnimation } from "./lib/chrome-cdp.mjs";

const projectArg = process.argv[2];
if (!projectArg) {
  console.error("用法: node export-mp4.mjs <project-folder>");
  process.exit(2);
}

const root = path.resolve(projectArg);
const board = JSON.parse(fs.readFileSync(path.join(root, "storyboard.json"), "utf8"));
const htmlPath = path.join(root, "animation.html");
const framesRoot = path.join(root, ".render-frames");
const exportsRoot = path.join(root, "exports");
const outputPath = path.join(exportsRoot, "animation.mp4");

function isInside(child, parent) {
  const relative = path.relative(parent, child);
  return relative && !relative.startsWith("..") && !path.isAbsolute(relative);
}

if (!isInside(framesRoot, root)) throw new Error("渲染缓存路径越出项目目录");
if (fs.existsSync(framesRoot)) fs.rmSync(framesRoot, { recursive: true, force: true });
fs.mkdirSync(framesRoot, { recursive: true });
fs.mkdirSync(exportsRoot, { recursive: true });

function resolveTool(name) {
  const executable = process.platform === "win32" ? `${name}.exe` : name;
  const candidates = [
    path.join(process.env.LOCALAPPDATA || "", "Programs", "ffmpeg", "bin", executable),
    path.join(process.env.ProgramFiles || "", "ffmpeg", "bin", executable),
    executable
  ];
  for (const candidate of candidates) {
    if (!path.isAbsolute(candidate) || fs.existsSync(candidate)) return candidate;
  }
  return executable;
}

const fps = board.output.fps;
const frameCount = Math.ceil(board.project.durationMs * fps / 1000);
const browser = await openAnimation(htmlPath, { width: board.output.width, height: board.output.height });
try {
  for (let frame = 0; frame < frameCount; frame += 1) {
    const ms = Math.min(board.project.durationMs - 1, frame * 1000 / fps);
    const filename = `frame-${String(frame + 1).padStart(6, "0")}.png`;
    await browser.capture(ms, path.join(framesRoot, filename));
    if ((frame + 1) % fps === 0 || frame + 1 === frameCount) {
      console.log(`渲染进度：${frame + 1}/${frameCount} 帧`);
    }
  }
} finally {
  await browser.close();
}

const ffmpeg = resolveTool("ffmpeg");
const encode = spawnSync(ffmpeg, [
  "-y", "-framerate", String(fps),
  "-i", path.join(framesRoot, "frame-%06d.png"),
  "-c:v", "libx264", "-preset", "medium", "-crf", "18",
  "-pix_fmt", "yuv420p", "-movflags", "+faststart",
  "-an", outputPath
], { stdio: "inherit", windowsHide: true });
if (encode.status !== 0) throw new Error(`ffmpeg 导出失败，退出码 ${encode.status}`);

const ffprobe = resolveTool("ffprobe");
const verify = spawnSync(ffprobe, [
  "-v", "error",
  "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,pix_fmt:format=duration",
  "-of", "json", outputPath
], { encoding: "utf8", windowsHide: true });
if (verify.status !== 0) throw new Error("ffprobe 验证失败");
const metadata = JSON.parse(verify.stdout);
const stream = metadata.streams?.find((item) => item.codec_type === "video");
const hasAudio = metadata.streams?.some((item) => item.codec_type === "audio");
const actualDuration = Number(metadata.format?.duration);
const durationTolerance = 1 / fps + 0.001;
if (
  stream?.codec_name !== "h264" || stream?.width !== 2048 || stream?.height !== 1536 ||
  stream?.pix_fmt !== "yuv420p" || stream?.r_frame_rate !== "30/1" || hasAudio ||
  Math.abs(actualDuration - board.project.durationMs / 1000) > durationTolerance
) {
  throw new Error(`导出规格不符: ${JSON.stringify(metadata)}`);
}

fs.copyFileSync(htmlPath, path.join(exportsRoot, "animation.html"));
if (isInside(framesRoot, root)) fs.rmSync(framesRoot, { recursive: true, force: true });
console.log(JSON.stringify(metadata, null, 2));
console.log(`MP4导出并验证通过：${outputPath}`);
