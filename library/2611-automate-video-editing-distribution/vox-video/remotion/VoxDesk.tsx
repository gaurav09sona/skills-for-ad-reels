import React from 'react';
import { AbsoluteFill, Sequence, interpolate, useCurrentFrame } from 'remotion';
import { Finish } from './layers/Finish';
import { Surface } from './layers/Surface';
import { Easing } from 'remotion';
import { punchEase } from './motion';

export type DeskTravel = 'glide' | 'whip' | 'cut' | 'punch';

/**
 * A camera move, independent of what is on the desk.
 *
 * Content and camera are separate timelines on purpose. A punch-in on a single
 * object is not a new scene — the §5c grammar is "punch, hold, release" over
 * the SAME thing — so it must not require re-mounting the thing. Decoupling
 * them is what lets a source document and its redraw sit side by side while the
 * camera reads one, then the other, then pulls back to show they are the same
 * fact (§0b's chart-frame crossing).
 *
 * `x`/`y` are the desk point to centre on, absolute.
 */
export type DeskCamera = {
  at: number;
  x: number;
  y: number;
  zoom?: number;
  travel?: DeskTravel;
  travelDur?: number;
};

export type DeskBeat = {
  id: string;
  /** absolute frame the camera arrives on this beat */
  at: number;
  dur: number;
  /** top-left of this beat's 1920×1080 tile, in desk coordinates */
  x: number;
  y: number;
  /** camera zoom on arrival. 1 = the tile exactly fills frame */
  zoom?: number;
  /** how the camera gets here from the previous beat */
  travel?: DeskTravel;
  /** frames the move takes (glide ~26–40, whip ~10–14) */
  travelDur?: number;
  component: React.FC;
};

/**
 * The desk — the whole piece as ONE continuous surface, navigated by camera.
 *
 * Instead of cutting between scenes, every beat is laid out somewhere on a
 * large sheet and the "transition" is the camera travelling from one to the
 * next. That answers §11 ("every scene starts on the exact last frame of the
 * previous — one continuous shot") literally rather than by approximation, and
 * it changes what the other moves mean: a whip pan becomes a real move across a
 * real surface, and the ambient drift of §6b finally has something to drift
 * over.
 *
 * It also gets the declutter rule (§0c) for free in the right way. The previous
 * beat does not vanish — it is still lying on the desk, just off frame or
 * sliding out of it, which is exactly "the frame holds the current idea plus at
 * most one prior element".
 *
 * Each beat authors in ordinary 1920×1080 coordinates; the desk places those
 * tiles, so an ordinary scene drops in unchanged.
 *
 * REACH FOR THIS SPARINGLY. The default assembly is one page with <Staged> —
 * see SKILL.md. Camera travel earns its place in a long piece where the beats
 * are genuinely in different places; in a short one it spends the runtime
 * moving instead of arguing.
 *
 * Layer order is deliberate: the Surface lives INSIDE the moving desk (the page
 * travels with the objects on it, because it is the same object), while grain,
 * weave, CA and vignette stay in screen space over the top — §6b is explicit
 * that grain must never parallax with the plane or it exposes the trick.
 */
export const VoxDesk: React.FC<
  Omit<React.ComponentProps<typeof Finish>, 'children'> & {
    beats: DeskBeat[];
    /** desk size in px — must contain every tile */
    width: number;
    height: number;
    surface?: Omit<React.ComponentProps<typeof Surface>, never>;
    /**
     * Screen-space children — they sit still while the desk moves under them,
     * and stay UNDER the grain. Where a marker wipe belongs: the hand is at the
     * camera, not lying on the page.
     */
    overlay?: React.ReactNode;
    /**
     * Camera keyframes. When given these drive the camera and the beats only
     * supply content — which is what lets a punch happen WITHIN one tile.
     * Omit it and the camera is derived from the beats, one stop each.
     */
    camera?: DeskCamera[];
  }
