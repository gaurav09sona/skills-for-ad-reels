import { describe, it, expect, beforeAll } from 'vitest';
import { buildIndex, search, SearchIndex, PaletteEntry } from '../src/search/engine.js';

const TEST_PALETTES: PaletteEntry[] = [
  {
    id: 'fintech-corporate',
    name: 'Fintech Corporate',
    colors: ['#1A2332', '#D4AF37', '#FFFFFF', '#F5F5F5', '#0F172A'],
    moods: ['corporate', 'professional', 'trustworthy'],
    industry: ['finance', 'fintech', 'banking'],
    style: ['dark', 'premium'],
  },
  {
    id: 'playful-startup',
    name: 'Playful Startup',
    colors: ['#FF6B6B', '#4ECDC4', '#FFE66D', '#F7FFF7', '#2F2F2F'],
    moods: ['playful', 'fun', 'energetic'],
    industry: ['tech', 'startup', 'saas'],
    style: ['vibrant', 'colorful'],
  },
  {
    id: 'healthcare-calm',
    name: 'Healthcare Calm',
    colors: ['#059669', '#34D399', '#F0FDF4', '#FFFFFF', '#064E3B'],
    moods: ['calm', 'serene', 'trustworthy'],
    industry: ['healthcare', 'medical', 'wellness'],
    style: ['clean', 'minimal'],
  },
  {
    id: 'dark-luxury',
    name: 'Dark Luxury',
    colors: ['#1A1A1A', '#C5A059', '#FFFFFF', '#F9F9F9', '#000000'],
    moods: ['luxury', 'elegant', 'sophisticated'],
    industry: ['fashion', 'beauty', 'lifestyle'],
    style: ['dark', 'premium', 'elegant'],
  },
  {
    id: 'minimal-clean',
    name: 'Minimal Clean',
    colors: ['#111111', '#666666', '#FFFFFF', '#F0F0F0', '#222222'],
    moods: ['minimal', 'clean', 'simple'],
    industry: ['tech', 'saas'],
    style: ['minimal', 'clean'],
  },
];

describe('BM25 Search Engine', () => {
  let index: SearchIndex;

  beforeAll(() => {
    index = buildIndex(TEST_PALETTES);
  });

  it('builds an index with correct document count', () => {
    expect(index.docCount).toBe(5);
    expect(index.byId.size).toBe(5);
  });

  it('builds inverted index with terms', () => {
    expect(index.terms.size).toBeGreaterThan(0);
    expect(index.terms.has('fintech')).toBe(true);
    expect(index.terms.has('playful')).toBe(true);
  });

  it('returns results for exact mood match', () => {
    const results = search(index, 'fintech', 5);
    expect(results.length).toBeGreaterThan(0);
    expect(results[0].palette.id).toBe('fintech-corporate');
  });

  it('returns results for synonym expansion', () => {
    // "finance" should match "fintech" via synonym map
    const results = search(index, 'finance', 5);
    expect(results.length).toBeGreaterThan(0);
    const ids = results.map((r) => r.palette.id);
    expect(ids).toContain('fintech-corporate');
  });

  it('returns results for prefix matching', () => {
    // "minim" should match "minimal" via prefix
    const results = search(index, 'minim', 5);
    expect(results.length).toBeGreaterThan(0);
    const ids = results.map((r) => r.palette.id);
    expect(ids).toContain('minimal-clean');
  });

  it('returns results for multi-word queries', () => {
    const results = search(index, 'dark luxury', 5);
    expect(results.length).toBeGreaterThan(0);
    expect(results[0].palette.id).toBe('dark-luxury');
  });

  it('respects limit parameter', () => {
    const results = search(index, 'tech', 2);
    expect(results.length).toBeLessThanOrEqual(2);
  });

  it('returns empty array for no-match query', () => {
    const results = search(index, 'zzzznonexistent', 5);
    expect(results.length).toBe(0);
  });

  it('returns empty array for empty query', () => {
    const results = search(index, '', 5);
    expect(results.length).toBe(0);
  });

  it('scores higher for exact category matches', () => {
    const results = search(index, 'playful', 5);
    expect(results.length).toBeGreaterThan(0);
    // "playful" is an exact mood for playful-startup
    expect(results[0].palette.id).toBe('playful-startup');
  });

  it('handles healthcare synonym correctly', () => {
    const results = search(index, 'medical', 5);
    expect(results.length).toBeGreaterThan(0);
    const ids = results.map((r) => r.palette.id);
    expect(ids).toContain('healthcare-calm');
  });

  it('handles "serene" matching healthcare palette via synonym', () => {
    const results = search(index, 'serene', 5);
    expect(results.length).toBeGreaterThan(0);
    const ids = results.map((r) => r.palette.id);
    expect(ids).toContain('healthcare-calm');
  });
});
