# manifest.json reference (manifestVersion 5)

Minimal panel manifest:

```json
{
  "id": "com.yourname.pluginid",
  "name": "Human Readable Name",
  "shortname": "shortid",
  "version": "1.0.0",
  "main": "index.html",
  "host": { "app": "premierepro", "minVersion": "25.6.0" },
  "manifestVersion": 5,
  "requiredPermissions": {},
  "entrypoints": [
    {
      "id": "mainpanel",
      "type": "panel",
      "minimumSize": { "width": 230, "height": 240 },
      "maximumSize": { "width": 2000, "height": 2000 },
      "preferredDockedSize": { "width": 240, "height": 320 },
      "preferredFloatingSize": { "width": 320, "height": 360 },
      "label": { "default": "Human Readable Name" },
      "icons": [
        { "width": 23, "height": 23, "path": "icons/dark.svg",
          "scale": [1, 2], "theme": ["darkest", "dark", "medium"] },
        { "width": 23, "height": 23, "path": "icons/light.svg",
          "scale": [1, 2], "theme": ["lightest", "light"] }
      ]
    }
  ],
  "icons": [
    { "width": 48, "height": 48, "path": "icons/plugin-icon.svg",
      "scale": [1, 2], "theme": ["all"], "species": ["pluginList"] }
  ]
}
```

## Fields

- `id` — reverse-DNS, globally unique. Changing it makes a *new* plugin.
- `host.app` — `"premierepro"`, `"photoshop"`, `"indesign"`, `"aftereffects"`, etc.
- `host.minVersion` — oldest app version allowed to load it. Must be ≥ the "Since"
  version of every API you call, or the call throws at runtime.
- `manifestVersion` — `5` is current.
- `requiredPermissions` — omit / `{}` when you only script the host. Add
  `"localFileSystem": "request"`, `"network": { "domains": [...] }`,
  `"clipboard": "readAndWrite"` only if actually used. Fewer permissions = fewer
  install warnings.
- `entrypoints[].type` — `"panel"` for a dockable UI; `"command"` for a menu action
  with no persistent UI.
- `icons` (top-level, `species: ["pluginList"]`) — 48px icon in the plugin list.
  Entry-point `icons` (23px) show on the panel tab.

## Common load failures

- Plugin won't load / greyed out → `host.minVersion` higher than the running app,
  or wrong `host.app`.
- Panel blank → JS error on load; open **Debug → Console** in UDT.
- Manifest edits not picked up → **Remove** and **Add Plugin** again (Reload only
  re-runs JS/HTML, not the manifest).
