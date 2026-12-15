# Full-Stack Refactor & Optimization — Design Spec

**Date:** 2026-07-03  
**Status:** Approved (user chose full-stack Phase A)  
**Scope:** Surgical, highest-ROI refactors on frontend and backend. No framework changes, no domain-layer rewrite.

## Goal

Reduce duplication, split oversized files, and fix stale-data gaps while preserving all existing behavior and API contracts. Prepare the codebase for Phase 3 (MQTT/IoT) without invasive architectural churn.

## Non-Goals (deferred to Phase B)

- `app/domain/` module extraction
- WebSocket auth unification with FastAPI deps
- Removing or wiring `household.cozy_meter` DB field
- Splitting `GameEngine` into multiple service classes
- React Query / Zustand adoption
- CSS modules or Tailwind migration

---

## 1. CSS Architecture

### Problem

`web/src/styles.css` is 1,235 lines (~36% of frontend source). Shop/perk styles, task forms, and scope picker are interleaved. Only `PixelAvatar.css` and `StarBurst.css` are co-located with components.

### Decision

Split into partial files imported from a barrel `styles.css`. **No class renames** — zero visual regression risk.

### File map

| File | Contents | Approx. lines |
|------|----------|---------------|
| `web/src/styles/tokens.css` | `:root` / `[data-theme]` CSS variables | 1–86 |
| `web/src/styles/base.css` | Reset, body, `.app`, cards, hero, task buttons, events, debug | 87–581 |
| `web/src/styles/nav.css` | Bottom navigation | 582–641 |
| `web/src/styles/tasks.css` | Task management header/rows, task-form, scope-picker | 642–1087 |
| `web/src/styles/shop.css` | `.perk-row*`, `.shop-card*`, perk sections | perk/shop selectors currently in 728–849, 1106–1171 |
| `web/src/styles/overlays.css` | `.confirm-overlay`, history load-more, theme toggle, utility classes | 1089–1235 + new utilities |
| `web/src/styles.css` | `@import` barrel (only imports, no rules) | ~10 |

### New utility classes

Add to `overlays.css` (or `base.css`) to replace repeated inline styles:

```css
.text-muted { color: var(--ink-muted); }
.flex-center { display: flex; gap: 0.75rem; justify-content: center; }
.text-center { text-align: center; }
.mt-sm { margin-top: 0.5rem; }
.success-msg { color: var(--accent-dark); }
```

### Import chain

`main.tsx` continues to import `./styles.css` only. The barrel re-exports partials in dependency order (tokens first).

### Testing

- Run existing Vitest suite — no CSS unit tests required.
- Manual smoke: light/dark theme, shop perk rows, task forms, confirm overlays, bottom nav.

---

## 2. Shared Frontend Components

### 2.1 `ConfirmOverlay`

**File:** `web/src/components/ConfirmOverlay.tsx`

Replaces identical overlay markup in:

- `TasksView.tsx` (deactivate task)
- `ShopView.tsx` (deactivate perk)
- `PerksView.tsx` (use perk confirmation)
- `TaskScopePicker.tsx` — **keep as-is** (custom body with scope options; only shares CSS class)

**Props:**

```tsx
interface ConfirmOverlayProps {
  title: React.ReactNode;
  confirmLabel: string;
  cancelLabel?: string;       // default "Cancel"
  working?: boolean;
  onConfirm: () => void;
  onCancel: () => void;
  children?: React.ReactNode; // optional extra content (PerksView delegate picker)
}
```

Uses existing `.confirm-overlay` and `.card` classes. Includes a Vitest test asserting confirm/cancel callbacks.

### 2.2 `EventListItem`

**File:** `web/src/components/EventListItem.tsx`

Replaces duplicated event row JSX in `DashboardView.tsx` and `HistoryView.tsx`.

**Props:**

```tsx
interface EventListItemProps {
  playerLabel: string;
  taskLabel: string;          // pre-formatted via formatTaskEventLabel
  createdAt: string;
  showUndo?: boolean;         // default true for Dashboard; History passes event.status === "confirmed"
  undoDisabled?: boolean;
  onUndo?: () => void;
}
```

**Bug fix included:** `HistoryView.tsx` uses `formatEventTime` but does not import it — add import as part of this refactor.

### 2.3 `useEditableList` hook

**File:** `web/src/hooks/useEditableList.ts`

Encapsulates shared CRUD-list UI state used by `TasksView` and `ShopView`:

```tsx
interface UseEditableListResult<T> {
  editMode: boolean;
  toggleEditMode: () => void;
  showAddForm: boolean;
  setShowAddForm: (v: boolean) => void;
  editItem: T | null;
  setEditItem: (item: T | null) => void;
  confirmDeactivate: T | null;
  setConfirmDeactivate: (item: T | null) => void;
  working: boolean;
  setWorking: (v: boolean) => void;
  error: string;
  setError: (msg: string) => void;
}
```

Does **not** wrap API calls — views keep domain-specific submit/deactivate handlers. Hook only manages UI state + `toggleEditMode` clears `editItem`.

Vitest: toggle edit mode clears edit item; setConfirmDeactivate round-trip.

---

## 3. State Fetching Contract

### Problem

`useHouseholdState.refreshDashboard()` fetches `me`, `household`, `tasks`, `events` but **not** `ownedPerks` or shop catalog. Views fetch independently:

- `ShopView` — local `shopItems` state + `loadShopItems()` on mount
- `PerksView` — duplicates `ownedPerks` in local state; re-fetches on mount ignoring stale `initialOwned`

`handleResetDb` already fetches `ownedPerks` — inconsistent with `refreshDashboard`.

### Decision

Extend `HouseholdState`:

