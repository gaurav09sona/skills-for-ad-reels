# staging/

`VegasBuild.cs` here is VegasBuild **v2**, developed and tested in this folder while the `vegas-pro-19` skill was
in use, then merged into `../../vegas-pro-19/scripts/VegasBuild.cs` on 22-11-2026 (the previous version is kept
there as `VegasBuild.cs.bak-20261122`). `vegas-run.ps1` is an unmodified copy of the skill's runner, used to test
this copy without touching the skill. Keep the two `VegasBuild.cs` files identical, or delete this folder once the
VEGAS skill is published next to this one.

Tested: compiles with `csc /langversion:5`; in VEGAS 19 build 341 every v2 feature once (job in the CHANGELOG),
the official smoke test, and legacy jobs (smoke + three production jobs) with identical results to v1
(smoke and a 28.7 s job with crossfades rendered pixel-identically). Not verified: OFX keyframe timing, keepPitch by ear.
