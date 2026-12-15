# Phase 5 · The horizontal layer

Vertical scrubbing alone reads as "a video with subtitles." The sideways motion during interludes is what makes the page feel like something that was built rather than recorded.

## Derive the mechanism, don't default to a rail

A plain row of tiles sliding sideways is the baseline, and it is fine, but twice now the more memorable result came from asking what the subject itself already does with objects arranged in a row, and building the interaction as that thing instead of a generic gallery.

A jewellery film became a horizontal section where the cards **hang from a real catenary chain** and swing as damped pendulums, each on a different wire length so they don't move in lockstep, because jewellery is displayed hanging. A burger film became a **broiler**: a fixed bank of flame sits still at the centre of the screen while cards ride a grate through it on the rail, visibly searing (contrast, saturation and an underglow all driven by proximity to the fire) as they cross, because that is literally how a commercial grill works. Both are still a one-to-one scroll-to-travel rail underneath. Only the presentation layer changed, and it changed by asking "what does this object's world actually do to a row of things," not by picking a transition from a list.

This costs more build time than a plain rail, so it doesn't have to happen in every interlude, but at least one of them in a build should get this treatment when the subject offers something specific to draw on. Ask the derivation question from Phase 6 again here: what does this subject's physical world suggest for motion, not just for colour.

## Pinned rail, one-to-one

Set the section's total height so vertical scroll travel exactly equals horizontal travel:

```js
const travel = track.scrollWidth - window.innerWidth;
section.style.height = `${window.innerHeight + travel}px`;
// each frame:
track.style.transform = `translate3d(${-progress * travel}px, 0, 0)`;
```

Inner wrapper is `position: sticky; top: 0; height: 100vh; overflow: hidden`.

## Parallax inside each card

Depth comes from each card's image drifting against the rail's own motion, not from the rail alone:

```js
const cardCenter = card.offsetLeft - railOffsetX + card.offsetWidth / 2;
const n = (cardCenter - viewportWidth / 2) / viewportWidth; // -1 left edge, +1 right edge
img.style.transform = `translate3d(${n * -34}px, 0, 0) scale(1.14)`;
card.style.opacity = 0.34 + ease(clamp(1.35 - Math.abs(n) * 1.1)) * 0.66;
```

The `scale(1.14)` matters, it gives the inner translate somewhere to go without ever exposing the image's edge.

## Marquee bands

Large outlined (not filled) type sliding sideways as a function of vertical scroll position, cheap to build and does more than almost anything else to break the page out of feeling single-axis.

```css
.marquee-text {
  color: transparent;
  -webkit-text-stroke: 1px rgba(255, 255, 255, 0.085);
}
```

Offset every marquee band well clear of the vertical range where real copy appears (roughly a third of the viewport height above or below center is a reasonable default). A band centered on the same line as body copy will collide with it and make both illegible, this is easy to introduce and only obvious once you actually look at a screenshot.

## Annotated hotspots

Freeze one strong, wide frame from the footage and annotate points on it, this is the moment the page stops feeling like a film and starts feeling like an object the visitor is inspecting up close. Pinged rings on staggered delays, hover-to-reveal on desktop, tap-to-reveal on mobile, a small glass-panel card above each point with a label and one or two sentences.

Plot hotspot coordinates as percentages by opening the actual still image and reading pixel positions off it directly, don't estimate from memory of the video.

## Exactly one real interactive control

Somewhere in the page, give the visitor one element where the subject visibly answers back, not a gimmick, one genuine control tied to something real about the subject. In a product film this might be a color/finish selector that re-tints a still image. On a resume site it might be a toggle between different facets of someone's work. One control done well reframes the whole page as something the visitor operates rather than watches. Two or more starts to feel like a toy and dilutes the effect, restraint here is deliberate.

## A film HUD and chapter rail

Live timecode, current chapter name, an act/section indicator, corner frame ticks, a thin overall progress line, and a clickable chapter list that converts a chapter's timecode **back** into a scroll target (so clicking a chapter name smooth-scrolls to it). This reframes scrolling as operating a piece of playback equipment rather than just reading a page.

> Anchor a right-hand rail's list items with `right: 0` (not `left: 0`) so text labels grow inward toward the page as they reveal on hover, anchored left, long labels run off the edge of the screen.
