# Full-Stack Refactor & Optimization — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Reduce frontend/backend duplication, split the monolithic stylesheet, centralize perk/shop data fetching, and DRY server mutation routes — without changing API contracts or visual design.

**Architecture:** CSS partials via import barrel; shared React primitives (`ConfirmOverlay`, `EventListItem`, `useEditableList`); extended `useHouseholdState`; server `commit_mutation` helper; perk update handler registry extracted from `game.py`.

**Tech Stack:** React 18 + Vite + Vitest; FastAPI + SQLAlchemy + pytest

**Spec:** `docs/superpowers/specs/2026-07-03-refactor-optimization-design.md`

---

## File Structure Summary

| Action | Path | Responsibility |
|--------|------|----------------|
| Create | `web/src/styles/tokens.css` | Theme CSS variables |
| Create | `web/src/styles/base.css` | Core layout and components |
| Create | `web/src/styles/nav.css` | Bottom navigation |
| Create | `web/src/styles/tasks.css` | Task admin, forms, scope picker |
| Create | `web/src/styles/shop.css` | Shop/perk row styles |
| Create | `web/src/styles/overlays.css` | Overlays, utilities, theme toggle |
| Modify | `web/src/styles.css` | Import barrel only |
| Create | `web/src/components/ConfirmOverlay.tsx` | Reusable confirm dialog |
| Create | `web/src/components/ConfirmOverlay.test.tsx` | Component tests |
| Create | `web/src/components/EventListItem.tsx` | Shared event row |
| Create | `web/src/components/EventListItem.test.tsx` | Component tests |
| Create | `web/src/hooks/useEditableList.ts` | CRUD list UI state hook |
| Create | `web/src/hooks/useEditableList.test.ts` | Hook tests |
| Modify | `web/src/hooks/useHouseholdState.ts` | Add shopItems, extend refresh |
| Modify | `web/src/hooks/useHouseholdState.test.ts` | New fetch assertions |
| Modify | `web/src/views/TasksView.tsx` | useEditableList + ConfirmOverlay |
| Modify | `web/src/views/ShopView.tsx` | useEditableList + ConfirmOverlay + props |
| Modify | `web/src/views/PerksView.tsx` | Remove duplicate fetch/state |
| Modify | `web/src/views/DashboardView.tsx` | EventListItem |
| Modify | `web/src/views/HistoryView.tsx` | EventListItem + formatEventTime import |
| Modify | `web/src/App.tsx` | Pass shopItems to routes |
| Modify | `web/src/views/ShopView.test.tsx` | Props-based shopItems |
| Modify | `web/src/views/PerksView.test.tsx` | Props-based ownedPerks |
| Create | `server/app/api/mutations.py` | commit_mutation helper |
| Create | `server/tests/test_mutations.py` | Helper unit tests |
| Modify | `server/app/api/routes/tasks.py` | Use commit_mutation |
| Modify | `server/app/api/routes/shop.py` | Use commit_mutation |
| Modify | `server/app/api/routes/perks.py` | Use commit_mutation |
| Modify | `server/app/api/routes/events.py` | Use commit_mutation |
| Create | `server/app/engine/perk_item_updates.py` | Slug handler registry |
| Create | `server/tests/test_perk_item_updates.py` | Handler validation tests |
| Modify | `server/app/engine/game.py` | Delegate to perk_item_updates |

---

### Task 1: Split CSS into partial files

**Files:**
- Create: `web/src/styles/tokens.css` (lines 1–86 of current `styles.css`)
- Create: `web/src/styles/base.css` (lines 87–581)
- Create: `web/src/styles/nav.css` (lines 582–641)
- Create: `web/src/styles/tasks.css` (lines 642–727, 850–1087 — task rows, forms, scope picker)
- Create: `web/src/styles/shop.css` (lines 728–849, 1106–1171 — perk rows, shop cards, perk sections)
- Create: `web/src/styles/overlays.css` (lines 1089–1235)
- Modify: `web/src/styles.css`

- [ ] **Step 1: Create `web/src/styles/` directory and copy line ranges**

Move content from `web/src/styles.css` into partials preserving exact order. Perk-row block (728–849) goes in `shop.css`; task-row extensions (850–899) stay in `tasks.css`.

- [ ] **Step 2: Replace `styles.css` with barrel imports**

