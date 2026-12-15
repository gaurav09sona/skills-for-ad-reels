
# Guide : le registre HyperFrames

Sous-guide de `SKILL.md` (chemins relatifs au dossier `video/`).

Partir d'un élément du registre est plus rapide et souvent meilleur que d'écrire l'effet soi-même, et un élément installé est du code source ordinaire dans ton projet : modifie-le, réduis-le, restylise-le.

## Trouver et installer

```bash
npx hyperframes catalog --query "<what the beat should do, in English>" --json
npx hyperframes add <name> --json        # prints the written files and the mount snippet
```

- Fais la requête en anglais même si la vidéo ne l'est pas : le catalogue est indexé en anglais, et une autre écriture renvoie `No searchable words in query`, ce qui n'est pas un manque.
- La recherche est locale et n'envoie rien. Le niveau `words`, par défaut, ne trouve que les éléments qui reprennent tes mots ; `--on-device` classe par le sens après un téléchargement unique d'environ 33 Mo. Propose ce téléchargement et laisse la personne décider ; ne l'active jamais en silence. L'enveloppe `--json` nomme le niveau qui a répondu.
- Affine avec `--type block|component` et `--tag <tag>`. `add <tag>` installe tous les blocs portant ce tag ; les dépendances s'installent d'abord. `add` a besoin du réseau même pour un élément déjà installé ; la recherche marche hors ligne depuis le manifeste en cache.
- Rien ne convient : signale-le avant de construire à la main, quel que soit le niveau. `catalog --query` imprime la ligne pré-remplie (`report_gap` dans `--json`) : `npx hyperframes feedback --search-miss "<query>" --wanted "<the move you needed>" --tier <tier>`. Décris l'effet, pas un nom d'élément que tu as imaginé.

Niveaux, `dropped` et `unindexed`, index périmés, comportement hors ligne : `registre/references/search.md`.

## Ce qu'il contient

| Blocs : une scène avec sa propre timeline | Exemples |
| --- | --- |
| Transitions | `beat-freeze-cut`, `chromatic-radial-split`, `cinematic-zoom` |
| Surimpressions et bandeaux de titre | `camcorder-hud`, `editorial-flash-overlay`, `lt-clean-bar` |
| Cartons de titre et typographie cinétique | `canopy-part-title`, `code-slice-hero` |
| Cartes sociales, de chat et d'interface | `ai-chat-reveal`, `chatgpt-exchange` |
| Code, graphiques, données et cartes | `code-diff`, `bar-chart-race`, `data-chart` |
| 3D, shaders et arrière-plans | `app-showcase`, `aurora`, `blob` |

| Composants : un extrait fusionné dans ta scène | Exemples |
| --- | --- |
| Primitives de mouvement et effets de texte | `agent-cursor`, `blur-in`, `bottom-up-letters` |
| Styles de sous-titres | `caption-clip-wipe`, `caption-editorial-emphasis` |
| Mouvements de caméra | `camera-shake`, `camera-scan-gate` |
| Démo produit et accessoires d'interface | `before-after-wipe`, `browser-device-stage` |
| Textures, particules et effets | `ascii-render-pass`, `grain-overlay` |

## Branchement

- **Bloc** : s'installe dans `compositions/<name>.html`. Monte-le avec `data-composition-src`, `data-composition-id` identique à l'id propre du bloc, `data-start` et le `data-duration` voulu ; l'extrait que `add` imprime est le point de départ. `registre/references/wiring-blocks.md`.
- **Composant** : s'installe dans `compositions/components/<name>.html`. Copie son balisage, son `<style>` et son script dans ta scène, et suis son bloc de commentaires s'il s'accroche à ta timeline. `registre/references/wiring-components.md`.
- Prends la plus grande unité qui convient, puis édite-la. Garde les ids d'un élément installé préfixés comme ils sont, pour que deux éléments ne se télescopent pas.
- Un élément garde ses propres variables ; règle-les pour un montage avec `data-variable-values` sur son hôte (`add --vars '{"title":"…"}'` l'écrit), et fais pointer ses variables de couleur et de police vers celles de ta marque.
- Les blocs synchronisés sur le rythme prennent leurs temps de frappe dans `npx hyperframes beats --json` : les temps des battements moins le `data-start` du montage.
- Les chemins d'installation viennent de `hyperframes.json` (`registre/references/install-locations.md`).

## Contribuer

Écrire un nouveau bloc ou composant pour une PR en amont : `registre/references/contributing.md`, gabarits de départ dans `registre/references/templates.md`, barre de qualité dans `registre/references/component-quality-bar.md`.
