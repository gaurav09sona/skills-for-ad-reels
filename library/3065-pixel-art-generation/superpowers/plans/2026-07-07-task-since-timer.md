# Task "Since Last Done" Timer — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Show a live relative "time since last done" on each quick-chore button, with escalating visibility (barely visible → normal → red) and tiered unit formatting.

**Architecture:** Server adds `last_completed_at` to `TaskPublic` via a single `GROUP BY` query per household. Client formats relative time in `taskSince.ts`, ticks with `useNow`, and renders `TaskSinceLabel` inside `QuickChoreButton`. No new API routes — extend existing `GET /tasks`.

**Tech Stack:** FastAPI, SQLAlchemy, pytest; React 18, Vite, Vitest

**Spec:** `docs/superpowers/specs/2026-07-07-task-since-timer-design.md`

---

## File Structure Summary

| Action | Path | Responsibility |
|--------|------|----------------|
| Modify | `server/app/storage/repositories/protocols.py` | Add `last_completed_at_by_household` to protocol |
| Modify | `server/app/storage/repositories/sqlite.py` | SQL implementation |
| Modify | `server/app/api/schemas.py` | `last_completed_at` on `TaskPublic` |
| Modify | `server/app/api/serializers.py` | Batch lookup in `tasks_public` / `task_public` |
| Create | `server/tests/test_task_last_completed.py` | Repo + API tests |
| Modify | `web/src/api.ts` | `last_completed_at` on `Task` type |
| Modify | `web/src/api.test.ts` | Type/parse regression |
| Create | `web/src/taskSince.ts` | Format + urgency + tick interval |
| Create | `web/src/taskSince.test.ts` | Unit tests |
| Create | `web/src/hooks/useNow.ts` | Interval-driven clock hook |
| Create | `web/src/hooks/useNow.test.ts` | Hook tests |
| Create | `web/src/components/TaskSinceLabel.tsx` | Accessible `<time>` label |
| Create | `web/src/components/TaskSinceLabel.test.tsx` | Component tests |
| Modify | `web/src/components/QuickChoreButton.tsx` | Render label |
| Modify | `web/src/components/QuickChoreList.test.tsx` | Timer visibility regression |
| Modify | `web/src/styles/base.css` | `.task-since` tier styles |

---

### Task 1: Repository — last completion per task

**Files:**
- Modify: `server/app/storage/repositories/protocols.py`
- Modify: `server/app/storage/repositories/sqlite.py`
- Create: `server/tests/test_task_last_completed.py`

- [ ] **Step 1: Write failing test**

Add to `server/tests/test_task_last_completed.py`:

```python
from datetime import datetime, timezone

from app.storage.repositories.protocols import TaskEvent


def test_last_completed_at_by_household_returns_latest_per_task(repositories, household):
    repos = repositories
    h = household
    player = repos.players.get(h.player1_id)
    dishes = repos.tasks.get_by_id(h.dishes_task_id)
    cooking = repos.tasks.get_by_id(h.cooking_task_id)

    older = datetime(2026, 6, 1, 10, 0, 0, tzinfo=timezone.utc)
    newer = datetime(2026, 6, 10, 10, 0, 0, tzinfo=timezone.utc)

  # Complete dishes twice (only latest counts)
    for created_at in (older, newer):
        repos.events.create(
            TaskEvent(
                id=f"evt-dishes-{created_at.timestamp()}",
                household_id=h.id,
                task_id=dishes.id,
                player_id=player.id,
                source="web",
                device_id=None,
                client_event_id=None,
                xp_awarded=10,
                coins_awarded=5,
                cozy_delta=0,
                mastery_delta=10,
                scope_id=None,
                status="confirmed",
                created_at=created_at,
            )
        )
    repos.events.create(
        TaskEvent(
            id="evt-cooking-1",
            household_id=h.id,
            task_id=cooking.id,
            player_id=player.id,
            source="web",
            device_id=None,
            client_event_id=None,
            xp_awarded=10,
            coins_awarded=5,
            cozy_delta=0,
            mastery_delta=10,
            scope_id=None,
            status="confirmed",
            created_at=older,
        )
    )

    result = repos.events.last_completed_at_by_household(h.id)

    assert result[dishes.id] == newer
    assert result[cooking.id] == older
    assert h.iot_task_id not in result  # never completed


def test_last_completed_at_ignores_non_confirmed(repositories, household):
    repos = repositories
    h = household
    player = repos.players.get(h.player1_id)
    task = repos.tasks.get_by_id(h.dishes_task_id)
    ts = datetime(2026, 6, 1, 10, 0, 0, tzinfo=timezone.utc)

    repos.events.create(
        TaskEvent(
            id="evt-pending",
            household_id=h.id,
            task_id=task.id,
            player_id=player.id,
            source="web",
            device_id=None,
            client_event_id=None,
            xp_awarded=0,
            coins_awarded=0,
            cozy_delta=0,
            mastery_delta=0,
            scope_id=None,
            status="pending",
            created_at=ts,
        )
    )

    result = repos.events.last_completed_at_by_household(h.id)
    assert task.id not in result
```

