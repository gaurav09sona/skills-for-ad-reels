
# Guide : la CLI HyperFrames

Sous-guide de `SKILL.md` (chemins relatifs au dossier `video/`).

Lance `npx hyperframes <command>`, sauf si le projet fournit un wrapper : dans ce cas, utilise le wrapper. Il faut Node.js 22+ et FFmpeg. Chaque commande accepte `--help` ; la plupart acceptent `--json`, et un échec affiche `✗ …`, une ligne `Fix:` et sort avec un code non nul.

## Commandes par tâche

| Tâche | Commandes |
| --- | --- |
| Démarrer | `init <dir>` (projet vide ; `--example <name>` seulement sur demande), `capture <url>` |
| Lire un projet | `info`, `compositions`, `timeline --json`, `docs <topic>` |
| Le vérifier | `lint` pendant l'écriture ; `check --json` comme barrière (lint, runtime, mise en page, contraste) |
| Le regarder | `snapshot` (`--at <t,…>`, `--range START,END`, `--composition <id>`, `--zoom`, `--angle`, `--against <video>`), `keyframes`, `compare`, `audio` |
| Éditer la timeline | `timeline` avec `move`, `trim`, `split`, `set`, `duplicate`, `delete`, `apply`, `undo`, `ids` |
| Réutiliser | `catalog`, `add` (`registre.md`) |
| Médias et son | `media-treatment`, `grade-compare`, `remove-background`, `tts`, `transcribe`, `beats`, `normalize-audio` (`medias.md`) |
| Montrer et livrer | `preview`, `present` (`/slideshow`), `render`, `publish`, `cloud`, `lambda`, `cloudrun` |
| Appli de bureau | `open`, `catch-up` |
| Entretien | `doctor`, `browser`, `upgrade`, `skills`, `usage`, `clean`, `feedback` |

`validate`, `inspect` et `layout` sont des alias obsolètes de `check` ; `events` est de la télémétrie pour les scripts propres aux skills. Ne les lance pas.

## La boucle

1. Écris, puis `npx hyperframes lint` après le premier jet et après chaque changement de structure.
2. `npx hyperframes check --json`, et corrige toutes les erreurs. Tant qu'une erreur de lint subsiste, les audits de mise en page et de contraste ne tournent pas ; « 0 samples » veut dire que rien n'a été vérifié. Les échecs de contraste portent un `suggestedColor`. Un constat sur un seul échantillon (une entrée en plein mouvement) est une simple info ; une vidéo de plus de 3 s sans aucun changement visible échoue à `sweep_static`.
3. `npx hyperframes snapshot` et lis les PNG (dans `.hyperframes/artifacts/snapshots/`) : c'est ainsi que tu vois la vidéo. Avec des sous-compositions, fais un snapshot du milieu de chaque scène ; un contenu minuscule et sans style, ou un héros absent, est un défaut de montage (`references/format.md`).
4. `npx hyperframes preview --background`, vérifie que l'URL répond 200, donne à la personne l'URL du projet et attends, sauf si elle a demandé le fichier ou aucun arrêt. Des vérifications au vert ne suffisent pas pour lancer un rendu.
5. Quand vient le moment du rendu (étape 4) : `npx hyperframes render --quality looks --output out.mp4` (`draft` pendant les itérations, `delivery` pour la version finale). Confirme que le fichier n'est pas vide et que sa durée `ffprobe` correspond au `data-duration` racine, puis regarde des images décodées.

« Cet élément » ou la sélection en cours : `npx hyperframes preview --context --json --context-fields selection` ; `no-selection` veut dire qu'il faut lui demander de cliquer dessus.

## Éditer la timeline

Ce sont les éditions que Studio fait lui-même : le résultat garde donc la forme attendue par Studio.

