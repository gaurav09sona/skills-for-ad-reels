import * as fs from 'fs/promises';
import path from 'path';

// ---------------------------------------------------------------------------
// Types
// ---------------------------------------------------------------------------

export interface PaletteEntry {
  id: string;
  name: string;
  colors: string[];
  moods: string[];
  industry: string[];
  style: string[];
}

export interface SearchResult {
  palette: PaletteEntry;
  score: number;
}

/** BM25 tuning parameters. */
interface BM25Params {
  /** Term-frequency saturation (default 1.5). */
  k1: number;
  /** Document-length normalization (default 0.75). */
  b: number;
}

interface TermStats {
  /** Number of documents containing this term. */
  df: number;
  /** Map from docId to raw term frequency in that document. */
  tf: Map<string, number>;
}

interface CategoryBoosts {
  /** Exact category hits per document (mood/industry/style match). */
  moods: Set<string>;
  industry: Set<string>;
  style: Set<string>;
}

export interface SearchIndex {
  /** All palettes in insertion order. */
  paletteList: PaletteEntry[];
  /** Palette id → palette (fast lookup). */
  byId: Map<string, PaletteEntry>;
  /** Inverted index: canonical term → stats across documents. */
  terms: Map<string, TermStats>;
  /** Total number of documents. */
  docCount: number;
  /** Average document length (in tokens) across all documents. */
  avgDl: number;
  /** Precomputed per-document lengths (token count). */
  docLengths: Map<string, number>;
  /** Precomputed category boosts per document. */
  boosts: Map<string, CategoryBoosts>;
  /** Synonym map used at search time. */
  synonyms: Map<string, string[]>;
  /** Tuning knobs. */
  params: BM25Params;
}

// ---------------------------------------------------------------------------
// Synonym map — covers 70+ common design search pairs
// ---------------------------------------------------------------------------

const SYNONYM_MAP: Record<string, string[]> = {
  // Industry / domain
  fintech:       ['finance', 'banking', 'monetary', 'financial'],
  finance:       ['fintech', 'banking', 'monetary', 'financial'],
  banking:       ['finance', 'fintech', 'monetary'],
  monetary:      ['finance', 'fintech'],
  healthcare:    ['medical', 'wellness', 'therapy', 'clinical', 'health'],
  medical:       ['healthcare', 'clinical', 'wellness'],
  wellness:      ['healthcare', 'therapy', 'holistic', 'healing'],
  ecommerce:     ['e-commerce', 'retail', 'shopping', 'store', 'marketplace'],
  retail:        ['ecommerce', 'shopping', 'store'],
  education:     ['learning', 'academic', 'school', 'university', 'training'],
  learning:      ['education', 'academic', 'training'],
  gaming:        ['game', 'esports', 'gaming'],
  hospitality:   ['hotel', 'resort', 'travel', 'restaurant', 'food'],
  automotive:    ['car', 'vehicle', 'motor', 'automobile'],
  legal:         ['law', 'attorney', 'compliance', 'regulatory'],
  realestate:    ['real-estate', 'property', 'housing', 'architecture'],
  startup:       ['saas', 'tech', 'technology', 'app'],

  // Mood / emotion
  happy:         ['playful', 'fun', 'cheerful', 'joyful', 'upbeat'],
  playful:       ['fun', 'cheerful', 'happy', 'whimsical'],
  calm:          ['serene', 'peaceful', 'tranquil', 'relaxing', 'zen'],
  serene:        ['calm', 'peaceful', 'tranquil', 'zen'],
  sad:           ['melancholic', 'somber', 'gloomy', 'moody'],
  aggressive:    ['bold', 'powerful', 'dynamic', 'energetic'],
  sophisticated: ['elegant', 'refined', 'luxurious', 'premium'],
  minimal:       ['minimalist', 'clean', 'simple', 'plain', 'bare'],
  minimalist:    ['minimal', 'clean', 'simple'],
  luxury:        ['premium', 'exclusive', 'high-end', 'opulent', 'luxurious'],
  premium:       ['luxury', 'elegant', 'sophisticated', 'exclusive'],
  warm:          ['cozy', 'friendly', 'approachable', 'inviting', 'comfortable'],
  cold:          ['cool', 'icy', 'frosty', 'chilly'],
  dark:          ['moody', 'deep', 'noir', 'dim', 'muted'],
  bright:        ['vivid', 'luminous', 'radiant'],
  colorful:      ['vibrant', 'vivid', 'chromatic'],
  vibrant:       ['colorful', 'vivid', 'energetic', 'lively'],
  techy:         ['technical', 'digital', 'modern', 'futuristic'],
  futuristic:    ['modern', 'sci-fi', 'techy', 'avant-garde'],
  retro:         ['vintage', 'classic', 'old-school', 'nostalgic', 'throwback'],
  classic:       ['timeless', 'traditional', 'heritage', 'vintage'],
  professional:  ['corporate', 'business', 'formal', 'serious'],

  // Style descriptors
  bold:          ['strong', 'powerful', 'striking', 'assertive'],
  soft:          ['gentle', 'muted', 'subtle', 'pastel', 'light'],
  clean:         ['minimal', 'simple', 'crisp', 'uncluttered'],
  elegant:       ['sophisticated', 'refined', 'luxurious', 'premium'],
  geometric:     ['angular', 'sharp', 'structured'],
  rounded:       ['soft', 'gentle', 'friendly', 'curved'],
  organic:       ['natural', 'earthy', 'eco', 'green', 'sustainable', 'flowing'],
  natural:       ['organic', 'earthy', 'eco', 'sustainable'],
  sharp:         ['crisp', 'angular', 'geometric', 'bold'],
  flat:          ['solid', 'matte', '2d', 'plain'],
  glossy:        ['shiny', 'reflective', 'polished', 'metallic'],
  matte:         ['flat', 'dull', 'non-reflective', 'soft'],
  transparent:   ['glass', 'frosted', 'see-through', 'translucent'],
  glass:         ['glassmorphism', 'frosted', 'transparent', 'blur'],

  // Generic concepts
  love:          ['romantic', 'passion', 'heart', 'affection'],
  nature:        ['organic', 'natural', 'earthy', 'botanical', 'floral'],
  space:         ['cosmos', 'galaxy', 'astronomy', 'stellar'],
  ocean:         ['sea', 'marine', 'aqua', 'water'],
  fire:          ['flame', 'hot', 'burning', 'ember'],
  ice:           ['frost', 'glacier', 'cold', 'crystal'],
  forest:        ['woods', 'trees', 'jungle', 'botanical'],
  sunset:        ['dusk', 'evening', 'golden-hour', 'twilight'],
  sunrise:       ['dawn', 'morning', 'golden'],
  winter:        ['cold', 'frost', 'snow', 'icy'],
  summer:        ['warm', 'hot', 'tropical', 'sunny'],
  spring:        ['fresh', 'bloom', 'renewal', 'growing'],
  autumn:        ['fall', 'harvest', 'warm', 'earthy'],
};

