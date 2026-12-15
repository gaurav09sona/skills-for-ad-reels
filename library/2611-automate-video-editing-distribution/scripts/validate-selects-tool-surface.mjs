#!/usr/bin/env node

import { spawn } from "node:child_process";
import { readFileSync, realpathSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

export const PREFERRED_TOOLS = [
  "scan_directory",
  "probe_media",
  "compare_audio",
  "add_files_to_project",
  "list_prep_files",
  "add_clips_to_timeline",
  "run_sequence_sync",
  "get_prep_workflows",
  "read_app_log",
  "list_prep_timeline",
  "start_analysis",
  "create_draft",
  "run_script",
  "capture_preview",
  "capture_camera_angles",
];

const DEFAULT_APP = "/Applications/Selects.app/Contents/Resources";
const DEFAULT_SERVER = path.join(
  DEFAULT_APP,
  "app.asar.unpacked/dist/mcp/server.js",
);
const DEFAULT_PROXY = path.join(DEFAULT_APP, "mcp-stdio-proxy.mjs");

export function extractRegisteredTools(source) {
  return new Set(
    [...source.matchAll(/\.registerTool\(\s*["']([^"']+)["']/g)].map(
      (match) => match[1],
    ),
  );
}

export function isMain(moduleUrl, argvPath) {
  if (!argvPath) return false;
  return realpathSync(fileURLToPath(moduleUrl)) === realpathSync(argvPath);
}

export function assessSurface(registeredTools) {
  const preferredMissing = PREFERRED_TOOLS.filter(
    (tool) => !registeredTools.has(tool),
  );
  const errors =
    registeredTools.size === 0 ? ["Selects MCP tool surface is empty"] : [];
  return { errors, preferredMissing, preflightReady: errors.length === 0 };
}

export function listLiveTools(proxyPath, timeoutMs = 15000) {
  return new Promise((resolve, reject) => {
    const child = spawn(process.execPath, [proxyPath], {
      stdio: ["pipe", "pipe", "pipe"],
    });
    let stdout = "";
    let stderr = "";
    const timer = setTimeout(() => finish(new Error("live tools/list timed out")), timeoutMs);

    function finish(error, tools) {
      clearTimeout(timer);
      child.kill();
      if (error) reject(error);
      else resolve(tools);
    }

    child.stderr.on("data", (chunk) => {
      stderr += chunk;
    });
    child.on("error", finish);
    child.on("exit", (code) => {
      if (code && !stdout.includes('"id":2')) {
        finish(new Error(`MCP proxy exited ${code}: ${stderr.trim()}`));
      }
    });
    child.stdout.on("data", (chunk) => {
      stdout += chunk;
      const lines = stdout.split("\n");
      stdout = lines.pop() ?? "";
      for (const line of lines) {
        let message;
        try {
          message = JSON.parse(line);
        } catch {
          continue;
        }
        if (message.id === 1 && message.result) {
          child.stdin.write(
            '{"jsonrpc":"2.0","method":"notifications/initialized","params":{}}\n',
          );
          child.stdin.write(
            '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}\n',
          );
        }
        if (message.id === 2 && message.result?.tools) {
          finish(null, new Set(message.result.tools.map((tool) => tool.name)));
        } else if (message.id === 2 && message.error) {
          finish(new Error(message.error.message ?? "tools/list failed"));
        }
      }
    });
    child.stdin.write(
      '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"selects-surface-validator","version":"1.0.0"}}}\n',
    );
  });
}

function option(name, fallback) {
  const index = process.argv.indexOf(name);
  return index === -1 ? fallback : process.argv[index + 1];
}

async function main() {
  const live = process.argv.includes("--live");
  const sourcePath = option("--server", DEFAULT_SERVER);
  const proxyPath = option("--proxy", DEFAULT_PROXY);
  const registeredTools = live
    ? await listLiveTools(proxyPath)
    : extractRegisteredTools(readFileSync(sourcePath, "utf8"));
  const result = assessSurface(registeredTools);
  const report = {
    mode: live ? "live-tools-list" : "installed-registration-source",
    source: live ? proxyPath : sourcePath,
    registeredCount: registeredTools.size,
    preferredToolCount: PREFERRED_TOOLS.length,
    preferredMissing: result.preferredMissing,
    preflightReady: result.preflightReady,
    errors: result.errors,
  };
  console.log(JSON.stringify(report, null, 2));
  if (!result.preflightReady) process.exitCode = 1;
}

if (isMain(import.meta.url, process.argv[1])) {
  main().catch((error) => {
    console.error(error instanceof Error ? error.message : String(error));
    process.exitCode = 1;
  });
}