Adjust `TaskEvent` construction to match the actual dataclass fields in `protocols.py` (read file first if field names differ).

- [ ] **Step 2: Run test to verify it fails**

Run: `cd server && pytest tests/test_task_last_completed.py -v`  
Expected: FAIL — `last_completed_at_by_household` not defined

- [ ] **Step 3: Add protocol method**

In `server/app/storage/repositories/protocols.py`, extend `TaskEventRepository`:

```python
def last_completed_at_by_household(self, household_id: str) -> dict[str, datetime]: ...
```

- [ ] **Step 4: Implement in sqlite repo**

In `server/app/storage/repositories/sqlite.py`:

```python
from sqlalchemy import func

def last_completed_at_by_household(self, household_id: str) -> dict[str, datetime]:
    rows = self._db.execute(
        select(TaskEventRow.task_id, func.max(TaskEventRow.created_at))
        .where(
            TaskEventRow.household_id == household_id,
            TaskEventRow.status == "confirmed",
        )
        .group_by(TaskEventRow.task_id)
    ).all()
    return {task_id: created_at for task_id, created_at in rows}
```

- [ ] **Step 5: Run tests**

Run: `cd server && pytest tests/test_task_last_completed.py -v`  
Expected: PASS

---

### Task 2: API — `last_completed_at` on TaskPublic

**Files:**
- Modify: `server/app/api/schemas.py`
- Modify: `server/app/api/serializers.py`
- Modify: `server/tests/test_task_last_completed.py`

- [ ] **Step 1: Write failing API test**

Append to `server/tests/test_task_last_completed.py`:

```python
def test_tasks_list_includes_last_completed_at(client, household):
    h = household
    switch(client, h.player1_id)

    client.post(f"/api/v1/tasks/{h.dishes_task_id}/complete")
    response = client.get("/api/v1/tasks")
    assert response.status_code == 200
    dishes = next(t for t in response.json() if t["id"] == h.dishes_task_id)
    cooking = next(t for t in response.json() if t["id"] == h.cooking_task_id)

    assert dishes["last_completed_at"] is not None
    assert cooking["last_completed_at"] is None
```

Use the project's `switch` helper from `conftest.py`.

- [ ] **Step 2: Run test to verify it fails**

Run: `cd server && pytest tests/test_task_last_completed.py::test_tasks_list_includes_last_completed_at -v`  
Expected: FAIL — key missing or assertion on `None`

- [ ] **Step 3: Extend schema**

In `server/app/api/schemas.py`, add to `TaskPublic`:

```python
last_completed_at: str | None = None
```

- [ ] **Step 4: Wire serializer**

In `server/app/api/serializers.py`:

```python
def tasks_public(
    repos: Repositories,
    household_id: str,
    tasks: list[Task],
    *,
    player: Player | None = None,
) -> list[TaskPublic]:
    players = repos.players.list_active(household_id)
    last_completed = repos.events.last_completed_at_by_household(household_id)
    return [
        task_public(
            t,
            repos=repos,
            players=players,
            player=player,
            last_completed_at=last_completed.get(t.id),
        )
        for t in tasks
    ]
```

Add optional `last_completed_at: datetime | None = None` to `task_public` and include in `TaskPublic`:

```python
last_completed_at=last_completed_at.isoformat() if last_completed_at else None,
```