```css
@import "./styles/tokens.css";
@import "./styles/base.css";
@import "./styles/nav.css";
@import "./styles/tasks.css";
@import "./styles/shop.css";
@import "./styles/overlays.css";
```

- [ ] **Step 3: Add utility classes to `overlays.css`**

```css
.text-muted { color: var(--ink-muted); }
.flex-center { display: flex; gap: 0.75rem; justify-content: center; }
.text-center { text-align: center; }
.mt-sm { margin-top: 0.5rem; }
.success-msg { color: var(--accent-dark); }
```

- [ ] **Step 4: Run web tests**

Run: `cd web && npm test`
Expected: PASS (no test changes needed)

- [ ] **Step 5: Verify TypeScript build**

Run: `cd web && npm run build`
Expected: PASS

---

### Task 2: ConfirmOverlay component

**Files:**
- Create: `web/src/components/ConfirmOverlay.tsx`
- Create: `web/src/components/ConfirmOverlay.test.tsx`
- Modify: `web/src/views/TasksView.tsx`
- Modify: `web/src/views/ShopView.tsx`
- Modify: `web/src/views/PerksView.tsx` (only if overlay markup matches; keep custom children for delegate flow)

- [ ] **Step 1: Write failing test**

```tsx
// web/src/components/ConfirmOverlay.test.tsx
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { ConfirmOverlay } from "./ConfirmOverlay";

describe("ConfirmOverlay", () => {
  it("calls onConfirm when confirm clicked", async () => {
    const onConfirm = vi.fn();
    const onCancel = vi.fn();
    render(
      <ConfirmOverlay
        title="Deactivate Dishes?"
        confirmLabel="Deactivate"
        onConfirm={onConfirm}
        onCancel={onCancel}
      />
    );
    await userEvent.click(screen.getByRole("button", { name: "Deactivate" }));
    expect(onConfirm).toHaveBeenCalledOnce();
  });

  it("calls onCancel when cancel clicked", async () => {
    const onConfirm = vi.fn();
    const onCancel = vi.fn();
    render(
      <ConfirmOverlay
        title="Deactivate Dishes?"
        confirmLabel="Deactivate"
        onConfirm={onConfirm}
        onCancel={onCancel}
      />
    );
    await userEvent.click(screen.getByRole("button", { name: "Cancel" }));
    expect(onCancel).toHaveBeenCalledOnce();
  });
});
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd web && npm test -- ConfirmOverlay.test.tsx`
Expected: FAIL — module not found

- [ ] **Step 3: Implement ConfirmOverlay**

```tsx
// web/src/components/ConfirmOverlay.tsx
import { ReactNode } from "react";

interface ConfirmOverlayProps {
  title: ReactNode;
  confirmLabel: string;
  cancelLabel?: string;
  working?: boolean;
  onConfirm: () => void;
  onCancel: () => void;
  children?: ReactNode;
}

export function ConfirmOverlay({
  title,
  confirmLabel,
  cancelLabel = "Cancel",
  working = false,
  onConfirm,
  onCancel,
  children,
}: ConfirmOverlayProps) {
  return (
    <div className="confirm-overlay">
      <div className="card text-center">
        <p>{title}</p>
        {children}
        <div className="flex-center">
          <button
            type="button"
            className="task-btn task-btn--action"
            disabled={working}
            onClick={onConfirm}
          >
            {working ? `${confirmLabel}…` : confirmLabel}
          </button>
          <button
            type="button"
            className="link-btn"
            disabled={working}
            onClick={onCancel}
          >
            {cancelLabel}
          </button>
        </div>
      </div>
    </div>
  );
}
```

- [ ] **Step 4: Replace overlay in TasksView**

Replace the `{confirmDeactivate && (...)}` block (lines ~201–227) with:

```tsx
{confirmDeactivate && (
  <ConfirmOverlay
    title={<>Deactivate <strong>{confirmDeactivate.name}</strong>?</>}
    confirmLabel={working ? "Deactivating" : "Deactivate"}
    working={working}
    onConfirm={handleDeactivateConfirm}
    onCancel={() => setConfirmDeactivate(null)}
  />
)}
```

- [ ] **Step 5: Replace overlay in ShopView** (same pattern for perk deactivate)

- [ ] **Step 6: Run tests**

Run: `cd web && npm test -- ConfirmOverlay TasksView ShopView`
Expected: PASS

