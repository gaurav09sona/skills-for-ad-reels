# Quick Chore Reorder — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Let each player reorder Quick chores via press-and-drag; order stored in `player_preferences` on the server and synced across devices. Theme stays local.

**Architecture:** New `player_preferences` table + repository + `GET/PUT /players/me/preferences`. `build_household_sync` broadcasts all household players' preferences. Frontend loads prefs in `useHouseholdState`, applies `applyQuickChoreOrder` in `DashboardView`, persists reorders via API. `@dnd-kit` with 250 ms activation delay preserves tap-to-complete.

**Tech Stack:** FastAPI, SQLAlchemy, Alembic, pytest; React 18, Vite, Vitest, @dnd-kit

**Spec:** `docs/superpowers/specs/2026-07-04-quick-chore-reorder-design.md`

---

## File Structure Summary

| Action | Path | Responsibility |
|--------|------|----------------|
| Create | `server/alembic/versions/009_player_preferences.py` | Migration |
| Modify | `server/app/storage/models.py` | `PlayerPreferencesRow` |
| Modify | `server/app/storage/repositories/protocols.py` | `PlayerPreferences` dataclass + protocol |
| Modify | `server/app/storage/repositories/sqlite.py` | `SqlitePlayerPreferencesRepository` |
| Modify | `server/app/storage/repositories/__init__.py` | Wire repository |
| Modify | `server/app/api/schemas.py` | Request/response models |
| Modify | `server/app/api/serializers.py` | `player_preferences_public`, extend `build_household_sync` |
| Modify | `server/app/api/routes/players.py` | GET/PUT `me/preferences` |
| Modify | `server/app/engine/reset.py` | Delete preferences on debug reset |
| Create | `server/tests/test_player_preferences.py` | API + isolation tests |
| Modify | `web/src/turnState.ts` | `quickChoreEntryKey`, `applyQuickChoreOrder` |
| Modify | `web/src/turnState.test.ts` | Ordering tests |
| Modify | `web/src/api.ts` | `PlayerPreferences` type + API methods |
| Modify | `web/src/api.test.ts` | Client URL/body tests |
| Modify | `web/src/useHouseholdSync.ts` | Extend `HouseholdSyncMessage` |
| Modify | `web/src/hooks/useHouseholdState.ts` | Preferences state + reorder handler |
| Modify | `web/src/hooks/useHouseholdState.test.ts` | Sync + reorder tests |
| Create | `web/src/components/QuickChoreList.tsx` | dnd-kit sortable list |
| Create | `web/src/components/QuickChoreList.test.tsx` | Component tests |
| Modify | `web/src/views/DashboardView.tsx` | Ordered sortable list |
| Modify | `web/src/views/DashboardView.test.tsx` | Order + tap regression |
| Modify | `web/src/styles/base.css` | Drag styles |
| Modify | `web/package.json` | @dnd-kit dependencies |

**Not modified:** `web/src/themePreference.ts` — theme remains device-local.

---

### Task 1: Database migration and model

**Files:**
- Create: `server/alembic/versions/009_player_preferences.py`
- Modify: `server/app/storage/models.py`

- [ ] **Step 1: Write failing test**

Create `server/tests/test_player_preferences.py`:

```python
def test_get_preferences_returns_empty_order_by_default(client):
    h = client.household
    switch(client, h.player1_id)

    response = client.get("/api/v1/players/me/preferences")
    assert response.status_code == 200
    assert response.json() == {"quick_chore_order": []}
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd server && pytest tests/test_player_preferences.py::test_get_preferences_returns_empty_order_by_default -v`
Expected: FAIL — 404 route not found

- [ ] **Step 3: Add migration**

Create `server/alembic/versions/009_player_preferences.py`:

```python
"""Add player_preferences

Revision ID: 009
Revises: 008
"""

import sqlalchemy as sa
from alembic import op

revision = "009"
down_revision = "008"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "player_preferences",
        sa.Column("player_id", sa.String(36), sa.ForeignKey("players.id"), primary_key=True),
        sa.Column("quick_chore_order", sa.Text(), nullable=False, server_default="[]"),
    )


def downgrade() -> None:
    op.drop_table("player_preferences")
```

