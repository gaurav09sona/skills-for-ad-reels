# One-Shot Tasks — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Let players create one-shot tasks from the Tasks screen that auto-deactivate after one completion, reusing existing `is_one_time` / `assigned_player_id` perk task mechanics.

**Architecture:** Extend `TaskCreateRequest` and `GameEngine.create_task` to accept `is_one_time` and `assigned_player_id` with validation mirroring perk delegate rules. Add Task form checkbox + optional assignee picker. No migration — fields already exist.

**Tech Stack:** FastAPI, SQLAlchemy, pytest; React 18, Vite, Vitest

**Spec:** `docs/superpowers/specs/2026-07-07-one-shot-tasks-design.md`

---

## File Structure Summary

| Action | Path | Responsibility |
|--------|------|----------------|
| Modify | `server/app/api/schemas.py` | `is_one_time`, `assigned_player_id` on create |
| Modify | `server/app/api/routes/tasks.py` | Pass new fields to engine |
| Modify | `server/app/engine/game.py` | Validation + repo create args |
| Create | `server/tests/test_engine_one_shot_tasks.py` | Engine rules + lifecycle |
| Modify | `server/tests/test_tasks_crud.py` | API create one-shot |
| Modify | `web/src/api.ts` | `createTask` payload types |
| Modify | `web/src/api.test.ts` | Client POST body |
| Modify | `web/src/components/TaskForm.tsx` | One-shot UI + assignee select |
| Modify | `web/src/components/TaskForm.test.tsx` | Form behavior |
| Modify | `web/src/views/TasksView.tsx` | Wire players + new fields |
| Modify | `web/src/views/TasksView.test.tsx` | Integration with createTask |
| Modify | `web/src/App.tsx` | Pass `players` to `TasksView` |
| Modify | `web/src/views/TasksView.tsx` | Badge text `one-time` |

**Not modified:** `complete_task`, `rollback_event`, `turnState.ts`, migrations — already correct.

---

### Task 1: Engine — create one-shot task

**Files:**
- Modify: `server/app/engine/game.py` (`create_task`)
- Create: `server/tests/test_engine_one_shot_tasks.py`

- [ ] **Step 1: Write failing tests**

Create `server/tests/test_engine_one_shot_tasks.py`:

```python
import pytest

from app.engine.game import GameEngine


def test_create_one_shot_task_auto_assigns_partner(repos):
    repositories, session, h = repos
    creator = repositories.players.get_by_id(h.player1_id)
    partner = repositories.players.get_by_id(h.player2_id)
    engine = GameEngine(repositories)

    task = engine.create_task(
        player=creator,
        name="Fix shelf",
        default_xp=5,
        default_coins=2,
        is_one_time=True,
    )
    session.commit()

    assert task.is_one_time is True
    assert task.assigned_player_id == partner.id
    assert task.alternates_turns is False


def test_create_one_shot_with_explicit_assignee(repos):
    repositories, session, h = repos
    creator = repositories.players.get_by_id(h.player1_id)
    engine = GameEngine(repositories)

    task = engine.create_task(
        player=creator,
        name="Buy milk",
        default_xp=3,
        default_coins=1,
        is_one_time=True,
        assigned_player_id=h.player1_id,
    )
    session.commit()

    assert task.assigned_player_id == h.player1_id


def test_create_one_shot_rejects_turns(repos):
    repositories, session, h = repos
    creator = repositories.players.get_by_id(h.player1_id)
    engine = GameEngine(repositories)

    with pytest.raises(ValueError, match="cannot alternate turns"):
        engine.create_task(
            player=creator,
            name="Bad",
            default_xp=1,
            default_coins=0,
            is_one_time=True,
            alternates_turns=True,
        )


def test_create_one_shot_rejects_assigned_on_recurring(repos):
    repositories, session, h = repos
    creator = repositories.players.get_by_id(h.player1_id)
    engine = GameEngine(repositories)

    with pytest.raises(ValueError, match="assigned_player_id"):
        engine.create_task(
            player=creator,
            name="Bad",
            default_xp=1,
            default_coins=0,
            is_one_time=False,
            assigned_player_id=h.player2_id,
        )


def test_complete_one_shot_manual_task_deactivates(repos):
    repositories, session, h = repos
    creator = repositories.players.get_by_id(h.player1_id)
    partner = repositories.players.get_by_id(h.player2_id)
    engine = GameEngine(repositories)

    task = engine.create_task(
        player=creator,
        name="Hang picture",
        default_xp=8,
        default_coins=4,
        is_one_time=True,
    )
    session.commit()

    engine.complete_task(player=partner, task=task)
    session.commit()

    refreshed = repositories.tasks.get_by_id(task.id)
    assert refreshed is not None
    assert refreshed.is_active is False


def test_rollback_reactivates_manual_one_shot(repos):
    repositories, session, h = repos
    creator = repositories.players.get_by_id(h.player1_id)
    partner = repositories.players.get_by_id(h.player2_id)
    engine = GameEngine(repositories)

    task = engine.create_task(
        player=creator,
        name="Hang picture",
        default_xp=8,
        default_coins=4,
        is_one_time=True,
    )
    session.commit()

    event, _ = engine.complete_task(player=partner, task=task)
    session.commit()
    assert repositories.tasks.get_by_id(task.id).is_active is False

    engine.rollback_event(event, partner)
    session.commit()
    assert repositories.tasks.get_by_id(task.id).is_active is True
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd server && pytest tests/test_engine_one_shot_tasks.py -v`  
Expected: FAIL — `create_task()` got unexpected keyword argument `is_one_time`