Ensure `create_task` / `patch_task` paths that call `task_public` without the batch map still default to `None` (correct for brand-new tasks).

- [ ] **Step 5: Run tests**

Run: `cd server && pytest tests/test_task_last_completed.py tests/test_health_and_public.py -v`  
Expected: PASS

---

### Task 3: Client types

**Files:**
- Modify: `web/src/api.ts`
- Modify: `web/src/api.test.ts`

- [ ] **Step 1: Add field to Task interface**

In `web/src/api.ts`:

```typescript
export interface Task {
  // ...existing fields
  last_completed_at: string | null;
}
```

Update any test fixtures that construct `Task` objects (grep `default_xp:` in `*.test.ts*`).

- [ ] **Step 2: Extend api.test.ts if tasks are parsed**

If `api.test.ts` has a tasks fixture assertion, add:

```typescript
expect(task.last_completed_at).toBeNull();
```

- [ ] **Step 3: Run web tests**

Run: `cd web && npm test -- api.test.ts`  
Expected: PASS (fix fixture compile errors if any)

---

### Task 4: `taskSince.ts` — format and urgency

**Files:**
- Create: `web/src/taskSince.ts`
- Create: `web/src/taskSince.test.ts`

- [ ] **Step 1: Write failing tests**

Create `web/src/taskSince.test.ts`:

```typescript
import { describe, expect, it } from "vitest";
import {
  formatTimeSince,
  taskSinceTickInterval,
  taskSinceUrgency,
} from "./taskSince";

const MIN = 60_000;
const HOUR = 60 * MIN;
const DAY = 24 * HOUR;
const WEEK = 7 * DAY;
const MONTH = 30 * DAY;
const YEAR = 365 * DAY;

describe("formatTimeSince", () => {
  it("formats minutes and seconds under one hour", () => {
    expect(formatTimeSince(4 * MIN + 12_000)).toBe("4m 12s");
  });

  it("formats hours and minutes under one day", () => {
    expect(formatTimeSince(3 * HOUR + 5 * MIN)).toBe("3h 05m");
  });

  it("formats days and hours under one week", () => {
    expect(formatTimeSince(2 * DAY + 6 * HOUR)).toBe("2d 6h");
  });

  it("formats weeks and days under one month", () => {
    expect(formatTimeSince(WEEK + 3 * DAY)).toBe("1w 3d");
  });

  it("formats months and days under one year", () => {
    expect(formatTimeSince(4 * MONTH + 2 * DAY)).toBe("4mo 2d");
  });

  it("formats years and months at one year or more", () => {
    expect(formatTimeSince(YEAR + 2 * MONTH)).toBe("1y 2mo");
  });
});

describe("taskSinceUrgency", () => {
  it("returns fresh under 12 hours", () => {
    expect(taskSinceUrgency(11 * HOUR)).toBe("fresh");
  });

  it("returns normal from 12 hours through one week", () => {
    expect(taskSinceUrgency(12 * HOUR)).toBe("normal");
    expect(taskSinceUrgency(WEEK)).toBe("normal");
  });

  it("returns urgent after one week", () => {
    expect(taskSinceUrgency(WEEK + 1)).toBe("urgent");
  });
});

describe("taskSinceTickInterval", () => {
  it("ticks every second under one hour", () => {
    expect(taskSinceTickInterval(30 * MIN)).toBe(1000);
  });

  it("ticks every minute at one hour or more", () => {
    expect(taskSinceTickInterval(HOUR)).toBe(60_000);
  });
});
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `cd web && npm test -- taskSince.test.ts`  
Expected: FAIL — module not found

- [ ] **Step 3: Implement**

Create `web/src/taskSince.ts`:

```typescript
export type TaskSinceUrgency = "fresh" | "normal" | "urgent";

const MIN = 60_000;
const HOUR = 60 * MIN;
const DAY = 24 * HOUR;
const WEEK = 7 * DAY;
const MONTH = 30 * DAY;
const YEAR = 365 * DAY;

const FRESH_MAX = 12 * HOUR;
const URGENT_MIN = WEEK;