- [ ] **Step 4: Add SQLAlchemy model**

In `server/app/storage/models.py`:

```python
class PlayerPreferencesRow(Base):
    __tablename__ = "player_preferences"

    player_id: Mapped[str] = mapped_column(String(36), ForeignKey("players.id"), primary_key=True)
    quick_chore_order: Mapped[str] = mapped_column(Text, nullable=False, default="[]")
```

- [ ] **Step 5: Run migration in test env**

Run: `sh scripts/test_all.sh` (or `cd server && alembic upgrade head && pytest ...`)
Expected: still FAIL on route — model only

---

### Task 2: Repository layer

**Files:**
- Modify: `server/app/storage/repositories/protocols.py`
- Modify: `server/app/storage/repositories/sqlite.py`
- Modify: `server/app/storage/repositories/__init__.py`

- [ ] **Step 1: Add protocol**

In `protocols.py`:

```python
@dataclass
class PlayerPreferences:
    player_id: str
    quick_chore_order: tuple[str, ...]


class PlayerPreferencesRepository(Protocol):
    def get(self, player_id: str) -> PlayerPreferences | None: ...

    def set_quick_chore_order(self, player_id: str, order: tuple[str, ...]) -> PlayerPreferences: ...

    def list_for_household(self, household_id: str) -> list[PlayerPreferences]: ...
```

- [ ] **Step 2: Implement SQLite repository**

In `sqlite.py`:

```python
import json

def _preferences_from_row(row: PlayerPreferencesRow) -> PlayerPreferences:
    try:
        parsed = json.loads(row.quick_chore_order)
        order = tuple(s for s in parsed if isinstance(s, str))
    except (json.JSONDecodeError, TypeError):
        order = ()
    return PlayerPreferences(player_id=row.player_id, quick_chore_order=order)


class SqlitePlayerPreferencesRepository(PlayerPreferencesRepository):
    def __init__(self, db: Session) -> None:
        self._db = db

    def get(self, player_id: str) -> PlayerPreferences | None:
        row = self._db.get(PlayerPreferencesRow, player_id)
        return _preferences_from_row(row) if row else None

    def set_quick_chore_order(self, player_id: str, order: tuple[str, ...]) -> PlayerPreferences:
        row = self._db.get(PlayerPreferencesRow, player_id)
        payload = json.dumps(list(order))
        if row is None:
            row = PlayerPreferencesRow(player_id=player_id, quick_chore_order=payload)
            self._db.add(row)
        else:
            row.quick_chore_order = payload
        self._db.flush()
        return _preferences_from_row(row)

    def list_for_household(self, household_id: str) -> list[PlayerPreferences]:
        rows = self._db.scalars(
            select(PlayerPreferencesRow)
            .join(PlayerRow, PlayerRow.id == PlayerPreferencesRow.player_id)
            .where(PlayerRow.household_id == household_id)
        ).all()
        return [_preferences_from_row(r) for r in rows]
```

- [ ] **Step 3: Wire into `Repositories` dataclass and `build_repositories`**

Add `player_preferences: PlayerPreferencesRepository` field and instantiate `SqlitePlayerPreferencesRepository(db)`.

- [ ] **Step 4: Add reset cleanup**

In `server/app/engine/reset.py`, after mastery delete:

```python
from app.storage.models import PlayerPreferencesRow

db.execute(
    delete(PlayerPreferencesRow).where(PlayerPreferencesRow.player_id.in_(player_ids))
)
```

---

### Task 3: API routes and schemas

**Files:**
- Modify: `server/app/api/schemas.py`
- Modify: `server/app/api/serializers.py`
- Modify: `server/app/api/routes/players.py`
- Modify: `server/tests/test_player_preferences.py`

- [ ] **Step 1: Add schemas**

```python
class PlayerPreferencesPublic(BaseModel):
    quick_chore_order: list[str]


class PlayerPreferencesUpdateRequest(BaseModel):
    quick_chore_order: list[str] = Field(max_length=100)
```