---

### Task 3: EventListItem component

**Files:**
- Create: `web/src/components/EventListItem.tsx`
- Create: `web/src/components/EventListItem.test.tsx`
- Modify: `web/src/views/DashboardView.tsx`
- Modify: `web/src/views/HistoryView.tsx`

- [ ] **Step 1: Write failing test**

```tsx
// web/src/components/EventListItem.test.tsx
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { EventListItem } from "./EventListItem";

describe("EventListItem", () => {
  it("renders player and task labels with formatted time", () => {
    render(
      <EventListItem
        playerLabel="Alex"
        taskLabel="Dishes"
        createdAt="2026-07-03T12:00:00Z"
        formattedTime="Jul 3, 12:00 PM"
      />
    );
    expect(screen.getByText(/Alex — Dishes/)).toBeInTheDocument();
    expect(screen.getByText("Jul 3, 12:00 PM")).toBeInTheDocument();
  });

  it("shows Undo button when showUndo and calls onUndo", async () => {
    const onUndo = vi.fn();
    render(
      <EventListItem
        playerLabel="Alex"
        taskLabel="Dishes"
        createdAt="2026-07-03T12:00:00Z"
        formattedTime="now"
        showUndo
        onUndo={onUndo}
      />
    );
    await userEvent.click(screen.getByRole("button", { name: "Undo" }));
    expect(onUndo).toHaveBeenCalledOnce();
  });
});
```

- [ ] **Step 2: Run test — expect FAIL**

Run: `cd web && npm test -- EventListItem.test.tsx`

- [ ] **Step 3: Implement EventListItem**

```tsx
// web/src/components/EventListItem.tsx
interface EventListItemProps {
  playerLabel: string;
  taskLabel: string;
  createdAt: string;
  formattedTime: string;
  showUndo?: boolean;
  undoDisabled?: boolean;
  onUndo?: () => void;
}

export function EventListItem({
  playerLabel,
  taskLabel,
  createdAt,
  formattedTime,
  showUndo = false,
  undoDisabled = false,
  onUndo,
}: EventListItemProps) {
  return (
    <li>
      <div className="event-summary">
        <span>
          {playerLabel} — {taskLabel}
        </span>
        <time className="event-time" dateTime={createdAt}>
          {formattedTime}
        </time>
      </div>
      {showUndo && onUndo && (
        <button
          type="button"
          className="link-btn"
          disabled={undoDisabled}
          onClick={onUndo}
        >
          Undo
        </button>
      )}
    </li>
  );
}
```

- [ ] **Step 4: Update DashboardView event list**

Import `EventListItem` and `formatEventTime`. Replace `<li>` block with:

```tsx
<EventListItem
  key={event.id}
  playerLabel={playerName(event.player_id)}
  taskLabel={formatTaskEventLabel(
    event.task_name ?? taskName(event.task_id),
    event.scope_label
  )}
  createdAt={event.created_at}
  formattedTime={formatEventTime(event.created_at)}
  showUndo
  undoDisabled={loading}
  onUndo={() => onRollback(event.id)}
/>
```

- [ ] **Step 5: Update HistoryView — fix missing import + use EventListItem**

Add: `import { formatEventTime } from "../formatEventTime";`

Replace event `<li>` with `EventListItem`, passing `showUndo={event.status === "confirmed"}`.

- [ ] **Step 6: Run tests**

Run: `cd web && npm test -- EventListItem DashboardView HistoryView`
Expected: PASS

---

### Task 4: useEditableList hook

**Files:**
- Create: `web/src/hooks/useEditableList.ts`
- Create: `web/src/hooks/useEditableList.test.ts`
- Modify: `web/src/views/TasksView.tsx`
- Modify: `web/src/views/ShopView.tsx`

- [ ] **Step 1: Write failing test**

```tsx
// web/src/hooks/useEditableList.test.ts
import { act, renderHook } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { useEditableList } from "./useEditableList";

describe("useEditableList", () => {
  it("toggleEditMode clears editItem when leaving edit mode", () => {
    const { result } = renderHook(() => useEditableList<{ id: string }>());
    act(() => result.current.setEditItem({ id: "a" }));
    act(() => result.current.toggleEditMode());
    expect(result.current.editMode).toBe(true);
    expect(result.current.editItem).toBeNull();
  });
});
```

