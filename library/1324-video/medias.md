
# Guide : les médias d'une vidéo HyperFrames

Sous-guide de `SKILL.md` (chemins relatifs au dossier `video/`).

Un média arrive comme fichier local dans le dossier `assets/` du projet, avec une entrée dans le registre ; les rendus ne téléchargent jamais rien. Un seul verbe le trouve ou le fabrique :

```bash
npx hyperframes media-use resolve --type <type> --intent "<what you need>" --project <dir>
```

Il imprime une ligne, `resolved <id> → <path> (<type>, <metadata>)`. Liste d'abord les assets réutilisables avec `--candidates` et juge toi-même s'ils conviennent ; réutiliser, ingérer (`--from`) et adopter sont dans `medias/references/resolve.md`.

## Deux façons de l'obtenir

| Besoin | HeyGen (meilleure qualité) | Gratuit, sans compte |
| --- | --- | --- |
| Musique (`bgm`) | Catalogue de plus de 10 000 pistes | MusicGen en local (`medias/audio/references/bgm.md`) |
| Effets sonores (`sfx`) | | Openverse ; 21 inclus hors ligne |
| Images, icônes | Recherche d'assets, plus de 75 000 | FLUX en local (mflux), si installé |
| Logos (`logo`) | | theSVG, avatar GitHub, favicon ; jamais redessinés |
| Voix off (`voice`) | Voix HeyGen, clonage de voix | `npx hyperframes tts` (Kokoro sur l'appareil ; Python 3.10+ avec `pip install kokoro-onnx soundfile`) |
| Un présentateur qui parle | Vidéo d'avatar (`--type video`) | LTX en local pour des clips génériques, si installé |
| Transcriptions | | `npx hyperframes transcribe` (Parakeet ou whisper) |
| Détourages | `heygen background-removal` | `npx hyperframes remove-background` |
| Étalonnages, LUT, looks | | `npx hyperframes media-treatment` |

**Applis hôtes.** Dans une appli qui te donne ses propres outils média, utilise-les en premier. Quand `HEYGEN_API_BASE` est défini, c'est l'hôte qui paie HeyGen : ne demande ni la CLI `heygen` ni une connexion, et quand un appel est refusé, relaie le message de l'hôte tel quel et arrête-toi.

**HeyGen.** Installe la [CLI `heygen`](https://developers.heygen.com/cli) et connecte-toi avec `heygen auth login --oauth` : la session OAuth porte une allocation gratuite sur les crédits d'abonnement ; une clé d'API (`--api-key`) débite des crédits d'API. Vérifie la configuration avec `npx hyperframes media-use resolve --doctor`. Quand une demande exige HeyGen (un présentateur ou avatar, une voix HeyGen, de la musique du catalogue) et que `heygen` est absent ou déconnecté, dis à la personne comment l'obtenir : le lien d'installation, `heygen auth login --oauth` pour l'allocation gratuite, ou une clé d'API pour des crédits. Puis propose la voie gratuite ou attends. Au-delà de `resolve`, la même CLI fait du texte vers vidéo (`heygen video-agent create`), des vidéos d'avatar avec une piste enregistrée (`heygen video create`), des voix clonées (`heygen voice clone create`), du doublage (`heygen lipsync`), des vidéos traduites (`heygen video-translate`) et des extraits courts tirés d'une longue vidéo (`heygen ai-clipping`) : recettes dans `medias/references/operations.md`.

**Gratuit.** Chaque outil de la colonne gratuite n'exige aucun compte ; les modèles locaux s'installent en option (`medias/references/setup-providers.md`). Sans `heygen`, `resolve` échoue pour la musique, les images et les icônes, et le dit ; cite les sons CC BY (`medias/audio/references/sfx.md`). `--local-only` saute tous les fournisseurs réseau.

**Coût.** Confirme avant un appel payant que tu as choisi de faire (une vidéo d'avatar compte) ; un appel que la personne a demandé part directement. `--provider <name>` impose un générateur quand la personne le nomme.

## Looks sur des images réelles

Un retour disant que l'image est sombre, plate ou terne, qu'elle doit faire rétro ou imprimée, qu'un visage doit être masqué, ou qu'il faut une révélation, relève de l'intention média : lis `medias/references/media-treatments.md`. Inspecte le vrai `<img>`/`<video>`, choisis une seule intention, pars de `npx hyperframes media-treatment --capabilities --json`, puis `--capability <id>` ; jamais `--all`. Enregistre le traitement final avec `npx hyperframes media-treatment` ; pas de CSS ni de SVG en remplacement des effets pris en charge, et pas de `.cube` généré juste pour encoder une exposition ou une chaleur.

## Proposer une fois, ne jamais ajouter en silence

Quand tu construis ou relis une pièce, cherche une seule fois les manques concrets (texte à l'écran sans voix off, emoji à la place d'icônes, images provisoires, coupes muettes, 10 s et plus sans musique, dominante de couleur) et propose les corrections précises en une seule question. Pas de signal, pas de suggestion ; respecte « laisse tel quel ».

## Où chercher

| Tâche | À lire |
| --- | --- |
| Résoudre, réutiliser, adopter, ingérer, options | `medias/references/resolve.md` |
| Étalonnage, LUT, `grade-compare` | `medias/references/grading.md` |
| Voix off, musique, effets sonores, sous-titres, transcription | `medias/references/audio.md` |
| Couper, recadrer ou transformer un média ; recettes HeyGen | `medias/references/operations.md` |
| Traitements, effets temps réel, surimpressions, révélations | `medias/references/media-treatments.md` |
| Installation, connexion, fournisseurs, paliers de RAM | `medias/references/setup-providers.md` |
| Fondus, gain, ducking, automation, effets, bus sur les pistes placées | `medias/references/mixing.md` |
| Commandes locales : étalonnage, détourage, volume sonore, battements | `medias/references/local.md` |
| Préférences mémorisées | `medias/references/memory.md` |