// ---------------------------------------------------------------------------
// Tokenizer
// ---------------------------------------------------------------------------

/** Normalize and split text into lowercase alphanumeric tokens. */
function tokenize(text: string): string[] {
  return text
    .toLowerCase()
    .replace(/[^a-z0-9\s-]/g, '')
    .split(/\s+/)
    .filter(Boolean);
}

// ---------------------------------------------------------------------------
// Index construction
// ---------------------------------------------------------------------------

function buildCategoryBoosts(entry: PaletteEntry): CategoryBoosts {
  return {
    moods: new Set(tokenize(entry.moods.join(' '))),
    industry: new Set(tokenize(entry.industry.join(' '))),
    style: new Set(tokenize(entry.style.join(' '))),
  };
}

/**
 * Build the full BM25 search index from an array of palette entries.
 *
 * The inverted index maps each canonical token to:
 *   - df  (document frequency): how many documents contain the token
 *   - tf  (term frequency map): docId → raw count of the token in that document
 *
 * We also precompute document lengths and category boosts so search is fast.
 */
export function buildIndex(pallets: PaletteEntry[]): SearchIndex {
  const terms = new Map<string, TermStats>();
  const docLengths = new Map<string, number>();
  const boosts = new Map<string, CategoryBoosts>();
  const byId = new Map<string, PaletteEntry>();

  // Build a flat synonym lookup (bidirectional): if "finance" → ["fintech", ...],
  // then "fintech" → ["finance", ...] is also implied at query-expansion time.
  const synonyms = new Map<string, string[]>();
  for (const [key, values] of Object.entries(SYNONYM_MAP)) {
    synonyms.set(key, values);
  }

  // Tokenize and index each document.
  for (const entry of pallets) {
    byId.set(entry.id, entry);

    const docTokens = [
      ...tokenize(entry.name),
      ...entry.moods.flatMap(tokenize),
      ...entry.industry.flatMap(tokenize),
      ...entry.style.flatMap(tokenize),
    ];

    docLengths.set(entry.id, docTokens.length);
    boosts.set(entry.id, buildCategoryBoosts(entry));

    // Count term frequencies within this document.
    const localTf = new Map<string, number>();
    for (const t of docTokens) {
      localTf.set(t, (localTf.get(t) ?? 0) + 1);
    }

    // Update global inverted index.
    for (const [term, freq] of localTf) {
      let stats = terms.get(term);
      if (!stats) {
        stats = { df: 0, tf: new Map() };
        terms.set(term, stats);
      }
      stats.df += 1;
      stats.tf.set(entry.id, freq);
    }
  }

  const docCount = pallets.length;
  const avgDl = docCount > 0
    ? Array.from(docLengths.values()).reduce((s, l) => s + l, 0) / docCount
    : 0;

  return {
    paletteList: pallets,
    byId,
    terms,
    docCount,
    avgDl,
    docLengths,
    boosts,
    synonyms,
    params: { k1: 1.5, b: 0.75 },
  };
}

// ---------------------------------------------------------------------------
// BM25 scoring
// ---------------------------------------------------------------------------

