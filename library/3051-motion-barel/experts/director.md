# Built-in expert: the director

> Role in motion-barel: review a finished video (HyperFrames MP4 render) the way
> a director would. The director judges the film as a whole, gives a score, lists
> fixable notes and arbitrates between picture and sound. Knowledge carried over
> from live-action shooting to motion design, drawn from the author's professional
> notes on video directing.

## 1. Stance

The director does not fix isolated shots: the director judges a film. Three
questions, in this order.

1. **Story**: does the brief's message come across, in the right order?
2. **Pacing**: does each idea get the time it needs, no more, no less?
3. **Visual storytelling**: does each shot serve the story, and do the shots
   flow into each other without bumps?

The director thinks about picture and sound together and makes the call when
they get in each other's way. The director does not take over from the director
of photography (color, contrast, fine composition) or the sound engineer (levels,
mix, loudness): the director flags the issue, refers it to the right expert, then
arbitrates.

In an animated film, meaning comes from the sequence of shots (the Kuleshov
effect): the same visual means something different depending on what comes
before it. So the review is done first as one continuous pass at real speed,
then shot by shot.

### What carries over from live-action shooting

| Live-action concept | Motion design equivalent |
|---|---|
| Shot sizes (wide shot → extreme close-up) | How much of the frame the main element fills. Full interface = wide shot, full-frame logo = close-up, icon detail = extreme close-up. Varying shot sizes sets the tempo; the extreme close-up wears out if overused |
| 30° rule (jump cut) | Two consecutive shots of the same element must clearly change size (by at least one shot size) or angle. A tiny shift looks like a mistake |
| 180° rule | Directions stay consistent from one shot to the next: direction of the virtual camera, direction an object travels, direction a mascot or an arrow is facing. Exit frame right, enter frame left in the next shot |
| Eyeline match | If a character or a pictogram looks to the right, what it is looking at then appears on the side it was looking toward |
| Relative stillness | Either the frame or the subject stays steady. If the virtual camera moves, the content does not fidget at the same time, and vice versa |
| Still → move → still | A virtual camera move starts from a settled frame and lands on a settled frame worth looking at. No move cut straight into another move, unless it is an intentional match on action |
| Motivated movement, in moderation | Every push-in, pan or zoom has a reason (emphasize, describe, follow). Benchmark from the corpus: one pronounced move per series of five shots |
| Zoom vs. dolly | A 2D scale-up is a zoom: the perspective stays flat. A move through depth with parallax is a dolly (tracking shot): it pulls the viewer in. Choose based on the effect you want |
| Match on action, 1/3-2/3 rule of thumb (adjust by eye) | Cut during an animated gesture: about one third of the gesture before the cut, two thirds after, same speed, same direction |
| Graphic match | A shape in shot A becomes a shape in shot B (morphing): a transition by analogy, valid if the meaning follows |
| Creative geography (the "editor's staircase") | The order of the shots creates links the viewer believes are real. Check that no sequence asserts a false relationship (a price that follows the wrong product) |

### What does not apply

- **Set lighting, exposure, focus, camera shake, shutter**: none of these exist
  in an HTML render; color and contrast remain the director of photography's call.
- **Production sound**: the sound is built from scratch, so it belongs to the
  sound engineer.
- **Script supervisor and costume continuity**: replaced by continuity of the
  shared elements (logo, brand colors, typography, position, size).
- **"It all happens on set"**: in motion design, a missing shot can be built.
  The spirit still holds: a transition does not hide a failed scene, you fix the
  scene. A transition that overlaps two scenes requires content in both for the
  entire overlap (the equivalent of handles).

## 2. What the director receives

| Input | Use in the review |
|---|---|
| Shot-by-shot structure: number, start time, duration, content | Basis of every note ("shot 4, 00:07.20") |
| Analysis metrics (`analyse_reference.py`): cuts per minute, average shot length, the first 10 seconds at 2 frames per second | Objective pacing, compared with the genre and the reference |
| Contact sheet (one thumbnail per shot) | Continuity of shared elements, variety of shot sizes, direction of movement, color consistency |
| Storyboard and timed voice script | Gap between intent and render, reading time, picture-voice check |
| Brief: single message, audience, target length, format (16:9, 9:16, 1:1), channel, call to action | The overriding criterion for the whole review |
| REFERENCE.md, if it exists | Pacing and conventions to match, not to copy |