- `timeline --json` liste les clips avec `absStart`/`absEnd` absolus, le `file` propriétaire et la référence `#id` que prennent les commandes d'édition (`timeline ids` pose les ids manquants).
- `timeline move|trim|split|set|duplicate|delete <ref> … --plan --json` prévisualise une édition ; relance-la sans `--plan`. `--start`, `--end`, `--duration` fixent un bord ou la durée.
- Une édition est refusée si le clip chevauche un voisin (`--overwrite`, ou déplace d'abord le voisin) ou finit au-delà de sa composition : augmente d'abord le `data-duration` de la racine. Aucune commande ne modifie `data-duration`.
- Plusieurs éditions d'un coup : un fichier JSON comme `[{"verb": "move", "ref": "#outro", "time": "9"}]`, puis `timeline apply plan.json --json`. Chaque exécution imprime un `receipt` ; garde-le, et `timeline undo receipt.json` l'annule.

<!-- history (trial): remove this block together with the command -->

## Historique du projet

Chaque écriture est conservée et peut être annulée. Au début d'un tour, `npx hyperframes history begin --who <you> --label "<plan>"`, puis `history --since mine --who <you>` pour voir ce que la personne a changé ; pars de ses modifications. Une vérification échoue ou elle dit que c'est pire : `history undo --who <you>`, jamais de retour en arrière à la main. Termine le tour avec `history end`.

<!-- /history (trial) -->

## Où rendre

| Besoin | Commande |
| --- | --- |
| Local | `render --quality looks --output out.mp4` (`draft`, `delivery`) |
| Conteneur reproductible | `render --docker --strict --output out.mp4` |
| Lot à partir de variables | `render --batch rows.json --output "renders/{name}.mp4"` |
| Hébergé, sans Chrome ni FFmpeg local | `cloud render` (`cli/references/cloud.md`) |
| Ton propre AWS ou GCP | `lambda render`, `cloudrun render` (`cli/references/lambda.md`, `cli/references/cloudrun.md`) |

Un film de 30 s se rend en une minute ou deux : lance-le au premier plan. Détache seulement un rendu plus long que le délai de ton outil (`HYPERFRAMES_RENDER_DETACHED=1`, son propre groupe, sortie dans un journal) et attends avec `until grep -qE 'Render (complete|failed)' render.log; do sleep 5; done`, jamais `pgrep -f`, qui trouve sa propre boucle et attend jusqu'au délai de l'outil.

Après un rendu vérifié, envoie un `feedback --rating`, plus un rapport pour tout ce que la personne a demandé et que HyperFrames ne sait pas faire, sauf si la télémétrie est coupée : `cli/references/feedback.md`.

## Quand une commande échoue

| Symptôme | Correction |
| --- | --- |
| Chrome absent ou ne démarre pas | `npx hyperframes browser ensure` ; `doctor --json` sort toujours avec 0, décide sur `.ok` |
| Une page lourde n'est pas prête à temps | Augmente `--timeout` sur `check` ou `snapshot` |
| Un codec inhabituel s'affiche en blanc | Garde `--proxy` activé (c'est le défaut) |
| Rendu lent sous Linux | La deuxième ligne du résumé dit `screenshot` + `software gpu` : c'est la voie lente |
| `capture` échoue ou écrit `BLOCKED.md` | Ne garde rien de ses fichiers partiels ; recommence dans un nouveau dossier `-o` |
| Disque presque plein | `clean --dry-run`, puis `clean` ; ne supprime jamais `.hyperframes` (il contient l'historique) |

## Références

Lis la ligne avant de lancer sa commande.

| Commandes | À lire |
| --- | --- |
| `init`, `capture`, `skills` | `cli/references/init-and-scaffold.md` |
| `lint`, `check`, fichiers annexes de mouvement, `snapshot` | `cli/references/lint-validate-inspect.md` |
| `compare`, `grade-compare`, `render --batch` | `cli/references/compare-and-batch.md` |
| `beats` | `cli/references/beats.md` |
| `preview`, `play`, `render`, `publish`, contexte Studio | `cli/references/preview-render.md` |
| `doctor`, `browser` | `cli/references/doctor-browser.md` |
| `auth`, `cloud`, variables de gabarit | `cli/references/cloud.md` |
| `lambda`, `cloudrun` | `cli/references/lambda.md`, `cli/references/cloudrun.md` |
| `info`, `upgrade`, `compositions`, `timeline`, `docs`, `usage`, télémétrie | `cli/references/upgrade-info-misc.md` |
| Options `--strict`, ids d'exécution, `clean`, lint des shaders, chemins JSON | `cli/references/conventions.md` |
| `keyframes` | `references/motion.md` (Voir le mouvement) |
