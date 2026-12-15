# Motion design and playback review

Use this reference for new animation, substantial redesign, or feedback about
pacing and animation quality. Scale the process to the change; a copy correction
does not need a new creative direction.

## Plan attention and time

Translate the brief into a compact scene plan. Each scene needs a message, focal
point, visible action, readable hold, and transition purpose. Include required
copy and footage ranges so a technically successful build cannot quietly omit
content. Keep project-specific branding and approved timing in the project plan,
not as universal skill defaults.

Derive the motion direction from supplied references and existing approved work.
Describe behavior: where attention travels, how elements accelerate and settle,
how long the composition rests, and how the next scene inherits focus. A reference
frame establishes appearance but not motion; inspect reference playback when
available. Do not invent having watched it.

For new sequences, block hierarchy and pacing before polishing effects. A useful
short study includes a representative title, the densest real content, and a
transition. Select a duration sufficient to judge these; roughly 6–12 seconds is
an example, not a requirement. Use actual copy and footage where available.
Proceed with reasonable creative choices without inserting an approval gate
unless the user requested one or a material decision requires their input.

## Choose motion by role

| Role | Behavior to consider | What to check in playback |
| --- | --- | --- |
| Entrance | Arrive decisively and decelerate into a readable hold; use position, mask, or opacity only as needed | Attention lands on the message without a long wait |
| Exit | Clear the focal area with timing coordinated to the next action | Copy remains readable until the viewer can finish |
| Continuous travel | Maintain deliberate velocity through intermediate keys | No accidental stop at a midpoint or change in direction |
| Emphasis | Brief contrast, highlight, scale, or position change tied to meaning | One focal event; no repeated competing pulses |
| Settling | A restrained overshoot and damping when the visual character calls for it | No unintended bounce or lingering oscillation |
| Transition | Connect a shared element, direction, shape, or editorial beat; use a cut when that is sufficient | The viewer understands the relationship between scenes |

These are choices, not a mandatory preset pack. Avoid automatic bounce, camera
moves, glow, or motion blur as substitutes for clear composition. A repeated
transition can support a brand; vary it only when the editorial relationship
calls for a different treatment.

## Timing and reusable helpers

Give animation helpers explicit parameters for duration, distance, delay, easing,
and endpoint behavior. Separate entrance, exit, and continuous-motion behavior
instead of sending every property through a single ease-all-keys function.
Implement only helpers needed by the current work, and retain proven ones for
reuse when appropriate.

- Choose easing per incoming and outgoing segment. A zero-speed intermediate key
  means a stop; use it when the element should stop. Continuous travel needs an
  intentional pass-through rather than another entrance/exit pair.
- Keep temporal easing and the spatial path separate. Inspect curves and motion
  paths when a move drifts, hooks, or changes speed unexpectedly. Handle property
  types and dimensions correctly when scripting; do not blindly use one ease
  array for every property.
- Express edit boundaries and beat offsets in frames where practical. Recalculate
  timing after cuts instead of scattering unexplained decimal offsets through
  revision scripts.
- Stagger according to meaning and reading order. Decorative elements should not
  delay the useful content or force every word to enter separately.
- Reading time begins when content is legible and sufficiently settled. Account
  for text density, unfamiliar terms, screen size, and footage competing for
  attention. Check by watching and reading the actual sequence, not just applying
  a words-per-second formula.
- Keep walkthrough movement restrained while the viewer is locating a control
  or reading interface text. Highlight the relevant region without fabricating UI.
- Use motion blur deliberately on moving artwork; judge small text and interface
  legibility at playback size before enabling it broadly.

Keep generators, scene data, and reusable JSX helpers separate when that makes
revision easier. A direct JSX patch can be appropriate for a small existing-project
edit; document or reconcile it with the generating source to avoid later erasure.
Do not rebuild an established project merely to force it into a new architecture.

## Review the sequence, then revise

Render or preview the representative interval with its real frame rate and enough
quality to judge edges, text, and movement. Watch at normal speed first; use
frame stepping and stills to diagnose specific problems afterward. If available
tools support only sampled frames, use them for layout/continuity checks and
explicitly leave the playback assessment unverified.

Review these questions:

- Is it clear where to look, and does the intended first focal point win?
- Can the actual text be read comfortably before the next event?
- Do moves accelerate, pass through, settle, and stop where intended?
- Does the sequence alternate action and breathing room appropriately?
- Do cuts, wipes, masks, and overlapping elements reveal accidental flashes,
  blank frames, clipped text, or distracting jumps?
- With sound, are narration, emphasis, and transitions synchronized? Are fades
  clean and speech intelligible? For a silent version, does pacing work on its own?
- Does the result preserve approved artwork and the requested tone?

Translate findings into specific edits: scene and time range, observed defect,
likely cause, smallest useful correction. Re-render the changed interval and
adjacent cuts after the correction. Expand to the rest of the film once the
representative sequence works; review the full assembled export before delivery.
Avoid endless speculative polishing after the requested result passes review.

Maintain a concise review note in the project when it helps later revisions:
what was reviewed, at what speed/size, defects corrected, approved choices, and
any remaining limitation. User feedback outweighs a self-assigned quality score.
