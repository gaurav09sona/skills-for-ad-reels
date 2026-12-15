# Teacherly Narration and Concrete Intuition

Use this reference when a technical explainer should feel like a capable teacher is guiding one learner through the material, rather than reading a polished abstract over animation.

## Adopt a teaching stance

The narrator should repeatedly help the learner answer four questions:

1. What problem are we trying to solve?
2. What would I naturally try first?
3. Where does that attempt struggle?
4. What new idea repairs that specific weakness?

Use brief phrases such as “先别急着看公式”, “这里停一下”, “你可能会问”, or “如果只记住一件事” only when they perform one of those teaching jobs. Avoid generic enthusiasm, fake intimacy, and filler transitions.

## Use the intuition-to-formal loop

For a difficult mechanism, prefer this beat sequence:

**learner question → concrete situation → visible mapping → formal notation → analogy boundary → consequence**

Example:

- learner question: why does momentum reduce oscillation?
- concrete situation: a shopping cart does not turn with every tiny shake of the hand;
- visible mapping: repeated forward pushes accumulate while alternating sideways pushes cancel;
- formal notation: reveal the exponential moving average;
- boundary: the cart explains temporal inertia, not Adam's coordinate-wise scaling;
- consequence: the path advances along the valley with less sideways motion.

The animation must show the mapped behavior. An analogy spoken over an unrelated static diagram does not satisfy the visual proof obligation.

## Maintain an analogy ledger

For every important analogy, record:

- target concept;
- concrete object or situation;
- exact correspondence between the two;
- what the analogy intentionally omits;
- the visual action that demonstrates the correspondence;
- the sentence that returns from the analogy to the technical mechanism.

Prefer one strong analogy that survives for a full mechanism over several decorative comparisons. Retire an analogy after it has done its job; do not keep extending it into details it cannot support.

## Sound conversational without losing precision

- Mix short orientation sentences with longer explanatory sentences.
- Let a question create genuine suspense before revealing the answer.
- Use first-person plural sparingly to signal joint reasoning: “我们先看一个极端例子”.
- Translate notation into natural speech, then show the compact equation.
- Explain why a condition or limitation matters to practice.
- Repeat a core idea in a new representation, not with the same wording.

Avoid three or more consecutive abstract claims without a concrete object, traced example, visual change, or learner-facing question. Avoid starting every paragraph with the same conversational phrase.

## Review the spoken draft

Read the narration aloud or generate a short voice preview before locking timing. Revise when:

- several sentences have identical length or cadence;
- technical nouns stack without verbs or concrete actions;
- a transition merely says “next” without motivating the next idea;
- the analogy is memorable but the actual mechanism is still unclear;
- mixed Chinese and English terms would be pronounced ambiguously;
- the narrator sounds like marketing copy, a paper abstract, or a list of captions.

For TTS, use punctuation and sentence boundaries to create intentional pauses. Keep a pronunciation note for abbreviations, model names, and researchers' names when the engine needs phonetic help.
