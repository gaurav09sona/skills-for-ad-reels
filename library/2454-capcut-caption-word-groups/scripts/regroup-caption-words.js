#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");

function usage() {
  console.log(`Usage:
  regroup-caption-words.js --draft <draft-dir> [options]

Options:
  --draft <dir>          CapCut draft directory.
  --groups-file <json>   Exact text -> ["word", "groups"] map.
  --fillers <csv>        Filler tokens to remove. Default: 呃
  --backup               Copy patched files to a timestamped backup directory first.
  --dry-run              Validate and print planned changes without writing.
  --help                 Show this help.
`);
}

function parseArgs(argv) {
  const args = { fillers: ["呃"], backup: false, dryRun: false };
  for (let i = 2; i < argv.length; i++) {
    const arg = argv[i];
    if (arg === "--help" || arg === "-h") args.help = true;
    else if (arg === "--draft") args.draft = argv[++i];
    else if (arg === "--groups-file") args.groupsFile = argv[++i];
    else if (arg === "--fillers") args.fillers = argv[++i].split(",").map(s => s.trim()).filter(Boolean);
    else if (arg === "--backup") args.backup = true;
    else if (arg === "--dry-run") args.dryRun = true;
    else throw new Error(`Unknown argument: ${arg}`);
  }
  return args;
}

function readJson(file) {
  return JSON.parse(fs.readFileSync(file, "utf8"));
}

function writeJson(file, data) {
  fs.writeFileSync(file, JSON.stringify(data));
}

function timestamp() {
  const d = new Date();
  const p = n => String(n).padStart(2, "0");
  return `${d.getFullYear()}${p(d.getMonth() + 1)}${p(d.getDate())}-${p(d.getHours())}${p(d.getMinutes())}${p(d.getSeconds())}`;
}

function findDraftFiles(draftDir) {
  const files = [];
  for (const name of ["draft_info.json", "template-2.tmp"]) {
    const file = path.join(draftDir, name);
    if (fs.existsSync(file)) files.push(file);
  }
  const timelinesDir = path.join(draftDir, "Timelines");
  if (fs.existsSync(timelinesDir)) {
    for (const timeline of fs.readdirSync(timelinesDir)) {
      const dir = path.join(timelinesDir, timeline);
      if (!fs.statSync(dir).isDirectory()) continue;
      for (const name of ["draft_info.json", "template-2.tmp"]) {
        const file = path.join(dir, name);
        if (fs.existsSync(file)) files.push(file);
      }
    }
  }
  return files;
}

function backupFiles(draftDir, files) {
  const backupDir = path.join(draftDir, `codex_backup_before_caption_word_groups_${timestamp()}`);
  for (const file of files) {
    const rel = path.relative(draftDir, file);
    const out = path.join(backupDir, rel);
    fs.mkdirSync(path.dirname(out), { recursive: true });
    fs.copyFileSync(file, out);
  }
  return backupDir;
}

function contentText(item) {
  try {
    return JSON.parse(item.content || "{}").text || "";
  } catch {
    return "";
  }
}

function charArray(text) {
  return Array.from(text);
}

function cleanText(text, fillers) {
  let cleaned = text;
  for (const filler of fillers) {
    if (!filler) continue;
    cleaned = cleaned.split(filler).join("");
  }
  return cleaned;
}

function boundaryMapAfterRemoval(oldText, fillers) {
  const oldChars = charArray(oldText);
  const keep = Array(oldChars.length).fill(true);
  for (const filler of fillers) {
    const f = charArray(filler);
    if (!f.length) continue;
    for (let i = 0; i <= oldChars.length - f.length; i++) {
      let match = true;
      for (let j = 0; j < f.length; j++) {
        if (oldChars[i + j] !== f[j]) {
          match = false;
          break;
        }
      }
      if (match) {
        for (let j = 0; j < f.length; j++) keep[i + j] = false;
      }
    }
  }
  const boundaries = [];
  let kept = 0;
  for (let i = 0; i <= oldChars.length; i++) {
    boundaries[i] = kept;
    if (i < oldChars.length && keep[i]) kept += 1;
  }
  return boundaries;
}

function adjustStyleRanges(content, oldText, fillers) {
  const boundaries = boundaryMapAfterRemoval(oldText, fillers);
  const max = boundaries[boundaries.length - 1];
  if (!Array.isArray(content.styles)) return;
  for (const style of content.styles) {
    if (!Array.isArray(style.range) || style.range.length < 2) continue;
    const start = Math.max(0, Math.min(style.range[0], boundaries.length - 1));
    const end = Math.max(0, Math.min(style.range[1], boundaries.length - 1));
    style.range[0] = Math.min(boundaries[start], max);
    style.range[1] = Math.min(boundaries[end], max);
  }
}

