---
name: video-pro
description: Produire une vidéo marketing SOLID de qualité pro avec Remotion (motion design aux couleurs de la marque), à partir d'un brief et de vidéos de référence analysées dans references/.
---

# Vidéo pro SOLID (Remotion)

Pour la technique Remotion (animations, transitions, sous-titres, audio, rendu), charger le skill `remotion-best-practices`. Ce skill-ci fixe **le style SOLID** et **la méthode**.

## Avant de produire
1. Lire `docs/charte.md` (couleurs, logo, slogan, promesses à valider) et `docs/solid-vision.md`.
2. Lire les fiches de style dans `references/` : la vidéo doit reprendre le rythme et les procédés de la référence choisie, jamais ses textes, sa musique ou ses images.
3. Pour des scènes filmées ou générées, partir du skill `scenes-realistes`.
4. Écrire d'abord `contenus/<segment>/<canal>/<AAAA-MM-JJ>-<slug>/storyboard.md` (scènes, durées, texte à l'écran, mouvement, son) et le faire valider par Toavina. **Ne pas rendre de vidéo sans validation.**

## Analyser une vidéo de référence
Pour chaque lien ou fichier fourni, créer `references/<slug>.md` :
- source (lien), format, durée ;
- découpage en plans : `ffmpeg -i ref.mp4 -vf "select='gt(scene,0.3)',showinfo" -f null - 2>&1 | grep pts_time` ;
- planche d'images : `ffmpeg -i ref.mp4 -vf "fps=1,scale=270:-1,tile=6x5" planche.png` ;
- rythme (durée moyenne d'un plan), accroche des 3 premières secondes, typographie, transitions, place du texte, musique/voix, appel à l'action ;
- ce qu'on reprend pour SOLID et ce qu'on laisse.
Les vidéos de référence elles-mêmes ne vont pas dans git (droits d'auteur) : seulement la fiche et la planche.

## Style de mouvement SOLID
- **Calme et solide** : `spring({ damping: 200 })` pour les entrées, pas de rebond sauf sur le logo (`damping: 14`).
- Entrées courtes (≈ 12 images à 30 fps), décalage de 8 à 12 images entre titre et sous-titre.
- Transitions : fondu ou glissement de 8 à 12 images. Pas d'effets gadgets (zoom tournant, glitch).
- Un seul message par scène, 2 à 4 s par scène, accroche lisible en moins de 2 s.
- Fonds : clair `#F7F9F4` par défaut, vert `#3BB352` pour la solution, marine `#15334D` pour le contraste. Logo couleur uniquement sur fond clair (sinon `logo-fond-sombre.png`).
- Texte en Inter (local, `assets/polices`), gras 800 pour les titres, marges de 8 % de la largeur. Prévoir la zone sûre TikTok/Reels : rien d'important dans les 15 % du bas ni les 10 % du haut.
- Fin : logo + « Gérez. Vendez. Suivez. » + appel à l'action.

## Styles disponibles
- **Trait + aplats pastel** (style de référence, voir `references/mcb-juice.md`) : `video/src/crayon/style-trait.tsx` (Fond, Titre, Bulle, StyloTrace, Craie, Manuscrit), `personnage.ts` (poses : bras, pointe, hanches, tient, salue), `Dessin mode="aplat"`. Exemple complet : `TraitBoutiques.tsx`.
- **Crayon de couleur** (hachures sur papier) : `Dessin mode="hachure"` + `Papier`. Exemple : `CrayonBoutiques.tsx`.
- Décors prêts dans `dessins.tsx` : épicerie, poissonnerie, quincaillerie, cahier, patron. Écrans SOLID dans `ecrans.tsx`.

## Projet Remotion (`video/`)
- `src/theme.ts` : couleurs, logos, formats (vertical, carré, paysage).
- `src/SolidVideo.tsx` : modèle générique (scènes texte + fin logo), props validées par zod.
- `src/scenes/` : scènes réutilisables. Ajouter ici les nouvelles scènes (capture d'écran animée, chiffres, liste à cocher…).
- Les assets viennent de `../assets` (`staticFile("logos/logo.png")`).

Commandes (dans `video/`) :
```bash
npm i                        # une fois
npm run studio               # aperçu interactif
npx remotion render src/index.ts Solid-vertical ../rendus/<slug>.mp4 --props=<props.json>
```
Dans le cloud Claude, ajouter `--browser-executable=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell` (le téléchargement de Chrome par Remotion y est bloqué).

## Licence
Remotion est gratuit pour un particulier ou une entreprise de 3 personnes maximum. Au-delà, une licence entreprise est nécessaire (voir le skill `remotion-best-practices` > licence).
