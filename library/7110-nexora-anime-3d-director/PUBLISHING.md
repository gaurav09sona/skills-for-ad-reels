# GitHub publishing workflow

This repository is structured so that the default branch is the current source and the GitHub Release marked **Latest** is the primary user download. Publish only the ready-to-upload Claude Skill ZIP as the release asset; do not attach the historical full-source archive as the main download.

## Repository metadata

**Repository name:** `claude-ai-connector-skill`

**Description:** `Latest-first Claude Skill for anime-style 3D animation production, project intake, dialogue, lip-sync, choreography, camera, audio, and quality control.`

**Suggested topics:** `claude`, `claude-skill`, `ai-agent`, `animation`, `anime`, `3d-animation`, `lip-sync`, `creative-tools`

## One-command publish

From the extracted repository folder:

```bash
chmod +x scripts/publish-github.sh
./scripts/publish-github.sh
```

Optional arguments:

```bash
./scripts/publish-github.sh OWNER/REPOSITORY public
./scripts/publish-github.sh OWNER/REPOSITORY private
```

The script uses GitHub CLI (`gh`) and Git. It checks authentication, initializes/uses the `main` branch, commits the repository, creates the remote repository when necessary, pushes the branch, sets repository metadata/topics, and creates or updates the versioned release with the latest marker.

If the target repository already has commits on GitHub that are not present locally, the script stops rather than force-pushing or overwriting that history. Use a new empty repository, or reconcile the histories manually first.

## Updating for a future release

1. Update `VERSION` and the release version in `SKILL.md` / changelog as appropriate.
2. Build a Claude Skill ZIP whose root contains `SKILL.md`.
3. Replace `release-assets/NEXORA-Claude-Skill-latest.zip` with that new Skill ZIP.
4. Regenerate its checksum:

   ```bash
   sha256sum release-assets/NEXORA-Claude-Skill-latest.zip > release-assets/NEXORA-Claude-Skill-latest.zip.sha256
   ```

5. Update `RELEASE_NOTES.md` with the new version and honest validation status.
6. Commit and push the changed source, then run the publisher with the new version tag. Before publishing, update the release tag/title constants near the top of `scripts/publish-github.sh`.

The permanent user download link remains:

`https://github.com/OWNER/claude-ai-connector-skill/releases/latest/download/NEXORA-Claude-Skill-latest.zip`

The `latest` marker is explicitly set with GitHub CLI's `gh release create --latest` / `gh release edit --latest` option.
