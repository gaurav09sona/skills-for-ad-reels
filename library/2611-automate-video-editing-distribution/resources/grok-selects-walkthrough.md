# Find the Trend. Cut the Video. One Agent.

Follow along with the video. Install to finished cut in about 20 minutes.

*Verified 2026-08-12 · Selects.app 2.0.5 · Grok CLI 1.0.3 · macOS*

---

## What you will build

One Grok session that does both halves of the job:

```
   X (live)  ──►  what's trending right now
                        │
                        ▼
                  pick the angle
                        │
                        ▼
   your raw footage ──► synced, cut, captioned ──► Premiere / FCP / Resolve
```

**This is not AI-generated video.** Grok Imagine makes footage out of nothing. This makes a real edit out of footage **you actually shot** — your cameras, your audio, your timeline.

---

## Before you start

| Requirement | Notes |
|---|---|
| macOS or Windows | Commands are macOS; Windows use PowerShell |
| **Selects** installed & **running** | Free trial at tryselects.com |
| **xAI API key** | console.x.ai — **$5 minimum credit.** Covers everything, see below. |
| Raw footage | Multicam interview/podcast shows the most. Single camera works too. |
| Node.js 18+ | `brew install node` if missing |

### About the API key

This guide uses an **xAI API key for everything** — signing in to Grok Build and searching X. One key, one account, one bill.

You may already have **SuperGrok** or **X Premium+**. Those sign you into Grok Build, but **they do not include API access** — separate products, separate billing. Without an API key, live X search will not work, which is half of this workflow. So: use the key.

**What it actually costs.** Measured on the real build of this workflow — 195 requests, 763,000 tokens, 28 X searches, a full day of heavy use:

| Item | |
|---|---|
| Prompt tokens (309K) | $0.52 |
| Cached tokens (425K) | $0.14 |
| Reasoning tokens (24K) | $0.14 |
| X searches (28 calls) | $0.14 |
| Other | $0.10 |
| **Total for the day** | **$1.04** |

A single run through this walkthrough lands around **$0.30–0.50**. The $5 minimum covers roughly ten of them.

**No API key and not willing to add one?** Grok Build has web search built in, and it does surface X posts indirectly — you lose date filters, engagement numbers, and handle targeting, but the editing half works fully.

### ⚠️ Grok app vs Grok Build

| | Works here? |
|---|---|
| Grok app — grok.com, iOS, Android | ❌ Runs in xAI's cloud, cannot reach your computer |
| **Grok Build — terminal** | ✅ Runs on your machine |

---

## Part 1 — Install Grok Build (3 min)

```bash
curl -fsSL https://x.ai/cli/install.sh | bash
```

Restart Terminal, or:

```bash
export PATH="$HOME/.grok/bin:$PATH"
```

## Part 2 — Get your API key (3 min)

This replaces `grok login`. You do not need a subscription.

1. Go to **console.x.ai** → sign in
2. **API Keys** → *Create API key* → copy it immediately, it is shown once
3. **Billing** → *Add credits* → **$5** is plenty
   - Leave **auto top-up OFF** while you are experimenting — a runaway loop with it on is expensive

Then put it in your shell so every tool can see it:

```bash
echo 'export XAI_API_KEY="xai-paste-yours-here"' >> ~/.zshrc
source ~/.zshrc
```

Check it:

```bash
echo $XAI_API_KEY     # should print your key
```

## Part 3 — Connect Selects (2 min)

**Launch Selects and log in first.** Then:

```bash
grok mcp add --transport http Selects http://127.0.0.1:23100/mcp
```

## Part 4 — Connect live X search (3 min)

Grok Build ships with web search, but **no X search**. This small bridge adds it.

```bash
mkdir -p ~/.local/share/x-search-mcp
curl -fsSL https://raw.githubusercontent.com/CutbackVideo/automate-video-editing-distribution/main/resources/grok-x-search-mcp/x-search-mcp.mjs -o ~/.local/share/x-search-mcp/x-search-mcp.mjs
```

Register it:

```bash
grok mcp add xsearch node -- ~/.local/share/x-search-mcp/x-search-mcp.mjs
```

It reads `XAI_API_KEY` from your environment, so **no key goes into any config file.**

## Part 5 — Verify (do not skip)

```bash
grok mcp doctor
```

You want **both**:

```
  Selects (http: http://127.0.0.1:23100/mcp)
    ✓ handshake OK (protocol 2025-11-25)
    ✓ 35 tools discovered

  xsearch (stdio: node .../x-search-mcp.mjs)
    ✓ handshake OK (protocol 2024-11-05)
    ✓ 1 tools discovered

Found 2 healthy, 0 failing.
```

**35 tools + 1 tool = you are ready.** If Selects shows 0, the app is not running.

---

## The walkthrough

```bash
cd ~/Footage/my-project
grok
```

### Step 1 — Find the wave

```
Use x_search to find what people are posting about [your topic] in the last 3 days.
Only include posts with real engagement. Give me 5 items with handle, date and numbers.
```

### Step 2 — Pick the angle

```
Of those, which single angle is worth making a video about this week, and why?
Tell me what the video would need to show to be better than what already exists.
```

