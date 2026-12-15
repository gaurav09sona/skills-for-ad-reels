# Emoji to Pet

**A guided workflow from an emoji or visual reference to an inspected animated-pet candidate.**

[简体中文](README.md) · [First-run walkthrough](examples/first-run.md) · [Workflow contract](references/workflow.md)

You generate images in ChatGPT on the web. Codex prepares prompts, tracks returned assets, and coordinates available processing tools. The bundled Python script produces **text prompts and a pending journal—not images**.

## Try it locally

Requires Git and Python 3. No API key, network service, or third-party Python package is needed to run the script.

```bash
git clone https://github.com/hellowmq/emoji-to-pet.git
cd emoji-to-pet
python3 scripts/prepare_run.py \
  --name "My Parrot" --seed "A calm parrot desktop companion" \
  --output ./my-parrot-run
```

This creates `run.json` and ten prompt drafts: one base character plus nine animation rows. All stages start pending. Existing output directories are protected from overwrite.

Review `prompts/00-base.md` against the real reference first. Generate and approve a character image before requesting animation rows. Attach the approved identity image to every row request. A base image alone is not a completed pet.

## Install as a Codex skill

Copy the complete repository folder into `~/.codex/skills/emoji-to-pet`, or `$CODEX_HOME/skills/emoji-to-pet` for a custom setup. Compare any existing destination before copying. Reopen the session or use your client's supported skill-refresh mechanism.

```text
Use $emoji-to-pet to make a pet inspired by 🦜.
I will generate images in ChatGPT on the web. Prepare the base prompt,
then guide me through animation assets, inspection, preview and export.
```

To resume:

```text
Use $emoji-to-pet to continue ./my-parrot-run/run.json.
I returned base.png and failed.png. Check the files and actual progress,
then give me the next action. Do not overwrite an installed pet.
```

## Scope

- **Included:** workflow instructions, phase gates, image-handoff guidance, a text preparation script, and CLI regression tests.
- **External:** image generation, frame extraction, transparent-background processing, atlas assembly, a preview renderer, and destination-runtime testing.
- **Not included:** an online converter, pet imagery, third-party skill code, API credentials, automatic installation, or access to Codex task internals.

Installed `hatch-pet` or `visual-hatch-pet` tools may be usable after checking their instructions and licenses. They are not bundled; this repository does not provide verified upstream installation links. Missing processing tools must remain an explicit blocker to export, not an implied success.

The script targets only `legacy-8x9`: 8 columns, 9 rows, 192×208 cells, a 1536×1872 atlas, and 57 used frames. It does not implement v2 or 16-direction animation. Confirm the actual target contract before adapting the workflow.

## Verification

```bash
python3 -m unittest discover -s tests -v
```

Tests cover Unicode input, the initialized contract, prompt/journal consistency, text-only output, existing-run protection and invalid CLI input. They do not validate generated motion, image processing or client compatibility.

Automated geometry checks, AI visual inspection, human motion review and destination installation tests are separate evidence. Without runtime testing, describe an export as an **installation candidate**. See [validation and export](references/validation-and-export.md).

## Authorship and licensing

The workflow grew out of the Polly project: the project initiator set the direction; AI assisted with the workflow and script. Historical local playback of Polly is sample evidence, not proof of this repository's end-to-end success across arbitrary characters.

No Polly atlas, emoji-rendered image, private photo or third-party skill source is distributed here. Record each asset's provenance and publication permissions; existing fictional characters are not original designs.

**No open-source license has been assigned.** Public visibility does not itself grant redistribution rights, and this project does not grant rights over third-party material.

Next milestones are a publishable complete example, a verified processing integration, destination installation tests, and a license selected by the rights holder. For bug reports, provide reproduction commands, Python version, target format and redacted errors—not private run directories or image-generation conversations.