Add a `@field_validator` on `quick_chore_order` items: each must start with `task:` or `perk:`.

- [ ] **Step 2: Add serializer helper**

```python
def player_preferences_public(prefs: PlayerPreferences | None) -> PlayerPreferencesPublic:
    if prefs is None:
        return PlayerPreferencesPublic(quick_chore_order=[])
    return PlayerPreferencesPublic(quick_chore_order=list(prefs.quick_chore_order))


def household_player_preferences_public(
    repos: Repositories, household_id: str
) -> dict[str, dict]:
    result: dict[str, dict] = {}
    for prefs in repos.player_preferences.list_for_household(household_id):
        result[prefs.player_id] = player_preferences_public(prefs).model_dump()
    return result
```

- [ ] **Step 3: Extend `build_household_sync`**

Add to return dict:
```python
"player_preferences": household_player_preferences_public(repos, household_id),
```

Also add `"player_preferences": {}` to the empty-household branch.

- [ ] **Step 4: Add routes** (in `players.py`, **before** any `/{id}` routes if added later)

```python
from app.api.deps import get_current_player, get_household_id
from app.api.mutations import commit_mutation

@router.get("/me/preferences", response_model=PlayerPreferencesPublic)
def get_my_preferences(
    player: Player = Depends(get_current_player),
    repos: Repositories = Depends(get_repositories),
) -> PlayerPreferencesPublic:
    prefs = repos.player_preferences.get(player.id)
    return player_preferences_public(prefs)


@router.put("/me/preferences", response_model=PlayerPreferencesPublic)
async def update_my_preferences(
    body: PlayerPreferencesUpdateRequest,
    player: Player = Depends(get_current_player),
    household_id: str = Depends(get_household_id),
    repos: Repositories = Depends(get_repositories),
    db: Session = Depends(get_db),
) -> PlayerPreferencesPublic:
    order = tuple(body.quick_chore_order)

    def action() -> PlayerPreferencesPublic:
        prefs = repos.player_preferences.set_quick_chore_order(player.id, order)
        return player_preferences_public(prefs)

    return await commit_mutation(db=db, household_id=household_id, action=action)
```

- [ ] **Step 5: Complete server tests**

Add to `test_player_preferences.py`:

```python
def test_put_preferences_persists_and_isolates_players(client):
    h = client.household
    switch(client, h.player1_id)
    order = ["task:t2", "task:t1"]
    put = client.put("/api/v1/players/me/preferences", json={"quick_chore_order": order})
    assert put.status_code == 200
    assert put.json()["quick_chore_order"] == order

    get = client.get("/api/v1/players/me/preferences")
    assert get.json()["quick_chore_order"] == order

    switch(client, h.player2_id)
    assert client.get("/api/v1/players/me/preferences").json() == {"quick_chore_order": []}


def test_put_rejects_invalid_keys(client):
    h = client.household
    switch(client, h.player1_id)
    response = client.put(
        "/api/v1/players/me/preferences",
        json={"quick_chore_order": ["invalid"]},
    )
    assert response.status_code == 422
```

- [ ] **Step 6: Run server tests**

Run: `cd server && pytest tests/test_player_preferences.py -v`
Expected: PASS

---

### Task 4: Client ordering helpers

**Files:**
- Modify: `web/src/turnState.ts`
- Modify: `web/src/turnState.test.ts`

- [ ] **Step 1: Write failing tests** (same as prior plan — `quickChoreEntryKey`, `applyQuickChoreOrder`)

- [ ] **Step 2: Implement in `turnState.ts`**

```ts
export function quickChoreEntryKey(entry: QuickChoreEntry): string {
  const perkKey = perkTaskGroupKey(entry.task);
  return perkKey ? `perk:${perkKey}` : `task:${entry.task.id}`;
}

export function applyQuickChoreOrder(
  entries: QuickChoreEntry[],
  savedKeys: string[]
): QuickChoreEntry[] {
  if (savedKeys.length === 0) return entries;
  const byKey = new Map(entries.map((e) => [quickChoreEntryKey(e), e]));
  const ordered: QuickChoreEntry[] = [];
  const used = new Set<string>();
  for (const key of savedKeys) {
    const entry = byKey.get(key);
    if (entry) {
      ordered.push(entry);
      used.add(key);
    }
  }
  for (const entry of entries) {
    const key = quickChoreEntryKey(entry);
    if (!used.has(key)) ordered.push(entry);
  }
  return ordered;
}
```

