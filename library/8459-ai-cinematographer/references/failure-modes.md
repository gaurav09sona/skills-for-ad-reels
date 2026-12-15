# Failure Modes — Diagnosis and Revision

Read this file when outputs are failing or the user is troubleshooting. Each failure mode
includes the likely cause, the fix, and the evidence level.

---

## 1. "The image is technically good but dramatically bland"

**Likely cause:** Too much style language, not enough composition or story intent.

**Fix:** Specify shot size, camera position, lens feel, and the emotional job of the frame.
Replace vague taste words with physical staging instructions.

**Evidence:** Observed best practice — supported by official guidance that starts with
cinematography before style.

**Example revision:**
- Before: "A cinematic portrait of a woman in a coffee shop, warm and beautiful"
- After: "Medium close-up, shallow depth of field, 85mm feel. Woman leaning forward over
  a ceramic mug, soft practical light from window on the left, warm tungsten fill from
  overhead pendant. Slight rim light separating her from the dark wood background."

---

## 2. "The clip tries to do too much"

**Likely cause:** Multi-beat or multi-scene prompt in one short output.

**Fix:** Split into multiple clips. Each 4/6/8-second clip should do one thing well.

**Evidence:** Documented best practice — Veo official guidance explicitly recommends
single-scene focus and multiple separate clips for complex stories.

**Diagnostic question:** Count the number of distinct actions, camera changes, or scene
shifts in your prompt. If it's more than two, you almost certainly need to split.

---

## 3. "The model keeps changing the thing I wanted to preserve"

**Likely cause:** Weak preservation constraints or wrong workflow family.

**Fix (NB2):** Explicitly say what stays the same in the edit prompt.
- "Edit this image: [change]. Keep [pose / face / camera angle / lighting / background] unchanged."

**Fix (Veo):** Use reference images, same seed, same character description, or first/last
frame as anchoring controls.

**Evidence:** NB2 preservation constraints are documented capability. Veo consistency
controls are documented capability + observed best practice.

---

## 4. "The video doesn't feel like the source image"

**Likely cause:** The prompt is re-describing the scene instead of animating it.

**Fix:** Use image-to-video guidance — start from the strong source image and prompt mainly
for motion, camera behavior, and environmental movement. Don't compete with the image.

**Evidence:** Documented best practice — official Veo i2v guidance says to refer to the
character in general terms and focus on motion.

**Key question:** Is there any sentence in your Veo prompt that duplicates information
already visible in the source image? If yes, remove it and replace with motion instructions.

---

## 5. "Dialogue shots look unstable"

**Source-backed fixes:**
- Improve source-image quality
- Reduce motion complexity
- Use references and same seed
- Generate coverage rather than forcing one perfect shot

**What NOT to overclaim:** There is no official evidence for one universally correct
framing rule for dialogue safety. Treat close framing for dialogue as a strong heuristic,
not a law. Wide shots and multi-character scenes can show more instability.

**Evidence:** Mix of documented best practice and open question.

**Practical approach:** Generate 3-4 variants at different framings (MCU, MS, OTS) and
evaluate which is most stable for your specific scene rather than assuming one answer.

---

## 6. "The model rendered text in the video instead of spoken dialogue"

**Root cause:** There is a genuine conflict in official documentation. The prompting guide
includes quoted dialogue examples, but Vertex best practices recommend avoiding quotation
marks because they can cause text rendering.

**Working recommendation:** For current Vertex/API production workflows, avoid quotation
marks when instructing spoken dialogue. Instead write:
- "The character says that they're excited about the news"
- NOT: "The character says 'I'm so excited about the news!'"

**Evidence:** Documented — conflicting official guidance, with best-practices page being
the safer bet for production.

---

## 7. "Veo feels more elaborate than what I asked for"

**Likely cause:** Prompt rewriting / prompt enhancement.

**Key fact:** Veo 3 and 3.1 use prompt enhancement that cannot be disabled.

**Mitigation:**
- Write tighter, more specific prompts (specificity leaves less room for enhancement)
- Use stronger physical staging language instead of abstract mood words
- Accept that some expansion will happen and design around it

**Evidence:** Documented capability — Vertex docs explicitly state the rewriter cannot
be turned off for Veo 3/3.1.

---

## 8. "Consecutive clips don't cut together"

**Likely cause:** No coverage or continuity strategy — each clip was generated as an
isolated "hero" without thinking about the edit.

**Fix:**
- Plan shots as coverage before generating: wide, medium, close-up, OTS, insert, reaction
- Use the same character description, seed, and reference images across all clips
- Maintain screen direction — if the character moves left in one clip, they should still
  move left in the next unless there's a motivated reason to change
- Use extend for temporal continuity within a single shot rather than generating a new clip

**Evidence:** Creative strategy supported by documented workflow constraints (single-scene
guidance, extend capability, reference-image consistency tools).

---

## 9. "The keyframe is good but Veo does something completely different with it"

**Likely cause:** The Veo prompt is fighting the keyframe rather than extending it.

**Fix:**
- Check whether the Veo prompt contradicts the composition, lighting, or subject position
  in the keyframe
- Strip the Veo prompt back to motion + camera + audio only
- If the keyframe's composition isn't what you want animated, fix the keyframe first —
  don't try to redirect Veo away from a strong source image

**Evidence:** Observed best practice — official i2v guidance strongly implies the source
image does more work than the text prompt for visual identity.

---

## Revision priority order

When an output fails, check these in order:

1. **Is the mode correct?** (Wrong mode = nothing else matters)
2. **Is the source image/keyframe strong enough?** (Garbage in = garbage out)
3. **Are preservation/continuity constraints explicit?** (Implicit = ignored)
4. **Is the prompt trying to do too much?** (Split before tweaking)
5. **Is camera/composition language specific?** (Vague = model's choice, not yours)
6. **Is motion separated from identity?** (Motion prompt ≠ scene description)
7. **Are references and seed being reused?** (Consistency is a workflow problem)
8. **Is audio written as separate sentences?** (Mixed = unpredictable)