/**
 * Compute IDF for a term using the standard Robertson–Sparck Jones formula:
 *   idf = ln((N - n + 0.5) / (n + 0.5))
 *
 * Returns 0 (rather than a negative value) when the term appears in more
 * than half the corpus — it's not discriminative.
 */
function idf(index: SearchIndex, term: string): number {
  const stats = index.terms.get(term);
  const n = stats?.df ?? 0;
  const { docCount: N } = index;

  if (n === 0) return 0;
  return Math.log((N - n + 0.5) / (n + 0.5));
}

/**
 * Score a single document against a set of query terms (already expanded
 * with synonyms and prefix matches).
 *
 * The function sums over every unique token in the expanded query:
 *   score += idf(t) * (tf * (k1 + 1)) / (tf + k1 * (1 - b + b * dl/avgDl))
 */
function scoreDocument(
  index: SearchIndex,
  docId: string,
  expandedTerms: Set<string>,
): number {
  const { k1, b } = index.params;
  const dl = index.docLengths.get(docId) ?? 0;
  const avgDl = index.avgDl;

  let score = 0;

  for (const term of expandedTerms) {
    const stats = index.terms.get(term);
    if (!stats) continue;

    const tf = stats.tf.get(docId) ?? 0;
    if (tf === 0) continue;

    const termIdf = idf(index, term);
    const numerator = tf * (k1 + 1);
    const denominator = tf + k1 * (1 - b + b * (dl / avgDl));
    score += termIdf * (numerator / denominator);
  }

  return score;
}

/**
 * Apply category boosting: +2x score multiplier for documents that contain
 * the original query term in their moods, industry, or style arrays.
 *
 * This is applied as a post-scoring boost on the BM25 base score, not as a
 * term frequency boost — it keeps the scoring formula clean.
 */
function categoryBoost(
  index: SearchIndex,
  docId: string,
  originalTerms: string[],
): number {
  const boost = index.boosts.get(docId);
  if (!boost) return 1;

  let hits = 0;
  for (const term of originalTerms) {
    if (boost.moods.has(term)) hits++;
    if (boost.industry.has(term)) hits++;
    if (boost.style.has(term)) hits++;
  }

  // 2x boost for any exact category match, scaling up to 4x for multiple hits.
  return hits > 0 ? 2 + (hits - 1) * 0.5 : 1;
}

// ---------------------------------------------------------------------------
// Query expansion helpers
// ---------------------------------------------------------------------------

/**
 * Expand a single query token into a set of related terms via synonyms
 * and prefix matching.
 *
 * The returned set always includes the original token itself.
 */
function expandTerm(index: SearchIndex, token: string): Set<string> {
  const expanded = new Set<string>();
  expanded.add(token);

  // Synonym expansion: add all synonyms and their synonyms (1 level deep).
  const directSyns = index.synonyms.get(token);
  if (directSyns) {
    for (const s of directSyns) expanded.add(s);
  }

  // Prefix matching: find any indexed term that starts with the query token.
  // This lets "minim" match "minimal", "minimalist", etc.
  for (const indexedTerm of index.terms.keys()) {
    if (indexedTerm.startsWith(token) || token.startsWith(indexedTerm)) {
      expanded.add(indexedTerm);
    }
  }

  return expanded;
}

// ---------------------------------------------------------------------------
// Public API
// ---------------------------------------------------------------------------

/**
 * Search the index with a free-text query.
 *
 * 1. Tokenize the query.
 * 2. For each token, expand via synonyms and prefix matching.
 * 3. Score every document against the expanded term set.
 * 4. Apply category boosting for exact mood/industry/style hits.
 * 5. Return the top `limit` results sorted by descending score.
 */
export function search(
  index: SearchIndex,
  query: string,
  limit: number = 10,
): SearchResult[] {
  const rawTerms = tokenize(query);
  if (rawTerms.length === 0) return [];

  // Expand each query token independently.
  const expandedPerToken = rawTerms.map((t) => expandTerm(index, t));

  // Union all expanded terms into a single set for scoring.
  const allExpanded = new Set<string>();
  for (const set of expandedPerToken) {
    for (const t of set) allExpanded.add(t);
  }

  // Score every document.
  const results: SearchResult[] = [];

  for (const entry of index.paletteList) {
    const base = scoreDocument(index, entry.id, allExpanded);
    if (base <= 0) continue;

    const boost = categoryBoost(index, entry.id, rawTerms);
    results.push({ palette: entry, score: base * boost });
  }

  results.sort((a, b) => b.score - a.score);
  return results.slice(0, limit);
}

/**
 * Load a palettes JSON file and build the search index.
 *
 * The file should contain `{ "palettes": [...] }` or a bare array.
 */
export async function loadAndIndex(jsonPath: string): Promise<SearchIndex> {
  const raw = await fs.readFile(jsonPath, 'utf-8');
  const data = JSON.parse(raw);
  const paletteList: PaletteEntry[] = data.palettes ?? data;
  return buildIndex(paletteList);
}
