# Platform sizes and safe zones

Defaults for `reframe_sequence`. Use the user's own delivery spec when they have one: platforms change their
overlays and limits often, so treat the safe-zone figures as conservative working values, not official specs.

## Sizes

| Version | `aspect` | Frame | Typical use |
| --- | --- | --- | --- |
| Vertical | `9:16` | 1080 × 1920 | TikTok, Instagram Reels and Stories, YouTube Shorts, Snapchat |
| Portrait | `4:5` | 1080 × 1350 | Instagram and Facebook feed, LinkedIn feed |
| Square | `1:1` | 1080 × 1080 | Feed posts, LinkedIn, X, carousel covers |
| Landscape | `16:9` | 1920 × 1080 | YouTube, LinkedIn, X, web |

Keep the master's frame rate. Export with `h264` (or `h264_high` for detailed footage); keep audio at 48 kHz.

## Safe zones for 9:16 (1080 × 1920)

App interfaces cover parts of a vertical video. Keep faces, key action and **all text** out of these bands:

| Band | Pixels | Normalised (y or x) | Covered by |
| --- | --- | --- | --- |
| Top | 0 – 220 | y < 0.12 | Account name, search, tabs, status bar |
| Bottom | 1500 – 1920 | y > 0.78 | Caption text, music, call-to-action buttons |
| Right | 940 – 1080 | x > 0.87 | Like / comment / share buttons |
| Left | 0 – 60 | x < 0.06 | Edge padding |

Working safe area: roughly x 0.06–0.87, y 0.12–0.78. Put on-screen text in the middle third vertically;
lower thirds belong at about y 0.65–0.75, higher than on 16:9.

## 4:5 and 1:1

- Feed overlays are small; keep about 5% padding on every side for text.
- Profile grids and previews may crop 4:5 towards the centre square or 3:4, so keep the subject and title
  near the centre.

## Framing checks with `preview_frame`

For each clip, check at its start and middle (and at every title):
1. Is the subject's face fully inside the safe area, with headroom, not cut by the top band?
2. Is any text clipped by the frame edge or inside a covered band?
3. For two-person shots: is anyone cut in half? If both can't fit, flag the shot for the user.
4. After `scale: "fit"` (letterboxing): are the bars intentional? Social versions normally use `fill`.
