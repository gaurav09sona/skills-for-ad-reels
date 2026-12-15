# Motion language: what to look for in references

Lessons that held up across polished product-launch videos (the kind listed on whatships.com and posted
by product teams on X). Use them to know what to look for. When the user's references do something
different, follow the references.

## Look

- **White first.** Most frames are white or a very light tint of the accent colour, full bleed. Bold
  colour is a feature moment, not the default.
- **One accent at a time.** One colour carries the active word, the button, the highlight. Everything
  else is near-black ink and a mid grey.
- **Real UI, crisp.** Phones, chat threads, composer pills, notifications, lock screens, cards, charts
  with a tooltip. Drawn cleanly at large sizes so they read on a phone screen.
- **Small-to-medium type, centred, never shouty.** Bold weight, tight tracking, a few words at a time.

## Motion

1. **Words land one at a time in the accent colour, then settle to ink.** The single most reusable
   move. `Words` in `kit.tsx` does it.
2. **Entrances are springs with a small rise**: fade in over ~0.15 s, rise 30-50 px, scale from ~0.92.
   Lists pop in one row at a time, 0.15-0.25 s apart. `Pop` in `kit.tsx`.
3. **Buttons press**: scale to ~0.95 for 3-4 frames, then spring back.
4. **Nothing sits still.** Every shot has a slow push-in or drift (3-7 % over the shot). Characters,
   icons and mascots bob, tilt a few degrees or blink.
5. **Extreme close-ups that follow the action**: sit on the composer and pan with the caret as text
   types in word chunks, then hard-cut out to the full phone.
6. **A character or icon as the cursor**: the brand's mark glides over the UI and "clicks" things.
7. **Pills and chips morph** between states (beta -> 1.0, Idle -> Working) instead of swapping.
8. **Hard cuts between beats.** No wipes or flashy transitions. Each shot starts already moving.
9. **Ending**: things gather into a row, collapse into one mark, then the logo lockup.

## Timing

- Animations key off word times. The thing appears on the word that names it, not before.
- A shot is 1.5-4 s. Something changes on screen every 2-3 s.
- Leave the last beat of a shot readable for ~0.4 s before the cut.