- [ ] **Step 3: Run tests**

Run: `cd web && npm test -- turnState.test.ts`
Expected: PASS

---

### Task 5: API client

**Files:**
- Modify: `web/src/api.ts`
- Modify: `web/src/api.test.ts`

- [ ] **Step 1: Write failing test**

```ts
describe("boringlifeApi player preferences", () => {
  it("getPreferences GETs /api/v1/players/me/preferences", async () => {
    mockFetchJson({ quick_chore_order: ["task:t1"] });
    const result = await boringlifeApi.getPreferences();
    expect(fetch).toHaveBeenCalledWith(
      "/api/v1/players/me/preferences",
      expect.objectContaining({ credentials: "include" })
    );
    expect(result.quick_chore_order).toEqual(["task:t1"]);
  });

  it("updatePreferences PUTs /api/v1/players/me/preferences", async () => {
    mockFetchJson({ quick_chore_order: ["task:t2", "task:t1"] });
    await boringlifeApi.updatePreferences({ quick_chore_order: ["task:t2", "task:t1"] });
    expect(fetch).toHaveBeenCalledWith(
      "/api/v1/players/me/preferences",
      expect.objectContaining({
        method: "PUT",
        body: JSON.stringify({ quick_chore_order: ["task:t2", "task:t1"] }),
      })
    );
  });
});
```

- [ ] **Step 2: Add to `api.ts`**

```ts
export interface PlayerPreferences {
  quick_chore_order: string[];
}

// in boringlifeApi:
getPreferences: () => api<PlayerPreferences>("/api/v1/players/me/preferences"),
updatePreferences: (data: PlayerPreferences) =>
  api<PlayerPreferences>("/api/v1/players/me/preferences", {
    method: "PUT",
    body: JSON.stringify(data),
  }),
```

- [ ] **Step 3: Run test**

Run: `cd web && npm test -- api.test.ts`
Expected: PASS

---

### Task 6: Household state + WebSocket sync

**Files:**
- Modify: `web/src/useHouseholdSync.ts`
- Modify: `web/src/hooks/useHouseholdState.ts`
- Modify: `web/src/hooks/useHouseholdState.test.ts`

- [ ] **Step 1: Extend sync message type**

```ts
import { PlayerPreferences } from "./api";

export interface HouseholdSyncMessage {
  // ...existing fields...
  player_preferences?: Record<string, PlayerPreferences>;
}
```

- [ ] **Step 2: Add state to `useHouseholdState`**

```ts
const [playerPreferences, setPlayerPreferences] = useState<
  Record<string, PlayerPreferences>
>({});

// In refreshDashboard, add:
const prefs = await boringlifeApi.getPreferences();
setPlayerPreferences((prev) => ({
  ...prev,
  [player.id]: prefs,
}));
```

- [ ] **Step 3: Apply WS sync**

In `applySync`:
```ts
if (sync.player_preferences) {
  setPlayerPreferences((prev) => ({ ...prev, ...sync.player_preferences }));
}
```

- [ ] **Step 4: Add reorder handler**

```ts
const handleQuickChoreReorder = useCallback(
  async (keys: string[]) => {
    if (!me) return;
    const optimistic = { quick_chore_order: keys };
    setPlayerPreferences((prev) => ({ ...prev, [me.id]: optimistic }));
    try {
      const saved = await boringlifeApi.updatePreferences(optimistic);
      setPlayerPreferences((prev) => ({ ...prev, [me.id]: saved }));
    } catch {
      const prefs = await boringlifeApi.getPreferences();
      setPlayerPreferences((prev) => ({ ...prev, [me.id]: prefs }));
      setError("Could not save chore order.");
    }
  },
  [me]
);
```

