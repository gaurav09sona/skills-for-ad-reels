# One-Shot Tasks — Design Spec

**Date:** 2026-07-07  
**Status:** Draft — pending user review

## Goal

Let players manually create **one-shot tasks** from the Tasks screen. A one-shot task disappears after it is completed once — the same lifecycle as tasks spawned by delegate perks (`is_one_time=True`, auto-deactivate on complete, reactivate on rollback).

## Background

The engine already supports one-time tasks for perk delegation:

| Behavior | Where |
|----------|-------|
| `is_one_time` + `assigned_player_id` on `Task` | `server/app/storage/models.py` |
| Deactivate on complete | `GameEngine.complete_task` |
| Reactivate on rollback | `GameEngine.rollback_event` |
| Only assignee sees on dashboard | `isTaskVisibleToPlayer` in `web/src/api.ts` |
| Quick-chore highlight + stacking | `web/src/turnState.ts` |

Manual task creation (`POST /api/v1/tasks`) does **not** expose `is_one_time` or `assigned_player_id` today. This feature wires those existing fields through create API + Task form UI.

**No database migration required.**

## Requirements

1. Task form offers a **One-shot** checkbox (off by default).
2. When one-shot is checked:
   - **Take turns** is disabled and forced off (mutually exclusive, same as perk-spawned tasks).
   - Creator picks **who should complete it** (assignee).
3. On completion, task is deactivated (`is_active=False`) — already handled by engine.
4. On event rollback, task is reactivated — already handled by engine.
5. Assignee-only visibility on dashboard — already handled by `isTaskVisibleToPlayer`.
6. One-shot flag and assignee are **immutable** after creation (not in `PATCH`).
7. Room scopes remain supported on one-shot tasks.

## Assignee selection

| Household size | Behavior |
|----------------|----------|
| 1 active player | `assigned_player_id` = creator (self-assign) |
| 2 active players | Auto-assign to the other player if request omits `assigned_player_id` (matches perk delegate default) |
| 3+ active players | `assigned_player_id` required in API; UI shows partner picker |

Assignee must be an active player in the same household (not necessarily “the other” player — self-assign is allowed).

## API

### `TaskCreateRequest` — add fields

```python
is_one_time: bool = False
assigned_player_id: str | None = None
```

### Validation (`GameEngine.create_task`)

- `is_one_time=True` + `alternates_turns=True` → `ValueError("One-shot tasks cannot alternate turns")`
- `assigned_player_id` not in household active players → `ValueError("Assignee not found")`
- `is_one_time=True` + 3+ players + no `assigned_player_id` → `ValueError("One-shot task requires choosing who completes it")`
- `is_one_time=False` + `assigned_player_id` set → ignore assignee (or reject — **reject** to avoid confusion)

### `TaskUpdateRequest`

No changes. `is_one_time` and `assigned_player_id` are create-only.

### `TaskPublic`

Already exposes `is_one_time` and `assigned_player_id`.

## UI

### Task form (`TaskForm`)

- Checkbox: **One-shot** — “Disappears after one completion”
- When checked: disable Take turns checkbox; show assignee `<select>` when `players.length > 2` (reuse pattern from `PerksView` delegate picker)
- Pass `players` and `me` into `TaskForm` from `TasksView`

### Tasks list (`TasksView`)

- Badge for one-shot tasks: **one-time** (admin list is not always “for you” — e.g. partner viewing their assigned task)
- Show assignee name when useful: e.g. “→ Jordan” muted suffix when viewing as household manager on a task assigned to someone else (optional polish; skip if only visible tasks are shown)

Because `App.tsx` filters tasks with `isTaskVisibleToPlayer`, the Tasks page only lists one-shot tasks **assigned to the current player** (plus all shared recurring tasks). This matches perk-spawned task visibility.

### Dashboard

No changes — existing `isAssignedPerkTask` / `taskTurnClass` / stacking already key off `is_one_time` + `assigned_player_id`.

## Approaches considered

| Approach | Pros | Cons |
|----------|------|------|
| **A. Reuse `is_one_time` (recommended)** | No migration; same code paths as perks; stacking/highlight free | Slightly overloaded name vs “perk task” |
| B. New `is_ephemeral` column | Clearer naming | Migration + duplicate logic |
| C. One-shot as perk slug | No API change | Wrong UX; costs coins; ties to shop |

**Recommendation:** Approach A.

## Testing

| Layer | Cases |
|-------|-------|
| Engine | Create one-shot; reject one-shot+turns; auto-assign with 2 players; require assignee with 3+; complete deactivates; rollback reactivates |
| API | POST with `is_one_time`; validation errors; GET reflects flags |
| Web API client | `createTask` sends new fields |
| TaskForm | Checkbox disables turns; submits assignee |
| TasksView | createTask called with one-shot payload |

Run: `sh scripts/test_all.sh`

## Out of scope

- Converting existing recurring tasks to one-shot via edit
- New perk types
- Separate “one-shot templates” or recurrence
- Showing creator-only one-shot tasks on assigner's Tasks page (same as perk delegate today)