- [ ] **Step 2: Run test — expect FAIL**

- [ ] **Step 3: Implement hook**

```tsx
// web/src/hooks/useEditableList.ts
import { useCallback, useState } from "react";

export function useEditableList<T>() {
  const [editMode, setEditMode] = useState(false);
  const [showAddForm, setShowAddForm] = useState(false);
  const [editItem, setEditItem] = useState<T | null>(null);
  const [confirmDeactivate, setConfirmDeactivate] = useState<T | null>(null);
  const [working, setWorking] = useState(false);
  const [error, setError] = useState("");

  const toggleEditMode = useCallback(() => {
    setEditMode((mode) => {
      if (mode) setEditItem(null);
      return !mode;
    });
  }, []);

  return {
    editMode,
    setEditMode,
    toggleEditMode,
    showAddForm,
    setShowAddForm,
    editItem,
    setEditItem,
    confirmDeactivate,
    setConfirmDeactivate,
    working,
    setWorking,
    error,
    setError,
  };
}
```

- [ ] **Step 4: Refactor TasksView to use hook**

Replace individual `useState` calls for editMode/showAddForm/editTask/confirmDeactivate/working/error with destructured `useEditableList<Task>()`. Rename `editTask` → `editItem`, `confirmDeactivate` type unchanged.

- [ ] **Step 5: Refactor ShopView similarly**

- [ ] **Step 6: Run tests**

Run: `cd web && npm test -- useEditableList TasksView ShopView`
Expected: PASS

---

### Task 5: Centralize shop/ownedPerks in useHouseholdState

**Files:**
- Modify: `web/src/hooks/useHouseholdState.ts`
- Modify: `web/src/hooks/useHouseholdState.test.ts`
- Modify: `web/src/App.tsx`
- Modify: `web/src/views/ShopView.tsx`
- Modify: `web/src/views/PerksView.tsx`
- Modify: `web/src/views/ShopView.test.tsx`
- Modify: `web/src/views/PerksView.test.tsx`

- [ ] **Step 1: Write failing test in useHouseholdState.test.ts**

Add to mock: `shopItems: vi.fn()`. Add test:

```tsx
it("refreshDashboard loads ownedPerks and shopItems", async () => {
  vi.mocked(boringlifeApi.ownedPerks).mockResolvedValue([]);
  vi.mocked(boringlifeApi.shopItems).mockResolvedValue([]);
  const { result } = renderHook(() => useHouseholdState());
  await waitFor(() => expect(result.current.bootstrapping).toBe(false));
  expect(boringlifeApi.ownedPerks).toHaveBeenCalled();
  expect(boringlifeApi.shopItems).toHaveBeenCalled();
});
```

- [ ] **Step 2: Run test — expect FAIL**

Run: `cd web && npm test -- useHouseholdState.test.ts`

- [ ] **Step 3: Extend useHouseholdState**

Add `shopItems` state and import `PerkItem`. Update `refreshDashboard`:

```tsx
const [shopItems, setShopItems] = useState<PerkItem[]>([]);

const refreshDashboard = useCallback(async () => {
  const [player, home, taskList, eventList, perkList, items] = await Promise.all([
    boringlifeApi.me(),
    boringlifeApi.household(),
    boringlifeApi.tasks(),
    boringlifeApi.events(),
    boringlifeApi.ownedPerks(),
    boringlifeApi.shopItems(),
  ]);
  setMe(player);
  setHousehold(home);
  setTasks(taskList);
  setEvents(eventList);
  setOwnedPerks(perkList);
  setShopItems(items);
  setLastPlayerId(player.id);
}, []);
```

Add `shopItems` to interface return. Update `handleResetDb` to also set `shopItems` from parallel fetch (add `boringlifeApi.shopItems()` to existing Promise.all).

Add `shopItems: vi.fn()` to test mock default resolving `[]`.

- [ ] **Step 4: Update App.tsx**

Destructure `shopItems` from hook. Pass to routes:

```tsx
<Route path="/shop" element={<ShopView me={me} shopItems={shopItems} refreshDashboard={refreshDashboard} />} />
<Route path="/perks" element={<PerksView ownedPerks={ownedPerks} shopItems={shopItems} me={me} players={players} tasks={tasks} refreshDashboard={refreshDashboard} />} />
```

