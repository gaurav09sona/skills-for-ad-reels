# Task Scopes & Remove Categories — Design Spec

**Date:** 2026-07-03  
**Status:** Approved

## Goal

Allow cleaning tasks to be completed per-room with individual rewards, plus a "Whole apartment" shortcut. Remove task categories as unnecessary complexity.

## Requirements

1. Remove `category` from tasks (DB, API, engine, UI).
2. Tasks may optionally define **scopes** — room/area options with per-scope XP and coins.
3. Completing a scoped task requires choosing a scope (or "Whole apartment").
4. "Whole apartment" is a virtual option: one event, rewards = sum of all room scopes, `scope_id = "whole_apartment"`.
5. Tasks without scopes complete with a single tap (unchanged behavior).
6. History shows scope label when present (e.g. "Cleaning — Kitchen").

## Data Model

### `tasks.scopes` (JSON text, nullable)

```json
[
  { "id": "kitchen", "label": "Kitchen", "xp": 15, "coins": 8 },
  { "id": "bathroom", "label": "Bathroom", "xp": 12, "coins": 6 }
]
```

- Empty/null = no scope picker.
- Scope IDs are slugified labels, unique within the task.

### `task_events.scope_id` (string, nullable)

- Null for plain completions.
- Room scope id or `"whole_apartment"`.

### Removed

- `tasks.category`

## API

### `POST /tasks/{id}/complete`

Optional body: `{ "scope_id": "kitchen" }`

- Scoped task + missing/invalid scope → 400.
- Unscoped task → body ignored.
- `scope_id: "whole_apartment"` → sum of all scope rewards, one event.

### Task create/update

- Remove `category` from request/response.
- Add optional `scopes` array on create/update.

### Event response

- Add `scope_id` and `scope_label` to `TaskEventPublic`.

## UI

### Dashboard

- Scoped task tap → modal/picker with room buttons (label + rewards) + "Whole apartment".
- Unscoped task → single tap.

### Task form

- Remove category dropdown.
- Optional "Room options" section: add/remove rows (label, XP, coins).

### Tasks list

- Remove category badge.

## Turns & Mastery

Unchanged — one completion = one turn tick, one mastery tick.

## Default Seed (Cleaning task)

| Room        | XP | Coins |
|-------------|----|-------|
| Home office | 8  | 4     |
| Bedroom     | 10 | 5     |
| Living room | 12 | 6     |
| Balcony     | 10 | 5     |
| Bathroom    | 12 | 6     |
| Kitchen     | 15 | 8     |

Whole apartment reward = sum (67 XP, 34 coins).

## Migration

Alembic revision: add columns, drop `category`, backfill existing tasks with `scopes = null`.