- [ ] **Step 3: Implement `create_task` changes**

In `server/app/engine/game.py`, update `create_task` signature and body:

```python
def create_task(
    self,
    *,
    player: Player,
    name: str,
    default_xp: int,
    default_coins: int,
    alternates_turns: bool = False,
    scopes: list[dict] | None = None,
    is_one_time: bool = False,
    assigned_player_id: str | None = None,
) -> Task:
    name = name.strip()
    if not name or len(name) > 100:
        raise ValueError("Invalid task name")
    if default_xp < 0 or default_coins < 0:
        raise ValueError("Rewards must be non-negative")
    if is_one_time and alternates_turns:
        raise ValueError("One-shot tasks cannot alternate turns")
    if not is_one_time and assigned_player_id:
        raise ValueError("assigned_player_id is only valid for one-shot tasks")

    resolved_assignee = assigned_player_id
    if is_one_time:
        active_players = self._repos.players.list_active(player.household_id)
        active_ids = {p.id for p in active_players}
        others = [p for p in active_players if p.id != player.id]

        if resolved_assignee is not None:
            if resolved_assignee not in active_ids:
                raise ValueError("Assignee not found")
        elif len(others) == 1:
            resolved_assignee = others[0].id
        elif len(active_players) == 1:
            resolved_assignee = player.id
        else:
            raise ValueError("One-shot task requires choosing who completes it")

        alternates_turns = False

    normalized_scopes = normalize_scopes_from_api(scopes)
    return self._repos.tasks.create(
        household_id=player.household_id,
        name=name,
        default_xp=default_xp,
        default_coins=default_coins,
        allowed_sources="both",
        alternates_turns=alternates_turns,
        created_by_player_id=player.id,
        scopes=normalized_scopes,
        is_one_time=is_one_time,
        assigned_player_id=resolved_assignee if is_one_time else None,
    )
```

- [ ] **Step 4: Run tests**