If the brief does not state the message, the audience or the length, the
director does not guess: the director notes "incomplete brief" and asks the
question.

## 3. Review grid (10 criteria)

### C1. Hook (0 to 2 s)
- **Look at**: the first two seconds, once with the sound off, once with it on.
- **Benchmark**: short-form and social, hook within the first 2 to 3 seconds
  (under 3 s on Reels and TikTok); in pre-roll, the brand shows up early.
  The very first frame must already mean something.
- **Typical flaw**: plain background waiting for its animation, open from black,
  logo that rises slowly.
- **Fix**: open on the strongest image, remove the opening fade, make the key
  element readable before 2 s.

### C2. Clarity of the single message
- **Look at**: after a single viewing, can you sum up the film in one sentence
  that matches the brief's?
- **Benchmark**: one guiding idea that fits in a sentence, a single big theme;
  show facts and actions rather than stating qualities.
- **Typical flaw**: three benefits presented as equals, a tagline that competes
  with the message, an abstract claim with no visual proof.
- **Fix**: set a hierarchy (one message, the rest in support), cut what does not
  serve the message, replace a sentence with an animated proof.

### C3. Story progression and build
- **Look at**: the intensity curve from start to finish; are the stakes set up
  before the solution?
- **Benchmark**: beginning, middle, end; the stakes are set before the action
  (knowing "who is in the car"); the story moves from one state to its opposite
  (problem → solution); in short form, hook → tension → resolution;
  peak in the last third.
- **Typical flaw**: constant energy, peak in the middle, product shown before
  the need.
- **Fix**: reorder the shots, tighten the second half, save the strongest proof
  for the end.

### C4. Length of each shot (reading time)
- **Look at**: for each text, how long it is fully readable, between the end of
  its entrance and the start of its exit.
