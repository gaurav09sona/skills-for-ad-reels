#!/usr/bin/env node
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const packageRoot = path.resolve(__dirname, "..");
const skill = "ugc-video-ads";
const packageJson = JSON.parse(fs.readFileSync(path.join(packageRoot, "package.json"), "utf8"));

function usage() {
  console.log(`evolink-ugc-video-ads v${packageJson.version}

Install the ${skill} EvoLink agent skill.

Usage:
  npx evolink-ugc-video-ads -y --path ./my-agent-project
  npx evolink-ugc-video-ads --skill

Options:
  -y, --yes       Accept install prompts.
  --path <dir>   Install into this project directory. Defaults to cwd.
  --skill        Print the bundled SKILL.md.
  --no-open      Accepted for CI compatibility.
  --version      Print package version.
  --help         Show this help.
`);
}

function parseArgs(argv) {
  const args = { target: process.cwd(), yes: false, printSkill: false };
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === "-y" || arg === "--yes") args.yes = true;
    else if (arg === "--no-open") continue;
    else if (arg === "--skill") args.printSkill = true;
    else if (arg === "--path") {
      args.target = path.resolve(argv[i + 1] || "");
      i += 1;
    } else if (arg === "--version") {
      console.log(packageJson.version);
      process.exit(0);
    } else if (arg === "--help" || arg === "-h") {
      usage();
      process.exit(0);
    } else {
      console.error(`Unknown argument: ${arg}`);
      usage();
      process.exit(2);
    }
  }
  return args;
}

const args = parseArgs(process.argv.slice(2));
const skillMarkdown = fs.readFileSync(path.join(packageRoot, "SKILL.md"), "utf8");

if (args.printSkill) {
  process.stdout.write(skillMarkdown);
  process.exit(0);
}

const destination = path.join(args.target, ".agents", "skills", skill);
fs.mkdirSync(destination, { recursive: true });
fs.writeFileSync(path.join(destination, "SKILL.md"), skillMarkdown);

console.log(`INSTALLED_SKILL=${skill}`);
console.log(`INSTALL_PATH=${destination}`);
console.log("EVOLINK_KEY_URL=https://evolink.ai?utm_source=npm&utm_medium=skill&utm_campaign=" + skill);
console.log("ENV_VAR_EXPORT=export EVOLINK_API_KEY=<your_evolink_api_key>");
console.log("AGENT_NEXT_ACTION=Use the installed SKILL.md whenever the user asks for this EvoLink workflow.");
