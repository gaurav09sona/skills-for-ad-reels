---
name: motion-v
description: API-ul motion-v (Motion for Vue) si sistemul de miscare al landing-ului BizzPick — componentele <motion.*>, AnimatePresence, useScroll/useTransform, tabelul de spring-uri, reduced motion, Lenis. Foloseste acest skill la orice componenta, composable sau fisier care anima ceva, care raspunde la scroll, sau care porneste un timer/RAF. NU folosi framer-motion, @vueuse/motion, v-motion, MotionPlugin sau <Transition>.
---

# motion-v in acest proiect

motion-v nu este framer-motion. Nu are `motion.create`, nu are `useAnimate`, nu are `<motion.div>`
cu props camelCase in JSX. Daca esti pe cale sa scrii sintaxa React, oprestete si citeste acest
fisier. Daca un API de aici nu se potriveste cu versiunea instalata (`motion-v` 2.4.4), verifica
in `node_modules/motion-v` inainte sa improvizezi.

## Regula unica

**Componenta `<motion.*>` peste tot. Directiva `v-motion` nu se foloseste. `MotionPlugin` nu se
instaleaza.** Un singur sistem, un singur model mental.

`<Transition>` si `<TransitionGroup>` din Vue sunt **interzise in tot `src/`**. motion-v detine
fiecare enter, exit si proprietate animata. Cele doua sisteme nu se amesteca niciodata pe acelasi
element sau aceeasi interactiune.

Componentele se rezolva automat prin `unplugin-vue-components` cu `MotionResolver` din
`motion-v/resolver` (deja configurat in `vite.config.ts`), deci `<motion.div>`, `<motion.path>` si
`<AnimatePresence>` nu se importa in SFC-uri.

## Forma de baza

```vue
<template>
  <motion.div
    :initial="{ opacity: 0, x: -10 }"
    :animate="{ opacity: 1, x: 0 }"
    :exit="{ opacity: 0 }"
    :transition="springs.sectionReveal"
  >
    ...
  </motion.div>
</template>
```

In template props-urile sunt kebab-case cand au mai multe cuvinte: `:while-in-view`,
`:in-view-options`, `:while-hover`, `:while-press`.

## Tabelul de spring-uri

Pune-l in `src/data/motion.ts` si importa-l. Nu scrie numere de spring inline in componente.

```ts
// src/data/motion.ts
import type { Transition } from 'motion-v'

export const springs = {
  /** apasare buton (scale .98), selectie chip, contur callout */
  micro:         { type: 'spring', stiffness: 600, damping: 34, mass: 1 },
  /** singurul overshoot din pagina: un mark care apare sau se umple */
  markLanding:   { type: 'spring', stiffness: 420, damping: 20, mass: 0.8 },
  /** componenta translateX a unui sheet de oferta care soseste */
  sheetArrival:  { type: 'spring', stiffness: 300, damping: 30, mass: 1 },
  /** componenta de slide a unui headline care intra in view */
  sectionReveal: { type: 'spring', stiffness: 260, damping: 32, mass: 1 },
  /** dialogul de confirmare a acceptarii */
  overlay:       { type: 'spring', stiffness: 340, damping: 30, mass: 1 },
} satisfies Record<string, Transition>

const EASE = [0.16, 1, 0.3, 1] as const

export const tweens = {
  /** clip-path nu se poate arcui credibil: mereu tween */
  clipWipe:     { duration: 0.22, ease: EASE },
  mastheadEdge: { duration: 0.24, ease: EASE },
  fanLine:      { duration: 0.42, ease: EASE },
  countUp:      { duration: 0.7,  ease: 'easeOut' },
} satisfies Record<string, Transition>
```

Regula de alegere: **spring pentru orice raspunde unui gest sau unei sosiri; tween pentru
`clip-path`, `pathLength` si numaratori.** `clip-path` nu se sprung-uieste stabil.

## Reveal-ul corect

Nimic nu se ridica si dispare in fade. Reveal-ul este o stergere clip de la stanga la dreapta cu
10px de slide, stagger 26ms:

```vue
<motion.h2
  :initial="{ clipPath: 'inset(0 100% 0 0)', x: -10 }"
  :while-in-view="{ clipPath: 'inset(0 0% 0 0)', x: 0 }"
  :in-view-options="{ once: true, amount: 0.4 }"
  :transition="{ ...tweens.clipWipe, delay: i * 0.026 }"
>
```

Doar patru lucruri sunt scroll-triggered in toata pagina: headline-urile de sectiune, cele cinci
randuri din 4.3, pip-urile din 4.6, cele trei numere din 4.7. Paragrafele, sheet-urile, listele si
butoanele sunt pur si simplu acolo.

## Scroll continuu (linked)

Pentru conectorul lifecycle si banda hinge — se umple si se **dezumple** la scroll invers:

