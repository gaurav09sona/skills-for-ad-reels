import * as fs from 'fs/promises';
import path from 'path';
import { fileURLToPath } from 'url';
import { PaletteEntry, SearchIndex, buildIndex } from '../search/engine.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

export interface FontPair {
  heading: string;
  body: string;
  moods: string[];
  headingUrl: string;
  bodyUrl: string;
}

export interface IconRecommendation {
  set: 'lucide' | 'phosphor' | 'tabler';
  reason: string;
}

export interface IconMapping {
  [key: string]: IconRecommendation;
}

export interface DesignSystemCandidate {
  name: string;
  description: string;
  headingFont: { family: string; weights: number[]; googleFontsURL: string };
  bodyFont: { family: string; weights: number[]; googleFontsURL: string };
  colorPalette: { primary: string; secondary: string; accent: string; background: string; text: string };
  iconSet: IconRecommendation;
  typeScale: Record<string, string | number>;
  paletteId: string;
  wcagAA: boolean;
  wcagAAA: boolean;
}

/**
 * In-memory cache for loaded data files.
 * Avoids re-reading disk on every MCP tool call.
 */
let cachedFonts: FontPair[] | null = null;
let cachedIcons: IconMapping | null = null;
let cachedIndex: SearchIndex | null = null;

async function loadFonts(): Promise<FontPair[]> {
  if (cachedFonts) return cachedFonts;
  const p = path.join(__dirname, '../../data/fonts.json');
  cachedFonts = JSON.parse(await fs.readFile(p, 'utf-8')) as FontPair[];
  return cachedFonts!;
}

async function loadIcons(): Promise<IconMapping> {
  if (cachedIcons) return cachedIcons;
  const p = path.join(__dirname, '../../data/icons.json');
  cachedIcons = JSON.parse(await fs.readFile(p, 'utf-8')) as IconMapping;
  return cachedIcons!;
}

async function loadSearchIndex(): Promise<SearchIndex> {
  if (cachedIndex) return cachedIndex;
  const p = path.join(__dirname, '../../data/palettes.json');
  const raw = JSON.parse(await fs.readFile(p, 'utf-8'));
  const palettes: PaletteEntry[] = raw.palettes ?? raw;
  cachedIndex = buildIndex(palettes);
  return cachedIndex!;
}

/**
 * Tool 1: suggest_design_system
 * Returns multiple curated design system candidates based on project requirements.
 * Supports custom color override — if the user specifies exact colors, they are honored.
 */
export async function suggestDesignSystem(
  projectName: string,
  description?: string,
  mood: string = 'minimal',
  customColors?: { primary?: string; secondary?: string; accent?: string; background?: string; text?: string }
): Promise<{ candidates: DesignSystemCandidate[]; customColorsApplied: boolean }> {
  const fonts = await loadFonts();
  const icons = await loadIcons();
  const index = await loadSearchIndex();

  // Use the real BM25 search engine to find matching palettes
  const { search } = await import('../search/engine.js');
  const searchQuery = [mood, projectName, description || ' '].join(' ');
  const searchResults = search(index, searchQuery, 3);

  // If no search results, fall back to mood-based lookup
  let topPalettes = searchResults.map((r) => r.palette);
  if (topPalettes.length === 0) {
    // Fallback: find any palette with matching mood
    const allPalettes = index.paletteList;
    topPalettes = allPalettes.filter((p) =>
      p.moods.some((m) => m.toLowerCase() === mood.toLowerCase())
    ).slice(0, 3);
    if (topPalettes.length === 0) {
      topPalettes = allPalettes.slice(0, 3);
    }
  }

  // Find font pairs matching the mood
  const matchingFonts = fonts.filter((f) =>
    f.moods.some((m) => m.toLowerCase() === mood.toLowerCase())
  );
  const fontCandidates =
    matchingFonts.length > 0
      ? [matchingFonts[0], ...fonts.filter((f) => !matchingFonts.includes(f))].slice(0, 3)
      : [fonts[0], fonts[1] || fonts[0], fonts[2] || fonts[0]];

  // Find icon set
  const iconSet =
    icons[mood.toLowerCase()] || {
      set: 'lucide' as const,
      reason: 'Defaulting to Lucide for versatility.',
    };

  // Type scale calculation (Major Third ratio)
  const baseSize = 16;
  const ratio = 1.25;
  const typeScale = {
    baseSize: `${baseSize}px`,
    ratio,
    h1: `${Math.round(baseSize * Math.pow(ratio, 5))}px`,
    h2: `${Math.round(baseSize * Math.pow(ratio, 4))}px`,
    h3: `${Math.round(baseSize * Math.pow(ratio, 3))}px`,
    h4: `${Math.round(baseSize * Math.pow(ratio, 2))}px`,
    h5: `${Math.round(baseSize * Math.pow(ratio, 1))}px`,
    h6: `${baseSize}px`,
  };

  // Build candidates
  const candidates: DesignSystemCandidate[] = topPalettes.map((palette, index) => {
    const font = fontCandidates[index % fontCandidates.length];
    const colors = customColors
      ? {
          primary: customColors.primary || palette.colors[0],
          secondary: customColors.secondary || palette.colors[1],
          accent: customColors.accent || palette.colors[2],
          background: customColors.background || palette.colors[3],
          text: customColors.text || palette.colors[4],
        }
      : {
          primary: palette.colors[0],
          secondary: palette.colors[1],
          accent: palette.colors[2],
          background: palette.colors[3],
          text: palette.colors[4],
        };

    return {
      name: palette.name,
      description: `Curated for ${palette.moods.join(', ')} — suitable for ${palette.industry.join(', ')} projects.`,
      headingFont: {
        family: font.heading,
        weights: [700, 800],
        googleFontsURL: font.headingUrl,
      },
      bodyFont: {
        family: font.body,
        weights: [400, 500],
        googleFontsURL: font.bodyUrl,
      },
      colorPalette: colors,
      iconSet,
      typeScale,
      paletteId: palette.id,
      wcagAA: (palette as any).wcagAA ?? true,
      wcagAAA: (palette as any).wcagAAA ?? false,
    };
  });

  return {
    candidates,
    customColorsApplied: !!customColors,
  };
}