Push back here. Make it defend the pick — this is where a good video is decided.

### Step 3 — Let it see your footage

```
Scan this folder for media and create a Selects project from everything you find.
Tell me how many files, total duration, and how many camera angles.
```

Analysis takes a few minutes. It transcribes, identifies speakers, and indexes what is visually in frame.

### Step 4 — Sync the cameras

*Skip if single camera.*

```
Create a synced multicam sequence from these clips. Align them frame-accurately
using the audio, pick the best audio track per speaker, then show me the layout.
```

This is the part that normally costs you an hour.

### Step 5 — Connect the angle to the footage

```
Based on the angle we picked in step 2, find the moments in my footage that support it.
Give me timecodes and a one-line reason for each.
```

**This is the whole point of the video.** The trend research and the footage meet here.

### Step 6 — Build the cut

```
Create a draft cut around that angle:
- remove silences and filler words
- drop bad takes, keep the best version of each repeated line
- switch cameras based on who is speaking
- target around 10 minutes
Then tell me the final duration and how many cuts you made.
```

### Step 7 — Check it before you trust it

```
Capture preview frames at the first five cut points so I can see them.
```

Actually look at them. When one is wrong:

```
The cut at 04:12 lands mid-sentence. Move it to the next natural pause and show me again.
```

Check the frames yourself before handing off. Reviewing at the cut points is the cheapest place to catch a problem.

### Step 8 — Hand off

```
Export this as a Premiere project to my Desktop, with bins organised by topic,
and include the transcript and markers.
```

Say *Final Cut* or *DaVinci Resolve* if that is your tool. Everything stays editable — nothing is baked in.

---

## Troubleshooting

| What you see | Why | Fix |
|---|---|---|
| Selects `0 tools discovered` | App not running | Open Selects, log in, retry |
| `NO X SEARCH` / no x_search tool | xsearch not registered | `grok mcp doctor`, expect 1 tool |
| xsearch returns `ERROR: XAI_API_KEY not set` | Key not in environment | `echo $XAI_API_KEY`, then re-add to `~/.zshrc` |
| `grok: command not found` | PATH not loaded | Restart Terminal or export PATH |
| Grok explains instead of doing | Tools not attached | Run `grok mcp doctor` |
| `permission-denied` from xAI | No credits, or a brand-new team | console.x.ai → Billing → Add credits. A new team with $0 is rejected even for listing models. |
| Grok app rejects `127.0.0.1` | Expected, localhost is blocked | Use Grok Build |
| A cut lands somewhere you don't want | — | Give the timecode, ask for the nearest natural pause |

---

## Quick reference

```bash
# install
curl -fsSL https://x.ai/cli/install.sh | bash
export PATH="$HOME/.grok/bin:$PATH"
export XAI_API_KEY="xai-..."

# connect both (Selects must be running)
grok mcp add --transport http Selects http://127.0.0.1:23100/mcp
mkdir -p ~/.local/share/x-search-mcp
curl -fsSL https://raw.githubusercontent.com/CutbackVideo/automate-video-editing-distribution/main/resources/grok-x-search-mcp/x-search-mcp.mjs -o ~/.local/share/x-search-mcp/x-search-mcp.mjs
grok mcp add xsearch node -- ~/.local/share/x-search-mcp/x-search-mcp.mjs

# verify — expect 35 tools + 1 tool, 2 healthy
grok mcp doctor

# work
cd ~/Footage/my-project && grok
```

---

## Bootstrap prompt

Do not want to read any of this? Paste this into Grok Build, Claude Code, Codex, or any agent with terminal access.

```
Set up Grok Build with two MCP servers on this machine, then verify.

1. Install Grok Build: curl -fsSL https://x.ai/cli/install.sh | bash
   Add $HOME/.grok/bin to PATH.
2. Check that XAI_API_KEY is set in my environment. If it is not, STOP and tell me
   to get one at console.x.ai and add at least $5 of credit. Do not continue.
3. Confirm Selects.app is in /Applications. If not, STOP and tell me to install it
   from tryselects.com.
4. Check Selects is running: POST an MCP `initialize` request to
   http://127.0.0.1:23100/mcp. If it does not respond, STOP and tell me to open
   Selects and log in.
5. Register Selects:
   grok mcp add --transport http Selects http://127.0.0.1:23100/mcp
6. Download the X search bridge to ~/.local/share/x-search-mcp/x-search-mcp.mjs
   from https://raw.githubusercontent.com/CutbackVideo/automate-video-editing-distribution/main/resources/grok-x-search-mcp/x-search-mcp.mjs, then register it:
   grok mcp add xsearch node -- ~/.local/share/x-search-mcp/x-search-mcp.mjs
   Do NOT put my API key in any config file — the server reads it from the environment.
7. Run `grok mcp doctor`. Success = Selects "35 tools discovered", xsearch
   "1 tools discovered", and "2 healthy, 0 failing".

Report the doctor output verbatim. If anything fails, diagnose it before telling me you are done.
```

---

## Links

- Selects — https://tryselects.com
- Selects MCP — https://cutback.video/selects/mcp
- Grok Build — https://x.ai/build
- xAI Console — https://console.x.ai
