// Loads ../theme.json (served by render.js) and registers brand fonts. Falls back to system fonts.
export const T = await (await fetch('/theme.json')).json();
const fam = k => `"brand-${k}", ${T.fonts[k].fallback || 'sans-serif'}`;
export const F = { d7: fam('display'), d6: fam('heading'), t4: fam('body') };
export async function loadFonts() {
  for (const k of Object.keys(T.fonts)) {
    const f = T.fonts[k]; if (!f.file) continue;
    try { const ff = new FontFace(`brand-${k}`, `url(/${f.file})`, { weight: String(f.weight || 400) }); await ff.load(); document.fonts.add(ff); }
    catch { console.warn(`font ${f.file} missing, using fallback`); }
  }
  await document.fonts.ready;
}
