# motion: make Claude animate like a studio

You commented **MOTION**. Here's the skill behind the bullet reel.

The bullet, the can and the countdown in that reel are one web page that Claude wrote. It only felt smooth because of a short list of motion rules: start fast and slow down, nothing just appears, and every move makes a sound. This skill hands Claude all twelve rules (with code where it helps), so it uses them every time it animates something.

---

## 1 · Install it

The whole skill is one file: [`SKILL.md`](./SKILL.md). For Claude.ai it comes zipped in a folder, ready to upload: [`motion-rules.zip`](./motion-rules.zip).

**Claude.ai (web/desktop):**
1. Download [`motion-rules.zip`](./motion-rules.zip) (don't unzip it)
2. Claude → **Settings → Capabilities → Skills → Upload skill**, pick the zip
3. Done. Claude now applies it whenever you ask for animation.

**Claude Code:**
```bash
mkdir -p ~/.claude/skills/motion-rules
curl -o ~/.claude/skills/motion-rules/SKILL.md \
  https://raw.githubusercontent.com/karthikodes/drops/main/motion/SKILL.md
```

**No Claude?** Paste [`SKILL.md`](./SKILL.md) into any model's prompt. It's just instructions.

## 2 · Use it

> Animate this landing page hero. Use the motion-rules skill.

> Make a 20 second product video of my app in HyperFrames, following motion-rules.

> Review this animation against motion-rules and fix what breaks them.

## 3 · The three rules from the reel

| Rule | What it means |
|---|---|
| Start fast, then slow down | Things arrive with ease-out; slow motion decays exponentially instead of crawling at one speed |
| Nothing just appears | Every element fades **and** moves a little on its way in and out |
| Every move makes a sound | One soft whoosh per big move, ticks that follow the motion, silence right before the hit |

The other nine (durations, focal point, overlap, camera, anticipation, weight, physics, time-driven code, small details) are in the file.

---

*AI Without The Hype, from [@karthikodes](https://instagram.com/karthikodes).*
