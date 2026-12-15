---
name: davinci
description: Use when controlling DaVinci Resolve from Claude Code — importing media, timelines, render jobs, media pool, switching pages — including when mcp__davinci-resolve__* tools are unavailable, disconnected, or return "Could not connect" errors
---

# Piloter DaVinci Resolve (station PEF)

Serveur MCP : `samuelgursky/davinci-resolve-mcp` (patché localement) dans
`F:\Projects\davinci-resolve-mcp`. Resolve Studio 21 installé sur **D:**.

## Démarche

1. **Outils MCP `mcp__davinci-resolve__*` connectés ?** → les utiliser directement.
   Préférer les variantes `safe_*` / `probe_*` / `dry_run` quand elles existent.
2. **Sinon** (outils absents de la session, déconnectés, ou erreur de connexion —
   si `mcp__davinci-resolve__*` n'apparaît pas, passer directement au stdio sans chercher plus) → **driver stdio** :
   importer `ResolveMCP` depuis `F:\Projects\DaVinciStudioPilot\tests\resolve_driver.py`
   (gère handshake, env et lecture des réponses). Exécuter avec le venv du serveur :
   ```powershell
   $env:PYTHONUTF8='1'; F:\Projects\davinci-resolve-mcp\venv\Scripts\python.exe <script>.py
   ```
3. Resolve doit tourner (process `Resolve`) ; sinon le serveur le lance depuis D: (≤ 60 s).

## Catalogue d'outils (compound, 34)

Source de vérité = docstrings dans `F:\Projects\davinci-resolve-mcp\src\server.py` :
`grep "^def <outil>(action"` puis lire le docstring (liste complète des actions).

| Outil | Usages fréquents |
|-------|------------------|
| `resolve_control` | `get_version`, `open_page` (media/edit/color/deliver…), `save_state`/`restore_state` |
| `project_manager` | `get_current`, ouvrir/lister les projets |
| `media_pool` | `safe_import_media(paths, target_folder?, dry_run?)`, `add_subfolder`, `create_timeline`, `create_timeline_from_clips`, `append_to_timeline`, `delete_timelines` (CATASTROPHIQUE) |
| `folder` | `get_clips(path)`, `get_subfolders` — path style `"Master/Intros PCG"` |
| `timeline` | `list`, `get_current`, pistes, clips, marqueurs |
| `render` | `list_presets`, `probe_render_settings`, `prepare_render_job`, `start` |

## Ontologie & commandes (objectif : pilotage complet de Resolve)

Architecture : **ce skill = hub de référence** ; **chaque opération = 1 commande slash légère**
dans `~/.claude/commands/davinci-*.md` (copie versionnée dans `commands/` du repo).
Carte complète des opérations et de leur statut : `F:\Projects\DaVinciStudioPilot\ONTOLOGY.md`.

**Convention permanente (PEF)** : chaque fois qu'on utilise une opération Resolve pour la
première fois (« nouveau projet », « sauver », « importer », …), créer son nœud d'ontologie :
1. une commande `~/.claude/commands/davinci-<op>.md` (déclencheur),
2. un script de test validé en vrai dans `tests/`,
3. une ligne mise à jour dans `ONTOLOGY.md` + `tests/README.md`,
4. commit + push.

Commandes existantes : `/davinci-new-project`, `/davinci-save`.

## Conventions

- **Tout nouveau script/test → `F:\Projects\DaVinciStudioPilot\tests\`**, puis commit + push
  (repo GitHub privé `zepef/DaVinciStudioPilot`). Ne pas jeter les scripts utiles.
- Lecture seule par défaut. Actions destructives (`delete_*`, ripple) : confirmer
  avec l'utilisateur d'abord ; utiliser `dry_run` quand disponible.
- Mettre à jour `tests/README.md` et `ONTOLOGY.md` à chaque nouveau nœud.

## Gotchas (vérifiés)

| Symptôme | Cause / remède |
|----------|----------------|
| Exit code 5, **aucun traceback** à l'import | Hôte Python ≠ 3.12 : `fusionscript.dll` charge un `python312.dll` étranger (Anaconda via PATH) → access violation. Toujours utiliser le venv 3.12 du serveur. |
| `DLL load failed… introuvable` au démarrage serveur | `server.py` écrasait `RESOLVE_SCRIPT_LIB` (chemin C: codé en dur) — **patché localement** ; un `git pull` du repo serveur peut réintroduire le bug. |
| `claude mcp list` → ✓ Connected mais outils en échec | ✓ Connected = le process démarre, pas la connexion à Resolve. Valider par `resolve_control(get_version)`. |
| Réponses manquantes en stdio | Le serveur abandonne les requêtes en attente à l'EOF : lire chaque réponse avant l'appel suivant (le driver le fait). |
| Crash emojis console | Lancer avec `PYTHONUTF8=1`. |
| Diagnostic crash DLL silencieux | Journal Windows Application, Id 1000 → nomme le module fautif. |