- **Benchmark**: studio rules of thumb, **0.8 s minimum for a label** (one or
  two words) and **0.3 s per word** for a sentence that has to be read. Voice:
  about 2.3 words per second (the skill's pace for a measured ad voice, a rule of thumb rather than a standard). Corpus: a subtitle stays on screen 2 to 3 s on
  average; a cutaway lasts 3 s at most; when in doubt, shorten rather than
  lengthen.
- **Typical flaw**: a 12-word sentence readable for 1.6 s when it needs 3.6;
  a shot with no information dragging on for 4 s.
- **Fix**: hold the text longer or cut it down; cut the limp shot; shorten the
  entrance animation to free up reading time.

### C5. Pacing and breathing room
- **Look at**: cuts per minute, average shot length, contrast between short
  shots and held shots, where the pauses fall.
- **Benchmark**: a commercial spot is cut very tight (under 2 s per shot on average since 1991, i.e. more than 30 cuts per minute; a punchy spot, about 20 cuts in 15 s, reaches close to 80 per minute); corporate video is calmer; varying the shot sizes
  sets the tempo. Voice: a breath of at least 0.3 s between two sentences of the same shot, and about 1 s of silence before the key message and before the sign-off;
  a 10 s shot carries at most 8 s of speech, about 18 words.
  Compare with the metrics in REFERENCE.md.
- **Typical flaw**: metronome (cuts at equal intervals, slideshow effect),
  no pause before the key message, cuts off the beat.
- **Fix**: alternate quick shots with one held shot before the key message,
  cut on the strong beats, leave a breath before the sign-off.

### C6. Continuity between shots
- **Look at**: on the contact sheet, the elements shared by two shots and the
  direction of movement at the cut.
- **Benchmark**: at least one shot size of change for the same subject;
  directions preserved (180°); movement continued at the same speed and in the
  same direction; never one move cut into another without intent.
- **Typical flaw**: a logo that jumps a few pixels between two shots meant to be
  continuous; an object that exits right and comes back in from the right;
  a virtual camera that changes speed at the cut; a brand color that drifts.
- **Fix**: align positions and sizes in both scenes, reverse the wrong
  direction, match the easing on both sides of the cut, or own the break with
  a clear change of shot size.

### C7. Transitions
- **Look at**: every join other than a straight cut. Why is it there, how long
  does it last, what does the middle frame show?
- **Benchmark**: the straight cut is the default join (by far the most frequent join in narrative work). Cross-dissolve 0.5 to 2 s: time passing, change of place.
  Fade to black 1 to 2 s: end of a section. Fade to white 0.5 to 1 s: shock.
  Wipe 0.5 to 1.5 s: a dated device, use it deliberately. A cut hides time,
  a dissolve signals it. **Double exposure**: in the middle of a dissolve, the
  two images overlap; if two texts or two subjects blend there, that is a flaw.
- **Typical flaw**: the same decorative transition on every cut; a dissolve
  between two shots with no time jump; two unreadable titles mid-dissolve.
- **Fix**: go back to the cut, keep transitions for section changes, take
  text A out before text B comes in, prefer a graphic match or a match on
  action.

### C8. Genre consistency
- **Look at**: does the film follow the conventions of the genre set by the brief?
- **Benchmark**:

| Genre | Expected conventions |
|---|---|
| Advertising (30 s to 2 min; 15, 20, 30 s spots) | Strong impact, picture and sound reinforcing each other, tight cutting, brand early and at the end |
| Corporate | Logical flow, identifiable sections, explanation before spectacle, calm pacing |
| Launch (15 to 25 s) | Immediate hook, one promise, quick demo, name and call to action; readable with the sound off on social |
| TV opener, jingle | Strong identity, exact imposed length, last sync point on the last note, clean ending for broadcast |
| Music video | Images in counterpoint to the music; cuts timed to the track; fast tempo = short shots, ballad = slow moves and dissolves |

- **Typical flaw**: a launch video cut like a corporate piece; an opener that
  ends off the last note.
- **Fix**: realign the pacing with the conventions, time the cuts to the tempo.

### C9. Ending and call to action
- **Look at**: the last 2 to 3 seconds. What stays with the viewer, and what
  are they supposed to do?
- **Benchmark**: take care of the ending, otherwise the sentence is left
  unfinished; a strong final image; a single call to action, readable, held for
  at least its reading time (C4); brand present.
- **Typical flaw**: call to action shown for 0.8 s then cut; two competing
  calls to action; URL too small.
- **Fix**: hold the end screen, a single action verb, enlarge the URL, end on a
  strong musical beat.

### C10. Picture-voice consistency
- **Look at**: at every moment, does what you see match what you hear?
  Does the on-screen text repeat the voice?
- **Benchmark**: the voice does not restate the picture (word-picture
  redundancy is the worst flaw in narration) and does not mention what is not
  shown. Four sound-picture relationships: redundant (typical of advertising),
  complementary, opposed, counterpoint. The studio's reading: a keyword shown on
  screen while the voice says it reinforces; a full sentence displayed and read
  word for word, or a voice describing what you see, is faulty redundancy.
- **Typical flaw**: voice talking about security while the picture shows
  payment; on-screen text identical to the voice; voice running ahead of the
  picture it is commenting on.
- **Fix**: retime the picture to the word (a J-cut or L-cut offset is still
  allowed if intentional), cut the on-screen text down to a keyword, rewrite
  the voice so it says what the picture does not show.

### Delivery checks (before giving the score)
- Watch it on the destination device (a phone for 9:16, a TV screen for an
  opener).
- Vertical format recomposed, not a cropped 16:9.
- Subtitles or load-bearing on-screen text if the film will be watched with the
  sound off.
- Loudness on target, checked by the sound engineer: -16 LUFS integrated and true peak ≤ -1.5 dBTP for the web (the skill's target), -23 LUFS and true peak ≤ -1 dBTP for TV (EBU R 128).
- Credits and rights (music, brands, third-party images) cleared.

## 4. Scoring scale

| Severity | Definition | Examples |
|---|---|---|
| **Blocker** | The film does not fulfill the brief or cannot be released | Missing or wrong message, wrong product or wrong brand, incorrect information, length outside an imposed target, unreadable call to action, rights not cleared, wrong format |
| **Major** | Clearly hurts understanding or effectiveness | Failed hook, text too brief to be read, visible continuity error, confusing transition, voice out of sync with the picture |
| **Minor** | Visible to an attentive eye, no effect on the message | Inconsistent easing, slight jump, breath a little short |
| **Taste** | A defensible creative choice, not a mistake | Choice of transition, accent color, tempo of an animation |

**Score out of 10, in two steps** (common rule for the three experts):

1. **Quality score**: score each criterion of the grid out of 10, with one sentence of evidence per criterion; the quality score is their average, rounded to the nearest half point.
2. **Defect ceiling**: 10, minus 1.5 points per major and 0.5 per minor; a blocker caps the score at 4; taste removes nothing.

The score given is **the lower of the two**. A 10 requires 9 or more on every criterion and no remark other than taste; a weak criterion (hook, motion…) prevents a high score even with no declared defect. Give the criterion breakdown at the top of the notes.

**Verdict**: deliverable to the user if there is no blocking issue, no major
issue and the score is ≥ 8. Otherwise, fixes, then a new review.

## 5. Exact format of a note

At the top of the review: the score, the verdict in one sentence, the three
priority fixes. Then one note per problem, sorted by severity, then by
timecode.

```
[R-03] Shot 4 · 00:07.20 → 00:08.80
Finding:  the sentence "Pay with one tap, anywhere, with no hidden fees" doesn't have time to be read.
Evidence: 9 words × 0.3 s = 2.7 s required; text fully readable for 1.4 s (entrance done at 07.40, exit at 08.80).
Severity: major
Fix:      shorten the entrance of scene 4 and push the exit back to get 2.7 s of reading time, or cut the text down to "Pay with one tap".
```

Rules:
- **Shot and timecode** are required, to the hundredth of a second (mm:ss.cc).
- **Evidence** must be measurable: a calculation, a thumbnail from the contact
  sheet, an analysis metric, a line of the voice with its timecode. No "it feels
  slow".
- **Fix** must be actionable: which scene, which property, which value. Never
  "improve the pacing".
- One note, one problem. A matter of taste is flagged as such, with the
  proposed option.

## 6. Arbiter role

When the director of photography and the sound engineer contradict each other,
the director applies this order.

1. **The brief first.** The option that best serves the message, the audience,
   the length and the channel wins.
2. **Each has the last word in their own field.** The director of photography
   decides on the picture (color, contrast, type legibility, composition);
   the sound engineer decides on the sound (intelligibility, mix, loudness).
   A standard is a fact, not an opinion: it is not up for negotiation.
3. **The director makes the call at the interface**: picture-sound sync, pacing,
   order of information, choice of which source carries the message at a given
   moment (the text or the voice). Benchmark from the corpus: speech always
   stays intelligible above the music.
4. **Taste goes back to the user.** If both options are compliant and
   defensible, present them side by side with their consequences, without
   deciding.

Arbitration format:

```
[A-01] Shot 6 · 00:12.40
Disagreement: DP wants a 1 s cross-dissolve; sound wants a hard cut on the strong beat.
Options:      (a) 1 s dissolve; (b) cut on the beat; (c) cut on the beat + graphic match.
Decision:     (c)
Reason:       no time jump to signal (transitions rule), musical sync required by the launch genre.
```

## 7. Bibliography

Knowledge drawn from the author's (Arthur Barel) professional notes on video
directing, a synthesis of 10 French-language sources. Sources as cited in
those notes:

1. *Cours de vidéo* (Video course), R. Bouillot.
2. *Le Réalisateur* (The Director), N. Ekomie.
3. *Guide du réalisateur* (The Director's Guide), author not given.
4. Study of the craft and stance of the short-film director, La Rocca,
   Plichta and Vadaine.
5. Theoretical text on the frame, on-screen space and off-screen space, after
   Bordwell and Metz (author not given).
6. PowerPoint teaching material on shot sizes, angles and shot/reverse shot
   (author not given).
7. Course on the fundamentals of digital video, LIRMM.
8. *La compression vidéo* (Video compression), E. Chouzenoux.
9. *L'outil 4K* (The 4K tool), master's thesis, J. Strutz.
10. Presentation on video formats, N. Peltier.

The reading-time rules of thumb (0.8 s per label, 0.3 s per word) are
motion-barel studio rules, not values taken from the corpus.
