---
name: uxp-plugin-dev
description: >
  Use this skill when the user asks to build, scaffold, debug, or distribute a
  UXP plugin for Adobe Premiere Pro using the Antigravity framework. Triggers
  include any mention of "UXP plugin", "Premiere plugin", "Antigravity",
  "manifest.json for UXP", "UXP panel", "UXP command", "UXP Developer Tool",
  or requests to automate/extend Premiere Pro via a panel or script. Also
  trigger when the user wants to migrate a CEP extension to UXP. Do NOT use
  for After Effects (UXP panels are not yet supported in AE — use ExtendScript
  or CEP for AE), nor for Photoshop/InDesign UXP work (different API surfaces).
---

# Antigravity — UXP Plugin Development Skill

Antigravity is a framework / toolchain for scaffolding, building, and shipping
UXP plugins for Adobe Premiere Pro. This skill captures the correct patterns,
file structures, API surfaces, and pitfalls so every plugin generated is
production-quality and ready to load in the UXP Developer Tool (UDT).

---

## 1. Platform Reality Check

Before writing a single line of code, confirm the target app:

| App | UXP Status | Recommended approach |
|---|---|---|
| Premiere Pro v25.6+ | ✅ GA (fully supported) | Build UXP panels/commands with Antigravity |
| After Effects 2025 | ⚠️ Not yet supported | Use ExtendScript (.jsx) or CEP — NOT UXP |
| Photoshop | ✅ Supported | Different API surface; this skill does not cover it |

**Never scaffold a UXP panel for After Effects** — UXP panel support has been
removed from AE 2025 without a replacement yet in place. Warn the user and
suggest ExtendScript instead.

---

## 2. Required Tools & Versions

The user must have these installed before any plugin will load:

