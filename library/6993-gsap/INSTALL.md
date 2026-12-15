# 📦 Installation Guide

This guide covers every way to install the GSAP Skill for Claude.

---

## Prerequisites

- An active [Claude.ai](https://claude.ai) account (Free, Pro, Team, or Enterprise)
- Skills feature enabled in your Claude settings

---

## Method 1: Install via `.skill` file (Recommended)

This is the easiest method — no terminal required.

### Step 1 — Download the skill file

Go to the [Releases](../../releases) page and download the latest `gsap.skill` file.

Or download directly:

```
https://github.com/YOUR_USERNAME/gsap-skill/releases/latest/download/gsap.skill
```

### Step 2 — Open Claude Settings

1. Go to [claude.ai](https://claude.ai)
2. Click your profile avatar (top right)
3. Select **Settings**
4. Navigate to the **Skills** tab

### Step 3 — Install the skill

1. Click **Install Skill** (or drag the `.skill` file into the skills area)
2. Browse to the downloaded `gsap.skill` file
3. Click **Open / Upload**
4. Claude will confirm the skill is installed

### Step 4 — Verify it works

Start a new conversation and try:

```
Create a ScrollTrigger animation that fades in elements as they scroll into view
```

Claude should automatically use the skill and produce correct, documented GSAP code.

---

## Method 2: Install via GitHub clone

Use this method if you want to stay up-to-date with changes or contribute.

### Step 1 — Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/gsap-skill.git
cd gsap-skill
```

### Step 2 — Build the `.skill` file

The `.skill` file is just a ZIP archive. Build it with Python:

```bash
python3 build.py
# Output: gsap.skill
```

Or build manually:

```bash
zip -r gsap.skill gsap-skill/
```

> **Note**: The root folder inside the zip must be named `gsap-skill` and must contain `SKILL.md` at its root.

### Step 3 — Install in Claude

Follow Steps 2–4 from Method 1 above using the `gsap.skill` you just built.

---

## Method 3: Install inside a Claude Project

If you use [Claude Projects](https://claude.ai/projects), you can add the skill directly to a project so it's always active in that context.

### Step 1 — Create or open a project

1. Go to [claude.ai](https://claude.ai)
2. Click **Projects** in the sidebar
3. Open an existing project or click **New Project**

### Step 2 — Add the skill to the project

1. Inside the project, click **Project Settings** (gear icon)
2. Go to the **Skills** section
3. Click **Add Skill** and upload `gsap.skill`

Now every conversation in that project automatically has GSAP knowledge active.

---

## Method 4: Manual file reference (Advanced)

If you're using Claude via API or Claude Code and want to reference the skill files directly:

### Option A: Pass SKILL.md as context

```python
import anthropic

with open("gsap-skill/SKILL.md", "r") as f:
    skill_content = f.read()

client = anthropic.Anthropic()
response = client.messages.create(
    model="claude-sonnet-4-6",
    max_tokens=4096,
    system=f"You have access to the following GSAP skill:\n\n{skill_content}",
    messages=[{"role": "user", "content": "Create a scroll-triggered animation"}],
)
```

### Option B: Use Claude Code with skills directory

If using Claude Code, place the skill in your project's skills directory:

```bash
# Copy to your project
cp -r gsap-skill/ /path/to/your/project/.claude/skills/

# Or symlink for development
ln -s /path/to/gsap-skill /path/to/your/project/.claude/skills/gsap-skill
```

---

## Verifying Installation

After installation, test with these prompts to confirm the skill is active:

### Test 1 — Basic trigger
```
Add GSAP animations to my website
```
✅ Claude should use the skill and reference GSAP docs

### Test 2 — Plugin selection
```
I want to make text animate in word by word when it scrolls into view
```
✅ Claude should identify SplitText + ScrollTrigger, reference both doc links

### Test 3 — Error avoidance
```
Create a ScrollTrigger animation for multiple sections that all use the same animation
```
✅ Claude should know to use a **loop** (not one single ScrollTrigger for all sections)

### Test 4 — React integration
```
Add GSAP ScrollTrigger to a React component with proper cleanup
```
✅ Claude should use `useGSAP` hook, `registerPlugin`, and handle cleanup

---

## Updating the Skill

When GSAP releases a new version or this skill is updated:

### If installed via `.skill` file:
1. Download the new `gsap.skill` from Releases
2. In Claude Settings → Skills, remove the old skill
3. Install the new one

### If installed via git clone:
```bash
cd gsap-skill
git pull origin main
python3 build.py
# Re-install gsap.skill in Claude
```

---

## Troubleshooting

### Skill isn't triggering

The skill description contains many GSAP keywords that trigger it. If it's not triggering:

- Make sure the skill is enabled (not disabled in settings)
- Use more explicit GSAP terminology: "GSAP", "ScrollTrigger", "animation", "tween"
- Start a **new conversation** (skills only activate from the beginning of a chat)

### Claude is generating incorrect GSAP code

The skill instructs Claude to fetch doc links before coding. If Claude skips this:

- Add to your prompt: *"Use the GSAP skill and reference the documentation"*
- Or be more specific: *"Use ScrollTrigger — read the docs before writing code"*

### Skill file won't upload

- Make sure the file extension is `.skill` (not `.zip`)
- File size should be under 1MB
- Try re-downloading from Releases

### GSAP version mismatch

This skill covers **GSAP v3.14.2**. If you're on an older version:

- Some features like SplitText's `mask`, `autoSplit`, and `aria` options require v3.13+
- ExpoScaleEase `curveMode` option requires v3.14+
- Check https://gsap.com for version-specific docs

---

## Building from Source

To build the `.skill` file yourself from the source files:

### Requirements
- Python 3.7+
- No external dependencies

### Build script

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/gsap-skill.git
cd gsap-skill

# Build the .skill file
python3 build.py

# The output gsap.skill will be in the current directory
```

### Manual build

```bash
# Create the zip archive
zip -r gsap.skill gsap-skill/SKILL.md gsap-skill/references/

# Verify contents
unzip -l gsap.skill
```

Expected output:
```
Archive:  gsap.skill
  Length      Date    Time    Name
---------  ---------- -----   ----
    40960  01-01-2025 00:00   gsap-skill/SKILL.md
    27648  01-01-2025 00:00   gsap-skill/references/plugins-deep.md
---------                     -------
    68608                     2 files
```

---

## What Gets Installed

The skill adds the following knowledge to Claude:

| File | Size | Purpose |
|------|------|---------|
| `SKILL.md` | ~40KB | Main reference — Plugin selector, all APIs, patterns, mistakes |
| `references/plugins-deep.md` | ~27KB | Deep plugin docs — loaded when needed for specific plugins |

Claude reads `SKILL.md` for every GSAP task, and fetches `plugins-deep.md` when it needs detailed API reference for a specific plugin.

---

## Next Steps

After installing:

1. **Read the [README](README.md)** to understand what the skill covers
2. **Check [CHANGELOG](CHANGELOG.md)** for what's new
3. **Try example prompts** from the README to see the skill in action
4. **Open an issue** if you find something wrong or missing
