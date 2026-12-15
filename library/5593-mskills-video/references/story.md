# Story: brief, idea, script

Rules carry their source. [practice] = studio or broadcast convention with no single study; [vendor] = a company's own data; [unverified] = could not be confirmed at a primary source.

## Why emotion

- Emotional campaigns beat rational ones over the long term: in 996 IPA Effectiveness Awards cases, emotional campaigns were about twice as likely to give top-box profit growth; rational messages work mostly short-term, on people about to buy. Binet, L. & Field, P. (2013). *The Long and the Short of It*. IPA.
- A story with a dramatic arc (tension, then release) moved viewers' physiology and their giving; the flat version with the same people did not. Zak, P. J. (2015). Why inspiring stories make us react. *Cerebrum*, PMC4445577. The oxytocin mechanism is disputed; the arc effect is the part to use.
- Ads that hold attention show characters with human expression, a place, lived time and something unusual happening; ads that lose it are close-up, abstract, fast-cut, with on-screen text and VO doing the work. Wood, O. (2019). *Lemon*. IPA. [details of the full list unverified]
- Six emotional arc shapes dominate stories; "man in a hole" (fall, then rise) is among the most popular. Reagan, A. J. et al. (2016). *EPJ Data Science* 5:31. DOI 10.1140/epjds/s13688-016-0093-1.

## Brief (one page)

Audience · the one sentence the viewer repeats · protagonist and the change in their life · length · formats and platform · three tone words · must-haves (logo, URL, app names, legal) · exclusions · language(s) · approver. Giant Ant: "Client problems are almost always process problems" (Communication Arts, commarts.com/features/giant-ant).

## Idea

- Write the brand truth in one plain sentence first ("Think different" came from pushing back on "Think IBM"; Wikipedia, *Think different*).
- Give 3 ideas, one line each. An idea is one device carried through the whole film plus one signature moment, not a feature list. "Elevation, not solution" (Giant Ant).
- Score each 1–5: says the promise · the real product or the real person is the hero · memorable · buildable now · not a repeat of the last video. Recommend the winner and keep the two losers in one line each (mort1d `references/direction.md`).
- Try the forms, not only the stories: one continuous take, an object that becomes the next world, an endless zoom, a split screen that collapses to one, one frame that rebuilds itself. "A pitch where all three are plain cuts has not tried the forms" (HyperFrames `references/story.md` §2).
- Find 1–3 reference films. Take their grammar (shot sizes, pacing, seams, camera), never their content, and mark what you measured apart from what you guessed. To break one down: `ffmpeg -i ref.mp4 -vf "select='gt(scene,0.3)',showinfo" -fps_mode vfr ref-%03d.png` for the cuts, then per shot write subject, subject motion, setting, framing, camera (OpenMontage `video-reference-analyst.md`).
- Make the user the hero and the brand the guide. Miller, D. (2017). *Building a StoryBrand*. HarperCollins.

## Structures

| Use | Structure | Source |
|---|---|---|
| Brand film 60–120 s | Man in a hole: normal life 0–15 %, struggle grows 15–55 % (2–3 small spikes), turn 55–80 %, release and new normal 80–100 % | Reagan 2016; Zak 2015 |
| Explainer 60–90 s | Problem → solution → proof (product working) → CTA | AIDA tradition [attribution unverified] |
| Any beat | And …, but …, therefore … | Olson, R. (2015). *Houston, We Have a Narrative*. U. Chicago Press |
| Narrative piece | Once upon a time… every day… until one day… because of that… until finally… ever since | Kenn Adams (2007), Story Spine |
| Manifesto 30–60 s | Anaphora list of concrete moments → the turn at 65–75 % → line that reframes the brand → name on screen, not spoken | "Here's to the crazy ones" (Siltanen/TBWA 1997); Nike "Dream Crazy" (W+K 2018) |
| AI product 30–90 s | User intent → the system working → what it can do → execution → output → proof → logo; one chain the viewer follows from request to result | minimax `brand-promo-video-generator` |
| Launch / feature 30–60 s | Typed request or question → the real app → UI builds itself → one claim in two lines → logo and URL held still | Figma Config, Vercel, Notion clips (see craft.md) [practice] |

