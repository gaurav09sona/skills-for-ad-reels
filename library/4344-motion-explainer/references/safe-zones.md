# Safe zones

A vertical video is watched through the app's own chrome: a title and camera button at the top; the username,
caption and audio ticker at the bottom; like, comment and share buttons down the right. Anything readable under
them is lost. A landscape video on YouTube or a website has only the caption band to keep clear.

## The bands (1080 x 1920)

| profile | top chrome | headers only | caption band | bottom chrome | right column | readable content |
|---|---|---|---|---|---|---|
| `reels` (organic Reels, TikTok, Shorts) | 0 to 150 | 150 to 250 | 1350 to 1500 | 1500 to 1920 | x 950+, y 1000 to 1500 | y 250 to 1420 (1250 with captions), x 140 to 940 |
| `tiktok-ad` | 0 to 150 | 150 to 250 | 1280 to 1430 | 1430 to 1920 | x 940+, y 900 to 1430 | y 250 to 1250, x 140 to 940 |
| `meta-ad` (paid Reels) | 0 to 270 | | | 1248 to 1920 | sides 65 | y 290 to 1060 |

Meta publishes its own: leave about 14 percent of the top, 35 percent of the bottom and 6 percent of each side free
of text and logos in a paid Reels ad. TikTok publishes templates rather than numbers and says the zone moves with
the caption length. YouTube Shorts publishes no pixel spec. The organic `reels` numbers are working numbers checked
against the apps; drop the platform's own template over the export before a paid launch.

16:9: content x 110 to 1810, y 110 to 960 (830 with captions); captions sit in y 860 to 1016.

## What the build does

- Headlines, titles, stats, CTAs, versus chips and the lockup are laid out inside the readable box (9:16: x 140 to
  940, y 250 to 1420, or 1250 when the film has captions) and measured every frame: a long line shrinks, it never
  moves into the chrome. The box is 800 wide and centred because the button column starts at x 950: a centred line
  that is safe beside the buttons is safe at every height.
- The screen scene's header (a chip and a title) sits in the headers-only strip (150 to 250); the phone starts below.
- Captions (narrated films) sit on a dark bar 880 wide from x 60, their bottom 420px up, so the bar ends left of the
  button column.
- Decoration may pass under the chrome: floods, outline walls, dot grids, the colour bands of a screen scene.
- For a paid Meta Reels ad, make a separate cut with shorter headlines and check it with the `meta-ad` profile.

## Prove it

```bash
bash tools/safe_zones.sh renders/draft.mp4 qa/zones            # every 3 seconds, the reels profile
bash tools/safe_zones.sh renders/draft.mp4 qa/zones 2 meta-ad   # every 2 seconds, the paid Reels profile
```

Red is chrome (nothing readable there), amber is headers only, cyan is the caption band (only captions there, and
only when the film has captions). Read the sheet: anything readable under red, or anything but a header under amber, is a bug. Send the sheet with
the render: it is the user's proof the reel is platform safe.
