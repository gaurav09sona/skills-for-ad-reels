import * as fs from 'fs/promises';
import path from 'path';
import { fileURLToPath } from 'url';
import { search as bm25Search, loadAndIndex, SearchIndex } from '../search/engine.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

/**
 * Cached search index to avoid reloading on every call.
 */
let cachedIndex: SearchIndex | null = null;

async function getIndex(): Promise<SearchIndex> {
  if (cachedIndex) return cachedIndex;
  const jsonPath = path.join(__dirname, '../../data/palettes.json');
  cachedIndex = await loadAndIndex(jsonPath);
  return cachedIndex!;
}

/**
 * Tool 5: search_palettes
 * Searches the curated palette database using real BM25 scoring with
 * synonym expansion, IDF weighting, and category boosting.
 */
export async function searchPalettes(
  query: string,
  limit: number = 10
): Promise<{ query: string; results: any[]; totalFound: number }> {
  const index = await getIndex();
  const results = bm25Search(index, query, limit);

  return {
    query,
    results: results.map((r) => ({
      ...r.palette,
      score: Math.round(r.score * 1000) / 1000,
    })),
    totalFound: results.length,
  };
}
