---
name: video
description: >-
  Charger pour faire, éditer, animer ou rendre une vidéo en HTML avec
  HyperFrames : film de lancement, explicatif, clip vertical, clip musical,
  sous-titres, titres, graphiques, cartes, médias, voix, musique, rendu local ou
  cloud.
---
# Vidéo avec HyperFrames

HyperFrames rend du HTML en vidéo : il avance une timeline en pause image par image, donc chaque rendu
est identique, et la personne retouche les mêmes fichiers dans l'aperçu (l'appli de bureau HyperFrames,
jamais « Studio »). À utiliser sauf demande d'un autre outil ou d'un simple enregistrement d'écran.

Sous-guides (chemins relatifs à ce dossier) :

| Besoin | Lire |
| --- | --- |
| Commandes `npx hyperframes` : créer, vérifier, voir les images, éditer la timeline, aperçu, rendu, publication, historique, pannes | `cli.md` |
| Chercher et installer un effet, une transition, un style de sous-titres, un graphique, une carte | `registre.md` |
| Obtenir ou fabriquer un média : musique, bruitages, images, icônes, logos, voix, avatar, transcription, détourage, étalonnage, mixage | `medias.md` |
| Installation plugin, mise à jour des skills et de la CLI épinglée | `references/plugin-installation.md`, `references/skill-lifecycle.md` |

Cas voisins : présentation `/slideshow`, source Remotion `/remotion-to-hyperframes`, Figma `/figma`.

## Principes

- `index.html` est la composition racine : elle déclare les variables de la vidéo et monte une scène par
  sous-composition de `compositions/`. Médias et polices vivent dans `assets/`.
