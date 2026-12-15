# Task "Since Last Done" Timer — Design Spec

**Date:** 2026-07-07  
**Status:** Approved (urgency thresholds confirmed by user)

## Goal

Show a live "time since last completed" label on each quick-chore task button. The label grows more prominent as the chore gets overdue, ending in red after one week.

## User-visible behavior

### Where it appears

- **Quick chores** on the dashboard (`QuickChoreButton`) — primary surface.
- Not on the admin Tasks list (`/tasks`) in v1; that view is for editing definitions, not doing chores.

### Label text (two largest units)

| Elapsed time | Format | Example |
|--------------|--------|---------|
| &lt; 1 hour | `Xm Ys` | `4m 12s` |
| &lt; 1 day | `Xh Ym` | `3h 05m` |
| &lt; 7 days | `Xd Yh` | `2d 6h` |
| &lt; 30 days | `Xw Yd` | `1w 3d` |
| &lt; 365 days | `Xmo Yd` | `4mo 2d` |
| ≥ 365 days | `Xy Ymo` | `1y 2mo` |

Units use floor division on fixed durations (60s, 60m, 24h, 7d, 30d, 12mo). No external date library.

### Urgency styling (fixed thresholds, tunable later)

| Elapsed since last completion | Visual tier | CSS class |
|-------------------------------|-------------|-----------|
| &lt; 12 hours | Barely visible (low opacity, muted) | `task-since--fresh` |
| 12 hours – 7 days | Normal visibility | `task-since--normal` |
| &gt; 7 days | Red / urgent | `task-since--urgent` |

### Never completed

- Hide the timer entirely (`null` label). No "never" text in v1.

### Whose completion counts

- **Household-wide** last confirmed `TaskEvent` for that `task_id` (any player). Matches how turn state already reads all events for a task.

### Live updates

- Tick every **1 second** while any visible chore is &lt; 1 hour old (needs second precision).
- Tick every **60 seconds** otherwise (minute/hour/day precision is enough).
- `useNow` hook centralizes the clock; components derive label + tier from `now` and `last_completed_at`.

## Architecture

### Problem: events list is insufficient

`GET /events` returns only the 20 most recent events. A task completed weeks ago may not appear there. **Do not** derive last completion from the client events array.

### Solution: expose `last_completed_at` on tasks API

1. Add `TaskEventRepository.last_completed_at_by_household(household_id) -> dict[str, datetime]` — single SQL `GROUP BY task_id` with `MAX(created_at)` for confirmed events.
2. Add `last_completed_at: str | null` (ISO) to `TaskPublic` and web `Task` type.
3. Populate in `tasks_public()` via one batch query per household (not N+1 per task).

### Frontend modules

| Module | Responsibility |
|--------|----------------|
| `web/src/taskSince.ts` | `formatTimeSince(ms)`, `taskSinceUrgency(ms)`, `taskSinceTickInterval(ms)` |
| `web/src/hooks/useNow.ts` | Returns current `Date`, re-renders on interval |
| `web/src/components/TaskSinceLabel.tsx` | `<time datetime=…>` with tier class |
| `QuickChoreButton.tsx` | Renders `TaskSinceLabel` when `task.last_completed_at` set |

### Data flow

```
GET /tasks  →  TaskPublic.last_completed_at (ISO)
                    ↓
DashboardView → QuickChoreList → QuickChoreButton
                    ↓
              useNow(tickInterval) + formatTimeSince(now - lastCompleted)
                    ↓
              CSS tier class on .task-since
```

After complete/rollback/sync, refreshed tasks carry updated `last_completed_at`.

## Accessibility

- Use semantic `<time dateTime={iso}>` with visible relative text.
- `aria-label` like `Last done 3 hours 5 minutes ago` (full words for screen readers).

## Testing

| Layer | What to test |
|-------|----------------|
| Server | `last_completed_at_by_household` repo; tasks list includes correct ISO/null |
| `taskSince.ts` | Format boundaries, urgency tiers, tick interval selection |
| `TaskSinceLabel` | Renders tier class + text; hidden when null |
| `QuickChoreButton` | Shows/hides label; updates after prop change |
| `api.test.ts` | `Task` type includes `last_completed_at` |

## Out of scope (v1)

- Per-task configurable overdue intervals
- Timer on admin Tasks view or History view
- Server-side relative strings (all formatting client-side)

## Future extension

- Move urgency thresholds to household settings or per-task `expected_interval_hours`.
- Optional sort quick chores by staleness.
