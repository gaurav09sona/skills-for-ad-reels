import fs from 'node:fs';
import path from 'node:path';
import { GlobalFonts } from '@napi-rs/canvas';

// Registers the bundled Poppins subsets (Latin + Devanagari incl. the rupee sign)
// and any extra fonts declared in reel.json under theme.fontFiles:
//   [{ "path": "fonts/NotoSansArabic-Medium.ttf", "family": "NotoAr" }]
// Then add the family name to theme.font. TTF/OTF recommended.
export function registerFonts(root, P) {
  const warnings = [];
  const list = [
    ['fonts/Poppins-latin-500.ttf', 'Poppins'],
    ['fonts/Poppins-latin-600.ttf', 'Poppins'],
    ['fonts/Poppins-devanagari-500.ttf', 'PoppinsDev'],
    ['fonts/Poppins-devanagari-600.ttf', 'PoppinsDev'],
    ...(P.theme.fontFiles || []).map((f) => [f.path, f.family]),
  ];
  for (const [rel, family] of list) {
    const p = path.join(root, rel);
    if (!fs.existsSync(p)) { warnings.push(`font file missing: ${rel}`); continue; }
    const ok = GlobalFonts.registerFromPath(p, family);
    if (!ok) warnings.push(`font not registered: ${rel}`);
  }
  return warnings;
}