export function formatTimeSince(elapsedMs: number): string {
  const ms = Math.max(0, elapsedMs);

  if (ms < HOUR) {
    const m = Math.floor(ms / MIN);
    const s = Math.floor((ms % MIN) / 1000);
    return `${m}m ${s}s`;
  }
  if (ms < DAY) {
    const h = Math.floor(ms / HOUR);
    const m = Math.floor((ms % HOUR) / MIN);
    return `${h}h ${String(m).padStart(2, "0")}m`;
  }
  if (ms < WEEK) {
    const d = Math.floor(ms / DAY);
    const h = Math.floor((ms % DAY) / HOUR);
    return `${d}d ${h}h`;
  }
  if (ms < MONTH) {
    const w = Math.floor(ms / WEEK);
    const d = Math.floor((ms % WEEK) / DAY);
    return `${w}w ${d}d`;
  }
  if (ms < YEAR) {
    const mo = Math.floor(ms / MONTH);
    const d = Math.floor((ms % MONTH) / DAY);
    return `${mo}mo ${d}d`;
  }
  const y = Math.floor(ms / YEAR);
  const mo = Math.floor((ms % YEAR) / MONTH);
  return `${y}y ${mo}mo`;
}

export function taskSinceUrgency(elapsedMs: number): TaskSinceUrgency {
  const ms = Math.max(0, elapsedMs);
  if (ms < FRESH_MAX) return "fresh";
  if (ms <= URGENT_MIN) return "normal";
  return "urgent";
}

export function taskSinceTickInterval(elapsedMs: number): number {
  return elapsedMs < HOUR ? 1000 : 60_000;
}

export function elapsedMsSince(iso: string, now: Date): number {
  return now.getTime() - new Date(iso).getTime();
}
```

- [ ] **Step 4: Run tests**

Run: `cd web && npm test -- taskSince.test.ts`  
Expected: PASS

---

### Task 5: `useNow` hook

**Files:**
- Create: `web/src/hooks/useNow.ts`
- Create: `web/src/hooks/useNow.test.ts`

- [ ] **Step 1: Write failing test**

```typescript
import { renderHook, act } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { useNow } from "./useNow";

describe("useNow", () => {
  beforeEach(() => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date("2026-07-07T12:00:00.000Z"));
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it("returns current time and updates on interval", () => {
    const { result } = renderHook(() => useNow(1000));
    expect(result.current.toISOString()).toBe("2026-07-07T12:00:00.000Z");

    act(() => {
      vi.advanceTimersByTime(1000);
    });

    expect(result.current.toISOString()).toBe("2026-07-07T12:00:01.000Z");
  });
});
```

- [ ] **Step 2: Run test — expect FAIL**

Run: `cd web && npm test -- useNow.test.ts`

- [ ] **Step 3: Implement**

```typescript
import { useEffect, useState } from "react";

export function useNow(intervalMs: number): Date {
  const [now, setNow] = useState(() => new Date());

  useEffect(() => {
    const id = window.setInterval(() => setNow(new Date()), intervalMs);
    return () => window.clearInterval(id);
  }, [intervalMs]);

  return now;
}
```

- [ ] **Step 4: Run test — expect PASS**

---

### Task 6: `TaskSinceLabel` component

**Files:**
- Create: `web/src/components/TaskSinceLabel.tsx`
- Create: `web/src/components/TaskSinceLabel.test.tsx`

- [ ] **Step 1: Write failing test**

```typescript
import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi, beforeEach, afterEach } from "vitest";
import { TaskSinceLabel } from "./TaskSinceLabel";

describe("TaskSinceLabel", () => {
  beforeEach(() => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date("2026-07-07T15:05:00.000Z"));
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it("renders nothing when lastCompletedAt is null", () => {
    const { container } = render(<TaskSinceLabel lastCompletedAt={null} />);
    expect(container).toBeEmptyDOMElement();
  });

  it("renders relative time with urgency class", () => {
    render(
      <TaskSinceLabel lastCompletedAt="2026-07-07T12:00:00.000Z" />
    );

    const time = screen.getByText("3h 05m");
    expect(time).toHaveClass("task-since", "task-since--normal");
    expect(time).toHaveAttribute("datetime", "2026-07-07T12:00:00.000Z");
  });
});
```

- [ ] **Step 2: Run test — expect FAIL**

- [ ] **Step 3: Implement component**

```tsx
import { useMemo } from "react";
import {
  elapsedMsSince,
  formatTimeSince,
  taskSinceTickInterval,
  taskSinceUrgency,
} from "../taskSince";
import { useNow } from "../hooks/useNow";

