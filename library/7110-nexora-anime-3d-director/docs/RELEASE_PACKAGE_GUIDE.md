# NEXORA release package guide — v1.9.0

Two ZIPs are created from the same audited source tree.

1. `NEXORA-Claude-Skill-v1.9.0.zip` is the small, upload-ready single Skill. The top-level `SKILL.md` is the Claude entry point. It excludes old release archives, reference uploads, intermediate drafts and demo media.
2. `NEXORA-Complete-Source-Archive-v1.9.0.zip` is the preservation archive. It includes all active source/docs, legacy TypeScript foundation, earlier release ZIPs, original user reference archive + provenance, partial intermediate workspace snapshots, design boards and prior demo output.

Both archives include a `RELEASE_FILE_MANIFEST.json` listing every package entry except the manifest itself, with path, byte length and SHA-256. A separate `.sha256` sidecar verifies the entire ZIP download.

Neither archive contains API keys, `.env`, `node_modules`, `.venv`, downloaded model weights or installed applications. Those are external runtime dependencies, intentionally not vendored.
