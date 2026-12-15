import { describe, it, expect } from 'vitest';
import { buildIndex, search, PaletteEntry } from '../src/search/engine.js';
import * as fs from 'fs';
import path from 'path';

// Load real palettes
const palettesData = JSON.parse(
  fs.readFileSync(path.join(process.cwd(), 'data/palettes.json'), 'utf-8')
);
const realPalettes: PaletteEntry[] = palettesData.palettes;

// Generate synthetic palettes to reach 1000+
function generateSyntheticPalettes(count: number): PaletteEntry[] {
  const moods = ['corporate', 'playful', 'minimal', 'modern', 'elegant', 'brutalist', 'luxury', 'warm', 'cool', 'bold'];
  const industries = ['finance', 'healthcare', 'education', 'gaming', 'ecommerce', 'tech', 'food', 'travel'];
  const styles = ['dark', 'light', 'vibrant', 'muted', 'pastel', 'neon', 'earth', 'monochrome'];

  const synthetics: PaletteEntry[] = [];
  for (let i = 0; i < count; i++) {
    const base = realPalettes[i % realPalettes.length];
    synthetics.push({
      ...base,
      id: `${base.id}-synth-${i}`,
      name: `${base.name} Variant ${i}`,
      moods: [moods[i % moods.length]],
      industry: [industries[i % industries.length]],
      style: [styles[i % styles.length]],
    });
  }
  return synthetics;
}

describe('BM25 Search Benchmark', () => {
  const allPalettes = [...realPalettes, ...generateSyntheticPalettes(1000 - realPalettes.length)];
  const index = buildIndex(allPalettes);

  it(`indexes ${allPalettes.length} palettes`, () => {
    expect(index.docCount).toBe(allPalettes.length);
  });

  it('searches 1000+ palettes within 50ms', () => {
    const start = performance.now();
    for (let i = 0; i < 100; i++) {
      search(index, 'fintech dark modern', 10);
    }
    const elapsed = performance.now() - start;
    const avgPerQuery = elapsed / 100;
    console.log(`Average search time: ${avgPerQuery.toFixed(2)}ms over 100 queries on ${allPalettes.length} palettes`);
    expect(avgPerQuery).toBeLessThan(50); // Must be under 50ms per query
  });

  it('searches with synonyms within 50ms', () => {
    const start = performance.now();
    search(index, 'healthcare medical wellness', 10);
    const elapsed = performance.now() - start;
    console.log(`Synonym search: ${elapsed.toFixed(2)}ms`);
    expect(elapsed).toBeLessThan(50);
  });

  it('searches with prefix matching within 50ms', () => {
    const start = performance.now();
    search(index, 'minim lux play', 10);
    const elapsed = performance.now() - start;
    console.log(`Prefix search: ${elapsed.toFixed(2)}ms`);
    expect(elapsed).toBeLessThan(50);
  });

  it('index build for 1000 palettes completes within 500ms', () => {
    const start = performance.now();
    buildIndex(allPalettes);
    const elapsed = performance.now() - start;
    console.log(`Index build: ${elapsed.toFixed(2)}ms for ${allPalettes.length} palettes`);
    expect(elapsed).toBeLessThan(500);
  });
});
