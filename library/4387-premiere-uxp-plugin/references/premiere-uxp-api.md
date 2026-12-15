# Premiere Pro UXP API — verified patterns

Module: `const ppro = require("premierepro");`
All APIs below are **Since 25.6** (present in Premiere Pro 26). Set
`host.minVersion` to `"25.6.0"` if you use them.

## Project + traversal

```js
const project = await ppro.Project.getActiveProject();   // null if none open
const root    = await project.getRootItem();             // a FolderItem (the bin root)
const items   = await root.getItems();                   // Promise<ProjectItem[]>
```

- `getItems()` lives on **FolderItem**, not generic ProjectItem. To recurse into a
  child bin, cast: `const folder = ppro.FolderItem.cast(item);` — truthy means the
  item is a bin; then `await folder.getItems()`.
- `item.name` — string property (read-only).
- `item.getColorLabelIndex()` → `Promise<number>` (0-based).

Recursive scan:

```js
async function collect(folder, out = []) {
  for (const item of await folder.getItems()) {
    out.push(item);
    const sub = ppro.FolderItem.cast(item);
    if (sub) await collect(sub, out);
  }
  return out;
}
```

## Mutations (actions)

Every change is an **Action** created on the item, added to a CompoundAction,
run inside `lockedAccess` → `executeTransaction` (see SKILL.md — this is where the
"script object is no longer valid" error comes from). Action factories on items:

- `item.createSetColorLabelAction(index)` — index **0-15**, 0-based. The index is a
  **slot position** in the user's Label Group, not a fixed color. So a `01_` name
  → index 0 → whatever color slot 1 holds.
- `item.createSetNameAction(name)` — rename.
- `rootItem.createMoveItemAction(item, targetFolder)` — move into a bin.
- `folder.createBinAction(name)` / `createSmartBinAction(name, query)`.

`project.executeTransaction(cb, undoString)` — `cb(compoundAction)` is sync;
`compoundAction.addAction(action)`. The whole transaction is one undo step.

## Color label index → default color names

`set_color_label` maps 0-15 to the *default* group:
0 Violet · 1 Iris · 2 Caribbean · 3 Lavender · 4 Cerulean · 5 Forest · 6 Rose ·
7 Mango · 8 Purple · 9 Blue · 10 Teal · 11 Magenta · 12 Tan · 13 Green · 14 Brown
· 15 Yellow.

But users can rename/recolor the Label Group (right-click item → Label → Select
Label Group), so treat the index as a position, not a color. If a naming-prefix
scheme (`01`→0, `02`→1…) comes out shifted by one, the base is the thing to flip.

## Gotchas specific to Premiere

- `getActiveProject()` returns undefined if called before the project finishes
  loading — guard with a null check and a user-facing "No project open".
- Don't hold ProjectItem references across long async gaps or background app
  activity; re-fetch right before mutating to avoid stale-object errors.
- `executeTransaction` callback must be synchronous — no `await` inside.
