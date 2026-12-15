## Craft checklist for 3D / 2.5D seek-page films
Paste into every 3D build brief (`scripts/brief-pack.mjs` adds it by default). Each line is a check the builder must pass.
- Camera: one authored continuous move per shot, planned once (soft start, then constant speed). Never a per-frame auto-fit: it breathes when subjects change size. Hard cuts only at story turns.
- Framing: the hero and its main subject fill 0.55-0.65 of the space between captions and UI while a shot holds; measure without labels or tags. A deliberate wide may run lower; say so.
- Exposure: keep lit surfaces at luma peak <= 235 with surface albedo/emissive or a softer, wider beam; never by cutting the key light (the scene goes murky).
- Board match: at every approved hero time inside the window, keep the approved still's fill (+-0.05) and hero (head) mean luma (+-15 %).
- Light: one key:fill number per scene; build the key first; one motivated practical; matte or clay material; dark ground.
- Set: at most 5 lit objects per shot; 30-50 % of the frame near black in moody looks; practical, glow and hero silhouette never touch (15 %+ of width apart).
- Glow: no glow or beam over text or a readable card face; luma p99 <= 235 inside every text-card box.
- Motion: one act per voice line, only a breath between acts (< 1.5 %, 3-4 s period); anticipation, overshoot and settle; hands on arcs; pose blends >= 4 frames; nothing pops in.
- Labels: tag cap height 16-18 px at 720 wide; tags never overlap each other, subjects, captions or UI.
- Type: one thin context line + one big key word in corner brackets; no colour pill per word; text on a 3D texture fits the visible span of its shot.
- Captions: never on a 3D screen, sign or glow; never drop a negation, a key claim word or a whole spoken line.
- Cuts: no object changes state or vanishes across a cut without a visible cause.
- Contact: a hand and a held object meet with gap 0 and no clip at the catch frame.
- Roles: builders never wait on long renders and never judge their own frames; the lead reviews with `scripts/film-review.sh` (Booster Pack) or full-size crops.
- Checks: run `scripts/check-seek-page.mjs` (Booster Pack; without it, check these lines by hand) on the page and fix every FAIL before returning; own motifs only, none copied from a reference.