```ts
import { useScroll, useTransform } from 'motion-v'

const section = ref<HTMLElement | null>(null)
const { scrollYProgress } = useScroll({
  target: section,
  offset: ['start 80%', 'end 40%'],
})

const connectorScaleY = useTransform(scrollYProgress, [0, 1], [0, 1])
const filledMarks = useTransform(scrollYProgress, (p) => Math.round(p * 25))
```

`target` este elementul sectiunii, nu fereastra. Punctele de aprindere ale dot-urilor: 0.1, 0.3,
0.5, 0.7, 0.9, derivate din acelasi progres.

Lenis ruleaza in mod nativ (fara wrapper/content), deci `useScroll` citeste scroll-ul real al
ferestrei si nu are nevoie de niciun bridge.

## AnimatePresence

Infasoara lista de oferte si dialogul de accept. Fara ea, sheet-urile dispar brusc la reset.

```vue
<AnimatePresence>
  <motion.div
    v-for="offer in offers"
    :key="offer.id"
    :initial="{ clipPath: 'inset(0 100% 0 0)', x: 12 }"
    :animate="{ clipPath: 'inset(0 0% 0 0)', x: 0 }"
    :exit="{ opacity: 0, transition: { duration: 0.16 } }"
    :transition="{ clipPath: tweens.clipWipe, x: springs.sheetArrival }"
  />
</AnimatePresence>
```

`:key` trebuie sa fie `offer.id`. **Indexul rupe exit-urile.** `layout` se foloseste exact aici si
nicaieri altundeva; e scump.

## Fan lines

Linia se deseneaza animand `pathLength`, niciodata `stroke-dasharray` manual:

```vue
<motion.path
  v-for="(d, i) in paths"
  :key="marks[i].id"
  :d="d"
  :initial="{ pathLength: 0 }"
  :animate="{ pathLength: 1 }"
  :transition="{ ...tweens.fanLine, delay: i * 0.03 }"
/>
```

SVG-ul este un singur overlay peste hero, `pointer-events: none`. Capetele se masoara **o data**
cu `useElementBounding` si se remasoara doar la resize. Niciodata pe frame.

## Reduced motion

`useReducedMotion()` din motion-v este sursa unica. Se citeste o data si se paseaza ca argument in
fiecare composable; nu se apeleaza din zece locuri.

```ts
import { useReducedMotion } from 'motion-v'
const reduced = useReducedMotion()
```

Cand e `true`:
- **Ramane**: culoarea, layout-ul, starile filled/outlined, accepted/declined, umplerea dot-urilor
  din lifecycle (calculata din scroll, aplicata fara tranzitie), numerele finale ale count-up-ului.
- **Dispare**: secventa de load, tastarea, sweep-urile, desenul mastheadului, fan lines,
  spring-urile, pulsul de asteptare, shimmerul, Lenis.
- **Devine instantaneu**: sosirea sheet-urilor, deschiderea overlay-ului, umplerea markurilor.
- Propozitia din composer e preumpluta, iar ofertele sosesc **toate odata dupa 600ms**.

Fiecare stare la care ajunge demo-ul trebuie sa fie accesibila si fara nicio animatie.

## Lenis

```ts
import Lenis from 'lenis'
import { useRafFn, useMediaQuery } from '@vueuse/core'

// NU se instantiaza deloc sub reduced motion sau pe pointer: coarse.
const lenis = new Lenis({
  lerp: 0.1,
  duration: 1.1,
  easing: (t: number) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
  smoothWheel: true,
  syncTouch: false,
  wheelMultiplier: 1,
  touchMultiplier: 1,
  autoRaf: false,
})
const raf = useRafFn(({ timestamp }) => lenis.raf(timestamp))

onUnmounted(() => { raf.pause(); lenis.destroy() })
```

Mod nativ, nu wrapper/content. `lenis.scrollTo(el, { offset: -64 })` pentru ancore.

## Capcane Vue care apar exact aici

1. In orice buclă `useRafFn`, citeste ref-urile cu `toValue()`. Nu destructura un ref inainte de
   bucla si nu captura `.value` la setup.
2. Fiecare `setTimeout`, `useRafFn`, `ResizeObserver`, listener si instanta Lenis se opreste in
   `onUnmounted` al composable-ului care a creat-o. Ruta `/` ↔ `/en` demonteaza pagina; un timer
   scapat trage intr-un demo mort.
3. Render-ul initial nu citeste `window`, `matchMedia`, `innerWidth` sau dimensiuni de element.
   Astea ruleaza in `onMounted`, cu valoarea implicita „oprit" pe server. Altfel prerenderul
   vite-ssg se rupe.
4. `will-change` se adauga printr-o clasa cu un frame inainte de animatie si se scoate la
   asezare. Niciodata permanent in stylesheet.
5. Tastarea in `<textarea>` din secventa de load scrie in model, nu in `.value` al elementului.

## Secventa de load (singura miscare automata)

2.4s, o data, la primul paint. Ordinea si momentele exacte sunt in `brief/07-motion.md` §7.1.
Traieste integral in `useLoadSequence()` si nu se repeta niciodata. Nicio alta miscare din pagina
nu porneste singura: totul raspunde la input sau la scroll.