- **Adobe Premiere Pro v25.6** or later (install via Creative Cloud Desktop)
- **UXP Developer Tool (UDT) v2.2.1** or later (install via Creative Cloud Desktop)
- **Node.js** v18+ (for dependency management and build steps)
- **VS Code** (recommended; TypeScript definitions are available for Premiere's UXP APIs)

**Admin privileges** are required to run UDT. On first launch the user must
click "Enable Developer Mode" when prompted.

---

## 3. Plugin Architecture

Every UXP plugin is a folder containing at minimum:

```
my-plugin/
├── manifest.json       ← Plugin identity, permissions, entry points
├── index.html          ← Panel UI (HTML + inline or linked CSS)
├── index.js            ← Plugin logic (ES6+ JavaScript)
└── icons/              ← (Optional) plugin icons for Creative Cloud
```

### 3.1 manifest.json — The Source of Truth

The manifest controls everything Adobe knows about the plugin. Always generate
a complete, valid manifest. Key fields:

```json
{
  "id": "com.yourcompany.pluginname",
  "name": "My Plugin",
  "version": "1.0.0",
  "manifestVersion": 5,
  "host": [
    {
      "app": "PPro",
      "minVersion": "25.6"
    }
  ],
  "entryPoints": [
    {
      "type": "panel",
      "id": "mainPanel",
      "label": { "default": "My Plugin" },
      "main": "index.html"
    }
  ],
  "requiredPermissions": {
    "localFileSystem": "request",
    "network": {
      "domains": ["https://api.example.com"]
    }
  }
}
```

Rules:
- `id` must be reverse-domain notation and **globally unique**
- `manifestVersion` must be `5` for Premiere UXP
- `host.app` value for Premiere Pro is `"PPro"` (not "premiere" or "PPRO")
- `minVersion` must be `"25.6"` or higher
- `entryPoints[].type` can be `"panel"`, `"command"`, or `"modal"`
- Any network domain the plugin calls must be declared in `requiredPermissions`
- Changes to `manifest.json` require a **manual unload + reload** in UDT —
  the Watch & Reload feature does NOT pick up manifest changes automatically

### 3.2 Entry Point Types

| Type | Description | Has persistent UI? |
|---|---|---|
| `panel` | Dockable side panel, stays open | Yes |
| `command` | Triggered from a menu item, runs and exits | No |
| `modal` | Blocking dialog, waits for user input | Temporary |

Most Antigravity plugins use a `panel` entry point.

---

## 4. The Premiere UXP API

Premiere exposes its own API on top of the core UXP layer. The two namespaces
to know:

```js
// Core UXP (filesystem, network, shell)
const { storage } = require("uxp");
const { localFileSystem } = storage;

// Premiere Pro API
const ppro = require("ppro");
const app = ppro.app;                  // Application object
const project = app.activeProject;    // Active project
const sequence = project.activeSequence; // Active sequence
```

### 4.1 Common Premiere API Objects

```js
ppro.app                          // Application
ppro.app.activeProject            // Project
ppro.app.activeProject.activeSequence  // Sequence
sequence.videoTracks              // Track collection
sequence.audioTracks
sequence.videoTracks[0].clips     // Clips on a track
project.rootItem.children         // Project panel items
```

### 4.2 Async Pattern

All Premiere API calls that touch the project are **async**. Always use
`async/await` or `.then()`:

```js
async function getProjectName() {
  const project = ppro.app.activeProject;
  return project ? project.name : "No active project";
}
```

### 4.3 What the API Can Do (as of Premiere v25.6)

- Read/write sequence metadata, in/out points, frame rate
- Access and manipulate tracks, clips, and markers
- Read project item names, paths, and metadata
- Trigger exports and render queue operations
- Access application settings and preferences
- Register for lifecycle events (app open/close, project open/save)

---

## 5. Building the Panel UI

UXP uses a **constrained subset of HTML and CSS** — it is NOT a full browser.

### 5.1 Supported HTML Elements

Standard form elements work: `<input>`, `<button>`, `<select>`, `<textarea>`,
`<label>`, `<div>`, `<span>`, `<p>`, `<h1>`–`<h6>`, `<img>`, `<a>`.

Not supported: `<canvas>` (partially), `<video>`, `<audio>`, `<iframe>`.
Use Adobe's **Spectrum Web Components** (`<sp-button>`, `<sp-textfield>`, etc.)
for native-feeling Adobe UI components.

### 5.2 CSS Limitations

UXP supports a subset of CSS. Known gaps:
- No CSS Grid (use Flexbox instead)
- Limited pseudo-elements
- No CSS animations/transitions in all contexts
- `position: fixed` behaves differently

Always test layout in UDT — do not assume browser CSS will work identically.

### 5.3 Spectrum Web Components (Recommended UI Library)

Adobe's design system. Import via CDN or local bundle:

```html
<link rel="stylesheet" href="https://opensource.adobe.com/spectrum-web-components/...">

<sp-button variant="cta" id="runBtn">Run</sp-button>
<sp-textfield label="Sequence Name" id="seqName"></sp-textfield>
<sp-divider></sp-divider>
```

Use Spectrum components wherever possible — they match Premiere's native UI and
handle dark/light theme switching automatically.

### 5.4 Minimal Working Panel Template

```html
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8" />
  <style>
    body {
      font-family: Adobe Clean, sans-serif;
      padding: 12px;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }
    button {
      padding: 6px 12px;
      cursor: pointer;
    }
    #output {
      font-size: 12px;
      color: #aaa;
      white-space: pre-wrap;
    }
  </style>
</head>
<body>
  <h3>My Plugin</h3>
  <button id="infoBtn">Get Project Info</button>
  <div id="output">Click the button above.</div>

  <script src="index.js"></script>
</body>
</html>
```

---

## 6. index.js — Plugin Logic Patterns

```js
const ppro = require("ppro");

// Wait for the panel to be ready
document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("infoBtn").addEventListener("click", onInfoClick);
});

async function onInfoClick() {
  const output = document.getElementById("output");
  try {
    const project = ppro.app.activeProject;
    if (!project) {
      output.textContent = "No active project.";
      return;
    }
    const seq = project.activeSequence;
    output.textContent = [
      `Project: ${project.name}`,
      `Sequence: ${seq ? seq.name : "None"}`,
      `Frame Rate: ${seq ? seq.timebase : "—"}`,
    ].join("\n");
  } catch (err) {
    output.textContent = `Error: ${err.message}`;
  }
}
```

Key patterns:
- Always wrap API calls in `try/catch` — Premiere can throw if there's no
  active project or sequence
- Check for `null`/`undefined` before accessing nested objects
  (e.g. `project.activeSequence` can be null)
- Use `document.addEventListener("DOMContentLoaded", ...)` as the entry point,
  not top-level code

---

## 7. Working with the UXP Developer Tool (UDT)

### 7.1 Loading a Plugin

1. Open Premiere Pro (must be running before UDT can connect)
2. Open UDT → it should show Premiere in the left pane
3. Click **Add Plugin** → navigate to your plugin's `manifest.json`
4. Click **Load & Watch** — plugin loads and UDT watches for file changes

### 7.2 Hot Reload

- Changes to `index.html` and `index.js` → auto-reloaded by Watch & Reload
- Changes to `manifest.json` → **must manually Unload then Load & Watch again**

### 7.3 Debugging

UDT includes Chrome DevTools-style debugging. Click the **debug icon** next to
a loaded plugin to open the inspector. Use `console.log()` freely — output
appears in the DevTools console.

### 7.4 Accessing the Plugin Panel

If the panel is closed, re-open it via: **Window > UXP Plugins > [Plugin Name]**

### 7.5 Hiding a Plugin from the Menu

To create a background/startup plugin that doesn't appear in the menu:

```json
// In manifest.json, under the entrypoint:
"hostUIContext": {
  "hideFromMenu": true
}
```

---

## 8. TypeScript Support

TypeScript definitions for Premiere's UXP APIs are available. To enable:

1. Copy `types.d.ts` from the sample SDK to the root of your plugin folder
2. VS Code will pick up the types automatically for autocomplete and type checking

Sample SDK location: https://github.com/AdobeDocs/uxp-premiere-pro-samples

---

## 9. Packaging & Distribution

### 9.1 Package as .ccx

In UDT: select your plugin → click **Package** → produces a `.ccx` file.
Users install `.ccx` by double-clicking it (Creative Cloud Desktop handles the rest).

### 9.2 Adobe Marketplace

To publish publicly:
- Submit via the [Adobe Developer Distribution portal](https://developer.adobe.com/developer-distribution/)
- Plugin is reviewed by Adobe before appearing in the Marketplace
- Users find installed plugins under **Window > UXP Plugins** in Premiere

### 9.3 Enterprise / Silent Install

Use the **Unified Plugin Installer Agent (UPIA)** CLI tool for automated
deployment:

```bash
# macOS
cd "/Library/Application Support/Adobe/Adobe Desktop Common/RemoteComponents/UPI/UnifiedPluginInstallerAgent/UnifiedPluginInstallerAgent.app/Contents/macOS"

# Windows
cd "C:\Program Files\Common Files\Adobe\Adobe Desktop Common\RemoteComponents\UPI\UnifiedPluginInstallerAgent"

# Install
./UnifiedPluginInstallerAgent --install /path/to/plugin.ccx
```

---

## 10. Permissions Reference

Declare all required permissions in `manifest.json`:

```json
"requiredPermissions": {
  "localFileSystem": "request",       // "request", "plugin", or "fullAccess"
  "network": {
    "domains": [
      "https://api.example.com",
      "wss://realtime.example.com"
    ]
  },
  "ipc": {
    "enablePluginCommunication": true  // Cross-plugin messaging
  },
  "clipboard": "readAndWrite",
  "webview": {
    "allow": "yes",
    "domains": ["https://embed.example.com"]
  }
}
```

Users are shown a permissions dialog on first install. Keep permissions minimal
— requesting `fullAccess` to the filesystem will trigger warnings that can
reduce install rates.

---

## 11. Common Pitfalls & Solutions

| Problem | Cause | Fix |
|---|---|---|
| Plugin doesn't appear in Premiere | UDT not connected / Premiere not running | Restart Premiere, reconnect UDT |
| Manifest changes not reflected | Watch & Reload doesn't handle manifest | Manually Unload → Load & Watch |
| `ppro is not defined` | Wrong require path | Use `require("ppro")` exactly |
| CSS layout broken | Unsupported CSS property | Switch to Flexbox; test in UDT |
| Network request blocked | Domain not declared in manifest | Add domain to `requiredPermissions.network.domains` |
| `activeSequence` is null | No sequence open in Premiere | Always null-check before use |
| Plugin works in UDT but not after install | Permissions mismatch | Ensure manifest permissions match what the code actually does |

---

## 12. After Effects — What to Do Instead

Since UXP panels are **not yet available in After Effects**, recommend these
alternatives depending on the use case:

- **Automation / batch operations**: Use ExtendScript (`.jsx` files), loaded via
  **File > Scripts > Run Script File** or auto-launched from the Scripts folder
- **Panel UI needed**: Use a CEP extension (HTML/JS/CSS + ExtendScript bridge) —
  note that CEP 12 is the last version; no new features will be added
- **Watch for**: Adobe has UXP for AE on their roadmap with no confirmed date;
  check the [Creative Cloud Developer Forums](https://forums.creativeclouddeveloper.com)
  for updates

---

## 13. Key URLs

| Resource | URL |
|---|---|
| Official Premiere UXP Docs | https://developer.adobe.com/premiere-pro/uxp/ |
| Sample SDK (GitHub) | https://github.com/AdobeDocs/uxp-premiere-pro-samples |
| Developer Distribution Portal | https://developer.adobe.com/developer-distribution/ |
| CC Developer Forums | https://forums.creativeclouddeveloper.com |
| Bolt UXP (open-source framework) | https://hyperbrew.co/resources/bolt-uxp/ |
| Developer Newsletter / Office Hours | https://developer.adobe.com/developers-live |