## Opening

- Face or payoff in the first 2–3 s, brand within 5 s, at least 2 shots in the first 5 s, and it must read muted. Google ABCD guide (services.google.com/fh/files/misc/youtube_google_abcd_reference_guide_en.pdf) [vendor].
- Most drop-off happens in the opening seconds (Wistia, wistia.com/blog/optimal-video-length) [vendor]. Open on a question the film answers.

## Length

- Aim 60–90 s for a site explainer, 2 min ceiling. Vidyard 2023: ~66 % finish videos under 1 min, ~56 % at 1–2 min [vendor].
- Hero loop 6–15 s, no VO. Social cut-down 15–45 s. A brand opener ~60 s (Figma Config 2024 film).

## Writing the VO

1. Word budget: 2.3–2.5 words/s (140–150 wpm) for a straight read [practice]; a manifesto with music and pauses: 90–120 words per 60 s. For non-native listeners, ~2.0 words/s. 30 s ≈ 60–70 words, 60 s ≈ 120–140, 120 s ≈ 250–270, minus 10–15 % for silence.
2. List 8–12 concrete moments (people, objects, actions, numbers); keep the best 4–6. Google "Parisian Love" (2010) tells a whole love story in search queries.
3. One line per breath, mostly under 8 words. Short words, short sentences, write the way you talk (Ogilvy, 1982 memo).
4. The picture tells the story; the VO adds meaning. Never describe what is on screen.
5. The turn at 65–75 % flips the premise. The last line makes the earlier moments read differently. Then the name on screen.
6. Read aloud and time it. Cut every word you trip on.
7. Name the key term once before the demo uses it (pre-training; Mayer 2020).
8. Conversational "you/we" (personalization; Mayer, R. E. 2020. *Multimedia Learning*, 3rd ed. CUP. DOI 10.1017/9781316941355).
9. Script lint (fails the script before any voice is paid for; higgsfield `validate_motion_script.py`): at most 2 sentences per VO line; numbers written as words; no filler ("in today's world", "imagine a world"); no word repeated within 6 words; the cold open's first sentence ≤ 8 words; each line tagged hook / build / turn / payoff with the turn before the payoff.
10. Every brand or technical term has a display form and a spoken form (`ucast.me` → how it is said), from the brand lexicon. An unknown term is asked about, never guessed (HyperFrames `changelog-video/references/script-voice.md`).
11. Voice direction plan, in `script.md`: one intent for the whole read, how energy moves across the film, and per scene the pace, the emphasis words, the pause before and after in seconds, and the exact text sent to the voice. Generate the most sensitive line first and approve it before the rest (OpenMontage `voice-performance-director.md`).
12. One script per language, not a translation. French and Spanish run 15–25 % longer [practice]; re-time the cuts.

## Claims about AI

- FTC, Atleson, M. (2023, Feb 27), "Keep your AI claims in check": are you exaggerating what it does, claiming it beats a non-AI product without proof, aware of the risks, and does it really use AI?
- Replace adjectives with a measured fact and its condition: "transcribes on your own computer, not on a server", not "revolutionary AI".
- A simulated or sped-up demo is labelled on screen.

## Anti-patterns

- A big abstraction no moment supports (Airbnb "Belong Anywhere" launch, 2014, mocked for it).
- Hype words in place of evidence.
- Writing to the maximum word count: no room for music, pauses and the beat after the turn.
- A feature list. In 30–120 s give at most one product fact in an emotional film.
- On-screen text repeating the narration word for word (redundancy; Mayer 2020). Captions for accessibility are the exception.

## Visible fall, shown payoff

- Each beat row names the face it needs (worry, awkward, proud). A picture that shows another emotion cannot carry the beat.
- The turn has a reaction shot: the people who change are on screen when it lands (the room hears the question; the speaker answers).
- The sentence to repeat plays over the shot that shows who it names: "everyone" over the room, not over two friends.
- A tension line must be set up: "he does something he never does" needs an earlier beat that shows him holding back.

## Self-check before the script gate

Can you tell the film without the brand name? Is there one protagonist, a fall before the rise, a face at the climax, one sentence to repeat? Does it fit the word budget read aloud? Is every claim true today?
