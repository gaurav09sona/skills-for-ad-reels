import { describe, it, expect } from 'vitest';
import { injectAnimations } from '../src/tools/injectAnimations.js';

describe('injectAnimations', () => {
  const sampleHtml = '<div><section><h1>Title</h1><p>Text</p></section></div>';

  it('generates GSAP JavaScript', async () => {
    const result = await injectAnimations(sampleHtml, { type: 'scroll-reveal' });
    expect(result.js).toContain('gsap.registerPlugin(ScrollTrigger)');
    expect(result.js).toContain('gsap.from');
    expect(result.js).toContain('scrollTrigger');
  });

  it('includes CSS base styles', async () => {
    const result = await injectAnimations(sampleHtml, { type: 'scroll-reveal' });
    expect(result.css).toContain('.gsap-reveal');
    expect(result.css).toContain('.gsap-hover');
  });

  it('annotates HTML with animation classes', async () => {
    const result = await injectAnimations(sampleHtml, { type: 'scroll-reveal' });
    expect(result.html).toContain('gsap-reveal');
  });

  it('includes cleanup function', async () => {
    const result = await injectAnimations(sampleHtml, { type: 'scroll-reveal' });
    expect(result.js).toContain('cleanupAnimations');
    expect(result.js).toContain('ScrollTrigger.getAll().forEach(st => st.kill())');
  });

  it('reports required libraries', async () => {
    const result = await injectAnimations(sampleHtml, { type: 'scroll-reveal' });
    expect(result.requiredLibraries).toContain('gsap');
    expect(result.requiredLibraries).toContain('@gsap/scrolltrigger');
  });

  it('includes CDN URLs in setup instructions', async () => {
    const result = await injectAnimations(sampleHtml, { type: 'scroll-reveal' });
    expect(result.setupInstructions.cdn.length).toBe(2);
    expect(result.setupInstructions.cdn[0]).toContain('gsap');
    expect(result.setupInstructions.npm).toContain('gsap');
  });

  it('supports stagger mode', async () => {
    const listHtml = '<ul><li>1</li><li>2</li><li>3</li></ul>';
    const result = await injectAnimations(listHtml, { type: 'stagger' });
    expect(result.html).toContain('gsap-stagger-container');
    expect(result.html).toContain('gsap-stagger-item');
    expect(result.js).toContain('stagger');
  });

  it('supports pin-scrub mode', async () => {
    const result = await injectAnimations('<section>Content</section>', { type: 'pin-scrub' });
    expect(result.html).toContain('gsap-pin-section');
    expect(result.js).toContain('scrub: true');
    expect(result.js).toContain('pin: true');
  });

  it('supports combination mode', async () => {
    const result = await injectAnimations(sampleHtml, { type: 'combination' });
    expect(result.html).toContain('gsap-reveal');
    expect(result.js).toContain('gsap.from');
  });

  it('respects custom duration', async () => {
    const result = await injectAnimations(sampleHtml, { type: 'scroll-reveal', duration: 1.5 });
    expect(result.js).toContain('duration: 1.5');
  });

  it('respects custom yOffset', async () => {
    const result = await injectAnimations(sampleHtml, { type: 'scroll-reveal', yOffset: 80 });
    expect(result.js).toContain('y: 80');
    expect(result.css).toContain('translateY(80px)');
  });
});
