import assert from "node:assert/strict";
import { mkdtempSync, symlinkSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import test from "node:test";
import { pathToFileURL } from "node:url";

import {
  assessSurface,
  extractRegisteredTools,
  isMain,
  PREFERRED_TOOLS,
} from "./validate-selects-tool-surface.mjs";

test("extracts registered tools when bundled server source is inspected", () => {
  const source = PREFERRED_TOOLS.map(
    (tool) => `server.registerTool("${tool}", {}, handler);`,
  ).join("\n");
  assert.deepEqual([...extractRegisteredTools(source)], PREFERRED_TOOLS);
});

test("recognizes the CLI entry when invoked through a symlink", () => {
  const root = mkdtempSync(path.join(tmpdir(), "selects-entrypoint-"));
  const target = path.join(root, "target.mjs");
  const link = path.join(root, "link.mjs");
  writeFileSync(target, "");
  symlinkSync(target, link);
  assert.equal(isMain(pathToFileURL(target).href, link), true);
});

test("marks preflight ready when every preferred tool is callable", () => {
  const result = assessSurface(new Set(PREFERRED_TOOLS));
  assert.deepEqual(result, {
    errors: [],
    preferredMissing: [],
    preflightReady: true,
  });
});

test("keeps preflight ready when a preferred tool is missing from a nonempty surface", () => {
  const tools = new Set(PREFERRED_TOOLS);
  tools.delete("get_prep_workflows");
  const result = assessSurface(tools);
  assert.deepEqual(result, {
    errors: [],
    preferredMissing: ["get_prep_workflows"],
    preflightReady: true,
  });
});

test("rejects an empty callable tool surface", () => {
  const result = assessSurface(new Set());
  assert.deepEqual(result, {
    errors: ["Selects MCP tool surface is empty"],
    preferredMissing: PREFERRED_TOOLS,
    preflightReady: false,
  });
});
