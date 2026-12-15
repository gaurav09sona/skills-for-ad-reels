# Smooth talking-head push-ins

## Status and intent

A native eased push was executed in the practice sequence and later reused in the full edit. See the executed continuation for actual keyframes, values, and verification limits. Use the following procedure to build it from scratch; copying a previous project’s layer is optional. Pat advanced from this demonstration to the next capability.

## Proposed starting look

Try 100% → 105% over about 1.5–2 seconds, then hold. These are suggested trial values, not Pat-approved timing. Adjust to the spoken phrase and available shot length; avoid constant movement. A push can start on the incoming shot or span a cut using one continuous adjustment layer, provided both underlying shots have compatible framing. An eased zoom does not itself conceal a discontinuity in pose or source crop.

## Native Premiere procedure

1. Work in a named sequence duplicate for the demonstration. Keep the timeline visible. Inspect underlying Motion crops and existing adjustment layers before adding scale: their crops compound. See jump-cuts.md for the verified adjustment-layer creation procedure and the inherited 121% crop encountered in the prior test.
2. Place an adjustment layer above the talking-head interval, matching sequence size, frame rate, and pixel aspect. Apply the actual Transform video effect. Select it in the timeline and open Window > Effect Controls. Expand Transform; animate its Scale rather than built-in Motion Scale. Enable Uniform Scale.
3. Establish framing before keyframing. One useful approach is matching Transform Anchor Point and Position to the desired eye-line pivot at neutral 100% scale. This holds that pivot during a scale change; setting only Anchor Point shifts the image. Derive the eye height from this shot, not a universal coordinate. Alternatively animate Position with Scale to compensate for center-based zoom. Use matching timing/easing on both properties and verify the resulting path. Real head motion is not stabilized by a fixed pivot.
4. At the intended move start, set Scale 100% and click its animation stopwatch to create the first key. Move the playhead to the intended end, still inside the adjustment layer, and set Scale 105% to create the second. Verify two visible keys and their actual sequence times. Do not toggle the stopwatch off to add keys: that removes the property's animation. If keys already exist, inspect or replace them deliberately instead of adding another Transform effect.
5. Right-click the first Scale key and choose Ease Out (under Temporal Interpolation when presented as a submenu). Right-click the last key and choose Ease In. These directions describe leaving the first key and arriving at the last. Apply equivalent easing to Position if it is animated. Tune Bezier velocity handles only if the default easing does not suit the phrase.
6. Expand the Scale graph in Effect Controls. Check that velocity rises smoothly from rest and returns to rest and that Scale stays within its intended range. Automatic Bezier interpolation can overshoot around repeated values; inspect the curve and sampled values instead of assuming its name guarantees a clean hold. Recheck easing after changing values or moving keys.
7. Hold the final crop after the last key. Keep the adjustment layer active through the intended hold: ending a 105% layer over an otherwise 100% shot creates an immediate return to wide. At the next clip, deliberately retain the final crop, cut back wide, or create a separate eased return according to the edit. Do not restart at 100% on every underlying clip if the movement is intended to be continuous.

## Verification before approval

Play the entire move with dialogue, then scrub its start, midpoint, end, hold, and both sides of every crossed edit. Confirm smooth acceleration/deceleration, stable eye placement, headroom, no exposed borders, no unintended snap at layer boundaries, and no crop overshoot. Inspect all active layers together. If preview stutters, render the preview before judging motion. Record sequence and layer bounds, key times/values, pivot or Position keys, interpolation, and observed results. Save, leave the timeline visible, and await Pat's approval before advancing.

Motion blur is optional, not required for this slow push. Leave it unchanged for the initial trial unless it improves the result; do not inherit a shutter setting as a personal preference without approval.

## Documentation consulted

Adobe describes property animation in Effect Controls and right-click keyframe interpolation controls:
https://helpx.adobe.com/premiere/desktop/add-text-images/insert-images-and-graphics/animate-layers-using-the-effect-controls-panel.html
https://helpx.adobe.com/uk/premiere/desktop/add-video-effects/control-effects-and-transitions-using-keyframes/change-keyframe-interpolation-method.html

Adobe documents expanding property graphs to inspect values and velocity and adjusting Bezier curves:
https://helpx.adobe.com/premiere/desktop/add-video-effects/control-effects-and-transitions-using-keyframes/edit-keyframes-graphs.html

Documentation checked 2026-09-11. These documented controls are not a claim of a new native UI test in this training session.

## Executed continuation, 2026-09-11

Duplicated jump-cut practice into `ASHER PRACTICE - PUSH AND TEXT` through Project > Duplicate, Return rename, double-click open. This duplicate inherited additional Scale keys present in the live project. Removed those keys in the duplicate via Scale stopwatch and confirmation. V2 adjustment remains 02:38–04:13. Set Transform Anchor and Position both (1920,500), Scale100 key at02:38 and105 key at04:00 (60fps); hold to layer end. Applied Ease In to final key, then selected Scale label and applied Ease Out to both keys. Visible velocity graph starts at zero, arches smoothly, and returns to zero. Program at02:54,03:06,04:00 showed progressively tighter crop with headroom. Saved. No rendered export or audio-listening verification. Next shot returns to its own crop after04:13; this test was a one-shot push, not a continuous multi-shot move. Pat said good job and advanced to B-roll.
