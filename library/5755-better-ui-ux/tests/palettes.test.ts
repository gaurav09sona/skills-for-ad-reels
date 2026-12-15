import { describe, it, expect } from 'vitest';
import { searchPalettes } from '../src/tools/searchPalettes.js';

describe('searchPalettes', () => {
  it('returns results for a valid query', async () => {
    const result = await searchPalettes('fintech', 5);
    expect(result.query).toBe('fintech');
    expect(result.results.length).toBeGreaterThan(0);
    expect(result.totalFound).toBeGreaterThan(0);
  });

  it('each result has required fields', async () => {
    const result = await searchPalettes('minimal', 3);
    for (const r of result.results) {
      expect(r.id).toBeTruthy();
      expect(r.name).toBeTruthy();
      expect(typeof r.score).toBe('number');
      expect(r.score).toBeGreaterThan(0);
      expect(Array.isArray(r.moods)).toBe(true);
      expect(Array.isArray(r.industry)).toBe(true);
      expect(Array.isArray(r.style)).toBe(true);
      expect(Array.isArray(r.colors)).toBe(true);
      expect(r.colors.length).toBe(5);
    }
  });

  it('respects limit parameter', async () => {
    const result = await searchPalettes('dark', 2);
    expect(result.results.length).toBeLessThanOrEqual(2);
  });

  it('finds palettes via synonym expansion', async () => {
    // "medical" should find healthcare palettes
    const result = await searchPalettes('medical', 5);
    expect(result.results.length).toBeGreaterThan(0);
    const ids = result.results.map((r: any) => r.id);
    expect(ids.some((id: string) => id.includes('health'))).toBe(true);
  });

  it('returns empty for nonsense query', async () => {
    const result = await searchPalettes('xyzzyplugh', 5);
    expect(result.results.length).toBe(0);
  });

  it('finds luxury palettes', async () => {
    const result = await searchPalettes('luxury elegant', 5);
    expect(result.results.length).toBeGreaterThan(0);
  });
});