function autoGroups(text) {
  if (!text) return [];
  if (typeof Intl !== "undefined" && Intl.Segmenter) {
    const segmenter = new Intl.Segmenter("zh", { granularity: "word" });
    const groups = [];
    let buffer = "";
    for (const part of segmenter.segment(text)) {
      const segment = part.segment;
      if (!segment.trim()) {
        buffer += segment;
        continue;
      }
      if (buffer) {
        groups.push(buffer);
        buffer = "";
      }
      groups.push(segment);
    }
    if (buffer) groups.push(buffer);
    return groups.filter(Boolean);
  }
  return charArray(text);
}

function normalizeGroups(groups, cleanedText) {
  const normalized = groups.filter(Boolean);
  if (normalized.join("") !== cleanedText) {
    throw new Error(`Groups do not match cleaned text: ${normalized.join("")} != ${cleanedText}`);
  }
  return normalized;
}

function oldEntriesFromWords(words) {
  if (!words || !Array.isArray(words.text) || !Array.isArray(words.start_time) || !Array.isArray(words.end_time)) {
    return [];
  }
  if (words.text.length !== words.start_time.length || words.text.length !== words.end_time.length) {
    throw new Error("words.text/start_time/end_time length mismatch");
  }
  return words.text.map((text, i) => ({ text, start_time: words.start_time[i], end_time: words.end_time[i] }));
}

function entriesToWords(entries) {
  return {
    text: entries.map(e => e.text),
    start_time: entries.map(e => e.start_time),
    end_time: entries.map(e => e.end_time),
  };
}

function looksCharacterSplit(entries) {
  const cjkEntries = entries.filter(entry => /[\u3400-\u9fff]/u.test(entry.text));
  if (cjkEntries.length < 2) return false;
  const singleCjkEntries = cjkEntries.filter(entry => charArray(entry.text).length === 1);
  return singleCjkEntries.length / cjkEntries.length >= 0.75;
}

function regroupEntries(entries, groups, fillers, context) {
  const output = [];
  let cursor = 0;
  for (const group of groups) {
    let joined = "";
    let start = null;
    let end = null;
    while (cursor < entries.length && joined !== group) {
      const entry = entries[cursor++];
      if (fillers.includes(entry.text)) continue;
      if (start == null) start = entry.start_time;
      end = entry.end_time;
      joined += entry.text;
      if (!group.startsWith(joined)) {
        throw new Error(`Cannot match group "${group}" in ${context}; got "${joined}"`);
      }
    }
    if (joined !== group) throw new Error(`Incomplete group "${group}" in ${context}`);
    output.push({ text: group, start_time: start, end_time: end });
  }
  while (cursor < entries.length) {
    const entry = entries[cursor++];
    if (!fillers.includes(entry.text)) throw new Error(`Unused word entry "${entry.text}" in ${context}`);
  }
  return output;
}

function updateContent(item, fillers) {
  const parsed = JSON.parse(item.content || "{}");
  const oldText = parsed.text || "";
  const cleaned = cleanText(oldText, fillers);
  if (oldText !== cleaned) {
    adjustStyleRanges(parsed, oldText, fillers);
    parsed.text = cleaned;
    item.content = JSON.stringify(parsed);
    if (item.recognize_text === oldText) item.recognize_text = cleaned;
    if (item.translate_original_text === oldText) item.translate_original_text = cleaned;
    if (item.base_content === oldText) item.base_content = cleaned;
  }
  return { oldText, cleaned };
}

function chooseGroups(oldText, cleaned, groupsMap) {
  const exact = groupsMap.get(oldText) || groupsMap.get(cleaned);
  return normalizeGroups(exact || autoGroups(cleaned), cleaned);
}

function patchTextMaterial(item, groupsMap, fillers) {
  const beforeWords = (item.words?.text || []).join("|");
  const { oldText, cleaned } = updateContent(item, fillers);
  if (!cleaned || !item.words || !Array.isArray(item.words.text) || item.words.text.length === 0) {
    return null;
  }
  const entries = oldEntriesFromWords(item.words);
  const cleanEntries = entries.filter(entry => !fillers.includes(entry.text));
  const hasExplicitGroups = groupsMap.has(oldText) || groupsMap.has(cleaned);
  if (!hasExplicitGroups && !looksCharacterSplit(cleanEntries)) {
    item.words = entriesToWords(cleanEntries);
    if (item.words.text.join("") !== cleaned) throw new Error(`Material words mismatch for ${cleaned}`);
    return { oldText, cleaned, groups: item.words.text, beforeWords };
  }
  const groups = chooseGroups(oldText, cleaned, groupsMap);
  let regrouped;
  try {
    regrouped = regroupEntries(entries, groups, fillers, oldText);
  } catch (error) {
    if (groupsMap.has(oldText) || groupsMap.has(cleaned)) throw error;
    regrouped = entries.filter(entry => !fillers.includes(entry.text));
  }
  item.words = entriesToWords(regrouped);
  if (item.words.text.join("") !== cleaned) throw new Error(`Material words mismatch for ${cleaned}`);
  return { oldText, cleaned, groups: item.words.text, beforeWords };
}

