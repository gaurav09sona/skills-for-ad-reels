import { describe, it, expect } from 'vitest';
import { generateIcon } from '../src/tools/generateIcon.js';

describe('generateIcon', () => {
  it('generates a valid SVG for known icon', async () => {
    const result = await generateIcon('home');
    expect(result.error).toBeUndefined();
    expect(result.svg).toContain('<svg');
    expect(result.svg).toContain('</svg>');
    expect(result.name).toBe('home');
    expect(result.size).toBe(24);
  });

  it('returns error for unknown icon', async () => {
    const result = await generateIcon('nonexistent');
    expect(result.error).toBeTruthy();
    expect(result.availableIcons).toContain('home');
    expect(result.availableIcons).toContain('search');
  });

  it('applies custom color', async () => {
    const result = await generateIcon('heart', { color: '#FF0000' });
    expect(result.svg).toContain('#FF0000');
    expect(result.color).toBe('#FF0000');
  });

  it('applies custom size', async () => {
    const result = await generateIcon('star', { size: 48 });
    expect(result.svg).toContain('width="48"');
    expect(result.svg).toContain('height="48"');
    expect(result.size).toBe(48);
  });

  it('applies fill mode', async () => {
    const result = await generateIcon('zap', { fill: true, color: '#FFC107' });
    expect(result.fill).toBe(true);
    expect(result.svg).toContain('fill="#FFC107"');
  });

  it('generates animation CSS when animated', async () => {
    const result = await generateIcon('search', { animated: true, animationType: 'spin' });
    expect(result.animated).toBe(true);
    expect(result.animationType).toBe('spin');
    expect(result.css).toContain('icon-spin');
    expect(result.svg).toContain('icon-spin');
  });

  it('supports all animation types', async () => {
    const types = ['spin', 'bounce', 'draw', 'pulse'] as const;
    for (const t of types) {
      const result = await generateIcon('bell', { animated: true, animationType: t });
      expect(result.animationType).toBe(t);
      expect(result.css).toContain(`icon-${t}`);
    }
  });

  it('lists all available icons', async () => {
    const result = await generateIcon('home');
    expect(result.availableIcons.length).toBeGreaterThanOrEqual(20);
    expect(result.availableIcons).toContain('home');
    expect(result.availableIcons).toContain('search');
    expect(result.availableIcons).toContain('heart');
    expect(result.availableIcons).toContain('settings');
  });

  it('all available icons generate valid SVG', async () => {
    const result = await generateIcon('home');
    for (const name of result.availableIcons) {
      const icon = await generateIcon(name);
      expect(icon.error).toBeUndefined();
      expect(icon.svg).toContain('<svg');
      expect(icon.shapeCount).toBeGreaterThan(0);
    }
  });
});
