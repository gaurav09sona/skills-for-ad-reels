# guess-quiz: lessons from real builds

One line per defect an editor (the viral-Short judge) or a machine check found in a film made with this kit, newest last.
A defect that shows up twice becomes an engine/template fix (then it moves to STYLE.md "Vertical pitfalls").
Format: `date slug score: category: what was wrong`

2026-11-13 look-upgrade 6: look: flat candy gradient, no set, no light, item floated (itemBox used max(rx,ry)); fixed with sets/look.js + sets/scenes.js, Hero o.foot, ring digit drawn in screen space
2026-12-11 story-pack: story: buyer prospect found films simple (1-2 items, no people, no cuts); added people.js cast (4 people, 20 acts, 7 faces), places.js (7 sets, time of day), engine/story.js (sizes, moves, cuts, word subtitles), templates/story-v.js; long subtitle chunks shrank under 64 px, fixed by a 15-letter chunk cap
2026-12-11 story-pack 2nd round: look: art director found the day places flat free-template vectors, the cast thin-limbed with tiny faces, an OTS head cut at the left edge, chalkboard + bus windows off the sides, card + subtitle stacked, a shrinking card bar, thin subtitles, a plain end card; fixed in the kit: lightBehind/lightOver per place (light + wall), chunky cast (head 0.15-0.20, w 0.20-0.25, plum outline, 12 px rim), OTS inside x 65+, board/windows whole in x 100-980, card hard on/off with subtitles waiting, chunky plum-stroked subtitles, kit-look end card in engine/story.js
