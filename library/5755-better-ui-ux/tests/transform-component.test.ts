import { describe, it, expect } from 'vitest';
import { transformComponent } from '../src/tools/transformComponent.js';

describe('transformComponent', () => {
  it('applies glassmorphism style', async () => {
    const result = await transformComponent('<div><button>Click</button></div>', 'glassmorphism');
    expect(result.html).toContain('glass-button');
    expect(result.html).toContain('glass-card');
    expect(result.css).toContain('.glass-card');
    expect(result.css).toContain('.glass-button');
    expect(result.requiredLibraries).toContain('gsap');
  });

  it('applies neumorphism style', async () => {
    const result = await transformComponent('<div><button>Click</button></div>', 'neumorphism');
    expect(result.html).toContain('neu-button');
    expect(result.html).toContain('neu-card');
    expect(result.css).toContain('.neu-card');
    expect(result.css).toContain('.neu-button');
  });

  it('applies brutalist style', async () => {
    const result = await transformComponent('<div><button>Click</button></div>', 'brutalist');
    expect(result.html).toContain('brutal-button');
    expect(result.html).toContain('brutal-card');
    expect(result.css).toContain('.brutal-card');
    expect(result.css).toContain('.brutal-button');
  });

  it('applies minimal animated style', async () => {
    const result = await transformComponent('<div><button>Click</button></div>', 'minimal animated');
    expect(result.html).toContain('minimal-button');
    expect(result.html).toContain('minimal-card');
    expect(result.css).toContain('.minimal-card');
    expect(result.css).toContain('.minimal-button');
    expect(result.requiredLibraries).toContain('gsap');
  });

  it('adds Lucide icon to buttons without icons', async () => {
    const result = await transformComponent('<button>Submit</button>', 'glassmorphism');
    expect(result.html).toContain('data-lucide="sparkles"');
    expect(result.requiredLibraries).toContain('lucide');
    expect(result.js).toContain('lucide.createIcons()');
  });

  it('does not add icon to buttons that already have one', async () => {
    const result = await transformComponent(
      '<button><svg>icon</svg>Submit</button>',
      'glassmorphism'
    );
    expect(result.html).not.toContain('data-lucide="sparkles"');
  });

  it('returns all required fields', async () => {
    const result = await transformComponent('<div>Content</div>', 'glassmorphism');
    expect(typeof result.html).toBe('string');
    expect(typeof result.css).toBe('string');
    expect(typeof result.js).toBe('string');
    expect(Array.isArray(result.requiredLibraries)).toBe(true);
  });
});
