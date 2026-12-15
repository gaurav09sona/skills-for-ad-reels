#!/usr/bin/env node
import fs from "node:fs";
import path from "node:path";

const projectArg = process.argv[2];
if (!projectArg) {
  console.error("用法: node version-project.mjs <project-folder>");
  process.exit(2);
}

const root = path.resolve(projectArg);
if (!fs.statSync(root).isDirectory()) throw new Error("项目路径不是文件夹");
const versionsRoot = path.join(root, "versions");
fs.mkdirSync(versionsRoot, { recursive: true });
const existing = fs.readdirSync(versionsRoot)
  .map((name) => /^v(\d{3})$/.exec(name))
  .filter(Boolean)
  .map((match) => Number(match[1]));
const versionNumber = (existing.length ? Math.max(...existing) : 0) + 1;
const version = `v${String(versionNumber).padStart(3, "0")}`;
const destination = path.join(versionsRoot, version);
fs.mkdirSync(destination, { recursive: false });

for (const relative of [
  "storyboard.json", "storyboard.md", "animation.html",
  path.join("qa", "qa-report.md"), "workflow-state.json"
]) {
  const source = path.join(root, relative);
  if (!fs.existsSync(source)) continue;
  const target = path.join(destination, relative);
  fs.mkdirSync(path.dirname(target), { recursive: true });
  fs.copyFileSync(source, target);
}

const statePath = path.join(root, "workflow-state.json");
if (fs.existsSync(statePath)) {
  const state = JSON.parse(fs.readFileSync(statePath, "utf8"));
  state.currentVersion = version;
  state.updatedAt = new Date().toISOString();
  fs.writeFileSync(statePath, `${JSON.stringify(state, null, 2)}\n`, "utf8");
  fs.copyFileSync(statePath, path.join(destination, "workflow-state.json"));
}

console.log(`已保存版本 ${version}: ${destination}`);
