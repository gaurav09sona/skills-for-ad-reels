---
name: motu-patlu-reel-producer
description: >-
  Use this skill FIRST whenever the user shares a new Motu Patlu Telugu comedy
  reel idea or asks to write a script, create new characters/Motu costume
  variants into characters/, generate ordered 15-second clips via Google Flow
  (Nano Banana 2.1 + Omni 1.2 Flash using Flow credits by default — zero API
  credits unless explicitly requested), run multimodal user-perspective video QA
  (including 4fps closed-mouth listener checks, 8fps full-prop physics checks,
  and syllable-by-syllable Telugu audio audits on every version), or assemble a
  100% clean 3D animated Motu Patlu Telugu comedy short (15s, ~20–30s, or
  ~45–60s) with strictly ZERO live-action meme cutaways.
---

# Motu Patlu Reel Producer Skill

This workspace skill activates the full **✦ మోటూ పట్లూ కామెడీ (M_P)** autonomous production pipeline for 100% clean 3D animated vertical Telugu comedy reels (`15s` / `~20–30s` / `~45–60s`).

## Mandatory Entry Action
Before writing a script, creating characters, generating clips, or editing video:

1. **Read the Master Skill File FIRST:**
   - [Skills.md](file:///C:/Users/akhil/Documents/M_P/Skills.md)
2. **Then load companion guides at their designated stages:**
   - [MASTER_SCRIPT_STANDARD.md](file:///C:/Users/akhil/Documents/M_P/MASTER_SCRIPT_STANDARD.md) — Isolated episode folder layout, 3 flexible Reel Tiers (`15s` / `20–29s` / `42–59.5s`), 3 Comedy Archetypes (A/B/C), 12 writing laws (authentic Andhra/Telangana Telugu & Tenglish slang, family-safe roasts, ZERO live-action meme cutaways, `14.0s` finish buffer) & copy-paste `script.md` template.
   - [MP_EP2_PRODUCTION_BLUEPRINT.md](file:///C:/Users/akhil/Documents/M_P/MP_EP2_PRODUCTION_BLUEPRINT.md) — Frame-by-frame comedy pacing, authentic Telugu slang cadence, 3D Indian Pixar/cartoon character bible, `180°` vertical framing, minimalist comic stings, top-left `✦ మోటూ పట్లూ కామెడీ` brand pill, gold-highlighted Telugu subtitles & 6 reference QA guardrails.
   - [GOOGLE_FLOW_INSTRUCTIONS.md](file:///C:/Users/akhil/Documents/M_P/GOOGLE_FLOW_INSTRUCTIONS.md) — Autonomous Google Flow Web UI (`flow.google.com`, Flow credits primary, reusing `MP Master Cast Vault` + clean `Start generation` execution; `generate_omni_clip.py` opt-in only), strict Story-Accurate Ingredient Verification (`≤ 3`), Character Separation / Voice Gender / Active-Speaker Closed-Mouth Listener prompt locks, 7-point multimodal QA watch, frame-accurate `ffmpeg` video-only splicing, and `v1 → v2 → v3` defect-fix loop.
   - [SERIES_LOG.md](file:///C:/Users/akhil/Documents/M_P/episodes/SERIES_LOG.md) — Local series continuity & anti-duplicate episode log (`ep01`, `ep02`, ...).

## Key Non-Negotiables (Motu Patlu Telugu Comedy Studio)
- **100% Clean 3D Animated Motu Patlu World (ZERO Live-Action Meme Cutaways):** Strictly NEVER splice real-life laughing people, viral reaction memes, or copyrighted SpongeBob time-skip cards anywhere in the reel. Every frame stays 100% inside the 3D animated Motu Patlu universe (closing on a native 3D Motu belly-laugh `"హహహహహ!"` + victim jaw-drop gasp `"ఆ?!"` or cartoon sweat-drop shock freeze / Patlu facepalm, and using custom `ffmpeg` `3 రోజుల తర్వాత...` cards when a time-skip is needed).
- **Flexible 3-Tier Runtime (`15s` / `~20–30s` / `~45–60s`):** Automatically match clip count (`1`, `2`, or `3–4` × `15s` clips, strictly `< 60.0s`) to what the joke/story naturally demands.
- **Standing Full-Autonomy & Flow Credits First:** Run Stages 0–8 end-to-end using **Google Flow credits (`https://flow.google.com`)** and deliver ONLY the final QA-approved `epXX_final.mp4`. **NEVER** pause for routine approvals or manual `Start generation` clicks, and **NEVER** spend `GEMINI_API_KEY` API credits unless explicitly requested.
- **Story-Accurate Character Check & Vault Reuse:** Before every generation, verify attached Ingredients (`1 / 2 / 3`) match ONLY the Motu Patlu characters/props required for that segment. Select recurring cast exclusively via **`Add ingredients` → `Select project` → `MP Master Cast Vault`**; never rely on automated `setInputFiles` on `flow.google.com` (ask user once for manual upload only when a custom local image is strictly required), and never attach unrelated characters from other projects or episodes.
- **Isolated Episode Folders & Permanent `characters/` Library:** Every reel lives in `episodes/epXX_<short_slug>/` (`script.md`, `flow_prompts/`, `clips/`, `assemble_epXX.ps1`, `qa_report.md`, `final/`). Any new character or Motu costume variant (`Nano Banana 2.1`, `9:16`, verified via `read_file`, preserving Motu's plump belly, shiny bald dome with lower side/back black hair tufts, thick curled black mustache, and clean 5-finger hands) is saved permanently into `characters/<Character_Name>.jpg`.
- **Mandatory Prompt, Pacing & Prop Locks:** Enforce **Authentic Andhra/Telangana Telugu & Tenglish Street Slang** (family-safe roasts), **Character Separation Lock**, **Voice Gender Lock**, **Active-Speaker Closed-Mouth Listener Lock**, **`0.2–0.3s` Instant Start on every clip + `≤ 1.0s` Cross-Clip Dialogue Gap** (`~0.5s` tail trim on `seg_01`), **Tight Beat Windows (`~2.0–2.5 words/sec`, `14.0s` finish buffer; `4.0–4.4s` + `0.3s` pause for 2-part co-star realization/reaction lines; `2.6–3.0s` brisk 4th-wall Follow CTA + `1.5–2.0s` 3D wink/wave hold)**, **Grounded Prop Staging** (explicit `1.0s` reach-back emptying shelf spot OR prop visible on counter from `00:00`), and **Zero `@handles`, AI Corner Sparkles, or Garbled Background Shelf Text**.
- **Multimodal Viewer QA & Word-Audited Subtitles:** Watch every clip and `epXX_final.mp4` end-to-end via `read_file` from a real Reels/Shorts viewer's perspective, run **`4 fps` zoomed face checks on all silent-listener / off-screen VO windows** + **`8 fps` full-prop/counter checks on pickup-to-handover and physical contact beats** (using a prop-level close-up cut-in for bend-down gags), and burn in word-audited Telugu/Tenglish subtitles (2 sequential cards for 2-part realization+reaction lines, punchline highlighted in gold/yellow, **ZERO subtitles over final peak shock/belly-laugh/3D wink-wave holds**) + top-left `✦ మోటూ పట్లూ కామెడీ` pill badge.
- **Syllable-by-Syllable Telugu Audio QA & Anti-Repeat/Stutter Skill:** Audit EVERY clip AND EVERY regenerated version (`v1`–`v4`) syllable-by-syllable for doubled Telugu consonants/*vattulu* (e.g., `"కొరకొద్దని"` → `"కొరకొద్దద్దని"`), slurred/rushed words, dropped punchline words, and duplicate/echoed phrases (`"లైక్ కొట్టి, లైక్ కొట్టి"`); trim clean pre-cut echoes via `ffmpeg` (`25ms` fades) or tighten beat windows and regenerate, and split dense stacked *vattulu* compounds (`"కొరకొద్దు అని"`) in `script.md` before generation.
- **Positive Staging & `-2.0 dBTP` Loudnorm Headroom:** For hands-free prop gags, tuck hands behind the back in the preceding beat with purely positive action phrasing (zero negative phrasing over props), and use `TP=-2.0` in `loudnorm` (or two-pass `loudnorm`) so post-AAC true peak stays strictly `≤ -1.5 dBTP`.
- **Automatic Self-Learning Sync:** Whenever a repeatable mistake is caught and corrected or a modification measurably improves output quality (not on routine runs with no new lessons), automatically update `Skills.md`, `AGENTS.md`, this `SKILL.md`, and the relevant master `.md` guides before finishing.
