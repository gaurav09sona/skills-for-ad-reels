# Sources, Version Boundaries, and Adaptation

## Upstream skill

- Repository: [aedev-tools/kling-4-prompting-skill](https://github.com/aedev-tools/kling-4-prompting-skill).
- Base commit: [f3808475a3293aa5885d53899b1ca99f41f530d7](https://github.com/aedev-tools/kling-4-prompting-skill/commit/f3808475a3293aa5885d53899b1ca99f41f530d7), dated 2026-10-16.
- Original author: Michael Nahmias / aedev-tools. This adaptation is distributed under Apache-2.0 ([LICENSE](../LICENSE)); the upstream MIT copyright and permission notice is retained in [NOTICE](../NOTICE).
- Base files: the upstream SKILL.md and references/examples.md, references/references-and-editing.md, references/shots-and-keyframes.md, and references/sources.md.

Inherited practices include concise treatment of simple requests, preservation of creative intent and exact dialogue, specific roles for each asset, targeted edit scope, shot continuity and timing checks, focused revisions after failures, and a copyable prompt as the primary output.

## Official Kling plugin

Kling AI's [video skill](https://github.com/klingai-tech/claude-plugin/blob/876af8f86a7c5e7d481f29fa7b7d6cff733c8917/skills/kling-ai-generate-video/SKILL.md) at revision `876af8f86a7c5e7d481f29fa7b7d6cff733c8917` documents **Kling 4.5 Preview**, 4.0 and 4.0 Flash. The following references from the same revision inform this writer.

- [Model routing](https://github.com/klingai-tech/claude-plugin/blob/876af8f86a7c5e7d481f29fa7b7d6cff733c8917/skills/kling-ai-generate-video/references/model-routing.md) and [model parameters](https://github.com/klingai-tech/claude-plugin/blob/876af8f86a7c5e7d481f29fa7b7d6cff733c8917/skills/kling-ai/references/model-parameters.md) cover variant choice, frame roles, duration, output settings, membership, draft upgrades and edit eligibility.
- [Motion and shots](https://github.com/klingai-tech/claude-plugin/blob/876af8f86a7c5e7d481f29fa7b7d6cff733c8917/skills/kling-ai-generate-video/references/motion-and-shots.md) and [scene patterns](https://github.com/klingai-tech/claude-plugin/blob/876af8f86a7c5e7d481f29fa7b7d6cff733c8917/skills/kling-ai-generate-video/references/scene-patterns.md) inform focused revisions, camera direction, hand contact, shot continuity and product demonstrations.

This writer uses the plugin's guidance for planning only. It neither requires the plugin nor performs account, upload, billing or generation operations. Keep the plugin and web guide distinct. For example, the plugin documents Flash opening images and a 3-second minimum where the earlier web FAQ gives only partial limits. The web guide's 4K option and image labels do not establish plugin support.

## Official Kling 4.0 web guide

[Kling 4.0 User Guide](https://kling.ai/quickstart/kling-4-model-user-guide). The page was dated 2026-10-26 when last checked on 2026-10-28. The capability summaries below describe the documented launch specifications, subject to the actual product interface; embedded examples are not generation-test evidence.

| Official section | Used for |
| --- | --- |
| 1.1 Key Upgrades at a Glance | Coming-soon status of HDR and video extension |
| 1.2 Core Capabilities and Specifications | Output boundaries, audio, languages, and token ceiling |
| 2.1 Choose a Creation Mode | Separate Omni and Keyframes entry points, their supported uploads, and no combination in one task |
| 2.2 Write Effective Prompts | Concrete visual descriptions; explicit exclusion of unwanted subtitles and background music |
| 3.1 Omni Reference — Input Limits and Parameters | Category, combined-asset, and shared-video quotas; duration, resolution, and aspect ratio |
| 3.1 Omni Reference Usage Guide / Prompt Structure | Upload-ordered @Image/@Video IDs, asset roles, scene, progression, and audio |
| 3.1 Video Editing / Creative Recreation | "Edit @Video1", @Element1, change targets, and preservation scope |
| 3.1 Audio and Languages / Text Generation | Speaker-linked dialogue, language, voice, subtitles, and visual copy |
| 3.2 Keyframes | First, last, start-and-last, and middle-frame formats; image limits; first-keyframe aspect ratio |
| FAQ | Flash boundaries, voice-only audio input, and default audio/storyboard behavior |

## Conflicts inside the guide

- 10-bit HDR is marked coming soon in the 1.1 overview but listed without that note in the 1.2 specifications. Treat current availability as unresolved until confirmed in the actual interface.
- Video extension is marked coming soon. Do not treat the two-minute extension description as a currently supported single-generation duration.
- Section 3.2 says the Keyframes entry does not support reference-asset uploads, and 2.1 lists its uploads as images only, yet the 3.2 first-frame example pairs @Image1 with @Video1 as a camera, motion, timing, and cut reference. Do not infer from that example that the Keyframes entry accepts video.
- Section 2.1 says keyframe-to-video is also available through Omni, but the first-, last-, and middle-frame prompt formats appear only under 3.2, and only the Keyframes entry is described as giving pixel-level keyframe consistency. Treat using those formats in Omni as an unverified adaptation.
- Asset labels vary: the usage guide specifies upload-ordered @Image1 and @Video1, while expanded examples also write "@Video 1", "Reference Image 1", or "Image 1", and the middle-frame example cites "Image Node_23". Use the compact @ form unless the interface shows otherwise.
- The guide recommends fewer negative instructions while some examples contain long prohibition lists. Prefer concrete positive direction, retaining necessary exclusions and the user's explicit constraints.
- Some examples contradict themselves: the interpreter example forbids a map close-up in its timeline but requests one in its camera section, and the street-escape example asks for 20 seconds while timing its action to 30 seconds. Do not copy entire examples as normative rules; resolve camera, cut, and timing conflicts for the actual request.

## Adaptation choices

This derivative adds explicit input-limit tables and over-limit examples, verified upload-ID handling, multi-view sheet handling, dialogue and subtitle guidance, English examples, and Codex interface metadata. These are workflow choices, not measured performance findings.

All skill instructions and references are written in English, and the final copyable video prompt uses English direction regardless of the conversation language. Exact dialogue, subtitles, signs, labels, names, and other intentional visual copy retain their requested content language. Explanations outside the prompt may follow the conversation language. The English-output convention is a library convention, not a claim that Kling only accepts English or that English is proven superior.

Apply each specification only to its documented model and interface. For questions about current availability, check the relevant official section and actual interface/provider documentation, distinguish dates, and disclose when only the pinned specification is available.
