# Scene library — recipes that work

Each recipe: what it shows · the beat · how (helpers). Keep one idea per scene, one or two elements in frame.

## People and worship
- **Du'a under a widening light** · on «ادعُ / يا رب»: hands rise (antic), trembling, palm glow breathes with the voice
  (`pose(POSES["dua"])`, a `#palm` circle in the light layer keyed to ENV).
- **Walking out of the dark** · «فتاب / ثم رجع»: he walks from a `dark` patch into `day`; light changes on the turning word.
- **Heavy load → relief** · «الهم / الدَّين»: a cloth bundle on his back grows on the heavy word (soft ease, shoulders down);
  on the relief word it dissolves into rising light dots (arcs), deep breath.
- **The old man and his cane** · parents (والدين = an old man only), age: bent back, cane, slow 1.4 s walk cycle.
- **Sujood / bowing** · humility: bow pose, the camera lowers to the floor tiles; a soft glint on the floor.

## Symbols (instead of the unseen)
- **The balance (الميزان)** · justice, deeds, «ولا يظلم ربك»: a golden scale pops in, swings, settles exactly level on the key word.
- **Weight of an atom (مثقال ذرة)** · a single gold grain pops, the camera pushes in, it glints.
- **Light rising** · accepted du'a, a good deed: an orb pops above the hand and rises in an arc into the sky.
- **Roundel name** · a prophet, companion or scholar is NEVER drawn: their name in a decorated circle (`draw_on` the rings,
  name in the title font), with «صلى الله عليه وسلم» / «رضي الله عنه» / «رحمه الله» above.
- **A king / a tyrant** · a silhouette only (dark shape, no details).
- **A woman in a story (not «الأم»)** · represented by objects: ribbons, bracelets, a trail of perfume smoke.
- **The mother («الأم» said explicitly)** · a dignified, modest figure from behind or at a distance.
- **Paradise / Hell** · never drawn: light, gold, a door of light, a balance, an hourglass — or darkness and heat haze.

## Ideas and time
- **Numbers** · «سبعين / ألف»: an odometer of digits (strips sliding with `expo.out`) landing exactly on the number word.
- **Hourglass / sundial** · time running out, «ساعة»: sand falls in arcs; the shadow sweeps.
- **Calendar pages** · days passing: pages flip, land on the key day.
- **Doors** · a chance, «الباب لسه مفتوح»: a tall arch door opens with light spilling on the floor (sunset → day).
- **Path of stones** · step by step: stones pop in sequence as he walks.
- **Birds of dhikr** · a flock lifts in arcs from the rooftops on «سبحان الله».

## Quran tafsir (meaning map)
For a verse: the verse in Amiri 700 on a calm card, key words connected to small icons by drawn lines (`draw_on`), the
tafsir sentence appearing word by word. Hook in Fusha. The verse text exact, with its sura and number.

## Transitions
`blur_through` (calm), `fade_through` (bloom wash — big changes of place), `leak` (light leak — reveals, «فأصبح…»),
whip-pan with blur for fast cuts. One transition style per change of place, not on every sentence.
