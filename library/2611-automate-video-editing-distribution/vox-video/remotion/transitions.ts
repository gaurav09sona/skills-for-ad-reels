/**
 * The page lift (§5b) — the sanctioned LITERAL transition.
 *
 * The outgoing sheet hinges on one edge and swings away, revealing what is
 * already lying underneath. Unlike a cut this OVERLAPS: both sheets are on
 * screen at once, which is the whole read — you are watching one sheet come off
 * a stack, not watching a slide change.
 *
 * Only correct when the thing on screen IS paper and turning it is what that
 * object does. As a generic joint between unrelated graphics it reads as a
 * slideshow, which is exactly the charge §5b levels at it.
 *
 * Pair it with <Staged>: the lifting sheet is the one exiting, the sheet beneath
 * is the one that was already on the page.
 *
 * Two things that make or break it:
 *  - The sheet underneath must sit INSIDE the top one's footprint and roughly
 *    centred on it. If it pokes out you are watching two cards swap.
 *  - ffmpeg's `perspective` has no alpha and smears the vacuum it leaves (§13).
 *    CSS 3D has neither problem — the rotation is real and the page keeps its
 *    edges.
 */

export const PAGE_DEFAULTS = { dur: 22, hinge: 'left' as const };

export const pageTurn = (opts: {
  frame: number;
  cutAt: number;
  dur?: number;
  hinge?: 'left' | 'right';
  /** perspective distance in px — lower is a more dramatic swing */
  perspective?: number;
}) => {
  const {
    frame, cutAt, dur = PAGE_DEFAULTS.dur,
    hinge = PAGE_DEFAULTS.hinge, perspective = 2200,
  } = opts;

  const raw = (frame - cutAt) / Math.max(1, dur);
  const t = Math.min(1, Math.max(0, raw));
  // ease in and out — a page has weight at both ends of the swing
  const e = t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;

  const dir = hinge === 'left' ? -1 : 1;
  const angle = 104 * e * dir;

  return {
    /** apply to the OUTGOING sheet */
    transform: `perspective(${perspective}px) rotateY(${angle.toFixed(2)}deg)`,
    transformOrigin: hinge === 'left' ? 'left center' : 'right center',
    /** the lifting sheet turns away from the light as it goes */
    shade: Math.min(0.55, e * 0.7),
    /** past edge-on there is nothing left to draw */
    gone: Math.abs(angle) >= 90,
    progress: e,
  };
};
