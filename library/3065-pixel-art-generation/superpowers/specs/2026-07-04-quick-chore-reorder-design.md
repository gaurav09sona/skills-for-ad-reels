# Quick Chore Reorder — Design Spec

**Date:** 2026-07-04  
**Status:** Approved (revised — server preferences)

## Goal

Let each player reorder their Quick chores list on the dashboard by press-and-drag (touch or mouse), without affecting other players' order. Order **syncs across devices** via server storage.

## Requirements

1. Hold (~250 ms) then drag to reorder rows in the Quick chores card.
2. A normal tap still completes the chore (or opens the scope picker) — drag must not steal taps.
3. Order is **per player** — Alex's layout is independent of Sam's.
4. Order persists on the server and syncs to all devices logged in as that player (or viewing that household via WebSocket).
5. New chores appear at the end until the player moves them.
6. Removed chores disappear from saved order silently.
7. Perk stacks (e.g. "Buy flowers ×3") move as a single row; order key is the perk group, not individual task IDs.
8. **Theme (dark/light) stays local** — `themePreference.ts` is unchanged; device appearance does not sync.

## Non-goals

- Syncing theme or other cosmetic UI prefs across devices.
- Reordering on the Tasks admin page (Quick chores only).
- Changing the server's default task list order for other views.

## Data Model

### Sort key

Each Quick chore row has a stable string key:

| Row type | Key format | Example |
|----------|------------|---------|
| Regular task | `task:{taskId}` | `task:t1` |
| Perk stack | `perk:{assignedPlayerId}:{name}` | `perk:pl-2:Buy flowers for Alex` |

### `player_preferences` table

| Column | Type | Notes |
|--------|------|-------|
| `player_id` | string PK, FK → `players.id` | One row per player |
| `quick_chore_order` | TEXT (JSON array) | `["task:t4","perk:pl-2:Buy flowers",...]` |

- Row created lazily on first reorder (or returns `[]` when missing).
- Debug DB reset clears preferences for household players (same as mastery).

### What stays local

| Preference | Storage | Reason |
|------------|---------|--------|
| `theme` (light/dark) | `localStorage` (`themePreference.ts`) | OK to differ per device |
| `last_player_id` | `localStorage` (`playerPreference.ts`) | Device convenience |
| `quick_chore_order` | **server** (`player_preferences`) | Must match across phones/tablets |

## Ordering Algorithm

`applyQuickChoreOrder(entries, savedKeys)` (client-side, same as before):

1. Build a map `key → entry` from current `quickChoreTasks()` output.
2. Emit entries whose keys appear in `savedKeys`, in saved order (skip missing keys).
3. Append any remaining entries in their default order.

Server stores the raw key array; merge with live tasks happens on the client after each fetch/sync.

## API

### `GET /api/v1/players/me/preferences`

Session player required.

Response:
```json
{ "quick_chore_order": ["task:t2", "task:t1"] }
```

Missing row → `{ "quick_chore_order": [] }`.

### `PUT /api/v1/players/me/preferences`

Body:
```json
{ "quick_chore_order": ["task:t2", "task:t1"] }
```

Validation:
- Must be a JSON array of strings.
- Each item must match `^task:` or `^perk:` prefix.
- Max 100 entries.

On success: commit + `broadcast_household_sync`.

## WebSocket sync

Extend `household_sync` payload:

```json
{
  "type": "household_sync",
  "player_preferences": {
    "pl-1": { "quick_chore_order": ["task:t2", "task:t1"] },
    "pl-2": { "quick_chore_order": [] }
  }
}
```

All household players' preferences included (typically 2 rows — negligible). Client updates in-memory map; dashboard re-renders when `me.id` entry changes.

## UI / Interaction

- Library: `@dnd-kit/core` + `@dnd-kit/sortable` (touch-friendly, activation delay).
- `PointerSensor` with `{ delay: 250, tolerance: 5 }` — distinguishes tap from drag.
- `KeyboardSensor` for accessibility.
- On drag end: optimistic UI update → `PUT` preferences → revert on error.
- Visual: dragging row gets elevated shadow; cursor `grab` / `grabbing`.

## Components

| File | Role |
|------|------|
| `server/.../player_preferences` | DB + repository + API |
| `turnState.ts` | `quickChoreEntryKey`, `applyQuickChoreOrder` |
| `useHouseholdState.ts` | Load/sync preferences, `handleQuickChoreReorder` |
| `QuickChoreList.tsx` | dnd-kit sortable list |
| `DashboardView.tsx` | Wire ordered list |
| `themePreference.ts` | **Unchanged** — local only |

## Testing

- Server: GET/PUT preferences, validation, per-player isolation, WS payload includes preferences.
- Client: `applyQuickChoreOrder`, API client URL/body, WS applies remote reorder.
- Component: drag callback triggers PUT; tap-to-complete regression.
