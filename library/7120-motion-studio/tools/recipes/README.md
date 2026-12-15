# Recipe verification harness

Regenerates and re-verifies references/recipes.md. Each recipe is `NN-name.js` + `NN-name.css` + `NN.json` (which scratch project, cues, cuts, strips, assets). The JS header lines (`// Imports`, `// Boot`) become the real imports and `boot()` call, so the doc's headers are tested along with the code.

```
python make.py 03                 # scaffold the scratch project if needed, drop recipe 03 in, check + safezone + sheet + qa.py text and lint
python make.py 03 --strip 1.2     # add a strip around a fast moment
python combine.py p2              # every recipe that can share a scene in one scene, then render.py check
python combine.py p1 --only 01-12 # the regression set: exactly the combined scene the 0.1.0 baseline was hashed from
python combine.py p1 --only 01-12 --dry-run   # write it to <scratch>/combine-dry/p1 instead; the project is untouched
python build_doc.py               # rebuild references/recipes.md from these files
```

The doc's prose lives in `recipes.tmpl.md`; each code block there is a `{{NN.js}}`, `{{NN.css}}` or `{{helpers}}` placeholder that build_doc.py fills from the recipe files, so edit prose in the template and code in the recipes.

A recipe whose NN.json says `"combine": false` never goes into a combined scene: 13 and 15 drive `#camera`, 14 fills the frame with its own two shots, 18 owns the GSAP lane, and 19 needs its Lottie files, which only make.py copies. `--only` takes `NN`, `NN-MM` or a comma list. p1 is the engine 0.1.0 regression baseline, so combine it only with `--only 01-12`.

`NN.json` `"assets"` maps a path under the scratch project's build/assets/ to a file under `tools/recipes/assets/`, for example `{"lottie/check.json": "19/check.json"}`. make.py copies each one on every build and exits naming a missing source. A Lottie (a path under `lottie/`) also gets a docs/sources.md section, once, logging it as an in-repo test asset under licence own work, so qa.py lint passes its source check. Recipe assets are our own work, recoloured to brand tokens; never put a downloaded LottieFiles file here.

Scratch projects live in `%TEMP%\motion-recipes` (override with `RECIPES_SCRATCH`): p1 is a 6 s youtube-kit at 29.97 fps in 16x9, 9x16 and 4x5; p2 a 6 s meta-ad (4x5, 9x16); p3 a 6 s youtube-kit at 16x9-4k with alpha. After any change to the lib/ modules or the shell, re-run every recipe and Read each sheet before trusting the doc.
