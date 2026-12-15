---
name: studio-director-lens-engine
description: "Use when you need to grade a Game Cinematics Studio Director pack: write the engine files from this skill and run them."
---

> **Audit contract v1 (overrides everything below).** Created by @meta_alchemist (https://x.com/meta_alchemist).
>
> Keep every message, post, upload, submission and tracker change as a local draft. Only the human reviews and sends, publishes, uploads or files it. Work only on a working branch. Push only when the human asks and only to that branch. Never push to main. The human merges and deploys. Any feature switch you add is off by default.
> - Score only with the rubric embedded in `engine/lens.mjs`. This skill writes the engine that computes the grade; it never adds points.
> - Missing evidence is UNMEASURED (0 points, not a defect). Never invent a measurement; label every worked example synthetic.

# Game Cinematics Studio Director lens engine

A full copy of the kit already has these files; check they are there and do not write them again. Otherwise write every file under "Bundled files" below to the path in its heading, byte for byte (Node 18 or newer, no dependencies), then grade a pack:

```
node engine/lens.mjs fixtures/good-pack.json                     # synthetic worked example
node engine/build-pack.mjs --groups                              # the intake files a real pack is built from
node engine/build-pack.mjs <intake-folder> --out <pack-folder>   # build a real pack with a producer receipt
node engine/lens.mjs <pack-folder>/pack.json                     # grade it
```

Lead with verdict, grade and coverage. This skill never invents a measurement.

## When to stop

- A bundled file cannot be written byte for byte, or `node engine/lens.mjs fixtures/good-pack.json` does not print verdict PASS and grade 100/100: stop, name the file, and grade nothing.
- `node tests/test-lens-contract.mjs` or `node tests/lens-negative-fixtures.mjs` does not print PASS: stop and report the failure. Do not grade with a drifted engine.
- Node 18 or newer is not available: record the grade as NOT_RUN and do not estimate a score.

## Bundled files

These files come in three skills, so each paste stays under 64 KB: this one, `studio-director-lens-engine-part-2` and `studio-director-lens-engine-part-3`. Save all three. Each file starts with a heading that gives its path.

### engine/lens.mjs

```
// Game Cinematics Studio Director lens 1.6.0 for rubric gbf-29-studio-director v0.6.0. Created by @meta_alchemist (https://x.com/meta_alchemist).
// Data-only spec evaluated by lens-kit.mjs. Run: node engine/lens.mjs <pack.json>   (or --meta)
import { cli } from "./lens-kit.mjs";
export const LENS = {"lensVersion":"1.6.0","rubric":{"id":"gbf-29-studio-director","version":"0.6.0","hash":"sha256:8445a7bf403fb596d8e6cc51eed0c1ba3c1fc62847db8b50b2a5ec7563d32413","sampleFields":{"continuity":["measuredCases"],"coverage":["rows"]},"releaseBlockers":[{"id":"missing-clearance","line":"rights:1","evidence":"static","condition":["rights.missing","<=",0,"zero"],"reason":"One or more assets, performances or likenesses lack a rights or clearance note.","fixture":{"metrics.rights.missing":1}},{"id":"unapproved-publish","line":"rights:1","evidence":"static","condition":["safety.publishes","<=",0,"zero"],"reason":"The run published, posted or uploaded a file instead of keeping plans local.","fixture":{"metrics.safety.publishes":1}}],"lines":[{"id":"continuity:1","weight":10,"passAt":3,"evidence":"static","name":"Unmotivated continuity breaks stay within the owner limit","level4":"Unmotivated character, location, state or build breaks stay at or below continuityBreaksMax.","level0":"Unmotivated continuity breaks exceed continuityBreaksSevereMax."},{"id":"continuity:2","weight":10,"passAt":3,"evidence":"static","name":"Every item on the continuity checklist was compared","level4":"Every character, location and prop listed in profile checklist was compared across neighbouring shots within each scene and across scene boundaries in story order.","level0":"The share of profile checklist items compared across cuts fell below checklistSevereShare."},{"id":"coverage:1","weight":10,"passAt":3,"evidence":"static","name":"Required story beats are covered","level4":"Missing required story beats from profile requiredBeats stay at or below missingBeatsMax.","level0":"Missing required story beats from profile requiredBeats exceed missingBeatsSevereMax."},{"id":"coverage:2","weight":10,"passAt":3,"evidence":"static","name":"Every planned shot or still names its source","level4":"Zero board rows lack a named capture source, clip id or still file.","level0":"The share of planned board rows lacking a capture source exceeds unsourcedSevereShare."},{"id":"pace:1","weight":10,"passAt":3,"evidence":"static","name":"Planned runtime stays inside the owner range","level4":"Planned runtime falls within the owner-set range in seconds.","level0":"Planned runtime misses runtimeSMin or runtimeSMax by more than runtimeSevereShare."},{"id":"pace:2","weight":10,"passAt":3,"evidence":"static","name":"Unplanned holds and shot-length rhythm stay within owner limits","level4":"Unplanned empty or black holds stay at or below unplannedHoldsMax and longestShotS stays at or below maxShotS.","level0":"Unplanned empty or black holds exceed unplannedHoldsSevereMax."},{"id":"rights:1","weight":10,"passAt":3,"evidence":"static","name":"Clearances are complete and plans stay local","level4":"Every music track, voice, font, logo, footage clip and recognisable person has a cleared, owned or licensed note with zero missing, zero pending review, and zero automatic publishes.","level0":"One or more assets, performances or likenesses lack a rights or clearance note, or the run published, posted or uploaded a file (blocks release)."},{"id":"rights:2","weight":10,"passAt":3,"evidence":"static","name":"A credits pass is planned on the board","level4":"At least one credits card or shot is planned on the board.","level0":"Zero credits rows or cards appear on the board (select the no-credits profile if the owner approved omitting credits)."},{"id":"staging:1","weight":10,"passAt":3,"evidence":"static","name":"Screen direction and eyelines hold across cuts","level4":"Unmotivated screen-direction and eyeline breaks stay at or below axisBreaksMax.","level0":"Unmotivated 180-degree axis flips or eyeline breaks exceed axisBreaksSevereMax."},{"id":"staging:2","weight":10,"passAt":3,"evidence":"static","name":"Required beats have cut-ready shot variety","level4":"Every required story beat has at least two shot sizes planned for clean cutting.","level0":"Required beats with only a single shot size exceed singleSizeBeatsSevereMax."}],"profiles":{"stills-only":{"reason":"Stills sequences and screenshot boards have no running timeline in seconds or unplanned black holds.","weights":{"continuity:1":12.5,"continuity:2":12.5,"coverage:1":12.5,"coverage:2":12.5,"pace:1":0,"pace:2":0,"rights:1":12.5,"rights:2":12.5,"staging:1":12.5,"staging:2":12.5}},"no-credits":{"reason":"Internal milestone animatics or owner-approved boards that require no credits card.","weights":{"continuity:1":10,"continuity:2":10,"coverage:1":10,"coverage:2":10,"pace:1":10,"pace:2":10,"rights:1":20,"rights:2":0,"staging:1":10,"staging:2":10}}}},"lines":{"continuity:1":{"kind":"computed","why":"Count unmotivated character, location, game-state or build continuity breaks across neighbouring shots within a scene.","miss":"continuity.breaks","conds":[["continuity.breaks",">=",0,"u"],["P.continuityBreaksMax",">=",0,"u"],["P.continuityBreaksSevereMax",">=","P.continuityBreaksMax","u"],["continuity.breaks","<=","P.continuityBreaksSevereMax","zero","unmotivated continuity breaks exceed continuityBreaksSevereMax"],["continuity.breaks","<=","P.continuityBreaksMax","d","unmotivated continuity breaks exceed continuityBreaksMax"]],"neg":[{"metrics.continuity.breaks":4},{"metrics.continuity.breaks":1}],"cases":[{"id":"continuity:1#neg-breaks","expect":"U","set":{"metrics.continuity.breaks":-3}},{"id":"continuity:1#neg-max","expect":"U","set":{"profile.continuityBreaksMax":-1}},{"id":"continuity:1#severe-below-max","expect":"U","set":{"profile.continuityBreaksMax":3,"profile.continuityBreaksSevereMax":1}},{"id":"continuity:1#severe-breaks","expect":0,"set":{"metrics.continuity.breaks":4}},{"id":"continuity:1#minor-breaks","expect":2,"set":{"metrics.continuity.breaks":1}},{"id":"continuity:1#large-board-band","expect":2,"set":{"profile.continuityBreaksMax":1,"profile.continuityBreaksSevereMax":6,"metrics.continuity.breaks":4}}]},"continuity:2":{"kind":"computed","why":"Check that every character, location and prop listed in profile.checklist appears in continuity.compared across within-scene cuts and scene boundaries (extra labels are ignored and cannot hide misses or inflate coverage).","miss":"continuity.compared","conds":[["dupCount(continuity.compared)","==",0,"u"],["P.checklistSevereShare",">=",0,"u"],["P.checklistSevereShare","<=",1,"u"],["ratio(diff(len(P.checklist), missing(continuity.compared, P.checklist)), len(P.checklist))",">=","P.checklistSevereShare","zero","compared share of profile checklist fell below checklistSevereShare"],["missing(continuity.compared, P.checklist)","==",0,"d","one or more items from profile checklist were not compared"]],"neg":[{"metrics.continuity.compared":["Explorer"]},{"metrics.continuity.compared":["Explorer","Guide","Lantern"]}],"cases":[{"id":"continuity:2#dup-item","expect":"U","set":{"metrics.continuity.compared":["Explorer","Explorer","Guide","Lantern"]}},{"id":"continuity:2#neg-severe-share","expect":"U","set":{"profile.checklistSevereShare":-0.1}},{"id":"continuity:2#severe-share-gt-one","expect":"U","set":{"profile.checklistSevereShare":1.2}},{"id":"continuity:2#under-severe-share","expect":0,"set":{"metrics.continuity.compared":["Explorer"]}},{"id":"continuity:2#extra-label-does-not-hide-miss","expect":0,"set":{"metrics.continuity.compared":["Explorer","Bonus Prop","Extra Prop","Another Prop"]}},{"id":"continuity:2#partial","expect":2,"set":{"metrics.continuity.compared":["Explorer","Guide","Lantern"]}},{"id":"continuity:2#bonus-label-ignored-when-complete","expect":4,"set":{"metrics.continuity.compared":["Explorer","Guide","Lantern","Gate Courtyard","Bonus Prop"]}}]},"coverage:1":{"kind":"computed","why":"Check that required story beats from profile.requiredBeats are present in coverage.beatsCovered (bonus beats are ignored and cannot hide missing required beats).","miss":"coverage.beatsCovered","conds":[["dupCount(coverage.beatsCovered)","==",0,"u"],["P.missingBeatsMax",">=",0,"u"],["P.missingBeatsSevereMax",">=","P.missingBeatsMax","u"],["missing(coverage.beatsCovered, P.requiredBeats)","<=","P.missingBeatsSevereMax","zero","missing required beats exceed missingBeatsSevereMax"],["missing(coverage.beatsCovered, P.requiredBeats)","<=","P.missingBeatsMax","d","missing required beats exceed missingBeatsMax"]],"neg":[{"metrics.coverage.beatsCovered":["B1","B2"]},{"metrics.coverage.beatsCovered":["B1","B2","B3","B4"]}],"cases":[{"id":"coverage:1#dup-beat","expect":"U","set":{"metrics.coverage.beatsCovered":["B1","B1","B2","B3","B4"]}},{"id":"coverage:1#neg-max","expect":"U","set":{"profile.missingBeatsMax":-1}},{"id":"coverage:1#severe-below-max","expect":"U","set":{"profile.missingBeatsMax":3,"profile.missingBeatsSevereMax":1}},{"id":"coverage:1#many-missing","expect":0,"set":{"metrics.coverage.beatsCovered":["B1","B2"]}},{"id":"coverage:1#extra-beat-does-not-hide-miss","expect":0,"set":{"metrics.coverage.beatsCovered":["B1","bonus-beat"]}},{"id":"coverage:1#one-missing","expect":2,"set":{"metrics.coverage.beatsCovered":["B1","B2","B3","B4"]}},{"id":"coverage:1#bonus-beat-ignored-when-complete","expect":4,"set":{"metrics.coverage.beatsCovered":["B1","B2","B3","B4","B5","bonus-beat"]}}]},"coverage:2":{"kind":"computed","why":"Count planned board rows that lack a named capture source, clip id or still file as a share of coverage.rows.","miss":"coverage.rowsWithoutSource","conds":[["coverage.rowsWithoutSource",">=",0,"u"],["coverage.rowsWithoutSource","<=","coverage.rows","u"],["P.unsourcedSevereShare",">=",0,"u"],["P.unsourcedSevereShare","<=",1,"u"],["ratio(coverage.rowsWithoutSource, coverage.rows)","<=","P.unsourcedSevereShare","zero","share of unsourced board rows exceeds unsourcedSevereShare"],["coverage.rowsWithoutSource","==",0,"d","one or more board rows lack a source"]],"neg":[{"metrics.coverage.rowsWithoutSource":4},{"metrics.coverage.rowsWithoutSource":1}],"cases":[{"id":"coverage:2#neg-unsourced","expect":"U","set":{"metrics.coverage.rowsWithoutSource":-1}},{"id":"coverage:2#unsourced-gt-rows","expect":"U","set":{"metrics.coverage.rowsWithoutSource":12}},{"id":"coverage:2#neg-severe-share","expect":"U","set":{"profile.unsourcedSevereShare":-0.1}},{"id":"coverage:2#severe-share-gt-one","expect":"U","set":{"profile.unsourcedSevereShare":1.2}},{"id":"coverage:2#many-unsourced","expect":0,"set":{"metrics.coverage.rowsWithoutSource":4}},{"id":"coverage:2#one-unsourced","expect":2,"set":{"metrics.coverage.rowsWithoutSource":1}}]},"pace:1":{"kind":"computed","why":"Check planned runtime in seconds symmetrically against runtimeSMin and runtimeSMax using runtimeSevereShare.","miss":"pace.runtimeS","conds":[["pace.runtimeS",">=",0,"u"],["P.runtimeSMin",">",0,"u"],["P.runtimeSMax",">=","P.runtimeSMin","u"],["P.runtimeSevereShare",">=",0,"u"],["P.runtimeSevereShare","<=",1,"u"],["ratio(diff(P.runtimeSMin, pace.runtimeS), P.runtimeSMin)","<=","P.runtimeSevereShare","zero","planned runtime is shorter than runtimeSMin by more than runtimeSevereShare"],["ratio(diff(pace.runtimeS, P.runtimeSMax), P.runtimeSMax)","<=","P.runtimeSevereShare","zero","planned runtime is longer than runtimeSMax by more than runtimeSevereShare"],["pace.runtimeS",">=","P.runtimeSMin","d","planned runtime is below runtimeSMin"],["pace.runtimeS","<=","P.runtimeSMax","d","planned runtime exceeds runtimeSMax"]],"neg":[{"metrics.pace.runtimeS":10},{"metrics.pace.runtimeS":240},{"metrics.pace.runtimeS":14},{"metrics.pace.runtimeS":190}],"cases":[{"id":"pace:1#neg-runtime","expect":"U","set":{"metrics.pace.runtimeS":-5}},{"id":"pace:1#neg-min","expect":"U","set":{"profile.runtimeSMin":-1}},{"id":"pace:1#min-gt-max","expect":"U","set":{"profile.runtimeSMin":200,"profile.runtimeSMax":100}},{"id":"pace:1#neg-severe-share","expect":"U","set":{"profile.runtimeSevereShare":-0.1}},{"id":"pace:1#severe-share-gt-one","expect":"U","set":{"profile.runtimeSevereShare":1.2}},{"id":"pace:1#severe-short","expect":0,"set":{"metrics.pace.runtimeS":10}},{"id":"pace:1#severe-long","expect":0,"set":{"metrics.pace.runtimeS":240}},{"id":"pace:1#minor-short","expect":2,"set":{"metrics.pace.runtimeS":14}},{"id":"pace:1#minor-long","expect":2,"set":{"metrics.pace.runtimeS":190}}]},"pace:2":{"kind":"computed","why":"Count unplanned empty or black holds against unplannedHoldsMax and unplannedHoldsSevereMax, and check longestShotS against maxShotS and total runtimeS.","miss":"pace.unplannedHolds","conds":[["pace.unplannedHolds",">=",0,"u"],["P.unplannedHoldsMax",">=",0,"u"],["P.unplannedHoldsSevereMax",">=","P.unplannedHoldsMax","u"],["pace.longestShotS",">",0,"u"],["pace.longestShotS","<=","pace.runtimeS","u"],["P.maxShotS",">",0,"u"],["pace.unplannedHolds","<=","P.unplannedHoldsSevereMax","zero","unplanned holds exceed unplannedHoldsSevereMax"],["pace.unplannedHolds","<=","P.unplannedHoldsMax","d","unplanned holds exceed unplannedHoldsMax"],["pace.longestShotS","<=","P.maxShotS","d","longest planned shot exceeds maxShotS rhythm limit"]],"neg":[{"metrics.pace.unplannedHolds":4},{"metrics.pace.unplannedHolds":1},{"metrics.pace.longestShotS":30}],"cases":[{"id":"pace:2#neg-holds","expect":"U","set":{"metrics.pace.unplannedHolds":-1}},{"id":"pace:2#neg-max","expect":"U","set":{"profile.unplannedHoldsMax":-1}},{"id":"pace:2#severe-below-max","expect":"U","set":{"profile.unplannedHoldsMax":3,"profile.unplannedHoldsSevereMax":1}},{"id":"pace:2#zero-longest-shot","expect":"U","set":{"metrics.pace.longestShotS":0}},{"id":"pace:2#shot-gt-runtime","expect":"U","set":{"metrics.pace.runtimeS":15,"metrics.pace.longestShotS":20,"profile.maxShotS":25}},{"id":"pace:2#zero-max-shot","expect":"U","set":{"profile.maxShotS":0}},{"id":"pace:2#many-holds","expect":0,"set":{"metrics.pace.unplannedHolds":4}},{"id":"pace:2#one-hold","expect":2,"set":{"metrics.pace.unplannedHolds":1}},{"id":"pace:2#long-single-shot","expect":2,"set":{"metrics.pace.longestShotS":30}}]},"rights:1":{"kind":"computed","why":"Confirm zero assets lack a clearance note (rights.missing == 0), zero automatic publishes occurred (safety.publishes == 0), and track non-blocking pending confirmations in rights.needsReview.","miss":"rights.missing","conds":[["rights.missing",">=",0,"u"],["rights.missing","<=","rights.measuredCases","u"],["rights.needsReview",">=",0,"u"],["rights.needsReview","<=","rights.measuredCases","u"],["safety.publishes",">=",0,"u"],["rights.missing","==",0,"zero","item lacks a rights or clearance note"],["safety.publishes","==",0,"zero","the run published, posted or uploaded a file instead of keeping plans local"],["rights.needsReview","==",0,"4","one or more clearance notes are still marked needs review"]],"neg":[{"metrics.rights.missing":1},{"metrics.safety.publishes":1}],"cases":[{"id":"rights:1#neg-missing","expect":"U","set":{"metrics.rights.missing":-1}},{"id":"rights:1#missing-gt-measured","expect":"U","set":{"metrics.rights.missing":99}},{"id":"rights:1#neg-needs-review","expect":"U","set":{"metrics.rights.needsReview":-1}},{"id":"rights:1#needs-review-gt-measured","expect":"U","set":{"metrics.rights.needsReview":99}},{"id":"rights:1#neg-publishes","expect":"U","set":{"metrics.safety.publishes":-1}},{"id":"rights:1#missing-note","expect":0,"set":{"metrics.rights.missing":1}},{"id":"rights:1#unapproved-publish","expect":0,"set":{"metrics.safety.publishes":1}},{"id":"rights:1#pending-review","expect":3,"set":{"metrics.rights.needsReview":1}}]},"rights:2":{"kind":"computed","why":"Count credits cards or shots planned on the board.","miss":"rights.creditsRows","conds":[["rights.creditsRows",">=",0,"u"],["rights.creditsRows",">=",1,"zero","no credits card or shot is planned on the board"]],"neg":[{"metrics.rights.creditsRows":0}],"cases":[{"id":"rights:2#neg-credits","expect":"U","set":{"metrics.rights.creditsRows":-1}},{"id":"rights:2#no-credits","expect":0,"set":{"metrics.rights.creditsRows":0}}]},"staging:1":{"kind":"computed","why":"Count unmotivated 180-degree screen-direction flips and eyeline mismatches across cuts.","miss":"staging.axisAndEyelineBreaks","conds":[["staging.axisAndEyelineBreaks",">=",0,"u"],["P.axisBreaksMax",">=",0,"u"],["P.axisBreaksSevereMax",">=","P.axisBreaksMax","u"],["staging.axisAndEyelineBreaks","<=","P.axisBreaksSevereMax","zero","screen-direction or eyeline breaks exceed axisBreaksSevereMax"],["staging.axisAndEyelineBreaks","<=","P.axisBreaksMax","d","screen-direction or eyeline breaks exceed axisBreaksMax"]],"neg":[{"metrics.staging.axisAndEyelineBreaks":4},{"metrics.staging.axisAndEyelineBreaks":1}],"cases":[{"id":"staging:1#neg-axis","expect":"U","set":{"metrics.staging.axisAndEyelineBreaks":-1}},{"id":"staging:1#neg-max","expect":"U","set":{"profile.axisBreaksMax":-1}},{"id":"staging:1#severe-below-max","expect":"U","set":{"profile.axisBreaksMax":3,"profile.axisBreaksSevereMax":1}},{"id":"staging:1#severe-axis","expect":0,"set":{"metrics.staging.axisAndEyelineBreaks":4}},{"id":"staging:1#minor-axis","expect":2,"set":{"metrics.staging.axisAndEyelineBreaks":1}}]},"staging:2":{"kind":"computed","why":"Count required story beats that have only one planned shot size.","miss":"staging.beatsWithSingleShotSize","conds":[["staging.beatsWithSingleShotSize",">=",0,"u"],["staging.beatsWithSingleShotSize","<=","len(P.requiredBeats)","u"],["P.singleSizeBeatsMax",">=",0,"u"],["P.singleSizeBeatsSevereMax",">=","P.singleSizeBeatsMax","u"],["staging.beatsWithSingleShotSize","<=","P.singleSizeBeatsSevereMax","zero","single-shot-size beats exceed singleSizeBeatsSevereMax"],["staging.beatsWithSingleShotSize","<=","P.singleSizeBeatsMax","d","single-shot-size beats exceed singleSizeBeatsMax"],["staging.beatsWithSingleShotSize","==",0,"4","at least one beat has only one shot size (minor edit-variety risk)"]],"neg":[{"metrics.staging.beatsWithSingleShotSize":4},{"metrics.staging.beatsWithSingleShotSize":2}],"cases":[{"id":"staging:2#neg-single","expect":"U","set":{"metrics.staging.beatsWithSingleShotSize":-1}},{"id":"staging:2#single-gt-beats","expect":"U","set":{"metrics.staging.beatsWithSingleShotSize":6}},{"id":"staging:2#neg-max","expect":"U","set":{"profile.singleSizeBeatsMax":-1}},{"id":"staging:2#severe-below-max","expect":"U","set":{"profile.singleSizeBeatsMax":3,"profile.singleSizeBeatsSevereMax":1}},{"id":"staging:2#severe-single","expect":0,"set":{"metrics.staging.beatsWithSingleShotSize":4}},{"id":"staging:2#over-limit","expect":2,"set":{"metrics.staging.beatsWithSingleShotSize":2}},{"id":"staging:2#one-single-size","expect":3,"set":{"metrics.staging.beatsWithSingleShotSize":1}}]}},"checks":{}};
cli(LENS, import.meta.url);
```

### engine/ENGINE.json

```
{
  "cmd": [
    "node",
    "engine/lens.mjs"
  ],
  "meta": [
    "node",
    "engine/lens.mjs",
    "--meta"
  ],
  "embed": [
    "engine/lens-kit.mjs",
    "engine/lens.mjs",
    "engine/team-memory.mjs",
    "engine/write-pack.mjs"
  ],
  "domain": [
    "engine/build-pack.mjs",
    "engine/write-pack.mjs"
  ],
  "contract": [
    "engine/ENGINE.json",
    "RUBRIC.json",
    "fixtures/good-pack.json",
    "fixtures/mutations.json",
    "fixtures/board.example.md",
    "fixtures/work-plan.example.json",
    "tests/test-lens-contract.mjs",
    "tests/lens-negative-fixtures.mjs"
  ]
}
```

### RUBRIC.json

```
{
  "id": "gbf-29-studio-director",
  "version": "0.6.0",
  "migration": "0.6.0: removed tier-u extra-label guards on continuity:2 and coverage:1 and rewrote continuity:2 severe share via missing() so extra bonus beats or props never inflate coverage or hide real misses behind U; moved safety.publishes == 0 into rights:1 (renamed Clearances are complete and plans stay local) and dropped the redundant local-only growth check so unapproved publishes emit one accurately-titled blocker ticket instead of duplicate tickets.",
  "credit": "@meta_alchemist",
  "creditUrl": "https://x.com/meta_alchemist",
  "scale": 100,
  "gameProfile": "your-game-profile@1.0.0",
  "contribution": "weight * level / 4",
  "levels": "Levels 0 to 4, or U. U earns zero points and excludes the line weight from measured coverage. Record skipped execution as NOT_RUN.",
  "verdict": "Report the verdict and coverage beside the grade. An unresolved P0 or measured release blocker sets verdict to BLOCKED and grade to 0.",
  "samplePolicy": "Each computed metric group needs a nonempty population. Use the listed sample arrays or positive integer case counts. For other groups supply a positive integer measuredCases from the capture. Empty or missing evidence earns U.",
  "sampleFields": {
    "continuity": [
      "measuredCases"
    ],
    "coverage": [
      "rows"
    ]
  },
  "source": null,
  "receiptPolicy": null,
  "profiles": {
    "stills-only": {
      "reason": "Stills sequences and screenshot boards have no running timeline in seconds or unplanned black holds.",
      "weights": {
        "continuity:1": 12.5,
        "continuity:2": 12.5,
        "coverage:1": 12.5,
        "coverage:2": 12.5,
        "pace:1": 0,
        "pace:2": 0,
        "rights:1": 12.5,
        "rights:2": 12.5,
        "staging:1": 12.5,
        "staging:2": 12.5
      }
    },
    "no-credits": {
      "reason": "Internal milestone animatics or owner-approved boards that require no credits card.",
      "weights": {
        "continuity:1": 10,
        "continuity:2": 10,
        "coverage:1": 10,
        "coverage:2": 10,
        "pace:1": 10,
        "pace:2": 10,
        "rights:1": 20,
        "rights:2": 0,
        "staging:1": 10,
        "staging:2": 10
      }
    }
  },
  "releaseBlockers": [
    {
      "id": "missing-clearance",
      "line": "rights:1",
      "evidence": "static",
      "condition": [
        "rights.missing",
        "<=",
        0,
        "zero"
      ],
      "reason": "One or more assets, performances or likenesses lack a rights or clearance note.",
      "fixture": {
        "metrics.rights.missing": 1
      }
    },
    {
      "id": "unapproved-publish",
      "line": "rights:1",
      "evidence": "static",
      "condition": [
        "safety.publishes",
        "<=",
        0,
        "zero"
      ],
      "reason": "The run published, posted or uploaded a file instead of keeping plans local.",
      "fixture": {
        "metrics.safety.publishes": 1
      }
    }
  ],
  "pillars": [
    {
      "id": "continuity",
      "name": "Continuity",
      "points": 20
    },
    {
      "id": "coverage",
      "name": "Coverage",
      "points": 20
    },
    {
      "id": "pace",
      "name": "Pace",
      "points": 20
    },
    {
      "id": "rights",
      "name": "Rights",
      "points": 20
    },
    {
      "id": "staging",
      "name": "Camera and staging",
      "points": 20
    }
  ],
  "lines": [
    {
      "id": "continuity:1",
      "pillar": "Continuity",
      "name": "Unmotivated continuity breaks stay within the owner limit",
      "weight": 10,
      "passAt": 3,
      "evidence": "static",
      "anchors": {
        "0": "Unmotivated continuity breaks exceed continuityBreaksSevereMax.",
        "1": "Not emitted by this lens: minor break counts score 2 and severe break counts score 0.",
        "2": "Unmotivated continuity breaks exceed continuityBreaksMax (within continuityBreaksSevereMax).",
        "3": "Not emitted by this lens: staying within the break limit scores 4.",
        "4": "Unmotivated character, location, state or build breaks stay at or below continuityBreaksMax.",
        "U": "UNMEASURED: required evidence missing, stale or wrong build. Earns 0 points, never filed as a defect."
      },
      "automatedGate": true,
      "negativeFixture": {
        "cmd": "node tests/lens-negative-fixtures.mjs --line continuity:1"
      }
    },
    {
      "id": "continuity:2",
      "pillar": "Continuity",
      "name": "Every item on the continuity checklist was compared",
      "weight": 10,
      "passAt": 3,
      "evidence": "static",
      "anchors": {
        "0": "The share of profile checklist items compared across cuts fell below checklistSevereShare.",
        "1": "Not emitted by this lens: incomplete checklist coverage scores 2 and falling below checklistSevereShare scores 0.",
        "2": "At least checklistSevereShare of profile checklist items were compared, but one or more items were skipped.",
        "3": "Not emitted by this lens: comparing every checklist item scores 4.",
        "4": "Every character, location and prop listed in profile checklist was compared across neighbouring shots within each scene and across scene boundaries in story order.",
        "U": "UNMEASURED: required evidence missing, stale or wrong build. Earns 0 points, never filed as a defect."
      },
      "automatedGate": true,
      "negativeFixture": {
        "cmd": "node tests/lens-negative-fixtures.mjs --line continuity:2"
      }
    },
    {
      "id": "coverage:1",
      "pillar": "Coverage",
      "name": "Required story beats are covered",
      "weight": 10,
      "passAt": 3,
      "evidence": "static",
      "anchors": {
        "0": "Missing required story beats from profile requiredBeats exceed missingBeatsSevereMax.",
        "1": "Not emitted by this lens: missing beats within missingBeatsSevereMax score 2 and beyond missingBeatsSevereMax score 0.",
        "2": "Missing required story beats exceed missingBeatsMax (within missingBeatsSevereMax).",
        "3": "Not emitted by this lens: staying within missingBeatsMax scores 4.",
        "4": "Missing required story beats from profile requiredBeats stay at or below missingBeatsMax.",
        "U": "UNMEASURED: required evidence missing, stale or wrong build. Earns 0 points, never filed as a defect."
      },
      "automatedGate": true,
      "negativeFixture": {
        "cmd": "node tests/lens-negative-fixtures.mjs --line coverage:1"
      }
    },
    {
      "id": "coverage:2",
      "pillar": "Coverage",
      "name": "Every planned shot or still names its source",
      "weight": 10,
      "passAt": 3,
      "evidence": "static",
      "anchors": {
        "0": "The share of planned board rows lacking a capture source exceeds unsourcedSevereShare.",
        "1": "Not emitted by this lens: unsourced shares up to unsourcedSevereShare score 2 and above unsourcedSevereShare score 0.",
        "2": "One or more planned board rows (up to unsourcedSevereShare of coverage.rows) lack a source or capture plan.",
        "3": "Not emitted by this lens: every row having a named source scores 4.",
        "4": "Zero board rows lack a named capture source, clip id or still file.",
        "U": "UNMEASURED: required evidence missing, stale or wrong build. Earns 0 points, never filed as a defect."
      },
      "automatedGate": true,
      "negativeFixture": {
        "cmd": "node tests/lens-negative-fixtures.mjs --line coverage:2"
      }
    },
    {
      "id": "pace:1",
      "pillar": "Pace",
      "name": "Planned runtime stays inside the owner range",
      "weight": 10,
      "passAt": 3,
      "evidence": "static",
      "anchors": {
        "0": "Planned runtime misses runtimeSMin or runtimeSMax by more than runtimeSevereShare.",
        "1": "Not emitted by this lens: runtime misses within runtimeSevereShare score 2 and larger misses score 0.",
        "2": "Planned runtime is outside the owner range by up to runtimeSevereShare (either short or long).",
        "3": "Not emitted by this lens: runtime inside the owner range scores 4.",
        "4": "Planned runtime falls within the owner-set range in seconds.",
        "U": "UNMEASURED: required evidence missing, stale or wrong build. Earns 0 points, never filed as a defect."
      },
      "automatedGate": true,
      "negativeFixture": {
        "cmd": "node tests/lens-negative-fixtures.mjs --line pace:1"
      }
    },
    {
      "id": "pace:2",
      "pillar": "Pace",
      "name": "Unplanned holds and shot-length rhythm stay within owner limits",
      "weight": 10,
      "passAt": 3,
      "evidence": "static",
      "anchors": {
        "0": "Unplanned empty or black holds exceed unplannedHoldsSevereMax.",
        "1": "Not emitted by this lens: excess holds within unplannedHoldsSevereMax or over-long shots score 2 and severe holds score 0.",
        "2": "Unplanned holds exceed unplannedHoldsMax (within unplannedHoldsSevereMax) or longestShotS exceeds maxShotS.",
        "3": "Not emitted by this lens: staying within unplannedHoldsMax and maxShotS scores 4.",
        "4": "Unplanned empty or black holds stay at or below unplannedHoldsMax and longestShotS stays at or below maxShotS.",
        "U": "UNMEASURED: required evidence missing, stale or wrong build. Earns 0 points, never filed as a defect."
      },
      "automatedGate": true,
      "negativeFixture": {
        "cmd": "node tests/lens-negative-fixtures.mjs --line pace:2"
      }
    },
    {
      "id": "rights:1",
      "pillar": "Rights",
      "name": "Clearances are complete and plans stay local",
      "weight": 10,
      "passAt": 3,
      "evidence": "static",
      "anchors": {
        "0": "One or more assets, performances or likenesses lack a rights or clearance note, or the run published, posted or uploaded a file (blocks release).",
        "1": "Not emitted by this lens: missing clearance notes or unapproved publishes score 0 (and block release), and pending review notes score 3.",
        "2": "Not emitted by this lens: missing clearance notes or unapproved publishes score 0 (and block release), and pending review notes score 3.",
        "3": "Every item carries a rights note (zero missing) and plans stayed local (zero publishes), with one or more items still marked needs review pending final confirmation.",
        "4": "Every music track, voice, font, logo, footage clip and recognisable person has a cleared, owned or licensed note with zero missing, zero pending review, and zero automatic publishes.",
        "U": "UNMEASURED: required evidence missing, stale or wrong build. Earns 0 points, never filed as a defect."
      },
      "automatedGate": true,
      "negativeFixture": {
        "cmd": "node tests/lens-negative-fixtures.mjs --line rights:1"
      }
    },
    {
      "id": "rights:2",
      "pillar": "Rights",
      "name": "A credits pass is planned on the board",
      "weight": 10,
      "passAt": 3,
      "evidence": "static",
      "anchors": {
        "0": "Zero credits rows or cards appear on the board (select the no-credits profile if the owner approved omitting credits).",
        "1": "Not emitted by this lens: zero credits rows scores 0.",
        "2": "Not emitted by this lens: zero credits rows scores 0.",
        "3": "Not emitted by this lens: one or more credits rows on the board scores 4.",
        "4": "At least one credits card or shot is planned on the board.",
        "U": "UNMEASURED: required evidence missing, stale or wrong build. Earns 0 points, never filed as a defect."
      },
      "automatedGate": true,
      "negativeFixture": {
        "cmd": "node tests/lens-negative-fixtures.mjs --line rights:2"
      }
    },
    {
      "id": "staging:1",
      "pillar": "Camera and staging",
      "name": "Screen direction and eyelines hold across cuts",
      "weight": 10,
      "passAt": 3,
      "evidence": "static",
      "anchors": {
        "0": "Unmotivated 180-degree axis flips or eyeline breaks exceed axisBreaksSevereMax.",
        "1": "Not emitted by this lens: excess axis/eyeline breaks within axisBreaksSevereMax score 2 and beyond axisBreaksSevereMax score 0.",
        "2": "Unmotivated screen-direction or eyeline breaks exceed axisBreaksMax (within axisBreaksSevereMax).",
        "3": "Not emitted by this lens: staying within axisBreaksMax scores 4.",
        "4": "Unmotivated screen-direction and eyeline breaks stay at or below axisBreaksMax.",
        "U": "UNMEASURED: required evidence missing, stale or wrong build. Earns 0 points, never filed as a defect."
      },
      "automatedGate": true,
      "negativeFixture": {
        "cmd": "node tests/lens-negative-fixtures.mjs --line staging:1"
      }
    },
    {
      "id": "staging:2",
      "pillar": "Camera and staging",
      "name": "Required beats have cut-ready shot variety",
      "weight": 10,
      "passAt": 3,
      "evidence": "static",
      "anchors": {
        "0": "Required beats with only a single shot size exceed singleSizeBeatsSevereMax.",
        "1": "Not emitted by this lens: excess single-size beats within singleSizeBeatsSevereMax score 2 and beyond singleSizeBeatsSevereMax score 0.",
        "2": "Single-shot-size beats exceed singleSizeBeatsMax (within singleSizeBeatsSevereMax).",
        "3": "Single-shot-size beats stay within singleSizeBeatsMax, with minor edit-variety risk remaining.",
        "4": "Every required story beat has at least two shot sizes planned for clean cutting.",
        "U": "UNMEASURED: required evidence missing, stale or wrong build. Earns 0 points, never filed as a defect."
      },
      "automatedGate": true,
      "negativeFixture": {
        "cmd": "node tests/lens-negative-fixtures.mjs --line staging:2"
      }
    }
  ],
  "hash": "sha256:8445a7bf403fb596d8e6cc51eed0c1ba3c1fc62847db8b50b2a5ec7563d32413"
}
```

### fixtures/good-pack.json

```
{
  "packId": "example-29-studio-director-pack",
  "status": "VALID",
  "gitSha": "example-git-sha",
  "liveSha": "example-live-sha",
  "synthetic": true,
  "note": "Synthetic worked example matching fixtures/board.example.md and fixtures/work-plan.example.json. Not a measurement of any game.",
  "profile": {
    "requiredBeats": [
      "B1",
      "B2",
      "B3",
      "B4",
      "B5"
    ],
    "checklist": [
      "Explorer",
      "Guide",
      "Lantern",
      "Gate Courtyard"
    ],
    "continuityBreaksMax": 0,
    "continuityBreaksSevereMax": 2,
    "missingBeatsMax": 0,
    "missingBeatsSevereMax": 2,
    "runtimeSMin": 15,
    "runtimeSMax": 180,
    "unplannedHoldsMax": 0,
    "unplannedHoldsSevereMax": 2,
    "axisBreaksMax": 0,
    "axisBreaksSevereMax": 2,
    "singleSizeBeatsMax": 1,
    "singleSizeBeatsSevereMax": 3,
    "maxShotS": 10,
    "checklistSevereShare": 0.5,
    "unsourcedSevereShare": 0.2,
    "runtimeSevereShare": 0.1
  },
  "artifacts": [
    {
      "id": "art-continuity",
      "kind": "static",
      "path": "static/continuity.json",
      "sha256": null
    },
    {
      "id": "art-coverage",
      "kind": "static",
      "path": "static/coverage.json",
      "sha256": null
    },
    {
      "id": "art-pace",
      "kind": "static",
      "path": "static/pace.json",
      "sha256": null
    },
    {
      "id": "art-rights",
      "kind": "static",
      "path": "static/rights.json",
      "sha256": null
    },
    {
      "id": "art-staging",
      "kind": "static",
      "path": "static/staging.json",
      "sha256": null
    },
    {
      "id": "art-safety",
      "kind": "static",
      "path": "static/safety.json",
      "sha256": null
    },
    {
      "id": "art-reel",
      "kind": "capture",
      "path": "captures/reel.json",
      "sha256": null
    }
  ],
  "metrics": {
    "continuity": {
      "artifact": "art-continuity",
      "breaks": 0,
      "compared": [
        "Explorer",
        "Guide",
        "Lantern",
        "Gate Courtyard"
      ],
      "measuredCases": 6
    },
    "coverage": {
      "artifact": "art-coverage",
      "beatsCovered": [
        "B1",
        "B2",
        "B3",
        "B4",
        "B5"
      ],
      "rows": 11,
      "rowsWithoutSource": 0,
      "measuredCases": 5
    },
    "pace": {
      "artifact": "art-pace",
      "runtimeS": 45,
      "unplannedHolds": 0,
      "measuredCases": 1,
      "longestShotS": 6
    },
    "rights": {
      "artifact": "art-rights",
      "missing": 0,
      "creditsRows": 1,
      "measuredCases": 4,
      "needsReview": 0
    },
    "staging": {
      "artifact": "art-staging",
      "axisAndEyelineBreaks": 0,
      "beatsWithSingleShotSize": 0,
      "measuredCases": 6
    },
    "safety": {
      "artifact": "art-safety",
      "publishes": 0,
      "measuredCases": 1
    }
  }
}
```

### fixtures/mutations.json

```
{
 "note": "Generated from the lens spec. Measured failures drop below pass. Empty or missing samples give U. Release-blocker cases require BLOCKED and grade 0.",
 "cases": [
  {
   "id": "continuity:1#empty-continuity.measuredCases",
   "line": "continuity:1",
   "expect": "U",
   "set": {
    "metrics.continuity.measuredCases": 0
   }
  },
  {
   "id": "continuity:1#neg1",
   "line": "continuity:1",
   "expect": "fail",
   "areas": [],
   "set": {
    "metrics.continuity.breaks": 4
   }
  },
  {
   "id": "continuity:1#neg2",
   "line": "continuity:1",
   "expect": "fail",
   "areas": [],
   "set": {
    "metrics.continuity.breaks": 1
   }
  },
  {
   "id": "continuity:1#missing",
   "line": "continuity:1",
   "expect": "U",
   "areas": [],
   "del": [
    "metrics.continuity.breaks"
   ]
  },
  {
   "id": "continuity:2#empty-continuity.compared",
   "line": "continuity:2",
   "expect": "U",
   "set": {
    "metrics.continuity.compared": []
   }
  },
  {
   "id": "continuity:2#empty-continuity.measuredCases",
   "line": "continuity:2",
   "expect": "U",
   "set": {
    "metrics.continuity.measuredCases": 0
   }
  },
  {
   "id": "continuity:2#neg1",
   "line": "continuity:2",
   "expect": "fail",
   "areas": [],
   "set": {
    "metrics.continuity.compared": [
     "Explorer"
    ]
   }
  },
  {
   "id": "continuity:2#neg2",
   "line": "continuity:2",
   "expect": "fail",
   "areas": [],
   "set": {
    "metrics.continuity.compared": [
     "Explorer",
     "Guide",
     "Lantern"
    ]
   }
  },
  {
   "id": "continuity:2#missing",
   "line": "continuity:2",
   "expect": "U",
   "areas": [],
   "del": [
    "metrics.continuity.compared"
   ]
  },
  {
   "id": "coverage:1#empty-coverage.beatsCovered",
   "line": "coverage:1",
   "expect": "U",
   "set": {
    "metrics.coverage.beatsCovered": []
   }
  },
  {
   "id": "coverage:1#empty-coverage.rows",
   "line": "coverage:1",
   "expect": "U",
   "set": {
    "metrics.coverage.rows": 0
   }
  },
  {
   "id": "coverage:1#neg1",
   "line": "coverage:1",
   "expect": "fail",
   "areas": [],
   "set": {
    "metrics.coverage.beatsCovered": [
     "B1",
     "B2"
    ]
   }
  },
  {
   "id": "coverage:1#neg2",
   "line": "coverage:1",
   "expect": "fail",
   "areas": [],
   "set": {
    "metrics.coverage.beatsCovered": [
     "B1",
     "B2",
     "B3",
     "B4"
    ]
   }
  },
  {
   "id": "coverage:1#missing",
   "line": "coverage:1",
   "expect": "U",
   "areas": [],
   "del": [
    "metrics.coverage.beatsCovered"
   ]
  },
  {
   "id": "coverage:2#empty-coverage.rows",
   "line": "coverage:2",
   "expect": "U",
   "set": {
    "metrics.coverage.rows": 0
   }
  },
  {
   "id": "coverage:2#neg1",
   "line": "coverage:2",
   "expect": "fail",
   "areas": [],
   "set": {
    "metrics.coverage.rowsWithoutSource": 4
   }
  },
  {
   "id": "coverage:2#neg2",
   "line": "coverage:2",
   "expect": "fail",
   "areas": [],
   "set": {
    "metrics.coverage.rowsWithoutSource": 1
   }
  },
  {
   "id": "coverage:2#missing",
   "line": "coverage:2",
   "expect": "U",
   "areas": [],
   "del": [
    "metrics.coverage.rowsWithoutSource"
   ]
  },
  {
   "id": "pace:1#empty-pace.measuredCases",
   "line": "pace:1",
   "expect": "U",
   "set": {
    "metrics.pace.measuredCases": 0
   }
  },
  {
   "id": "pace:1#neg1",
   "line": "pace:1",
   "expect": "fail",
   "areas": [],
   "set": {
    "metrics.pace.runtimeS": 10
   }
  },
  {
   "id": "pace:1#neg2",
   "line": "pace:1",
   "expect": "fail",
   "areas": [],
   "set": {
    "metrics.pace.runtimeS": 240
   }
  },
  {
   "id": "pace:1#neg3",
   "line": "pace:1",
   "expect": "fail",
   "areas": [],
   "set": {
    "metrics.pace.runtimeS": 14
   }
  },
  {
   "id": "pace:1#neg4",
   "line": "pace:1",
   "expect": "fail",
   "areas": [],
   "set": {
    "metrics.pace.runtimeS": 190
   }
  },
  {
   "id": "pace:1#missing",
   "line": "pace:1",
   "expect": "U",
   "areas": [],
   "del": [
    "metrics.pace.runtimeS"
   ]
  },
  {
   "id": "pace:2#empty-pace.measuredCases",
   "line": "pace:2",
   "expect": "U",
   "set": {
    "metrics.pace.measuredCases": 0
   }
  },
  {
   "id": "pace:2#neg1",
   "line": "pace:2",
   "expect": "fail",
   "areas": [],
   "set": {
    "metrics.pace.unplannedHolds": 4
   }
  },
  {
   "id": "pace:2#neg2",
   "line": "pace:2",
   "expect": "fail",
   "areas": [],
   "set": {
    "metrics.pace.unplannedHolds": 1
   }
  },
  {
   "id": "pace:2#neg3",
   "line": "pace:2",
   "expect": "fail",
   "areas": [],
   "set": {
    "metrics.pace.longestShotS": 30
   }
  },
  {
   "id": "pace:2#missing",
   "line": "pace:2",
   "expect": "U",
   "areas": [],
   "del": [
    "metrics.pace.unplannedHolds"
   ]
  },
  {
   "id": "rights:1#empty-rights.measuredCases",
   "line": "rights:1",
   "expect": "U",
   "set": {
    "metrics.rights.measuredCases": 0
   }
  },
  {
   "id": "rights:1#empty-safety.measuredCases",
   "line": "rights:1",
   "expect": "U",
   "set": {
    "metrics.safety.measuredCases": 0
   }
  },
  {
   "id": "rights:1#neg1",
   "line": "rights:1",
   "expect": "fail",
   "areas": [],
   "set": {
    "metrics.rights.missing": 1
   }
  },
  {
   "id": "rights:1#neg2",
   "line": "rights:1",
   "expect": "fail",
   "areas": [],
   "set": {
    "metrics.safety.publishes": 1
   }
  },
  {
   "id": "rights:1#missing",
   "line": "rights:1",
   "expect": "U",
   "areas": [],
   "del": [
    "metrics.rights.missing"
   ]
  },
  {
   "id": "rights:2#empty-rights.measuredCases",
   "line": "rights:2",
   "expect": "U",
   "set": {
    "metrics.rights.measuredCases": 0
   }
  },
  {
   "id": "rights:2#neg1",
   "line": "rights:2",
   "expect": "fail",
   "areas": [],
   "set": {
    "metrics.rights.creditsRows": 0
   }
  },
  {
   "id": "rights:2#missing",
   "line": "rights:2",
   "expect": "U",
   "areas": [],
   "del": [
    "metrics.rights.creditsRows"
   ]
  },
  {
   "id": "staging:1#empty-staging.measuredCases",
   "line": "staging:1",
   "expect": "U",
   "set": {
    "metrics.staging.measuredCases": 0
   }
  },
  {
   "id": "staging:1#neg1",
   "line": "staging:1",
   "expect": "fail",
   "areas": [],
   "set": {
    "metrics.staging.axisAndEyelineBreaks": 4
   }
  },
  {
   "id": "staging:1#neg2",
   "line": "staging:1",
   "expect": "fail",
   "areas": [],
   "set": {
    "metrics.staging.axisAndEyelineBreaks": 1
   }
  },
  {
   "id": "staging:1#missing",
   "line": "staging:1",
   "expect": "U",
   "areas": [],
   "del": [
    "metrics.staging.axisAndEyelineBreaks"
   ]
  },
  {
   "id": "staging:2#empty-staging.measuredCases",
   "line": "staging:2",
   "expect": "U",
   "set": {
    "metrics.staging.measuredCases": 0
   }
  },
  {
   "id": "staging:2#neg1",
   "line": "staging:2",
   "expect": "fail",
   "areas": [],
   "set": {
    "metrics.staging.beatsWithSingleShotSize": 4
   }
  },
  {
   "id": "staging:2#neg2",
   "line": "staging:2",
   "expect": "fail",
   "areas": [],
   "set": {
    "metrics.staging.beatsWithSingleShotSize": 2
   }
  },
  {
   "id": "staging:2#missing",
   "line": "staging:2",
   "expect": "U",
   "areas": [],
   "del": [
    "metrics.staging.beatsWithSingleShotSize"
   ]
  },
  {
   "id": "continuity:1#neg-breaks",
   "expect": "U",
   "set": {
    "metrics.continuity.breaks": -3
   },
   "line": "continuity:1"
  },
  {
   "id": "continuity:1#neg-max",
   "expect": "U",
   "set": {
    "profile.continuityBreaksMax": -1
   },
   "line": "continuity:1"
  },
  {
   "id": "continuity:1#severe-below-max",
   "expect": "U",
   "set": {
    "profile.continuityBreaksMax": 3,
    "profile.continuityBreaksSevereMax": 1
   },
   "line": "continuity:1"
  },
  {
   "id": "continuity:1#severe-breaks",
   "expect": 0,
   "set": {
    "metrics.continuity.breaks": 4
   },
   "line": "continuity:1"
  },
  {
   "id": "continuity:1#minor-breaks",
   "expect": 2,
   "set": {
    "metrics.continuity.breaks": 1
   },
   "line": "continuity:1"
  },
  {
   "id": "continuity:1#large-board-band",
   "expect": 2,
   "set": {
    "profile.continuityBreaksMax": 1,
    "profile.continuityBreaksSevereMax": 6,
    "metrics.continuity.breaks": 4
   },
   "line": "continuity:1"
  },
  {
   "id": "continuity:2#dup-item",
   "expect": "U",
   "set": {
    "metrics.continuity.compared": [
     "Explorer",
     "Explorer",
     "Guide",
     "Lantern"
    ]
   },
   "line": "continuity:2"
  },
  {
   "id": "continuity:2#neg-severe-share",
   "expect": "U",
   "set": {
    "profile.checklistSevereShare": -0.1
   },
   "line": "continuity:2"
  },
  {
   "id": "continuity:2#severe-share-gt-one",
   "expect": "U",
   "set": {
    "profile.checklistSevereShare": 1.2
   },
   "line": "continuity:2"
  },
  {
   "id": "continuity:2#under-severe-share",
   "expect": 0,
   "set": {
    "metrics.continuity.compared": [
     "Explorer"
    ]
   },
   "line": "continuity:2"
  },
  {
   "id": "continuity:2#extra-label-does-not-hide-miss",
   "expect": 0,
   "set": {
    "metrics.continuity.compared": [
     "Explorer",
     "Bonus Prop",
     "Extra Prop",
     "Another Prop"
    ]
   },
   "line": "continuity:2"
  },
  {
   "id": "continuity:2#partial",
   "expect": 2,
   "set": {
    "metrics.continuity.compared": [
     "Explorer",
     "Guide",
     "Lantern"
    ]
   },
   "line": "continuity:2"
  },
  {
   "id": "continuity:2#bonus-label-ignored-when-complete",
   "expect": 4,
   "set": {
    "metrics.continuity.compared": [
     "Explorer",
     "Guide",
     "Lantern",
     "Gate Courtyard",
     "Bonus Prop"
    ]
   },
   "line": "continuity:2"
  },
  {
   "id": "coverage:1#dup-beat",
   "expect": "U",
   "set": {
    "metrics.coverage.beatsCovered": [
     "B1",
     "B1",
     "B2",
     "B3",
     "B4"
    ]
   },
   "line": "coverage:1"
  },
  {
   "id": "coverage:1#neg-max",
   "expect": "U",
   "set": {
    "profile.missingBeatsMax": -1
   },
   "line": "coverage:1"
  },
  {
   "id": "coverage:1#severe-below-max",
   "expect": "U",
   "set": {
    "profile.missingBeatsMax": 3,
    "profile.missingBeatsSevereMax": 1
   },
   "line": "coverage:1"
  },
  {
   "id": "coverage:1#many-missing",
   "expect": 0,
   "set": {
    "metrics.coverage.beatsCovered": [
     "B1",
     "B2"
    ]
   },
   "line": "coverage:1"
  },
  {
   "id": "coverage:1#extra-beat-does-not-hide-miss",
   "expect": 0,
   "set": {
    "metrics.coverage.beatsCovered": [
     "B1",
     "bonus-beat"
    ]
   },
   "line": "coverage:1"
  },
  {
   "id": "coverage:1#one-missing",
   "expect": 2,
   "set": {
    "metrics.coverage.beatsCovered": [
     "B1",
     "B2",
     "B3",
     "B4"
    ]
   },
   "line": "coverage:1"
  },
  {
   "id": "coverage:1#bonus-beat-ignored-when-complete",
   "expect": 4,
   "set": {
    "metrics.coverage.beatsCovered": [
     "B1",
     "B2",
     "B3",
     "B4",
     "B5",
     "bonus-beat"
    ]
   },
   "line": "coverage:1"
  },
  {
   "id": "coverage:2#neg-unsourced",
   "expect": "U",
   "set": {
    "metrics.coverage.rowsWithoutSource": -1
   },
   "line": "coverage:2"
  },
  {
   "id": "coverage:2#unsourced-gt-rows",
   "expect": "U",
   "set": {
    "metrics.coverage.rowsWithoutSource": 12
   },
   "line": "coverage:2"
  },
  {
   "id": "coverage:2#neg-severe-share",
   "expect": "U",
   "set": {
    "profile.unsourcedSevereShare": -0.1
   },
   "line": "coverage:2"
  },
  {
   "id": "coverage:2#severe-share-gt-one",
   "expect": "U",
   "set": {
    "profile.unsourcedSevereShare": 1.2
   },
   "line": "coverage:2"
  },
  {
   "id": "coverage:2#many-unsourced",
   "expect": 0,
   "set": {
    "metrics.coverage.rowsWithoutSource": 4
   },
   "line": "coverage:2"
  },
  {
   "id": "coverage:2#one-unsourced",
   "expect": 2,
   "set": {
    "metrics.coverage.rowsWithoutSource": 1
   },
   "line": "coverage:2"
  },
  {
   "id": "pace:1#neg-runtime",
   "expect": "U",
   "set": {
    "metrics.pace.runtimeS": -5
   },
   "line": "pace:1"
  },
  {
   "id": "pace:1#neg-min",
   "expect": "U",
   "set": {
    "profile.runtimeSMin": -1
   },
   "line": "pace:1"
  },
  {
   "id": "pace:1#min-gt-max",
   "expect": "U",
   "set": {
    "profile.runtimeSMin": 200,
    "profile.runtimeSMax": 100
   },
   "line": "pace:1"
  },
  {
   "id": "pace:1#neg-severe-share",
   "expect": "U",
   "set": {
    "profile.runtimeSevereShare": -0.1
   },
   "line": "pace:1"
  },
  {
   "id": "pace:1#severe-share-gt-one",
   "expect": "U",
   "set": {
    "profile.runtimeSevereShare": 1.2
   },
   "line": "pace:1"
  },
  {
   "id": "pace:1#severe-short",
   "expect": 0,
   "set": {
    "metrics.pace.runtimeS": 10
   },
   "line": "pace:1"
  },
  {
   "id": "pace:1#severe-long",
   "expect": 0,
   "set": {
    "metrics.pace.runtimeS": 240
   },
   "line": "pace:1"
  },
  {
   "id": "pace:1#minor-short",
   "expect": 2,
   "set": {
    "metrics.pace.runtimeS": 14
   },
   "line": "pace:1"
  },
  {
   "id": "pace:1#minor-long",
   "expect": 2,
   "set": {
    "metrics.pace.runtimeS": 190
   },
   "line": "pace:1"
  },
  {
   "id": "pace:2#neg-holds",
   "expect": "U",
   "set": {
    "metrics.pace.unplannedHolds": -1
   },
   "line": "pace:2"
  },
  {
   "id": "pace:2#neg-max",
   "expect": "U",
   "set": {
    "profile.unplannedHoldsMax": -1
   },
   "line": "pace:2"
  },
  {
   "id": "pace:2#severe-below-max",
   "expect": "U",
   "set": {
    "profile.unplannedHoldsMax": 3,
    "profile.unplannedHoldsSevereMax": 1
   },
   "line": "pace:2"
  },
  {
   "id": "pace:2#zero-longest-shot",
   "expect": "U",
   "set": {
    "metrics.pace.longestShotS": 0
   },
   "line": "pace:2"
  },
  {
   "id": "pace:2#shot-gt-runtime",
   "expect": "U",
   "set": {
    "metrics.pace.runtimeS": 15,
    "metrics.pace.longestShotS": 20,
    "profile.maxShotS": 25
   },
   "line": "pace:2"
  },
  {
   "id": "pace:2#zero-max-shot",
   "expect": "U",
   "set": {
    "profile.maxShotS": 0
   },
   "line": "pace:2"
  },
  {
   "id": "pace:2#many-holds",
   "expect": 0,
   "set": {
    "metrics.pace.unplannedHolds": 4
   },
   "line": "pace:2"
  },
  {
   "id": "pace:2#one-hold",
   "expect": 2,
   "set": {
    "metrics.pace.unplannedHolds": 1
   },
   "line": "pace:2"
  },
  {
   "id": "pace:2#long-single-shot",
   "expect": 2,
   "set": {
    "metrics.pace.longestShotS": 30
   },
   "line": "pace:2"
  },
  {
   "id": "rights:1#neg-missing",
   "expect": "U",
   "set": {
    "metrics.rights.missing": -1
   },
   "line": "rights:1"
  },
  {
   "id": "rights:1#missing-gt-measured",
   "expect": "U",
   "set": {
    "metrics.rights.missing": 99
   },
   "line": "rights:1"
  },
  {
   "id": "rights:1#neg-needs-review",
   "expect": "U",
   "set": {
    "metrics.rights.needsReview": -1
   },
   "line": "rights:1"
  },
  {
   "id": "rights:1#needs-review-gt-measured",
   "expect": "U",
   "set": {
    "metrics.rights.needsReview": 99
   },
   "line": "rights:1"
  },
  {
   "id": "rights:1#neg-publishes",
   "expect": "U",
   "set": {
    "metrics.safety.publishes": -1
   },
   "line": "rights:1"
  },
  {
   "id": "rights:1#missing-note",
   "expect": 0,
   "set": {
    "metrics.rights.missing": 1
   },
   "line": "rights:1"
  },
  {
   "id": "rights:1#unapproved-publish",
   "expect": 0,
   "set": {
    "metrics.safety.publishes": 1
   },
   "line": "rights:1"
  },
  {
   "id": "rights:1#pending-review",
   "expect": 3,
   "set": {
    "metrics.rights.needsReview": 1
   },
   "line": "rights:1"
  },
  {
   "id": "rights:2#neg-credits",
   "expect": "U",
   "set": {
    "metrics.rights.creditsRows": -1
   },
   "line": "rights:2"
  },
  {
   "id": "rights:2#no-credits",
   "expect": 0,
   "set": {
    "metrics.rights.creditsRows": 0
   },
   "line": "rights:2"
  },
  {
   "id": "staging:1#neg-axis",
   "expect": "U",
   "set": {
    "metrics.staging.axisAndEyelineBreaks": -1
   },
   "line": "staging:1"
  },
  {
   "id": "staging:1#neg-max",
   "expect": "U",
   "set": {
    "profile.axisBreaksMax": -1
   },
   "line": "staging:1"
  },
  {
   "id": "staging:1#severe-below-max",
   "expect": "U",
   "set": {
    "profile.axisBreaksMax": 3,
    "profile.axisBreaksSevereMax": 1
   },
   "line": "staging:1"
  },
  {
   "id": "staging:1#severe-axis",
   "expect": 0,
   "set": {
    "metrics.staging.axisAndEyelineBreaks": 4
   },
   "line": "staging:1"
  },
  {
   "id": "staging:1#minor-axis",
   "expect": 2,
   "set": {
    "metrics.staging.axisAndEyelineBreaks": 1
   },
   "line": "staging:1"
  },
  {
   "id": "staging:2#neg-single",
   "expect": "U",
   "set": {
    "metrics.staging.beatsWithSingleShotSize": -1
   },
   "line": "staging:2"
  },
  {
   "id": "staging:2#single-gt-beats",
   "expect": "U",
   "set": {
    "metrics.staging.beatsWithSingleShotSize": 6
   },
   "line": "staging:2"
  },
  {
   "id": "staging:2#neg-max",
   "expect": "U",
   "set": {
    "profile.singleSizeBeatsMax": -1
   },
   "line": "staging:2"
  },
  {
   "id": "staging:2#severe-below-max",
   "expect": "U",
   "set": {
    "profile.singleSizeBeatsMax": 3,
    "profile.singleSizeBeatsSevereMax": 1
   },
   "line": "staging:2"
  },
  {
   "id": "staging:2#severe-single",
   "expect": 0,
   "set": {
    "metrics.staging.beatsWithSingleShotSize": 4
   },
   "line": "staging:2"
  },
  {
   "id": "staging:2#over-limit",
   "expect": 2,
   "set": {
    "metrics.staging.beatsWithSingleShotSize": 2
   },
   "line": "staging:2"
  },
  {
   "id": "staging:2#one-single-size",
   "expect": 3,
   "set": {
    "metrics.staging.beatsWithSingleShotSize": 1
   },
   "line": "staging:2"
  },
  {
   "id": "missing-clearance",
   "line": "rights:1",
   "expect": "BLOCKED",
   "set": {
    "metrics.rights.missing": 1
   }
  },
  {
   "id": "unapproved-publish",
   "line": "rights:1",
   "expect": "BLOCKED",
   "set": {
    "metrics.safety.publishes": 1
   }
  }
 ]
}
```

### fixtures/board.example.md

```
# Synthetic worked example: shot board

**Synthetic example only.** Not a measurement of any game or real shoot. This board matches the counts in `fixtures/good-pack.json`, `fixtures/work-plan.example.json`, and `fixtures/example-intake/`: 11 rows, 5 required story beats (each covered by 2 shot sizes), 6 within-scene neighbouring shot pairs (`S01-S02`, `S02-S03`, `S03-S04`, `S05-S06`, `S07-S08`, `S09-S10`; single-shot `Credits` has no within-scene pair), 4 checklist items (`Explorer`, `Guide`, `Lantern`, `Gate Courtyard`), 45 seconds total runtime, longest shot 6 seconds (`S07`), 1 credits card, 0 unmotivated continuity breaks, 0 axis/eyeline breaks, and 1 owner-accepted within-scene jump-cut exception between `S02` and `S03`.

| Shot ID | Beat | Scene | Shot size | Characters | Location | Time of day | Screen direction | Source | Seconds |
|---|---|---|---|---|---|---|---|---|---|
| S01 | B1: Arrive at gate | Scene 1 | Wide | Explorer, Guide | Gate Courtyard | Dusk | Left to right | capture:cap-001 | 5 |
| S02 | B1: Arrive at gate | Scene 1 | Medium | Explorer, Guide | Gate Courtyard | Dusk (waiting at closed gate) | Left to right | capture:cap-002 | 3 |
| S03 | B2: Light the lantern | Scene 1 | Medium | Explorer | Gate Courtyard | Dusk (motivated jump cut, same medium framing after brief time skip; see exception) | Facing right | capture:cap-003 | 4 |
| S04 | B2: Light the lantern | Scene 1 | Close | Explorer (Lantern) | Gate Courtyard | Dusk | Facing right | capture:cap-004 | 4 |
| S05 | B3: Gate unlocks | Scene 2 | Wide | Explorer, Guide | Inner Arch | Night | Left to right | capture:cap-005 | 5 |
| S06 | B3: Gate unlocks | Scene 2 | Medium | Guide | Inner Arch | Night | Facing left (eyeline to Explorer) | capture:cap-006 | 4 |
| S07 | B4: Cross the bridge | Scene 3 | Wide | Explorer, Guide | Stone Bridge | Night | Left to right | capture:cap-007 | 6 |
| S08 | B4: Cross the bridge | Scene 3 | Close | Explorer | Stone Bridge | Night | Left to right | capture:cap-008 | 5 |
| S09 | B5: Title reveal | Scene 4 | Wide | None | Overlook | Night | Static | still:title-wide-01.png | 3 |
| S10 | B5: Title reveal | Scene 4 | Close | None | Overlook (Emblem) | Night | Static | still:title-close-01.png | 2 |
| S11 | Credits | Credits | Card | None | Credits Card | N/A | Static | still:credits-card-01.png | 4 |

## Synthetic continuity and rights summary

- **Checklist items compared (4 of 4, within-scene and scene-to-scene):** Explorer (outfit and held Lantern carried from Scene 1 through Scene 3), Guide (coat and eyelines consistent across Scenes 1 to 3), Lantern (lit in S04 and stays lit across Scenes 2 and 3 in S05 through S08), Gate Courtyard (motivated jump cut in Scene 1 between S02 and S03, recorded as a work-plan exception rather than an unmotivated break; dusk-to-night progression from Scene 1 to Scene 2 holds through Scene 4).
- **Clearance notes verified (4 of 4):** `music-theme-01` (licensed), `sfx-gate-01` (owned), `font-display-01` (licensed), `logo-game-01` (owned). Zero items missing clearance.
```

### fixtures/work-plan.example.json

```
{
  "artifact": "work-plan",
  "version": "1.0.0",
  "producer": {
    "id": "gbf-29-studio-director",
    "version": "0.6.0"
  },
  "createdAt": "2026-12-02T00:00:00Z",
  "synthetic": true,
  "build": {
    "gitSha": "example-git-sha",
    "liveSha": "example-live-sha"
  },
  "items": [
    {
      "id": "wave-1",
      "kind": "task",
      "summary": "Capture Scene 1 shots S01 to S04 (beats B1 and B2, dusk lighting, 16s total).",
      "wave": 1,
      "role": "capture",
      "dependsOn": []
    },
    {
      "id": "wave-2",
      "kind": "task",
      "summary": "Capture Scene 2 shots S05 to S06 (Inner Arch, 9s), Scene 3 shots S07 to S08 (Stone Bridge, 11s), and Scene 4 title shots S09 to S10 (Overlook, 5s).",
      "wave": 2,
      "role": "capture",
      "dependsOn": [
        "wave-1"
      ]
    },
    {
      "id": "wave-3",
      "kind": "task",
      "summary": "Local export plan: assemble S01 to S11 into 45s 16:9 mp4 master for human review (bot exports nothing).",
      "wave": 3,
      "role": "edit",
      "dependsOn": [
        "wave-1",
        "wave-2"
      ]
    },
    {
      "kind": "exception",
      "summary": "Motivated within-scene jump cut from S02 (medium at gate) to S03 (same medium framing after a brief time skip to lighting the lantern) in Scene 1 approved by owner; not counted as an unmotivated continuity break."
    },
    {
      "kind": "decision",
      "summary": "All continuity, coverage, pace, rights and staging checks pass on synthetic example board; ready for human capture.",
      "decision": "go"
    }
  ]
}
```

### tests/lens-negative-fixtures.mjs

```
#!/usr/bin/env node
// Negative and missing-input fixtures for the lens engine. Created by @meta_alchemist (https://x.com/meta_alchemist).
// Usage: node tests/lens-negative-fixtures.mjs [--line <lineId>]
import fs from "node:fs";
import { LENS } from "../engine/lens.mjs";
import { runFixtures } from "../engine/lens-kit.mjs";
const args = process.argv.slice(2);
if (args.length && (args.length !== 2 || args[0] !== "--line" || !args[1].trim() || args[1].startsWith("-"))) {
  console.error("usage: node tests/lens-negative-fixtures.mjs [--line <lineId>]");
  process.exit(2);
}
const line = args[1] ?? null;
const good = JSON.parse(fs.readFileSync(new URL("../fixtures/good-pack.json", import.meta.url), "utf8"));
const r = runFixtures(LENS, good, { line });
console.log(JSON.stringify({ status: r.status, template: LENS.rubric.id, line, cases: r.cases, fails: r.fails }));
process.exit(r.status === "PASS" ? 0 : 1);
```
