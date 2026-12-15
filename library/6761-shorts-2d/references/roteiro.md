# Script format

A two-column table. The left column is narration (it becomes `episode/roteiro.txt`, one row per line), the right column is
the image for that line. One row = one shot, about 2 seconds.

```
| Narração | O que aparece |
|---|---|
| Nesta cidade, ninguém acredita no Luca quando ele diz que viu alguma coisa estranha. | A praça de dia, plano aberto. Corte para o Luca acenando, ninguém acena de volta. |
| Ontem à noite, voltando pra casa, ele achou no meio da praça uma pedra que brilhava sozinha. | A praça à noite. O Luca para e olha para baixo. Close da pedra, que acende na palavra "brilhava". |
```

A long row can hold two or three images; mark them in the right column and anchor them to words in `Episode.tsx`.

## Beat formula (2-3 min)
1. **Impossible opening** (first 3 s): one sentence that sounds impossible. If it is a fact, it must be true and sourced.
2. **Who and where**: the main character in one trait ("faz o que dá na telha") and the place.
3. **The trigger**: the thing that starts the story, with a concrete detail (the colour, the weight, the sound).
4. **Escalation in three steps**, each a little bigger (night one: nothing; night two: it moved; night three: footsteps).
5. **The low point**: something is lost or goes wrong. Darker image, vignette.
6. **Investigation or effort**: clues, tries, a plan. Quoted lines from the characters inside the narration.
7. **The twist**: the reveal that changes what we thought ("o monstro era o pai").
8. **The lesson**: one sentence the character learns, said simply, never preached.
9. **The hook**: a new mystery in the last 5 s, cut on it.

## How the narration should sound
- Third person narrator (or first person if the user prefers), short concrete sentences, sensory details.
- Characters speak inside the narration: `Correu até a Ana: olha isso!` The speaker gets lip sync on those words.
- Never describe what the viewer already sees; say what they cannot see (what he thought, how it felt, what it weighed).
- Rhythm: vary long and very short sentences. A very short one after a long one is a punch ("O ovo mexeu.").
- Run the final narration through a humanizer pass: no forced triads, no "not X but Y", no slogans.

## Length
Count words of the narration column: 2 min = ~420 words, 3 min = ~630 words (at 3.5 words/s). The real length is set by
the voice (`scripts/voice.py` prints it). Adjust the script, never the speed, if it is off.
