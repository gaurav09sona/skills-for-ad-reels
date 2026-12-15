# Third-Party Sources Registry

This file is the human-readable companion to
[`sources/third-party-providers.yaml`](sources/third-party-providers.yaml). It
lists every third-party repository reviewed for this project, its license
status, a one-line original summary, and whether it is safe to reference by
link or must not be copied.

All entries were reviewed on **2026-08-19**. License status comes from the
GitHub API (SPDX id) or the repo's own README badge when the API reports
`None` / `NOASSERTION`.

## Policy summary

- **Reference by link is always safe.** Linking to a public repository is not
  redistribution.
- **Copying is only safe from MIT-licensed repos, and even then only with
  attribution and only when the copied material is actually needed.** This
  project's policy is to write original content and copy nothing.
- **Never copy from no-license repos** (no permission granted), **AGPL repos**
  (would force AGPL on this project), or **CC BY 4.0 prompt collections**
  (prompt texts there are community-collected with unclear provenance).
- **Never present any third-party marketing claim as an official capability.**
  The exact claims to avoid are listed per repo below and in the YAML registry.

## Repositories reviewed

| Repo | License | Safe to reference by link | Safe to copy from | One-line summary |
|---|---|---|---|---|
| [SamurAIGPT/Seedance-2.5-API](https://github.com/SamurAIGPT/Seedance-2.5-API) | MIT | Yes | Yes (with attribution), but not needed | Python wrapper for a third-party Seedance 2.5 API reseller (MuAPI) with T2V/I2V/keyframe/Omni/Edit/Extend routes and resolution tiers. |
| [dexhunter/seedance2-skill](https://github.com/dexhunter/seedance2-skill) | MIT | Yes | Yes (with attribution), but not needed | Agent skill for writing Seedance 2.0 prompts, covering @ reference syntax, camera language and prompt structure. |
| [songguoxs/seedance-prompt-skill](https://github.com/songguoxs/seedance-prompt-skill) | **No license** | Yes | **No** | Claude Code skill that turns ideas into production-ready Chinese Seedance 2.0 prompts with ten "core capabilities". |
| [ZeroLu/awesome-seedance](https://github.com/ZeroLu/awesome-seedance) | MIT | Yes | Yes (with attribution), but prompt texts are community-sourced | Curated collection of Seedance 2.0 prompts and resources sourced from X/WeChat and "top prompt engineers". |
| [Emily2040/seedance-2.0](https://github.com/Emily2040/seedance-2.0) | MIT | Yes | Yes (with attribution), but not needed | "Skill OS" for Seedance 2.0 that reads a scene before writing prompts, with a directing engine and 33 worked derivations. |
| [MemeCalculate/moyin-creator](https://github.com/MemeCalculate/moyin-creator) | **AGPL-3.0** | Yes | **No** | Chinese AI film production tool (魔因漫创) covering script-to-video batch workflows with Seedance 2.0 support. |
| [liangdabiao/Seedance2-Storyboard-Generator](https://github.com/liangdabiao/Seedance2-Storyboard-Generator) | **No license** | Yes | **No** | Storyboard skill that converts novels/stories into multi-episode Seedance 2.0 video series with four-act scripts. |
| [YouMind-OpenLab/awesome-seedance-2-prompts](https://github.com/YouMind-OpenLab/awesome-seedance-2-prompts) | CC BY 4.0 (badge); GitHub API reports NOASSERTION | Yes | **No** (prompt texts are community-collected) | Large community prompt collection for Seedance 2.0 with a web gallery and multi-language READMEs. |

## Per-repo notes

### SamurAIGPT/Seedance-2.5-API (MIT)
A Python wrapper for **MuAPI**, a third-party reseller of Seedance 2.5 API
access. Its README claims "72 early-access routes", "native 4K", "30 images /
10 videos / 10 audio" Omni references, "Intl and Spicy" variants, and lists
prices and endpoints. Its own README admits the 1080p/4K routes are **upscaled
from a 720p base render**. None of these are ByteDance official facts. Useful
as a pointer to what third-party wrappers exist; nothing to copy.

### dexhunter/seedance2-skill (MIT)
A clean, MIT-licensed skill for **Seedance 2.0** (not 2.5) prompt writing. It
cites official ByteDance lark wiki docs as its sources. Its technique notes
(@ reference syntax, camera language) are community interpretation. Safe to
reference; no need to copy.

### songguoxs/seedance-prompt-skill (No license)
**No license file detected.** The README claims "Ten Core Prompt Generation
Capabilities", "Multi-Segment Stitching" for videos longer than 15 seconds,
"Voice cloning", "Music Beat Sync" and a "4K medical CGI" example. These are
community claims. Because there is no license, **nothing may be copied** from
this repo.

### ZeroLu/awesome-seedance (MIT)
MIT-licensed, but the prompt texts inside are **sourced from X (Twitter) and
WeChat** with unclear provenance. The repo itself is safe to link; the prompt
texts must not be copied into this project.

### Emily2040/seedance-2.0 (MIT)
A polished MIT-licensed "Skill OS" for **Seedance 2.0**. Its methodology
("Director's Read", directing engine) is original community work. It also
lists third-party hosting surfaces (Volcengine Ark, BytePlus ModelArk, Runway,
fal) that must not be presented as official ByteDance surfaces. Safe to
reference; no need to copy.

### MemeCalculate/moyin-creator (AGPL-3.0)
**AGPL-3.0.** Any code derived from this repo must be AGPL-licensed, which
would be incompatible with this project's MIT code license. **Do not copy any
code from this repo.** Its README claims "production-grade" script-to-film
batch workflows and a "prompt <= 5000 characters" constraint that is its own
number, not official.

### liangdabiao/Seedance2-Storyboard-Generator (No license)
**No license file detected**; the README states the content is "for learning
and reference only". **Nothing may be copied.** It also redistributes a copy
of the official Seedance 2.0 manual (docx) — that redistribution is the repo's
own concern and is not endorsed here.

### YouMind-OpenLab/awesome-seedance-2-prompts (CC BY 4.0 badge / NOASSERTION)
The README badge claims CC BY 4.0, but the GitHub API reports `NOASSERTION`
(custom license text not auto-detected). The repo itself states all prompts
are "collected from the community for educational purposes". **Do not copy
prompt texts** from this repo; linking is fine. Its self-reported counts are
inconsistent ("2000+" in the description vs "6062" in the README stats).

## Bottom line

- Reference-by-link: all 8 repos are safe to link.
- Copy: only the MIT repos are legally copyable, and this project's policy is
  to write original content instead. The no-license repos (songguoxs,
  liangdabiao) and the AGPL repo (MemeCalculate) must never be copied from.
- Claims: every marketing claim listed in
  `sources/third-party-providers.yaml` must never appear in this project's
  official capability files.