Export `playerPreferences` and `handleQuickChoreReorder` from the hook.

- [ ] **Step 5: Write hook test** — WS `player_preferences` updates state; reorder calls `updatePreferences`.

- [ ] **Step 6: Run hook tests**

Run: `cd web && npm test -- useHouseholdState.test.ts`
Expected: PASS

---

### Task 7: Install @dnd-kit and build QuickChoreList

**Files:**
- Modify: `web/package.json`
- Create: `web/src/components/QuickChoreList.tsx`
- Create: `web/src/components/QuickChoreList.test.tsx`
- Modify: `web/src/styles/base.css`

- [ ] **Step 1: Install packages**

Run: `cd web && npm install @dnd-kit/core @dnd-kit/sortable @dnd-kit/utilities`

- [ ] **Step 2: Implement `QuickChoreList`** (same structure as prior plan)

- `PointerSensor` activation `{ delay: 250, tolerance: 5 }`
- `onReorder(keys: string[])` called from `handleDragEnd` via `arrayMove`
- Wrap each `QuickChoreButton` in `useSortable` row

- [ ] **Step 3: Add CSS**

```css
.quick-chore-list { touch-action: pan-y; }
.quick-chore-row { cursor: grab; }
.quick-chore-row--dragging { cursor: grabbing; z-index: 1; filter: drop-shadow(0 4px 12px rgba(0,0,0,0.15)); }
```

- [ ] **Step 4: Component tests**

Run: `cd web && npm test -- QuickChoreList.test.tsx`
Expected: PASS

---

### Task 8: Wire DashboardView and App

**Files:**
- Modify: `web/src/views/DashboardView.tsx`
- Modify: `web/src/views/DashboardView.test.tsx`
- Modify: `web/src/App.tsx`

- [ ] **Step 1: Pass preferences through App**

```tsx
// App.tsx — destructure from useHouseholdState:
playerPreferences,
handleQuickChoreReorder,

// DashboardView props:
quickChoreOrder={playerPreferences[me.id]?.quick_chore_order ?? []}
onQuickChoreReorder={handleQuickChoreReorder}
```

- [ ] **Step 2: Update DashboardView**

```tsx
const entries = useMemo(
  () => applyQuickChoreOrder(quickChoreTasks(tasks), quickChoreOrder),
  [tasks, quickChoreOrder]
);

<QuickChoreList
  entries={entries}
  turnClassFor={(task) => taskTurnClass(task, me.id)}
  loading={loading}
  onComplete={onComplete}
  onPickScope={setScopeTask}
  onReorder={onQuickChoreReorder}
/>
```

- [ ] **Step 3: Dashboard test** — renders chores in `quickChoreOrder` order; tap still completes.

- [ ] **Step 4: Run view tests**

Run: `cd web && npm test -- DashboardView.test.tsx`
Expected: PASS

---

### Task 9: Full verification

- [ ] **Step 1: Run full suite**

Run: `sh scripts/test_all.sh`
Expected: all PASS

- [ ] **Step 2: Manual cross-device check**

1. Alex reorders on device A → `PUT` succeeds.
2. Device B (same household, Alex session or WS connected) receives `household_sync` with updated `player_preferences.pl-1`.
3. Device B dashboard reflects new order without reload.
4. Sam's order on device B unchanged.
5. Theme toggle on device A does not affect device B.

---

## Preference storage summary

| Data | Where | Syncs? |
|------|-------|--------|
| `quick_chore_order` | `player_preferences` table | Yes — API + WebSocket |
| `theme` | `localStorage` / `themePreference.ts` | No — intentional |
| `last_player_id` | `localStorage` / `playerPreference.ts` | No |

---

## Execution Handoff

Plan complete and saved to `docs/superpowers/plans/2026-07-04-quick-chore-reorder.md`.

**1. Subagent-Driven (recommended)** — fresh subagent per task, review between tasks

**2. Inline Execution** — implement all tasks in one session with checkpoints

**Which approach?**
