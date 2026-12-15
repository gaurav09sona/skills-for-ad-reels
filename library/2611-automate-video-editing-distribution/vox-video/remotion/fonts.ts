import { loadFont as loadInter } from '@remotion/google-fonts/Inter';
import { loadFont as loadArchivo } from '@remotion/google-fonts/Archivo';
import { loadFont as loadSourceSerif } from '@remotion/google-fonts/SourceSerif4';
import { loadFont as loadIBMPlexMono } from '@remotion/google-fonts/IBMPlexMono';

/**
 * The three type registers (§7d) as actual loaded webfonts.
 *
 * Why this file exists: a missing webfont does not throw — it silently falls
 * back to a system face, and "heavy sans" quietly becomes Helvetica. That is
 * the one contract violation you cannot see in a still frame, so the family
 * names are read back from the loader rather than typed by hand.
 *
 * Note `Source Serif 4` registers under the family name "Source Serif Four".
 * Never hardcode these strings anywhere — import FONT_FAMILIES (or better,
 * FONTS from vox-theme, which is built from it).
 *
 * Weights loaded match the weights vox-theme actually asks for. Adding a weight
 * to the theme means adding it here too, or it renders synthetically bolded.
 */

// sans — our voice. 800 for statements (FONTS.sansWeight), 900 for VoxCounter.
const inter = loadInter('normal', { weights: ['800', '900'], subsets: ['latin'] });
// Archivo is the documented second choice in the same slot.
const archivo = loadArchivo('normal', { weights: ['800', '900'], subsets: ['latin'] });
// serif — quoted voice.
const sourceSerif = loadSourceSerif('normal', { weights: ['600'], subsets: ['latin'] });
// mono — metadata (dates, file numbers, coordinates, source lines).
const ibmPlexMono = loadIBMPlexMono('normal', { weights: ['500'], subsets: ['latin'] });

export const FONT_FAMILIES = {
  sans: inter.fontFamily,
  sansAlt: archivo.fontFamily,
  serif: sourceSerif.fontFamily,
  mono: ibmPlexMono.fontFamily,
} as const;

/** Await every register before measuring text or rasterizing. */
export const waitForFonts = (): Promise<unknown> =>
  Promise.all([
    inter.waitUntilDone(),
    archivo.waitUntilDone(),
    sourceSerif.waitUntilDone(),
    ibmPlexMono.waitUntilDone(),
  ]);
