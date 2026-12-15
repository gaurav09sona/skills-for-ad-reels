# Navigation continuity: index, case study and return

Use when motion links pages or views: a portfolio index and its case studies, a product grid and its detail, a dashboard list and its record. The animation is the visible part; the contract is that a person can leave, come back and land where they were, with focus and history intact, whether they clicked, swiped back, pressed a key or opened the URL cold.

## Model the journey as state

Before choreography, write down what must survive each move: the item that was opened, the index scroll offset, the element that had focus, any filter or tab, and the URL that reproduces the view. Motion then expresses a state change the page can also reach without motion.

## Mechanisms

- **Same-document transitions.** `document.startViewTransition(update)` snapshots, runs the DOM update, then animates. Give `view-transition-name` only to the element that travels (the clicked card and its destination hero), set just before the call; names must be unique while the snapshot is taken. Starting a new transition skips the running one, and `transition.skipTransition()` lets you end it on interrupt; await `finished` before you clean up.
- **Cross-document transitions.** Same-origin multi-page sites can opt in with `@view-transition { navigation: auto; }` on both pages and coordinate in the `pageswap` and `pagereveal` events. Support differs by engine and version: feature-detect, treat it as an enhancement, and check current support before relying on it.
- **Back/forward cache.** A page restored from the bfcache keeps its DOM, including the faded or translated state an exit animation left behind. Reset transient motion state in `pageshow` when `event.persisted` is true. `unload` handlers make pages ineligible; use `pagehide`.
- **Scroll restoration.** Multi-page sites get the browser's restoration for free unless late content changes the layout first, so reserve space for images and async blocks (`frontend-visual-qa` covers measuring this). Single-page routers: either let the router restore or set `history.scrollRestoration = 'manual'` and restore from the entry's own state after the content renders. Restoring before layout settles lands on the wrong item.
- **Focus.** On arrival move focus to the new view's heading (`tabindex="-1"`) or the main landmark, and update `document.title`. On return, focus the link that opened the case study. A transition that leaves focus on a removed node strands keyboard and screen-reader users.
- **Direct navigation.** A case study opened from a shared link has no index state and no in-site history. It must render complete without the index, and its "all work" link must be a real link, not `history.back()`, or Back leaves the site.
- **Platform gestures.** Mobile Safari's edge swipe plays its own back animation; a custom transition on top shows motion twice. Skip the custom one when the navigation already had a UA visual transition (`hasUAVisualTransition` where available), and test on a device.
- **Reduced motion.** Under `prefers-reduced-motion: reduce`, replace travel with an instant swap or a short opacity change (`::view-transition-group(*) { animation: none; }` or skip the call). Content, order and focus behavior stay the same.

## Kinetic type inside transitions

Split headlines keep the real text available: animate a visual copy marked `aria-hidden="true"` next to the accessible text, or label the container. Start type motion after `document.fonts.ready` or with metric-matched fallbacks, so the split lines do not reflow when the web font arrives. Animate `transform` and `opacity`, not properties that move neighbors.

## Verify the journey, not the frame

Drive it with real input in a browser automation tool and record the result per step:

| Step | Check |
| --- | --- |
| Index → case study by pointer, Enter and tap | URL, title, focus on the heading, one transition |
| Back by button, `Alt+←` and mobile swipe | Same scroll item visible, focus on the originating link, no double animation |
| Back during the transition, then forward again | No stuck snapshot, no orphan `view-transition-name`, final state correct |
| Cold load of the case-study URL | Complete page, working route to the index |
| Reduced motion emulated | Same states, no travel |
| bfcache restore (`pageshow.persisted`) | No leftover exit state |

Sample frames at the transition's start, middle and settle to judge the choreography; the table above judges the contract. A smooth recording with lost focus or scroll is a failed journey.

Playwright launches Chromium with `--disable-back-forward-cache`, so a Back in an automated run is a fresh load and the bfcache row passes without being exercised. Remove that default argument and confirm `pageshow` reported `persisted: true` before counting the row; if it never does (headless builds may not restore), mark the row BLOCKED and check it in a desktop browser.
