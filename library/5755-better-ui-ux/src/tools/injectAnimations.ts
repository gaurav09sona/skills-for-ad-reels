import * as cheerio from 'cheerio';

/**
 * Animation types supported by the inject_animations tool.
 */
export type AnimationType =
  | 'scroll-reveal'
  | 'stagger'
  | 'pin-scrub'
  | 'hover-lift'
  | 'combination';

/**
 * Configuration for animation injection.
 */
export interface AnimationConfig {
  type: AnimationType;
  triggerSelector?: string;
  duration?: number;
  ease?: string;
  yOffset?: number;
  staggerDelay?: number;
}

/**
 * Tool 4: inject_animations
 * Adds GSAP + ScrollTrigger powered animations to HTML code.
 * Supports scroll-reveal, stagger, pin-scrub, hover-lift, and combination modes.
 */
export async function injectAnimations(
  htmlCode: string,
  config: AnimationConfig = { type: 'scroll-reveal' }
) {
  // Use default htmlparser mode (not xmlMode) for correct HTML parsing
  const $ = cheerio.load(htmlCode);

  const duration = config.duration || 0.8;
  const ease = config.ease || 'power3.out';
  const yOffset = config.yOffset || 40;
  const staggerDelay = config.staggerDelay || 0.1;

  const animatableSelectors = 'div, section, article, h1, h2, h3, p, img';
  const interactiveSelectors = 'button, a, .card';

  // Add animation target classes based on config type
  switch (config.type) {
    case 'scroll-reveal':
      $(animatableSelectors).each((_, el) => { $(el).addClass('gsap-reveal'); });
      $(interactiveSelectors).each((_, el) => { $(el).addClass('gsap-hover'); });
      break;

    case 'stagger':
      $('ul, ol, .grid, .list, [class*="grid"]').each((_, list) => {
        $(list).children().each((i, child) => {
          $(child).addClass('gsap-stagger-item').attr('data-stagger-index', String(i));
        });
        $(list).addClass('gsap-stagger-container');
      });
      $('div').each((_, el) => {
        const $el = $(el);
        if (
          $el.children().length > 2 &&
          !$el.hasClass('gsap-stagger-container') &&
          $el.find('.gsap-stagger-item').length === 0
        ) {
          $el.children().each((i, child) => {
            $(child).addClass('gsap-stagger-item').attr('data-stagger-index', String(i));
          });
          $el.addClass('gsap-stagger-container');
        }
      });
      break;

    case 'pin-scrub':
      $('section, .hero, .banner, [class*="hero"], [class*="banner"]').each((_, el) => {
        $(el).addClass('gsap-pin-section').attr('data-scrub', 'true');
      });
      break;

    case 'hover-lift':
      $(interactiveSelectors).each((_, el) => { $(el).addClass('gsap-hover'); });
      break;

    case 'combination':
      $(animatableSelectors).each((_, el) => { $(el).addClass('gsap-reveal'); });
      $(interactiveSelectors).each((_, el) => { $(el).addClass('gsap-hover'); });
      $('ul, ol, .grid, .list').each((_, list) => {
        $(list).children().each((i, child) => {
          $(child).addClass('gsap-stagger-item').attr('data-stagger-index', String(i));
        });
        $(list).addClass('gsap-stagger-container');
      });
      break;
  }

  // Build GSAP JavaScript code
  let js = `// Better-UI-UX Animation Setup (GSAP + ScrollTrigger)\n`;
  js += `// Include GSAP: <script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js"><\/script>\n`;
  js += `// Include ScrollTrigger: <script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/ScrollTrigger.min.js"><\/script>\n\n`;
  js += `gsap.registerPlugin(ScrollTrigger);\n\n`;

  if (['scroll-reveal', 'combination'].includes(config.type)) {
    js += `// Scroll Reveal Animations\n`;
    js += `document.querySelectorAll('.gsap-reveal').forEach((el) => {\n`;
    js += `  gsap.from(el, {\n`;
    js += `    opacity: 0, y: ${yOffset},\n`;
    js += `    duration: ${duration}, ease: '${ease}',\n`;
    js += `    scrollTrigger: { trigger: el, start: 'top 85%', toggleActions: 'play none none none' }\n`;
    js += `  });\n`;
    js += `});\n\n`;
  }

  if (['stagger', 'combination'].includes(config.type)) {
    js += `// Stagger Animations\n`;
    js += `document.querySelectorAll('.gsap-stagger-container').forEach((container) => {\n`;
    js += `  const items = container.querySelectorAll('.gsap-stagger-item');\n`;
    js += `  gsap.from(items, {\n`;
    js += `    opacity: 0, y: ${Math.round(yOffset * 0.75)}, stagger: ${staggerDelay},\n`;
    js += `    duration: ${duration}, ease: '${ease}',\n`;
    js += `    scrollTrigger: { trigger: container, start: 'top 80%' }\n`;
    js += `  });\n`;
    js += `});\n\n`;
  }

  if (['pin-scrub', 'combination'].includes(config.type)) {
    js += `// Pin + Scrub Animations\n`;
    js += `document.querySelectorAll('.gsap-pin-section').forEach((section) => {\n`;
    js += `  gsap.to(section, {\n`;
    js += `    yPercent: -10, ease: 'none',\n`;
    js += `    scrollTrigger: {\n`;
    js += `      trigger: section, start: 'top top',\n`;
    js += `      end: '+=' + (window.innerHeight * 1.5), scrub: true, pin: true\n`;
    js += `    }\n`;
    js += `  });\n`;
    js += `});\n\n`;
  }

  if (['hover-lift', 'scroll-reveal', 'combination'].includes(config.type)) {
    js += `// Hover interactions are handled via CSS (gsap-hover class)\n`;
  }

  js += `\n// Cleanup: call to kill all ScrollTriggers on unmount\n`;
  js += `function cleanupAnimations() {\n`;
  js += `  ScrollTrigger.getAll().forEach(st => st.kill());\n`;
  js += `}\n`;

  let css = `
    .gsap-reveal { opacity: 0; transform: translateY(${yOffset}px); }
    .gsap-stagger-item { opacity: 0; transform: translateY(${Math.round(yOffset * 0.75)}px); }
    .gsap-hover { transition: transform 0.2s cubic-bezier(0.4, 0, 0.2, 1), box-shadow 0.2s cubic-bezier(0.4, 0, 0.2, 1); }
    .gsap-hover:hover { transform: translateY(-4px); box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1); }
    .gsap-pin-section { min-height: 100vh; display: flex; align-items: center; justify-content: center; }
  `;

  const requiredLibraries = ['gsap', '@gsap/scrolltrigger'];

  return {
    html: $.html(),
    css,
    js,
    requiredLibraries,
    setupInstructions: {
      npm: 'npm install gsap',
      cdn: [
        'https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js',
        'https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/ScrollTrigger.min.js',
      ],
      note: 'Include both GSAP core and ScrollTrigger plugin. Call cleanupAnimations() to remove all ScrollTriggers on unmount.',
    },
  };
}
