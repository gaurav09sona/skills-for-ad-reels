# Manim Docker reference

Verified on April 6, 2026 against the official stable Docker page:

- <https://docs.manim.community/en/stable/installation/docker.html>

## Upstream facts

- Manim Community maintains an official Docker image: `manimcommunity/manim`.
- The stable docs say the image supports `latest`, `stable`, and pinned release tags like `v0.20.1`.
- The docs also note that `-p` and `-f` are not supported inside the container.
- The official image ships with a minimal TeX Live installation.

## Local policy for this plugin

- Prefer a pinned image tag for deterministic behavior.
- Mount only the user's Manim project directory into the container.
- Keep output files on the mounted project directory so renders remain visible in the host workspace.
- On Linux, use the host UID and GID when running the container to avoid root-owned outputs.

## Local commands

Render with the pinned official image:

```bash
/absolute/path/to/plugins/manim/scripts/render_manim_docker.sh \
  --project-dir /path/to/workspace/manim \
  --scene-file /path/to/workspace/manim/scenes/example.py \
  --scene-name ExampleScene \
  --quality low
```

Pull the image first:

```bash
/absolute/path/to/plugins/manim/scripts/render_manim_docker.sh \
  --pull \
  --project-dir /path/to/workspace/manim \
  --scene-file /path/to/workspace/manim/scenes/example.py \
  --scene-name ExampleScene
```

## Devcontainer

This repo also includes a root `.devcontainer/devcontainer.json` that uses the plugin's pinned Dockerfile. That path is intended for developing this plugin repo itself inside the same isolated Manim environment.
