# seedance montage cheatsheet

goal: ship a clean 30s promo fast.

## default workflow

1) write 30s script
2) split into 5 x 6s segments
3) generate 15s per segment (mini montage)
4) keep the best 6s per segment
5) stitch + export

## keeper rule (most important)

in each 15s generation:

- 00:00-00:06 = keeper take (must be clean)
- 00:06-00:15 = coverage (nice-to-have)

## what to upload

- up to 9 screenshots as `@Image1..@Image9`
- optional: 1 short reference video for camera motion as `@Video1`
- optional: 1 audio track as `@Audio1`

## keep / reject

keep:
- stable motion
- legible ui (big elements)
- no flicker/warping

reject:
- melting/dithered text
- ui layout drifting
- sudden object swaps

## filter pass tips

- lead with cinematic language: "cinematic wide shot, 35mm film grain, 16:9"
- describe characters by role, never age: "rider" not "young boy"
- faces in image inputs = auto-reject: crop to back of head/shoulders
- build context around sensitive elements: don't strip down, build up