> = ({ beats, width, height, surface, overlay, camera, ...finishProps }) => {
  const frame = useCurrentFrame();

  const ordered = React.useMemo(() => [...beats].sort((a, b) => a.at - b.at), [beats]);

  // one camera stop per beat unless an explicit camera timeline is supplied
  const stops: DeskCamera[] = React.useMemo(
    () =>
      camera?.length
        ? [...camera].sort((a, b) => a.at - b.at)
        : ordered.map((b) => ({
            at: b.at,
            x: b.x + 960,
            y: b.y + 540,
            zoom: b.zoom,
            travel: b.travel,
            travelDur: b.travelDur,
          })),
    [camera, ordered],
  );

  const sIdx = Math.max(
    0,
    stops.findIndex((s, i) => {
      const next = stops[i + 1];
      return frame >= s.at && (!next || frame < next.at);
    }),
  );
  const cur = stops[sIdx];
  const prev = stops[sIdx - 1];

  const defaultDur = (t?: DeskTravel) => (t === 'whip' ? 14 : t === 'punch' ? 24 : 40);

  // §5's easing table separates these. A punch is a GESTURE — it accelerates
  // away from rest and decelerates into a landing, so cubic in-out is right. A
  // travel across the surface is a CAMERA: it should leave and arrive gently
  // but hold a near-constant speed through the middle, because pronounced
  // easing throughout reads as An Animation rather than as an operator moving.
  const easingFor = (t?: DeskTravel) =>
    t === 'glide' ? Easing.bezier(0.33, 0, 0.15, 1) : punchEase;

  let cx = cur.x;
  let cy = cur.y;
  let z = cur.zoom ?? 1;
  let blur = 0;

  if (prev && cur.travel !== 'cut') {
    const dur = cur.travelDur ?? defaultDur(cur.travel);
    // Centred on the boundary rather than starting at it: half the move happens
    // under the outgoing beat, half under the incoming one. §5c wants the move
    // to LAND on the word, and §5b wants the action overlapped — starting the
    // travel at the boundary does neither, and spends the head of every beat
    // arriving instead of holding.
    const lead = dur / 2;
    const t = interpolate(frame, [cur.at - lead, cur.at - lead + dur], [0, 1], {
      easing: easingFor(cur.travel),
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    });
    const pz = prev.zoom ?? 1;
    cx = prev.x + (cur.x - prev.x) * t;
    cy = prev.y + (cur.y - prev.y) * t;
    z = pz + ((cur.zoom ?? 1) - pz) * t;
    // a real move smears while it is fast; peak blur at peak velocity, none at
    // either end. A pin-sharp fast move is the clearest tell it was software.
    const inMove = frame > cur.at - lead && frame < cur.at - lead + dur;
    // longer move, lower peak blur — blur scales with velocity, not distance
    const peak = cur.travel === 'whip' ? 12 : cur.travel === 'punch' ? 3.5 : 2.5;
    blur = inMove ? Math.sin(Math.PI * t) * peak : 0;
  }

  return (
    <AbsoluteFill>
      <Finish {...finishProps}>
        <AbsoluteFill style={{ overflow: 'hidden' }}>
          <div
            style={{
              position: 'absolute',
              left: 0,
              top: 0,
              width,
              height,
              transformOrigin: '0 0',
              transform: `translate(${(960 - cx * z).toFixed(2)}px, ${(540 - cy * z).toFixed(
                2,
              )}px) scale(${z.toFixed(4)})`,
              filter: blur > 0.3 ? `blur(${blur.toFixed(1)}px)` : undefined,
            }}
          >
            {/* the page travels with the objects on it — it IS the object */}
            <Surface {...surface} />

            {ordered.map((b, i) => {
              const next = ordered[i + 1];
              // a beat stays on the desk through the move away from it: the
              // previous idea is still physically present at the frame edge
              const until = next
                ? next.at + (next.travelDur ?? (next.travel === 'whip' ? 12 : 30))
                : b.at + b.dur;
              const Comp = b.component;
              return (
                <div
                  key={b.id}
                  style={{ position: 'absolute', left: b.x, top: b.y, width: 1920, height: 1080 }}
                >
                  <Sequence
                    from={b.at}
                    durationInFrames={Math.max(1, until - b.at)}
                    name={b.id}
                    layout="none"
                  >
                    <Comp />
                  </Sequence>
                </div>
              );
            })}
          </div>
        </AbsoluteFill>
        {overlay}
      </Finish>
    </AbsoluteFill>
  );
};