- [ ] **Step 5: Simplify ShopView**

Remove `shopItems` local state, `loadShopItems`, `loadingItems`, mount `useEffect`. Accept props:

```tsx
interface Props {
  me: Player;
  shopItems: PerkItem[];
  refreshDashboard: () => Promise<void>;
}
```

After purchase/create/edit/deactivate, call `refreshDashboard()` instead of `loadShopItems()`.

- [ ] **Step 6: Simplify PerksView**

Remove local `ownedPerks` state and mount fetch. Use `ownedPerks` prop directly. Build `itemById` from `shopItems` prop:

```tsx
interface Props {
  ownedPerks: OwnedPerk[];
  shopItems: PerkItem[];
  // ... rest unchanged
}
const itemById = new Map(shopItems.map((item) => [item.id, item]));
```

Update local optimistic patches to call `refreshDashboard()` after use/return instead of manual `setOwnedPerks`.

- [ ] **Step 7: Update ShopView.test.tsx and PerksView.test.tsx**

Pass `shopItems={[]}` and `refreshDashboard={vi.fn()}` in default render helpers. Remove tests that wait for internal fetch if any.

- [ ] **Step 8: Run full web tests**

Run: `cd web && npm test`
Expected: PASS

---

### Task 6: Server commit_mutation helper

**Files:**
- Create: `server/app/api/mutations.py`
- Create: `server/tests/test_mutations.py`
- Modify: `server/app/api/routes/tasks.py`
- Modify: `server/app/api/routes/shop.py`
- Modify: `server/app/api/routes/perks.py`
- Modify: `server/app/api/routes/events.py`

- [ ] **Step 1: Write failing test**

```python
# server/tests/test_mutations.py
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi import HTTPException

from app.api.mutations import commit_mutation


@pytest.mark.asyncio
async def test_commit_mutation_maps_value_error_to_400():
    db = MagicMock()
    with pytest.raises(HTTPException) as exc:
        await commit_mutation(
            db=db,
            household_id="hh-1",
            action=lambda: (_ for _ in ()).throw(ValueError("bad input")),
        )
    assert exc.value.status_code == 400
    assert exc.value.detail == "bad input"
    db.commit.assert_not_called()


@pytest.mark.asyncio
async def test_commit_mutation_commits_and_broadcasts():
    db = MagicMock()
    with patch("app.api.mutations.broadcast_household_sync", new_callable=AsyncMock) as broadcast:
        result = await commit_mutation(
            db=db,
            household_id="hh-1",
            action=lambda: "ok",
        )
    assert result == "ok"
    db.commit.assert_called_once()
    broadcast.assert_awaited_once_with("hh-1", db)
```

- [ ] **Step 2: Run test — expect FAIL**

Run: `cd server && pytest tests/test_mutations.py -v`
Expected: FAIL — import error

- [ ] **Step 3: Implement mutations.py**

```python
# server/app/api/mutations.py
from collections.abc import Callable
from typing import TypeVar

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.realtime.sync import broadcast_household_sync

T = TypeVar("T")


async def commit_mutation(
    *,
    db: Session,
    household_id: str,
    action: Callable[[], T],
) -> T:
    try:
        result = action()
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    db.commit()
    await broadcast_household_sync(household_id, db)
    return result
```

- [ ] **Step 4: Refactor tasks.py create_task**

Before:
```python
engine = GameEngine(repos)
try:
    task = engine.create_task(...)
except ValueError as exc:
    raise HTTPException(...)
db.commit()
await broadcast_household_sync(...)
```

After:
```python
from app.api.mutations import commit_mutation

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
    ),
)
```

Apply same pattern to `patch_task`. For `complete_task`, wrap only the engine call; build `CompleteTaskResponse` after helper returns (helper still commits + broadcasts).

- [ ] **Step 5: Refactor shop.py, perks.py, events.py**

Same pattern for all mutation handlers. Remove unused `HTTPException` imports where no longer needed (keep for 404 lookups).

- [ ] **Step 6: Run server tests**

Run: `cd server && pytest -q`
Expected: PASS

---

### Task 7: Perk update handler registry

**Files:**
- Create: `server/app/engine/perk_item_updates.py`
- Create: `server/tests/test_perk_item_updates.py`
- Modify: `server/app/engine/game.py`

