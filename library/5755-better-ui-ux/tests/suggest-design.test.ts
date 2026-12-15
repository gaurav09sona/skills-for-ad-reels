import { describe, it, expect } from 'vitest';
import { suggestDesignSystem } from '../src/tools/suggestDesignSystem.js';

describe('suggestDesignSystem', () => {
  it('returns 3 candidates', async () => {
    const result = await suggestDesignSystem('TestApp', 'A test app', 'minimal');
    expect(result.candidates.length).toBe(3);
    expect(result.customColorsApplied).toBe(false);
  });

  it('each candidate has required fields', async () => {
    const result = await suggestDesignSystem('TestApp', 'A test app', 'modern');
    for (const c of result.candidates) {
      expect(c.name).toBeTruthy();
      expect(c.description).toBeTruthy();
      expect(c.headingFont.family).toBeTruthy();
      expect(c.bodyFont.family).toBeTruthy();
      expect(c.colorPalette.primary).toMatch(/^#[0-9A-Fa-f]{6}$/);
      expect(c.colorPalette.secondary).toMatch(/^#[0-9A-Fa-f]{6}$/);
      expect(c.colorPalette.accent).toMatch(/^#[0-9A-Fa-f]{6}$/);
      expect(c.colorPalette.background).toMatch(/^#[0-9A-Fa-f]{6}$/);
      expect(c.colorPalette.text).toMatch(/^#[0-9A-Fa-f]{6}$/);
      expect(c.iconSet.set).toMatch(/^(lucide|phosphor|tabler)$/);
      expect(c.typeScale.h1).toBeTruthy();
      expect(c.typeScale.h6).toBeTruthy();
      expect(c.paletteId).toBeTruthy();
    }
  });

  it('applies custom colors when provided', async () => {
    const result = await suggestDesignSystem('TestApp', 'A test app', 'minimal', {
      primary: '#FF0000',
      secondary: '#00FF00',
    });
    expect(result.customColorsApplied).toBe(true);
    expect(result.candidates[0].colorPalette.primary).toBe('#FF0000');
    expect(result.candidates[0].colorPalette.secondary).toBe('#00FF00');
    // Non-specified colors should use palette defaults
    expect(result.candidates[0].colorPalette.accent).toMatch(/^#[0-9A-Fa-f]{6}$/);
  });

  it('includes WCAG metadata', async () => {
    const result = await suggestDesignSystem('TestApp', 'A test app', 'minimal');
    for (const c of result.candidates) {
      expect(typeof c.wcagAA).toBe('boolean');
      expect(typeof c.wcagAAA).toBe('boolean');
    }
  });

  it('works with different moods', async () => {
    const moods = ['corporate', 'playful', 'luxury', 'tech', 'health'];
    for (const mood of moods) {
      const result = await suggestDesignSystem('TestApp', 'A test app', mood);
      expect(result.candidates.length).toBeGreaterThan(0);
    }
  });
});
