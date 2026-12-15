import { describe, it, expect } from 'vitest';
import { generateLogo } from '../src/tools/generateLogo.js';

describe('generateLogo', () => {
  it('generates minimal logo', async () => {
    const result = await generateLogo('Acme', 'minimal');
    expect(result.svg).toContain('<svg');
    expect(result.svg).toContain('</svg>');
    expect(result.svg).toContain('Acme'.charAt(0));
    expect(result.style).toBe('minimal');
    expect(result.companyName).toBe('Acme');
  });

  it('generates geometric logo', async () => {
    const result = await generateLogo('TestCo', 'geometric');
    expect(result.svg).toContain('<rect');
    expect(result.svg).toContain('<circle');
    expect(result.style).toBe('geometric');
  });

  it('generates abstract logo', async () => {
    const result = await generateLogo('WaveApp', 'abstract');
    expect(result.svg).toContain('<path');
    expect(result.svg).toContain('<circle');
    expect(result.style).toBe('abstract');
  });

  it('defaults to minimal style', async () => {
    const result = await generateLogo('DefaultCo');
    expect(result.style).toBe('minimal');
  });

  it('uses correct primary color', async () => {
    const result = await generateLogo('ColorCo', 'minimal');
    expect(result.svg).toContain('#2563EB');
  });

  it('geometric logo uses both colors', async () => {
    const result = await generateLogo('ColorCo', 'geometric');
    expect(result.svg).toContain('#2563EB');
    expect(result.svg).toContain('#7C3AED');
  });

  it('handles single-letter company name', async () => {
    const result = await generateLogo('X', 'minimal');
    expect(result.svg).toContain('X');
  });

  it('handles long company name', async () => {
    const result = await generateLogo('Very Long Company Name', 'minimal');
    expect(result.svg).toContain('V');
  });
});
