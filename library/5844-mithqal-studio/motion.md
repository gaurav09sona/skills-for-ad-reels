# Motion rules — so it looks drawn and directed, not tweened

## 1. Beats come from the speaker's words
Every important event is tied to a word: `t = WC.t("كلمة")` (nth occurrence: `WC.t("كلمة", 2)`). Never type seconds by hand.
Write the beat table first (`BS.beat(t, "what happens", "rule")`), then the code. A beat lands **on** its word or 1–2 frames
before — never after. The key word of a sentence (the one in the hook or the one the speaker stresses) is the hit:
camera hit-stop (4 frames, then catch up), `impact()` on the element, the caption word highlighted (`word_key`).

## 2. The five rules
| rule | how | helper |
|---|---|---|
| Anticipation | a small move the other way first (hand dips before rising in du'a, body leans back before walking, camera eases back before a whip) | `antic()` |
| Overlap | parts never move together: upper arm → forearm 2 frames later → hand; robe hem and cane settle after the body | `follow()`, `pose(lag_back=3)` |
| Arcs | anything that flies (light, birds, petals, gold, a file) travels a gravity arc | `arc_kf()`, `fly()` |
| Squash & stretch | things appear with `pop()` (stretch → squash → settle). Objects and symbols only — characters stay dignified | `pop()` |
| Hit-stop | on the key word the camera freezes 4 frames then catches up in 0.25 s, the element punches | `hitstop_warp()`, `impact()` |

Easing names only (`EASE`): `settle` (default for any new pose), `soft` (heavy/sad), `antic`, `impact`, `breath`/`drift`, `fall`/`rise`.
`ease:"none"` only for the camera, birds, water and rays.

## 3. Avoid → do instead
| avoid | do |
|---|---|
| straight-line flight | gravity arc |
| fading in an important element (roundel, symbol, sign) | `draw_on` for lines, `pop` for objects |
| a fade on the hit | `impact` + hit-stop |
| all limbs moving in the same frame | 2–3 frame lag, back arm 5–10° less |
| a motion with no reason in the words | every motion has a beat |
| a frozen character | breathing + tiny tremble |
| crowding | one or two elements in frame, lots of empty space |
| a static frame | the camera always moves (drift + keyframes) |

## 4. Camera and depth
- Keyframes `(t, cx, cy, s)` in world coordinates; first and last = `HOOKCAM`.
- Layers: world (`#cam`), light (`#cam2`, screen blend), far background (parallax .45), a blurred foreground layer in front
  of the camera (lantern, leaves) moving 1.35× — that's what puts the viewer *inside* the shot.
- The speaker's voice gently pushes the camera zoom (≤2%) and the sunlight; nobody should notice it as an effect.
- Pauses: a silence ≥0.45 s right before a key word becomes a held breath (camera eases almost to a stop, the character
  breathes), then the word lands. At most twice per episode.
- Whip-pans / calm transitions between places: `blur_through`, `fade_through` (bloom wash), `leak` (light leak).

## 5. Lighting by meaning
| meaning | light |
|---|---|
| hope, mercy, du'a, reassurance (default) | `day` |
| fajr, new beginnings | `dawn` |
| maghrib, endings, reflection | `sunset` |
| qiyam al-layl, quiet worship, the grave's stillness | `night` |
| punishment, fear, worry, sins | `dark` |
When the meaning turns (sin → repentance, fear → hope) the light changes **inside** the episode, on the turning word.

## 6. The hook and the loop
- First frame = a real scene already in motion (someone walking, light moving) — never an empty sky or a camera descending.
- Hook title: one line, hook font, white with ink outline and shadow, the key word in the highlight colour; under it a
  red capsule with a **command** to the viewer («ابعتها لحد محتاجها», «قولها النهارده»), never a question. It leaves when the
  voice starts and returns at the end.
- Loop: the last frame equals the first (same scene, camera, hook, light). Anything still moving must finish before the end.

## 7. Bodies (rig.py)
du'a: uarm −40, larm −112, back arm 3 frames later · hands raised: −150/−10 (dip to −5 first) · worry: torso +6, head +12,
`soft` ease · relief: one deep breath (torso −3 → 0 over 1.2 s, head follows 3 frames later) · walking: 1 s cycle, head bobs
on an arc · the bottom of the frame is never empty (floor, tiles, reflection).