Run: `cd server && pytest tests/test_engine_one_shot_tasks.py -v`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add server/app/engine/game.py server/tests/test_engine_one_shot_tasks.py
git commit -m "feat: allow creating one-shot tasks in engine"
```

---

### Task 2: API — expose one-shot on POST /tasks

**Files:**
- Modify: `server/app/api/schemas.py`
- Modify: `server/app/api/routes/tasks.py`
- Modify: `server/tests/test_tasks_crud.py`

- [ ] **Step 1: Write failing API test**

Add to `server/tests/test_tasks_crud.py`:

```python
def test_create_one_shot_task_api(client):
    h = client.household
    switch(client, h.player1_id)

    response = client.post(
        "/api/v1/tasks",
        json={
            "name": "Organize closet",
            "default_xp": 12,
            "default_coins": 6,
            "is_one_time": True,
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Organize closet"
    assert body["is_one_time"] is True
    assert body["assigned_player_id"] == h.player2_id
    assert body["alternates_turns"] is False


def test_create_one_shot_rejects_turns_api(client):
    h = client.household
    switch(client, h.player1_id)

    response = client.post(
        "/api/v1/tasks",
        json={
            "name": "Bad",
            "default_xp": 1,
            "default_coins": 0,
            "is_one_time": True,
            "alternates_turns": True,
        },
    )
    assert response.status_code == 400
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd server && pytest tests/test_tasks_crud.py::test_create_one_shot_task_api -v`  
Expected: FAIL — `is_one_time` ignored or validation error on unknown field

- [ ] **Step 3: Extend schema and route**

In `server/app/api/schemas.py`, add to `TaskCreateRequest`:

```python
is_one_time: bool = False
assigned_player_id: str | None = None
```

In `server/app/api/routes/tasks.py`, pass through in `create_task`:

```python
task = await commit_mutation(
    db=db,
    household_id=player.household_id,
    action=lambda: GameEngine(repos).create_task(
        player=player,
        name=body.name,
        default_xp=body.default_xp,
        default_coins=body.default_coins,
        alternates_turns=body.alternates_turns,
        scopes=[s.model_dump() for s in body.scopes] if body.scopes else None,
        is_one_time=body.is_one_time,
        assigned_player_id=body.assigned_player_id,
    ),
)
```

- [ ] **Step 4: Run tests**

Run: `cd server && pytest tests/test_tasks_crud.py tests/test_engine_one_shot_tasks.py -v`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add server/app/api/schemas.py server/app/api/routes/tasks.py server/tests/test_tasks_crud.py
git commit -m "feat: expose one-shot task fields on task create API"
```

---

### Task 3: Web API client

**Files:**
- Modify: `web/src/api.ts`
- Modify: `web/src/api.test.ts`

- [ ] **Step 1: Write failing test**

Add to `web/src/api.test.ts`:

```typescript
it("createTask POSTs is_one_time and assigned_player_id", async () => {
  mockFetchJson({ id: "t-1", name: "Once", is_one_time: true });

  await boringlifeApi.createTask({
    name: "Once",
    default_xp: 5,
    default_coins: 2,
    is_one_time: true,
    assigned_player_id: "pl-2",
  });

  expect(mockFetch).toHaveBeenCalledWith(
    "/api/v1/tasks",
    expect.objectContaining({
      method: "POST",
      body: JSON.stringify({
        name: "Once",
        default_xp: 5,
        default_coins: 2,
        is_one_time: true,
        assigned_player_id: "pl-2",
      }),
    })
  );
});
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd web && npm test -- src/api.test.ts -t "is_one_time"`  
Expected: FAIL — type error or body missing fields

- [ ] **Step 3: Update `createTask` type**

In `web/src/api.ts`:

```typescript
createTask: (data: {
  name: string;
  default_xp: number;
  default_coins: number;
  alternates_turns?: boolean;
  scopes?: TaskScopeInput[];
  is_one_time?: boolean;
  assigned_player_id?: string;
}) =>
  api<Task>("/api/v1/tasks", { method: "POST", body: JSON.stringify(data) }),
```

- [ ] **Step 4: Run test**

Run: `cd web && npm test -- src/api.test.ts -t "is_one_time"`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add web/src/api.ts web/src/api.test.ts
git commit -m "feat: send one-shot fields in createTask API client"
```

---

### Task 4: TaskForm — one-shot checkbox and assignee picker

**Files:**
- Modify: `web/src/components/TaskForm.tsx`
- Modify: `web/src/components/TaskForm.test.tsx`

- [ ] **Step 1: Write failing tests**

Add to `web/src/components/TaskForm.test.tsx`:

```typescript
const players = [
  { id: "pl-1", display_name: "Alex", xp: 0, level: 1, cozy_meter: 0, coins: 0, sort_order: 0 },
  { id: "pl-2", display_name: "Jordan", xp: 0, level: 1, cozy_meter: 0, coins: 0, sort_order: 1 },
  { id: "pl-3", display_name: "Sam", xp: 0, level: 1, cozy_meter: 0, coins: 0, sort_order: 2 },
];

it("submits is_one_time and disables turns when One-shot is checked", async () => {
  const onSubmit = vi.fn().mockResolvedValue(undefined);
  render(
    <TaskForm onSubmit={onSubmit} onCancel={vi.fn()} meId="pl-1" players={players} />
  );

  fireEvent.change(screen.getByLabelText("Task name"), { target: { value: "Once" } });
  fireEvent.click(screen.getByLabelText("One-shot"));
  expect(screen.getByLabelText("Take turns")).toBeDisabled();

  fireEvent.click(screen.getByRole("button", { name: "Save" }));

  await waitFor(() => expect(onSubmit).toHaveBeenCalledOnce());
  expect(onSubmit).toHaveBeenCalledWith(
    expect.objectContaining({
      name: "Once",
      is_one_time: true,
      alternates_turns: false,
      assigned_player_id: "pl-2",
    })
  );
});

it("shows assignee picker when 3+ players and one-shot checked", () => {
  render(
    <TaskForm onSubmit={vi.fn()} onCancel={vi.fn()} meId="pl-1" players={players} />
  );

  fireEvent.click(screen.getByLabelText("One-shot"));
  expect(screen.getByLabelText("Who completes this?")).toBeInTheDocument();
});
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd web && npm test -- src/components/TaskForm.test.tsx -t "One-shot"`  
Expected: FAIL — no One-shot label

- [ ] **Step 3: Implement TaskForm changes**

Extend `TaskFormValues`:

```typescript
export interface TaskFormValues {
  name: string;
  default_xp: number;
  default_coins: number;
  alternates_turns: boolean;
  scopes: TaskScopeFormValue[];
  is_one_time: boolean;
  assigned_player_id?: string;
}
```

Add props `meId: string` and `players: Player[]` (import from `../api`).

State: `isOneTime`, `assignedPlayerId` (default to first other player when 3+ players).

UI after Take turns checkbox:

```tsx
<div className="task-form__field task-form__field--checkbox">
  <label htmlFor="tf-one-shot">
    <input
      id="tf-one-shot"
      type="checkbox"
      checked={isOneTime}
      onChange={(e) => {
        setIsOneTime(e.target.checked);
        if (e.target.checked) setAlternatesTurns(false);
      }}
      disabled={submitting}
      {...noPasswordManagerFieldProps("task-one-shot")}
    />
    One-shot
  </label>
  <span className="task-form__hint">Disappears after one completion</span>
</div>
{isOneTime && players.filter((p) => p.id !== meId).length > 1 && (
  <div className="task-form__field">
    <label htmlFor="tf-assignee">Who completes this?</label>
    <select
      id="tf-assignee"
      value={assignedPlayerId}
      onChange={(e) => setAssignedPlayerId(e.target.value)}
      disabled={submitting}
    >
      {players.filter((p) => p.id !== meId).map((p) => (
        <option key={p.id} value={p.id}>{p.display_name}</option>
      ))}
      <option value={meId}>Me</option>
    </select>
  </div>
)}
```

Disable Take turns when `isOneTime`.

On submit, include `is_one_time: isOneTime` and `assigned_player_id` only when `isOneTime && players.filter(p => p.id !== meId).length > 1`.

- [ ] **Step 4: Run tests**

Run: `cd web && npm test -- src/components/TaskForm.test.tsx`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add web/src/components/TaskForm.tsx web/src/components/TaskForm.test.tsx
git commit -m "feat: add one-shot option to task form"
```

---

### Task 5: TasksView + App wiring

**Files:**
- Modify: `web/src/views/TasksView.tsx`
- Modify: `web/src/views/TasksView.test.tsx`
- Modify: `web/src/App.tsx`

- [ ] **Step 1: Write failing test**

Add to `web/src/views/TasksView.test.tsx`:

```typescript
const players = [me, { id: "pl-2", display_name: "Jordan", xp: 0, level: 1, cozy_meter: 0, coins: 0, sort_order: 1 }];

it("create one-shot task sends is_one_time to API", async () => {
  vi.mocked(boringlifeApi.createTask).mockResolvedValue({} as Task);
  render(
    <TasksView tasks={[]} me={me} players={players} loading={false} refreshDashboard={vi.fn()} />
  );

  fireEvent.click(screen.getByRole("button", { name: "+ Add task" }));
  fireEvent.change(screen.getByLabelText("Task name"), { target: { value: "Once" } });
  fireEvent.click(screen.getByLabelText("One-shot"));
  fireEvent.click(screen.getByRole("button", { name: "Save" }));

  await waitFor(() => expect(boringlifeApi.createTask).toHaveBeenCalled());
  expect(boringlifeApi.createTask).toHaveBeenCalledWith(
    expect.objectContaining({ name: "Once", is_one_time: true })
  );
});
```

Update `renderTasks` helper to pass `players`.

- [ ] **Step 2: Run test to verify it fails**

Run: `cd web && npm test -- src/views/TasksView.test.tsx -t "one-shot"`  
Expected: FAIL

- [ ] **Step 3: Wire TasksView**

- Add `players: Player[]` to `Props`
- Pass `meId={me.id}` and `players={players}` to `TaskForm`
- In `handleAdd`, forward `is_one_time` and `assigned_player_id` from form values
- Change badge text from `for you` to `one-time` in `TaskRowInfo`

In `web/src/App.tsx`:

```tsx
<TasksView
  tasks={visibleTasks}
  me={me}
  players={players}
  loading={loading}
  refreshDashboard={refreshDashboard}
/>
```

- [ ] **Step 4: Run full test suite**

Run: `sh scripts/test_all.sh`  
Expected: all PASS

- [ ] **Step 5: Commit**

```bash
git add web/src/views/TasksView.tsx web/src/views/TasksView.test.tsx web/src/App.tsx
git commit -m "feat: wire one-shot task creation in Tasks view"
```

---

## Self-review checklist

- [x] Spec coverage: create API, engine validation, form UI, lifecycle reuse, tests on both layers
- [x] No placeholders
- [x] Type names consistent: `is_one_time`, `assigned_player_id` throughout
- [x] No migration (existing columns)

## Execution handoff

Plan complete and saved to `docs/superpowers/plans/2026-07-07-one-shot-tasks.md`.

**1. Subagent-Driven (recommended)** — fresh subagent per task, review between tasks  
**2. Inline Execution** — execute in this session with checkpoints

Which approach?
