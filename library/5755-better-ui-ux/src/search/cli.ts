#!/usr/bin/env node

import path from 'path';
import { fileURLToPath } from 'url';
import { loadAndIndex, search } from './engine.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// ---------------------------------------------------------------------------
// Argument parsing — intentionally minimal, no external deps.
// ---------------------------------------------------------------------------

function parseArgs(argv: string[]): { query: string; limit: number; dataPath: string } {
  let query = '';
  let limit = 10;
  let dataPath = path.resolve(__dirname, '../../data/palettes.json');

  for (let i = 2; i < argv.length; i++) {
    const arg = argv[i];
    if (arg === '--query' || arg === '-q') {
      query = argv[++i] ?? '';
    } else if (arg === '--limit' || arg === '-l') {
      limit = parseInt(argv[++i] ?? '10', 10);
    } else if (arg === '--data' || arg === '-d') {
      dataPath = path.resolve(argv[++i] ?? dataPath);
    } else if (arg === '--help' || arg === '-h') {
      printUsage();
      process.exit(0);
    } else {
      // Bare positional argument treated as the query.
      query = arg;
    }
  }

  return { query, limit, dataPath };
}

function printUsage(): void {
  console.log(
    `Usage: tsx search/cli.ts [options] [query]

Options:
  -q, --query <text>   Search query (required)
  -l, --limit <n>      Max results to return (default: 10)
  -d, --data <path>    Path to palettes JSON (default: data/palettes.json)
  -h, --help           Show this help message

Examples:
  tsx search/cli.ts --query "fintech dark" --limit 5
  tsx search/cli.ts "playful startup"
  tsx search/cli.ts -q "minimal healthcare" -l 3`,
  );
}

// ---------------------------------------------------------------------------
// Main
// ---------------------------------------------------------------------------

async function main(): Promise<void> {
  const { query, limit, dataPath } = parseArgs(process.argv);

  if (!query) {
    console.error('Error: --query is required. Use --help for usage.');
    process.exit(1);
  }

  const index = await loadAndIndex(dataPath);
  const results = search(index, query, limit);

  const output = {
    query,
    totalFound: results.length,
    results: results.map((r) => ({
      id: r.palette.id,
      name: r.palette.name,
      score: Math.round(r.score * 1000) / 1000,
      moods: r.palette.moods,
      industry: r.palette.industry,
      style: r.palette.style,
      colors: r.palette.colors,
    })),
  };

  // Write JSON to stdout so the MCP server can pipe it.
  process.stdout.write(JSON.stringify(output, null, 2) + '\n');
}

main().catch((err) => {
  console.error('Fatal:', err);
  process.exit(1);
});
