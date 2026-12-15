# Beat examples (step 3)

## 15 s grid
Situation: a 15 s launch Reel for a receipt-scanning app. Start from this grid, then move each cut to the nearest spoken word edge.
Good:
- 0-3 s hook: a crumpled receipt pile slides off a desk mid-fall. No logo. Shortest, loudest beat; its only job is to stop the scroll.
- 3-7 s what it is: the phone scans one receipt and it files itself. First sight of the product, 4 s so text can be read.
- 7-11 s proof: "47 receipts sorted in 9 s" as the counter runs, 4 s.
- 11-15 s payoff: the clean desk held, including a 1.7-2.0 s hold after the last spoken word.
Weak: a 3 s logo fade, then 12 s of one feature list.
Why: the hook must stop the thumb in 0-3 s; longer films repeat the proof beat and add a re-hook instead of stretching beats.

## Re-hook
Situation: a 32 s explainer on why phone bills creep up.
Good `rehooks`: {at: 0, "Why is my bill higher?"}, {at: 6, "Where did the extra 4 go?"}, {at: 14, "Is it the plan or me?"}, {at: 22, "So what do I cancel?"}. The first question is paid at 12 s (under 60 % of 32 s) by a visual event: the hidden add-on line lights up. The next question opens at once.
Weak: one question at 0 s answered at 30 s, with a skippable 3-item list in between.
Why: a new reason every 15-25 s (tighter interrupts the payoff, looser lets the viewer guess); 30 s or more needs at least 2, 15-30 s at least 1; no gap passes 25 s; every open question names its payoff beat or is cut.

## Pacing
Situation: a 30 s film with the voice as the clock.
Good: punch 0.8 s, punch 1.2 s, proof hold 3 s, punch 0.6 s, hold 2.5 s; hook lands by 3 s; 0.5 s of near-silence before the climax hit (allowed 0.3-0.9 s); the payoff holds 1.5-2 s.
Weak: twelve beats of 2.5 s each at one even speed, voice running without a pause.
Why: fast punches (0.5-1.5 s) alternate with proof holds (2-4 s); never 3 beats of the same length in a row; fast then slow is what keeps people watching.

## One scene vs four
Situation: a 30 s explainer, "paying only the minimum keeps the card debt alive". Voice is the clock; check 3 needs ceil(30/8) = 4 scenes, none held over 8 s, hook beat 0-1.5 s with motion.
Weak (one scene): `scene: "desk"` for every beat. A card and a jar sit on one desk for 30 s; labels "Balance" and "Interest" start as empty boxes and fill later; frame 0 is a still title. Check 3 FAILs: 1 composition, held 30 s, static hook, empty placeholders.
Strong (four scenes):
- 0-1.4 s `scene: "drain"`: a coin drops into a slot and falls straight out the bottom of the card. Hook = motion at frame 0.
- 1.4-8 s `scene: "drain"`: the payment slides in, interest leaks back out, the balance number barely moves.
- 8-15 s `scene: "ladder"`: whip down to a ladder of 12 months; each rung shows the balance as a stack that shrinks by a sliver.
- 15-23 s `scene: "race"`: two stacks race, minimum vs double payment; the double stack hits zero at month 26 while the other is still tall.
- 23-30 s `scene: "key"`: push through the zero stack to a card cut in half; hold 1.7 s after the last word.
Why: each new composition re-hooks the eye and carries the next step of the argument; every value is on screen from its first frame, never an empty slot.