interface Props {
  lastCompletedAt: string | null;
}

export function TaskSinceLabel({ lastCompletedAt }: Props) {
  const elapsedForTick = lastCompletedAt
    ? elapsedMsSince(lastCompletedAt, new Date())
    : 0;
  const now = useNow(taskSinceTickInterval(elapsedForTick));

  const { text, urgency } = useMemo(() => {
    if (!lastCompletedAt) {
      return { text: "", urgency: "fresh" as const };
    }
    const elapsed = elapsedMsSince(lastCompletedAt, now);
    return {
      text: formatTimeSince(elapsed),
      urgency: taskSinceUrgency(elapsed),
    };
  }, [lastCompletedAt, now]);

  if (!lastCompletedAt) return null;

  return (
    <time
      className={`task-since task-since--${urgency}`}
      dateTime={lastCompletedAt}
      aria-label={`Last done ${text} ago`}
    >
      {text}
    </time>
  );
}
```

- [ ] **Step 4: Run test — expect PASS**

---

### Task 7: Wire into QuickChoreButton + CSS

**Files:**
- Modify: `web/src/components/QuickChoreButton.tsx`
- Modify: `web/src/styles/base.css`
- Modify: `web/src/components/QuickChoreList.test.tsx`

- [ ] **Step 1: Write failing test**

In `QuickChoreList.test.tsx`, extend `baseTask`:

```typescript
last_completed_at: "2026-07-07T12:00:00.000Z",
```

Add test:

```typescript
it("shows since-last-done label when task has last_completed_at", () => {
  vi.useFakeTimers();
  vi.setSystemTime(new Date("2026-07-07T15:00:00.000Z"));

  renderList({
    entries: [{ task: { ...baseTask, last_completed_at: "2026-07-07T12:00:00.000Z" }, stackCount: null }],
  });

  expect(screen.getByText("3h 00m")).toBeInTheDocument();
  vi.useRealTimers();
});
```

- [ ] **Step 2: Run test — expect FAIL**

- [ ] **Step 3: Update QuickChoreButton**

Inside `.task-btn__meta`, after the name:

```tsx
import { TaskSinceLabel } from "./TaskSinceLabel";

// inside JSX, after task name:
<TaskSinceLabel lastCompletedAt={task.last_completed_at} />
```

- [ ] **Step 4: Add CSS to `web/src/styles/base.css`**

```css
.task-since {
  font-size: 0.85rem;
  font-weight: 600;
  line-height: 1.2;
}

.task-since--fresh {
  opacity: 0.35;
}

.task-since--normal {
  opacity: 0.85;
}

.task-since--urgent {
  opacity: 1;
  color: var(--error, #c62828);
}
```

Check if `--error` exists in theme tokens; if not, use an existing danger/red variable from the project's CSS variables.

- [ ] **Step 5: Fix all Task fixtures**

Grep `last_completed_at` across `web/src/**/*.test.*` and add `last_completed_at: null` to every `Task` literal.

- [ ] **Step 6: Run tests**

Run: `cd web && npm test -- QuickChoreList.test.ts TaskSinceLabel.test.ts taskSince.test.ts`  
Expected: PASS

---

### Task 8: Full verification

- [ ] **Step 1: Run full test suite**

Run: `sh scripts/test_all.sh`  
Expected: all green

- [ ] **Step 2: Manual smoke test**

1. Open dashboard — chores never done have no timer.
2. Complete a chore — timer appears as `0m 0s` (or `0m 1s`) in faint style.
3. (Optional) Temporarily lower thresholds in `taskSince.ts` to verify normal/red tiers.

---

## Urgency reference (locked for v1)

| Tier | Elapsed | Appearance |
|------|---------|------------|
| `fresh` | &lt; 12 h | opacity 0.35 |
| `normal` | 12 h – 7 d | opacity 0.85 |
| `urgent` | &gt; 7 d | red, full opacity |

Constants live in `taskSince.ts` (`FRESH_MAX`, `URGENT_MIN`) for easy future extraction to config.
