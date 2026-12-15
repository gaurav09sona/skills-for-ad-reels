# Install In Codex

Install this skill from GitHub and follow its README:
https://github.com/TheVault-by-SASA/skill-ai-ugc-video-system

## Option 1: Clone With Git

Open PowerShell and run:

```powershell
cd "$env:USERPROFILE\.codex\skills"
git clone https://github.com/TheVault-by-SASA/skill-ai-ugc-video-system.git ai-ugc-video-system
```

Restart Codex.

## Option 2: Download ZIP

1. Open the GitHub repo.
2. Download the ZIP.
3. Extract it.
4. Move the extracted folder to:

```text
C:\Users\<you>\.codex\skills\ai-ugc-video-system
```

The folder must contain `SKILL.md` at its root.

Restart Codex.

## Verify

Ask Codex:

```text
Use $ai-ugc-video-system to build a hyper-real AI UGC video package for my product.
```

The skill should begin with a short creative brief intake.

## Optional fal.ai Execution

The skill can plan fal.ai/Seedance-style execution, but this repo does not include keys.

If you want Codex to run fal.ai jobs, set your own key in your environment:

```powershell
$env:FAL_KEY = "paste-your-own-fal-key"
```

For permanent setup, use your normal operating-system secret manager or environment variable workflow. Never commit your key to this repo.

