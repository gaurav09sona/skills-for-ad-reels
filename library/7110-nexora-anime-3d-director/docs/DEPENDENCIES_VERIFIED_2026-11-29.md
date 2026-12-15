# Dependency verification — checked 2026-11-29

The following stable versions were checked against official release pages or package registries on 2026-11-29. Alpha/pre-release versions are not used by this runtime.

| Component | Pinned/selected version | Verification |
|---|---:|---|
| Three.js | `0.187.0` (r187) | Official Three.js releases show r187 as Latest. |
| `@pixiv/three-vrm` | `3.6.0` | npm package page identifies 3.6.0 as latest. |
| `@pixiv/three-vrm-animation` | `3.6.0` | npm package page identifies 3.6.0 as latest. |
| Playwright | `1.65.1` | npm package page identifies 1.65.1 as latest stable; 1.66 alpha is not selected. |
| Rhubarb Lip Sync | `1.14.0` | Official GitHub releases identify 1.14.0 as latest. |
| Whisper | latest `openai-whisper` package | Upstream OpenAI README documents `pip install -U openai-whisper`; version is not hard-pinned because the upstream project publishes through pip/GitHub. |
| OpenAI Images | `gpt-image-2.6-flare` default | Current official API reference lists this as a supported model. |
| Runway API version header | `2024-11-06` | Runway API reference requires this exact `X-Runway-Version` header for the current API. |

## Official references

- Three.js releases: https://github.com/mrdoob/three.js/releases
- Three-VRM npm package: https://www.npmjs.com/package/@pixiv/three-vrm
- Three-VRM Animation npm package: https://www.npmjs.com/package/@pixiv/three-vrm-animation
- Playwright npm package: https://www.npmjs.com/package/playwright
- Rhubarb releases: https://github.com/DanielSWolf/rhubarb-lip-sync/releases
- OpenAI Whisper upstream install: https://github.com/openai/whisper#setup
- OpenAI Image generation API: https://developers.openai.com/api/reference/resources/images/methods/generate
- Runway API reference: https://docs.dev.runwayml.com/api/

## Compatibility caveat

Latest package versions are not automatically guaranteed to work together on every OS/browser/GPU. The package versions are pinned exactly in `package.json`; the complete browser-based render still needs an install and runtime test on the target machine. `npm install` could not complete in the current build environment because registry access timed out. The package set is therefore current by registry verification, but the full installed renderer is not certified by this build.
