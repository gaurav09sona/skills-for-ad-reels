import * as cheerio from 'cheerio';
import { GLASSMORPHISM_CSS, NEUMORPHISM_CSS, BRUTALIST_CSS, MINIMAL_ANIMATED_CSS } from '../knowledge/templates/styles.js';

/**
 * Tool 2: transform_component
 * Takes source HTML/JSX and applies a target style transformation.
 * Returns the transformed HTML, required CSS, initialization JS, and library dependencies.
 */
export async function transformComponent(sourceCode: string, targetStyle: string) {
  // Use htmlparser2 mode (not xmlMode) for correct HTML parsing
  const $ = cheerio.load(sourceCode);
  const requiredLibraries: string[] = [];

  // Apply style-specific CSS classes to elements
  switch (targetStyle) {
    case 'glassmorphism':
      $('button').addClass('glass-button');
      $('div').each((_, el) => {
        if ($(el).children().length > 0) {
          $(el).addClass('glass-card');
        }
      });
      requiredLibraries.push('gsap');
      break;

    case 'neumorphism':
      $('button').addClass('neu-button');
      $('div').addClass('neu-card');
      break;

    case 'brutalist':
      $('button').addClass('brutal-button');
      $('div').each((_, el) => {
        if ($(el).children().length > 0) {
          $(el).addClass('brutal-card');
        }
      });
      break;

    case 'minimal animated':
      $('button').addClass('minimal-button');
      $('div').each((_, el) => {
        if ($(el).children().length > 0) {
          $(el).addClass('minimal-card');
        }
      });
      requiredLibraries.push('gsap');
      break;

    default:
      break;
  }

  // Add Lucide icon to buttons that do not already have one
  $('button').each((_, el) => {
    if ($(el).find('i, svg').length === 0) {
      const text = $(el).text();
      $(el).html(`<i data-lucide="sparkles"></i> <span>${text}</span>`);
      if (!requiredLibraries.includes('lucide')) requiredLibraries.push('lucide');
    }
  });

  // Select the appropriate CSS template
  let css = '';
  switch (targetStyle) {
    case 'glassmorphism':
      css = GLASSMORPHISM_CSS;
      break;
    case 'neumorphism':
      css = NEUMORPHISM_CSS;
      break;
    case 'brutalist':
      css = BRUTALIST_CSS;
      break;
    case 'minimal animated':
      css = MINIMAL_ANIMATED_CSS;
      break;
  }

  // Generate initialization JS for icon rendering
  const js = requiredLibraries.includes('lucide')
    ? `lucide.createIcons();\n`
    : '';

  return {
    html: $.html(),
    css,
    js,
    requiredLibraries,
  };
}