function patchSubtitleCache(data, groupsByOldOrClean, fillers) {
  let patched = 0;
  for (const fragment of data.extra_info?.subtitle_fragment_info_list || []) {
    if (!fragment.subtitle_cache_info) continue;
    const cache = JSON.parse(fragment.subtitle_cache_info);
    let changed = false;
    for (const sentence of cache.sentence_list || []) {
      const oldText = sentence.text || "";
      const cleaned = cleanText(oldText, fillers);
      const groups = groupsByOldOrClean.get(oldText) || groupsByOldOrClean.get(cleaned) || chooseGroups(oldText, cleaned, new Map());
      const beforeWords = (sentence.words || []).map(w => w.text).join("|");
      const regrouped = regroupEntries(sentence.words || [], groups, fillers, oldText);
      const afterWords = regrouped.map(w => w.text).join("|");
      if (oldText !== cleaned || beforeWords !== afterWords) {
        sentence.text = cleaned;
        sentence.words = regrouped;
        changed = true;
      }
    }
    if (changed) {
      fragment.subtitle_cache_info = JSON.stringify(cache);
      patched += 1;
    }
  }
  return patched;
}

function patchData(data, groupsMap, fillers) {
  const learnedGroups = new Map(groupsMap);
  const changedTexts = [];
  for (const item of data.materials?.texts || []) {
    const before = contentText(item);
    const result = patchTextMaterial(item, groupsMap, fillers);
    if (!result) continue;
    learnedGroups.set(result.oldText, result.groups);
    learnedGroups.set(result.cleaned, result.groups);
    const after = contentText(item);
    if (before !== after || result.beforeWords !== (item.words.text || []).join("|")) {
      changedTexts.push({ before, after, groups: item.words.text });
    }
  }
  const cacheFragments = patchSubtitleCache(data, learnedGroups, fillers);
  return { changedTexts, cacheFragments };
}

function validateData(data, fillers) {
  const errors = [];
  for (const item of data.materials?.texts || []) {
    const text = contentText(item);
    const joined = (item.words?.text || []).join("");
    if (joined && text !== joined) errors.push(`text words mismatch: ${text} != ${joined}`);
    for (const filler of fillers) {
      if (filler && text.includes(filler)) errors.push(`filler remains in material text: ${filler}`);
    }
  }
  for (const fragment of data.extra_info?.subtitle_fragment_info_list || []) {
    if (!fragment.subtitle_cache_info) continue;
    const cache = JSON.parse(fragment.subtitle_cache_info);
    for (const sentence of cache.sentence_list || []) {
      const joined = (sentence.words || []).map(w => w.text).join("");
      if (joined && sentence.text !== joined) errors.push(`cache words mismatch: ${sentence.text} != ${joined}`);
      for (const filler of fillers) {
        if (filler && sentence.text.includes(filler)) errors.push(`filler remains in cache text: ${filler}`);
      }
    }
  }
  if (errors.length) throw new Error(errors.join("\n"));
}

function main() {
  const args = parseArgs(process.argv);
  if (args.help) {
    usage();
    return;
  }
  if (!args.draft) throw new Error("--draft is required");
  const draftDir = path.resolve(args.draft);
  const files = findDraftFiles(draftDir);
  if (!files.length) throw new Error(`No draft JSON files found in ${draftDir}`);
  const groupsMap = args.groupsFile
    ? new Map(Object.entries(readJson(path.resolve(args.groupsFile))))
    : new Map();

  let backupDir = null;
  if (args.backup && !args.dryRun) backupDir = backupFiles(draftDir, files);

  let totalTexts = 0;
  let totalCache = 0;
  for (const file of files) {
    const data = readJson(file);
    const result = patchData(data, groupsMap, args.fillers);
    validateData(data, args.fillers);
    totalTexts += result.changedTexts.length;
    totalCache += result.cacheFragments;
    if (!args.dryRun) writeJson(file, data);
    console.log(`${args.dryRun ? "would patch" : "patched"} ${file}: ${result.changedTexts.length} text materials, ${result.cacheFragments} cache fragments`);
  }
  if (backupDir) console.log(`backup: ${backupDir}`);
  console.log(`${args.dryRun ? "dry run complete" : "complete"}: ${totalTexts} text material updates, ${totalCache} cache fragment updates`);
}

try {
  main();
} catch (error) {
  console.error(error.message);
  process.exit(1);
}