- [ ] **Step 1: Write failing validation tests**

```python
# server/tests/test_perk_item_updates.py
import pytest
from app.engine.perk_item_updates import validate_cost_coins, validate_name


def test_validate_name_rejects_empty():
    with pytest.raises(ValueError, match="Invalid perk name"):
        validate_name("   ")


def test_validate_cost_coins_rejects_zero():
    with pytest.raises(ValueError, match="at least 1"):
        validate_cost_coins(0)
```

- [ ] **Step 2: Run test — expect FAIL**

Run: `cd server && pytest tests/test_perk_item_updates.py -v`

- [ ] **Step 3: Implement perk_item_updates.py**

Extract shared validators and four handler functions (`apply_custom_updates`, `apply_coins_to_xp_updates`, `apply_skip_turn_updates`, `apply_delegate_updates`). Each returns `(fields: dict, config: dict)`.

```python
# server/app/engine/perk_item_updates.py
import json
from typing import Any

from app.storage.repositories.protocols import PerkItem


def validate_name(name: str | None) -> str | None:
    if name is None:
        return None
    trimmed = name.strip()
    if not trimmed or len(trimmed) > 100:
        raise ValueError("Invalid perk name")
    return trimmed

# ... validate_description, validate_cost_coins, etc.

def apply_perk_item_updates(
    item: PerkItem,
    config: dict[str, Any],
    *,
    name: str | None = None,
    description: str | None = None,
    cost_coins: int | None = None,
    min_coins: int | None = None,
    default_xp: int | None = None,
    default_coins: int | None = None,
    xp_gained: int | None = None,
    is_active: bool | None = None,
) -> tuple[dict[str, object], dict[str, Any]]:
    if item.slug == "custom":
        return _apply_custom(...)
    if item.slug == "coins_to_xp":
        return _apply_coins_to_xp(...)
    if item.slug == "skip_turn":
        return _apply_skip_turn(...)
    if item.effect_type == "delegate":
        return _apply_delegate(...)
    raise ValueError("Unknown perk item type")
```

- [ ] **Step 4: Slim game.py update_perk_item**

Replace slug branches with:

```python
from app.engine.perk_item_updates import apply_perk_item_updates, parse_effect_config

def update_perk_item(self, *, player, item, **kwargs) -> PerkItem:
    if item.household_id != player.household_id:
        raise ValueError("Perk item does not belong to household")
    if kwargs.get("is_active") is False and item.slug == "custom":
        raise ValueError("Custom treat cannot be deactivated")

    config = parse_effect_config(item)
    fields, updated_config = apply_perk_item_updates(item, config, **kwargs)
    if updated_config != parse_effect_config(item):
        fields["effect_config"] = json.dumps(updated_config)
    if not fields:
        raise ValueError("No fields to update")
    return self._repos.perk_items.update(item.id, **fields)
```

Rename `_parse_effect_config` → export as `parse_effect_config` from `perk_item_updates.py` (update `serializers.py` import accordingly).

- [ ] **Step 5: Run full test suite**

Run: `sh scripts/test_all.sh`
Expected: PASS (server + web)

---

### Task 8: Final verification

- [ ] **Step 1: Run full test suite**

Run: `sh scripts/test_all.sh`
Expected: All tests PASS

- [ ] **Step 2: Verify line-count goals**

Run: `wc -l web/src/styles.css server/app/engine/game.py`
Expected: `styles.css` ≤ 15 lines; `game.py` reduced by ≥ 80 lines vs baseline (522 → ~440)

- [ ] **Step 3: Verify no duplicate mutation boilerplate**

Run: `rg "await broadcast_household_sync" server/app/api/routes --count-matches`
Expected: 0 matches in tasks/shop/perks/events (only debug.py may remain)

- [ ] **Step 4: Replace inline styles with utilities (optional cleanup)**

In ShopView/TasksView/HistoryView, replace `style={{ color: "var(--ink-muted)" }}` with `className="text-muted"` where applicable.

---

## Execution Handoff

Plan complete and saved to `docs/superpowers/plans/2026-07-03-refactor-optimization.md`.

**Two execution options:**

1. **Subagent-Driven (recommended)** — dispatch a fresh subagent per task, review between tasks, fast iteration
2. **Inline Execution** — execute tasks in this session using executing-plans, batch execution with checkpoints

**Which approach?**
