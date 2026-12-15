# NEXORA source file inventory — v1.9.0

This release has two editions: a lean upload-ready single Skill ZIP and a Full Source Archive. The Full Source Archive is the preservation copy and includes the complete active source, legacy TypeScript foundation, all released historical ZIPs, original user reference files, intermediate workspace snapshots and design/demo artifacts.

| Path | Contents |
|---|---|
| `SKILL.md` | Upload-ready root Skill entry |
| `skills/` | Specialist director, audio and motion instructions |
| `scripts/` | Python production, analysis, ASR, lip-sync, motion capture, API adapters, rendering and QA |
| `scripts/providers/` | Runway and OpenAI Images API adapters |
| `web/` | Three.js scene, camera, action/motion and phoneme-viseme runtime |
| `configs/` | Default audio/motion parameters |
| `examples/` | Prompt, sample motion plans, combat plan, dialogue SRT, viseme map |
| `docs/` | Architecture, contracts, integrations, QA, capabilities, release audit and dependency notes |
| `models/voices/` | Empty destination for optional user-installed voice models; model weights are not bundled |
| `archive/legacy-typescript-foundation/` | Original v1.0/v1.1 TypeScript and animatic source, clearly marked legacy |
| `archive/historical-releases/` | All previous distributed NEXORA release ZIPs, byte-for-byte |
| `archive/original-reference-inputs/` | Original user reference archive and provenance hashes |
| `archive/intermediate-workspaces/` | Available intermediate README/SKILL/preview snapshots; not full source releases |
| `archive/design-previews/` | Concept boards generated during the design process |
| `archive/demo-artifacts/` | Historical demo MP4/WAV from earlier build, clearly identified as non-final 3D |
| `CHANGELOG.md` | Release history |
| `THIRD_PARTY_NOTICES.md` | Attribution and licensing boundaries |
| `RELEASE_FILE_MANIFEST.json` | SHA-256 and byte size for every package file except the manifest itself |

The Full Source Archive preserves source and reference history, but intentionally does not bundle external runtimes or user credentials: `node_modules`, `.venv`, Whisper/Rhubarb/MediaPipe/Piper model weights, browser caches, large model files, private API keys, `.env` files and generated current render output are excluded. The upload-ready Skill edition excludes historical ZIPs, user source media, intermediate snapshots and visual/demo archives to keep the Claude upload smaller.
