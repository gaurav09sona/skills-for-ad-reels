# DaVinci Resolve Agent Skill

![DaVinci Resolve agent skill: Edit + Fusion, Color + Fairlight, Deliver + Resolve 21](.github/readme-banner.png)

Gives Claude Code, Codex and other coding agents the DaVinci Resolve 20.3 Reference Manual and the Resolve 21 New Features Guide as 1,191 topic pages, so they can answer with the page, control names, menu paths and conditions Resolve uses for editing, Fusion, color, Fairlight audio and delivery.

**Status: early draft.** The reference pages are in place; scripts, assets and evaluations will be added over time.

## Install

These commands make a skills folder, copy this skill into it, and link it into the folders Claude Code and Codex load skills from. Linking saves storage space: every agent and project uses the one copy in the skills folder instead of keeping a duplicate of its own, and an update to that copy reaches all of them. The example keeps the skills folder at `D:\dev\SKILLS` on Windows and `~/dev/SKILLS` on Linux, and names it with an environment variable, `DEVSKILLS`; any folder works. Copying the repository needs [Git](https://git-scm.com/downloads).

<details>
<summary>Windows directions - expand for commands</summary>

These commands run in PowerShell.

[`install_skill.py`](https://github.com/LevyBytes/AI-skill-drafting/blob/HEAD/scripts/install_skill.py), from the skill-drafting skill, does every step in this section in one run. It needs Python 3.12 or newer and Git. It prints each step as it goes; without `--apply` it prints the plan and changes nothing.

This downloads `install_skill.py` into the current folder:

```powershell
Invoke-WebRequest -UseBasicParsing -Uri "https://raw.githubusercontent.com/LevyBytes/AI-skill-drafting/HEAD/scripts/install_skill.py" -OutFile install_skill.py
```

This installs the skill: it saves `DEVSKILLS` as `D:\dev\SKILLS` for your Windows account when it is not saved yet, makes the folders, copies the repository into `SKILLS\davinci-resolve` and links it into `~/.claude/skills` and `~/.agents/skills`. Open a new terminal afterwards so it has `DEVSKILLS`:

```powershell
python install_skill.py --repository https://github.com/LevyBytes/AI-SKILL-davinci-resolve --skills-root "D:\dev\SKILLS" --apply
```

To run each step yourself instead:

This saves `DEVSKILLS` for your Windows account, so every terminal opened from now on has it:

```powershell
setx DEVSKILLS "D:\dev\SKILLS"
```

This sets `DEVSKILLS` in the current terminal too, since `setx` reaches only terminals opened afterwards:

```powershell
$env:DEVSKILLS = "D:\dev\SKILLS"
```

This makes the `dev` folder on drive D:, and changes nothing if it already exists:

```powershell
New-Item -ItemType Directory -Force -Path "D:\dev"
```

This makes the `SKILLS` folder inside `dev`, at the path `DEVSKILLS` holds:

```powershell
New-Item -ItemType Directory -Force -Path $env:DEVSKILLS
```

This copies the skill's repository into a folder of the skill's own name, `davinci-resolve`, without the repository's `AI-SKILL-` prefix:

```powershell
git clone https://github.com/LevyBytes/AI-SKILL-davinci-resolve "$env:DEVSKILLS\davinci-resolve"
```

Linking takes four commands, which make the agents' skills folders and link the skill into them. [`link_skills.py`](https://github.com/LevyBytes/AI-skill-drafting/blob/HEAD/scripts/link_skills.py), from the skill-drafting skill, does all four in one run, and these two commands use it instead.

This copies the skill-drafting skill, which holds the script, into `SKILLS` the same way:

```powershell
git clone https://github.com/LevyBytes/AI-skill-drafting "$env:DEVSKILLS\skill-drafting"
```

This links the skill into `~/.claude/skills` and `~/.agents/skills`, making either folder when it is missing. The script reads the skills folder from `DEVSKILLS`, needs Python 3.12 or newer, and links every skill in `SKILLS` when `--skill` is left out:

```powershell
python "$env:DEVSKILLS\skill-drafting\scripts\link_skills.py" --skill davinci-resolve --apply
```

Without the script, these four commands do the same by hand:

This makes Claude Code's personal skills folder, `~/.claude/skills`, and changes nothing if it already exists:

```powershell
New-Item -ItemType Directory -Force -Path "$HOME\.claude\skills"
```

This links the skill into it as a directory junction, a Windows folder link that needs no administrator rights, so Claude Code loads the copy in `SKILLS`:

```powershell
New-Item -ItemType Junction -Path "$HOME\.claude\skills\davinci-resolve" -Target "$env:DEVSKILLS\davinci-resolve"
```

This makes Codex's personal skills folder, `~/.agents/skills`, and changes nothing if it already exists:

```powershell
New-Item -ItemType Directory -Force -Path "$HOME\.agents\skills"
```

This links the skill into it the same way, so Codex loads the same copy:

```powershell
New-Item -ItemType Junction -Path "$HOME\.agents\skills\davinci-resolve" -Target "$env:DEVSKILLS\davinci-resolve"
```

</details>

<details>
<summary>Linux directions - expand for commands</summary>

These commands run in bash.

[`install_skill.py`](https://github.com/LevyBytes/AI-skill-drafting/blob/HEAD/scripts/install_skill.py), from the skill-drafting skill, does every step in this section in one run. It needs Python 3.12 or newer and Git. It prints each step as it goes; without `--apply` it prints the plan and changes nothing.

This downloads `install_skill.py` into the current folder:

```sh
curl -fsSLO https://raw.githubusercontent.com/LevyBytes/AI-skill-drafting/HEAD/scripts/install_skill.py
```

This installs the skill: it saves `DEVSKILLS` as `~/dev/SKILLS` in your shell's startup file when it is not saved yet, makes the folders, copies the repository into `SKILLS/davinci-resolve` and links it into `~/.claude/skills` and `~/.agents/skills`. Open a new terminal afterwards so it has `DEVSKILLS`:

```sh
python3 install_skill.py --repository https://github.com/LevyBytes/AI-SKILL-davinci-resolve --skills-root ~/dev/SKILLS --apply
```

To run each step yourself instead:

This saves `DEVSKILLS` in `~/.bashrc`, so every terminal opened from now on has it:

```sh
echo 'export DEVSKILLS="$HOME/dev/SKILLS"' >> ~/.bashrc
```

This sets `DEVSKILLS` in the current terminal too, since bash reads `~/.bashrc` only when a terminal starts:

```sh
export DEVSKILLS="$HOME/dev/SKILLS"
```

This makes the `dev` folder in your home folder, and changes nothing if it already exists:

```sh
mkdir -p ~/dev
```

This makes the `SKILLS` folder inside `dev`, at the path `DEVSKILLS` holds:

```sh
mkdir -p "$DEVSKILLS"
```

This copies the skill's repository into a folder of the skill's own name, `davinci-resolve`, without the repository's `AI-SKILL-` prefix:

```sh
git clone https://github.com/LevyBytes/AI-SKILL-davinci-resolve "$DEVSKILLS/davinci-resolve"
```

Linking takes four commands, which make the agents' skills folders and link the skill into them. [`link_skills.py`](https://github.com/LevyBytes/AI-skill-drafting/blob/HEAD/scripts/link_skills.py), from the skill-drafting skill, does all four in one run, and these two commands use it instead.

This copies the skill-drafting skill, which holds the script, into `SKILLS` the same way:

```sh
git clone https://github.com/LevyBytes/AI-skill-drafting "$DEVSKILLS/skill-drafting"
```

This links the skill into `~/.claude/skills` and `~/.agents/skills`, making either folder when it is missing. The script reads the skills folder from `DEVSKILLS`, needs Python 3.12 or newer, and links every skill in `SKILLS` when `--skill` is left out:

```sh
python3 "$DEVSKILLS/skill-drafting/scripts/link_skills.py" --skill davinci-resolve --apply
```

Without the script, these four commands do the same by hand:

This makes Claude Code's personal skills folder, `~/.claude/skills`, and changes nothing if it already exists:

```sh
mkdir -p ~/.claude/skills
```

This links the skill into it as a symbolic link, so Claude Code loads the copy in `SKILLS`:

```sh
ln -s "$DEVSKILLS/davinci-resolve" ~/.claude/skills/davinci-resolve
```

This makes Codex's personal skills folder, `~/.agents/skills`, and changes nothing if it already exists:

```sh
mkdir -p ~/.agents/skills
```

This links the skill into it the same way, so Codex loads the same copy:

```sh
ln -s "$DEVSKILLS/davinci-resolve" ~/.agents/skills/davinci-resolve
```

</details>

## Use

Ask your agent about DaVinci Resolve as usual; it loads the skill when a task matches. You can also call it by name with `/davinci-resolve` in Claude Code or `$davinci-resolve` in Codex.

- "Which composite operators does the Fusion Merge node offer, and what do its inputs do?"
- "How is a DCTL `transform` function declared, and why does it need `__DEVICE__`?"
- "What do the Proxy Format settings in Blackmagic Proxy Generator control?"
- "Which panels and albums does the Resolve 21 Photo page have?"

## What's inside

| Area | Pages | Covers |
| --- | ---: | --- |
| [Interface and setup](references/getting-started/INDEX.md) | 24 | Interface controls, preferences, control panel setup |
| [Projects and collaboration](references/projects/INDEX.md) | 36 | Projects, project libraries, Blackmagic Cloud, review integrations, collaboration |
| [Media and ingest](references/media/INDEX.md) | 39 | Importing, organizing, syncing and describing source media |
| [Proxies and performance](references/performance/INDEX.md) | 9 | Proxies, Blackmagic Proxy Generator, render and node caching, playback |
| [Color management and HDR](references/color-management/INDEX.md) | 35 | Camera RAW decoding, RCM and ACES, working color spaces, HDR, output transforms |
| [Cut page](references/cut/INDEX.md) | 44 | Assembling and trimming a program on the Cut page |
| [Edit page](references/edit/INDEX.md) | 84 | Timelines, track selection, trimming, multicamera editing |
| [Timeline effects and titles](references/timeline-effects/INDEX.md) | 35 | Transitions, titles, subtitles, compositing, speed effects |
| [Conforming and interchange](references/conforming/INDEX.md) | 20 | Importing and relinking edits, interchange format support |
| [Fusion workflows](references/fusion/INDEX.md) | 169 | Compositing, animation, tracking, paint, particles |
| [Fusion nodes and modifiers](references/fusion-nodes/INDEX.md) | 295 | Each Fusion node's inputs and parameters, and the modifiers |
| [Color grading](references/color/INDEX.md) | 112 | Grading, grade management, qualifiers, color node graphs |
| [Resolve FX](references/resolve-fx/INDEX.md) | 76 | Choosing and configuring Resolve FX effects |
| [Fairlight audio](references/fairlight/INDEX.md) | 103 | Recording, editing, mixing, routing and automation |
| [Delivery and export](references/delivery/INDEX.md) | 28 | Rendering, export, burn-in metadata, delivery packages |
| [Immersive and stereo video](references/immersive-and-stereo/INDEX.md) | 19 | Apple Immersive and stereoscopic video |
| [Integration and live grading](references/integration/INDEX.md) | 9 | DCTL, workflow integrations, transport control, Resolve Live |
| [Menu reference](references/menus/INDEX.md) | 14 | Documented menu commands |
| [Resolve 21 new features](references/resolve-21/INDEX.md) | 39 | The Photo page, AI tools, editing, color, compositing and audio additions in Resolve 21 |

The Resolve 21 area comes from the separate New Features Guide; a Resolve 21 feature does not mean it exists in 20.3. The [version and scope guidance](references/reading-versioned-references.md) explains what to check before applying a procedure.

## When agents load this skill

Use when working in DaVinci Resolve: Media, Cut, Edit, Fusion, Color, Fairlight, Deliver, or the Resolve 21 Photo page; media/proxies, timelines, trimming, transitions, titles, grading, RCM/ACES/LUTs, nodes, Resolve FX, audio, rendering, project libraries, Blackmagic Cloud, collaboration, immersive workflows, DCTL or transport controls. Covers the Resolve 20.3 Reference Manual and the Resolve 21 New Features Guide. Not for other editing or audio applications.

## The work behind the references

Manual material is interpreted into page and workflow categories with descriptive topic names. Controls, shortcuts and procedure conditions remain associated with their subject, while the Resolve 21 additions have a separate reference area.

## Contributing

Pull requests are accepted from approved contributors only. To propose a fix or a feature, first open an issue that describes the change your pull request would make, such as a page that is wrong or out of date and the Resolve manual section it should match. The maintainer reviews the issue and your GitHub account, then approves or declines. New maintainers are approved the same way. See [CONTRIBUTING](.github/CONTRIBUTING.md).

## Sources and license

Skill reference documentation is interpreted content for use in open source projects. Check against [official documentation sources](https://www.blackmagicdesign.com/support/family/davinci-resolve-and-fusion) when dealing with defects or issues that may come up from interpreting this skill's references.

Licensed under **Apache-2.0**; see [LICENSE](LICENSE). Part of the [Agent Kaizen](https://github.com/LevyBytes/agent-kaizen) skill library.