```tsx
interface HouseholdState {
  // ... existing fields ...
  shopItems: PerkItem[];
  refreshDashboard: () => Promise<void>;
}
```

**`refreshDashboard` fetches in parallel:**

```tsx
const [player, home, taskList, eventList, perkList, items] = await Promise.all([
  boringlifeApi.me(),
  boringlifeApi.household(),
  boringlifeApi.tasks(),
  boringlifeApi.events(),
  boringlifeApi.ownedPerks(),
  boringlifeApi.shopItems(),
]);
```

### View changes

| View | Change |
|------|--------|
| `ShopView` | Accept `shopItems` + `refreshDashboard` props; remove local fetch state |
| `PerksView` | Use `ownedPerks` prop directly; remove local owned state + mount fetch; keep local `perkItems` map from `shopItems` prop |
| `App.tsx` | Pass `shopItems` and `ownedPerks` to Shop/Perks routes |

WebSocket `applySync` already patches `owned_perks` — unchanged. After shop CRUD mutations, views call `refreshDashboard()` (already do for tasks).

### Tests

- `useHouseholdState.test.ts`: assert `refreshDashboard` calls `ownedPerks` and `shopItems`, sets state.
- `ShopView.test.tsx`: mock props instead of expecting internal fetch.
- `PerksView.test.tsx`: verify no duplicate mount fetch when props provided.

---

## 4. Server Mutation Pipeline

### Problem

11 route handlers repeat:

```python
engine = GameEngine(repos)
try:
    result = engine.some_method(...)
except ValueError as exc:
    raise HTTPException(400, detail=str(exc)) from exc
db.commit()
await broadcast_household_sync(player.household_id, db)
return ...
```

### Decision

**File:** `server/app/api/mutations.py`

```python
async def commit_mutation(
    *,
    db: Session,
    household_id: str,
    action: Callable[[], T],
) -> T:
    try:
        result = action()
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    db.commit()
    await broadcast_household_sync(household_id, db)
    return result
```

**Usage in routes:**

```python
task = await commit_mutation(
    db=db,
    household_id=player.household_id,
    action=lambda: GameEngine(repos).create_task(player=player, name=body.name, ...),
)
```

### Routes to refactor

| File | Handlers |
|------|----------|
| `routes/tasks.py` | create, patch, complete |
| `routes/shop.py` | create, patch, purchase |
| `routes/perks.py` | use, return |
| `routes/events.py` | rollback |

**Excluded:** `routes/debug.py` (no engine, no ValueError mapping).

### Tests

**File:** `server/tests/test_mutations.py`

- ValueError → HTTP 400
- Success path calls `db.commit()` and `broadcast_household_sync` (mock both)
- Existing route tests remain as integration regression

---

## 5. Engine Perk Update Registry

### Problem

`GameEngine.update_perk_item` (lines 253–364) has four near-identical slug branches (~110 lines duplicated validation).

### Decision

**File:** `server/app/engine/perk_item_updates.py`

Extract slug-specific update logic into handler functions registered by slug:

```python
PerkUpdateHandler = Callable[..., tuple[dict[str, object], dict]]  # fields, config_mutations

PERK_UPDATE_HANDLERS: dict[str, PerkUpdateHandler] = {
    "custom": _update_custom,
    "coins_to_xp": _update_coins_to_xp,
    "skip_turn": _update_skip_turn,
}

def resolve_handler(item: PerkItem) -> PerkUpdateHandler:
    if item.slug in PERK_UPDATE_HANDLERS:
        return PERK_UPDATE_HANDLERS[item.slug]
    if item.effect_type == "delegate":
        return _update_delegate
    raise ValueError("Unknown perk item type")
```

Shared validators extracted once:

```python
def _validate_name(name: str | None) -> str | None: ...
def _validate_description(description: str | None) -> str | None: ...
def _validate_cost_coins(cost: int | None) -> int | None: ...
```

`GameEngine.update_perk_item` becomes ~40 lines: guard checks → resolve handler → apply → persist.

**Public API unchanged** — no route or schema changes.

### Tests

Existing `test_engine_perks.py` and `test_shop.py` serve as regression. Add focused unit tests in `test_perk_item_updates.py` for each handler's validation edge cases (invalid name, cost < 1, etc.).

---

## 6. Implementation Order

Dependencies flow top-to-bottom:

```
Phase 1: CSS split (independent)
Phase 2: ConfirmOverlay + EventListItem (independent)
Phase 3: useEditableList → refactor TasksView + ShopView
Phase 4: useHouseholdState shop/ownedPerks → App + views
Phase 5: server commit_mutation → route refactors
Phase 6: perk_item_updates registry → slim game.py
```

Each phase ends with `sh scripts/test_all.sh` green.

---

## 7. Success Criteria

| Criterion | Measure |
|-----------|---------|
| No visual regression | Manual theme + shop + task smoke |
| All tests pass | `scripts/test_all.sh` |
| `styles.css` barrel ≤ 15 lines | grep |
| `game.py` loses ≥ 80 lines | line count |
| Route handlers lose duplicate try/commit/broadcast | grep count → 0 outside `mutations.py` |
| ShopView no local `shopItems` fetch | code review |
| HistoryView `formatEventTime` imported | TypeScript compiles |

---

## 8. Risks & Mitigations

| Risk | Mitigation |
|------|------------|
| CSS split breaks cascade order | Barrel import order matches original file order exactly |
| ShopView purchase updates stale catalog | Call `refreshDashboard()` after purchase (already partially done) |
| WebSocket sync races with refreshDashboard | No change to sync logic; owned_perks still patched on sync |
| commit_mutation hides route-specific response building | Routes build response *after* helper returns; complete_task keeps custom response assembly |