- Nouveau projet : `npx hyperframes init <dir>`. Un site comme sujet : `npx hyperframes capture <url> --json`.
- Début d'une nouvelle vidéo : `npx hyperframes usage --json` donne l'usage restant du forfait (dire
  « inconnu » si la réponse l'est).
- Faire ce qui est demandé : ni voix off, ni sous-titres, ni nouveau format sans que la demande ou la
  source l'exige. Un film de plus de 15 s qui raconte quelque chose a de la musique et des sons sur ses
  actions visibles, sauf demande de silence (`references/sound.md`).
- Une vidéo neuve fait 1920x1080 à 30 i/s.
- Une question, une pause ou une idée vague appelle une réponse ou une proposition, pas une modification.
- Avant d'écrire à la main un effet, une transition, un style de sous-titres, un graphique ou une carte :
  chercher dans le registre (`registre.md`).
- Montrer le réel depuis sa source (écrans du produit, logo de la marque, images d'un lieu) ; ne dessiner
  que ce qui n'en a pas. Logos : jamais redessinés (`medias.md`).

## Contrat de rendu

`npx hyperframes check --json` signale la plupart des violations avec une ligne `Fix:`.

1. Tout élément temporisé porte `class="clip"`, `data-start` et `data-duration` (secondes) et s'affiche
   sur `[start, start + duration)` : l'état final se pose juste avant la fin. `data-track-index` n'est
   qu'une piste de l'aperçu ; l'ordre de peinture est le `z-index`.
2. La durée de la vidéo est le `data-duration` de la racine : le surplus est coupé, une fin anticipée
   garde la dernière image.
3. Chaque composition construit une timeline en pause et l'enregistre après ses tweens :
   `window.__timelines["<data-composition-id>"] = tl`.
4. Pas de `Date.now()`, de `Math.random()` sans graine, de requête réseau, de minuteur ni de
   `repeat: -1` : tout ce qui se voit dépend du temps de la timeline.
5. Ne jamais animer `display`, `visibility` ou `autoAlpha` sur un `.clip` : animer un enfant.
6. Pas de `transform` CSS sur un élément que GSAP transforme ; animer des transforms, pas
   `left`/`top`/`width`/`height`.
7. Ne jamais `play()`, `pause()` ni chercher dans un média. Une `<video>` garde son son avec
   `data-has-audio="true"`, sinon elle est `muted` ; musique, voix, son de remplacement et coupes en J/L
   sont un `<audio>` séparé.
8. Tout `<audio>` a un `id`, sinon il sort du mixage. Pas de `crossorigin` sur les médias. Temporiser la
   `<video>` ou son conteneur, jamais les deux.
9. Seules les polices fournies (`references/format.md`) se résolvent par leur nom ; toute autre famille
   demande un `@font-face` vers un fichier de `assets/fonts/`.
10. Chemins d'assets relatifs à la racine (`assets/...`), sous-compositions comprises.
11. Étalonnage, grain, flou et vignettes sur une prise passent par `npx hyperframes media-treatment`
    (`medias.md`), jamais par des filtres CSS.
12. Un fichier de scène met styles, balisage et scripts dans `<template>` et style sa racine en `#root`.
    Débordement ou chevauchement voulu : `data-layout-allow-overflow`, `data-layout-allow-overlap`.

## Rester modifiable

L'aperçu édite les balises écrites ; donc :

- une scène par sous-composition, des ids courts et lisibles ; la racine ne tient que les hôtes de scène,
  les médias et l'audio ;
- les éléments temporisés sont écrits dans le HTML, pas créés par script, chacun avec un `id` stable ;
- textes, couleurs de marque et médias échangeables sont des variables (`data-var-text`,
  `data-var-src`, `var(--id)`) ;
- une sorte de contenu par piste : `data-track-kind="graphics"` sur les hôtes de scène et de surcouche,
  `captions` sur l'unique hôte qui porte tous les groupes de sous-titres ;
- le contenu reste dans la zone d'action de 90 %, sous-titres et textes clés dans celle de 80 % ; l'aperçu
  trace les repères, ne jamais en ajouter.

## Boucle de travail

1. Projet existant : `npx hyperframes timeline --json` montre ce qui joue quand ; avant toute
   modification, `npx hyperframes history --since mine --who <vous>` montre ce que la personne a changé
   depuis votre dernier tour : s'appuyer dessus (`cli.md`). Si une commande dit `catch-up`, lancer
   `npx hyperframes catch-up [dir]` avant la modification suivante : ce qu'elle liste est le travail de la
   personne, pas une demande.
2. Film de plus de 15 s qui raconte quelque chose : lire le fichier de son type (tableau ci-dessous), puis
   `references/story.md` (trois scénarios qui sont trois films différents, en mots seulement ; la personne
   choisit, sauf demande du fichier ou « sans arrêt »), puis écrire `SPEC.md` (`references/spec.md`) :
   chaque adjectif en nombre, les défauts bannis par leur nom, les plans image par image.
3. Après la dernière modification : `npx hyperframes check --json` ; corriger toute erreur, peser tout
   avertissement. Un film : `npx hyperframes snapshot --review` puis `references/review.md`, qui finit
   par `REVIEW.md`. Une petite retouche : capturer ce qui a changé (`--at`, `--range`, `--composition`) et
   regarder avant de répondre.
4. Avant le rendu final d'une vidéo neuve, ouvrir l'aperçu (même en mode sans question) et dire que la
   personne peut y éditer ; si `preview` a écrit « Keep editing by chatting with Framey », ajouter que le
   bouton **Edit with Framey** ouvre l'appli. Après le rendu, relayer en ses mots la ligne Framey
   (proposer le `hyperframes open` indiqué ou le lien de téléchargement), sinon ne rien dire.
5. Rendre quand la personne approuve l'aperçu, demande le fichier ou demande « sans arrêt », après
   `check` et relecture ; sinon s'arrêter à l'aperçu et attendre.

## Que lire selon la demande

| Demande | Lire |
| --- | --- |
| Lancement, promo, fonctionnalité | `references/types/launch.md` |
| Explicatif, tutoriel | `references/types/explainer.md` |
| Clip musical | `references/types/music.md` |
| Graphique, chiffres | `references/types/data.md` |
| Clip vertical ou réseaux sociaux | `references/types/vertical.md` |
| 3D, simulation, génératif | `references/types/3d.md` |
| Personnage, mascotte, court récit | `references/types/character.md` |
| Lieu réel ou carte ; site, PR ou script ; typographie cinétique | `references/film.md` |
| Sous-titres ; cartes sur une tête qui parle | `references/captions.md`, `references/overlays.md` |
| Mouvement : eases, titres, coupes, plongées, vitesse, arrêts | `references/motion.md` |
| Scènes, attributs, médias, lint ; GSAP, Lottie, 3D, canvas | `references/format.md`, `references/runtimes.md` |
| Direction visuelle, cadres prêts à l'emploi | `references/look.md`, `assets/frame-presets/` |

Le dossier `scripts/` contient `locate.mjs` (repérer un élément dans une image, voir `references/film.md`), `bake-basemap.mjs` et le lanceur de plugin `plugin-cli.mjs`.
