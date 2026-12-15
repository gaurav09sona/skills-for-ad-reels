# Phase 2 — Gifts, Custom Tasks & History Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `superpowers:subagent-driven-development` (recommended) or `superpowers:executing-plans` to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ship Phase 2 of BoringLife — custom tasks, gift shop + coupon economy, and multi-screen UI with dashboard recent activity plus a dedicated paginated history screen.

**Architecture:** Extend the existing repository → `GameEngine` → FastAPI route pattern. All mutations go through the engine; routes commit once and call `broadcast_household_sync`. React gets `react-router-dom` for navigation; shared household state lives in one hook fed by REST bootstrap + WebSocket sync.

**Tech Stack:** Python 3.12 / FastAPI / SQLAlchemy 2 / Alembic / pytest · React 18 / TypeScript / Vite / Vitest · `react-router-dom` v6 (only new runtime dep)

**Locked decisions:**
- History: dashboard keeps recent 20 **and** `/history` gets paginated load-more
- Rollback: keep delete-on-rollback (no `rolled_back` audit migration)

**Specs:** [SYSTEM_DESIGN.md](../../SYSTEM_DESIGN.md) §17 · [MVP.md](../../MVP.md) §2 · [AUTO_TESTS.md](../../AUTO_TESTS.md) §Phase 2

---

## File map (create / modify)

| File | Responsibility |
|------|----------------|
| `server/alembic/versions/004_phase2_gifts.py` | `gift_items` + `coupons` tables; backfill catalog for existing households |
| `server/app/storage/models.py` | `GiftItemRow`, `CouponRow` |
| `server/app/storage/repositories/protocols.py` | `GiftItem`, `Coupon` dataclasses; extended protocols |
| `server/app/storage/repositories/sqlite.py` | SQLite impl for new + extended repos |
| `server/app/storage/repositories/__init__.py` | Wire `gift_items`, `coupons` into `Repositories` |
| `server/app/engine/game.py` | `create_task`, `update_task`, `purchase_gift`, `redeem_coupon` |
| `server/app/api/deps.py` | `get_household_id(db)` helper |
| `server/app/api/schemas.py` | Request/response models with Pydantic `Field` constraints |
| `server/app/api/serializers.py` | `gift_item_public`, `coupon_public`; extend `build_household_sync` |
| `server/app/api/routes/tasks.py` | `POST`, `PATCH` |
| `server/app/api/routes/shop.py` | `GET items`, `POST purchase` (new) |
| `server/app/api/routes/coupons.py` | `GET`, `POST redeem` (new) |
| `server/app/api/routes/events.py` | `limit` + `offset` query params |
| `server/app/api/router.py` | Register shop + coupons routers |
| `scripts/seed_household.py` | Seed gift catalog on first household create |
| `scripts/pi_smoke.sh` | Smoke-check shop items endpoint |
| `server/tests/test_engine_phase2.py` | Engine unit tests (TDD first) |
| `server/tests/test_tasks_crud.py` | Task API integration tests |
| `server/tests/test_shop.py` | Shop + coupon API tests |
| `server/tests/test_errors.py` | Extend with shop error cases |
| `server/tests/conftest.py` | Gift seed rows + `grant_coins` helper |
| `web/package.json` | Add `react-router-dom` |
| `web/src/api.ts` | Types + methods + `parseApiError` helper |
| `web/src/hooks/useHouseholdState.ts` | Shared state + `applySync` |
| `web/src/useHouseholdSync.ts` | Extend message type with `tasks`, `coupons` |
| `web/src/App.tsx` | Router shell + layout |
| `web/src/components/BottomNav.tsx` | Mobile nav |
| `web/src/components/TaskForm.tsx` | Create/edit task form |
| `web/src/components/PlayerPicker.tsx` | Extract from App (reuse in Shop) |
| `web/src/views/DashboardView.tsx` | Cozy meter, quick chores, recent 20 |
| `web/src/views/TasksView.tsx` | Full task list + add/edit/deactivate |
| `web/src/views/ShopView.tsx` | Catalog + purchase |
| `web/src/views/CouponsView.tsx` | Open/redeemed coupons |
| `web/src/views/HistoryView.tsx` | Paginated events + undo |
| `web/src/styles.css` | Nav, shop cards, coupon badges |
| `docs/PHASE2_COMPLETE.md` | Done checklist |
| `docs/SYSTEM_DESIGN.md` | Tick Phase 2 items |

---

## Domain model

### `gift_items`

| Column | Type | Notes |
|--------|------|-------|
| `id` | UUID PK | |
| `household_id` | FK | Per-household catalog |
| `slug` | str unique per household | `restaurant_night`, `flowers`, `custom` |
| `name`, `description` | str | UI copy |
| `cost_coins` | int nullable | Fixed price; NULL for `custom` |
| `min_coins` | int nullable | 100 for `custom`; NULL otherwise |
| `is_active` | bool | default true |

### `coupons`

| Column | Type | Notes |
|--------|------|-------|
| `id` | UUID PK | |
| `household_id` | FK | |
| `gift_item_id` | FK | Always set (custom uses `custom` row) |
| `buyer_player_id`, `recipient_player_id` | FK | |
| `title` | str | Snapshot: catalog name or custom free-text |
| `cost_coins` | int | Snapshot at purchase |
| `status` | str | `open` \| `redeemed` |
| `purchased_at` | datetime | |
| `redeemed_at` | datetime nullable | |

### Starter catalog (seed + migration backfill)

```python
GIFT_ITEMS = [
    ("restaurant_night", "Restaurant night", "Partner redeems; you pay at the restaurant.", 500, None),
    ("flowers", "Flowers", "A bouquet IOU.", 200, None),
    ("custom", "Custom treat", "Name your own gift.", None, 100),
]
```

---

## Cross-cutting patterns

### `get_household_id` — add to `deps.py`

```python
def get_household_id(db: Session = Depends(get_db)) -> str:
    household_id = db.scalar(select(HouseholdRow.id).limit(1))
    if not household_id:
        raise HTTPException(status_code=404, detail="Household not found")
    return household_id
```

Replace the inline `select(HouseholdRow.id)` in `tasks.py` list endpoint.

### `deduct_coins` — atomic SQL guard in `SqlitePlayerRepository`

```python
def deduct_coins(self, player_id: str, amount: int) -> Player:
    row = self._db.get(PlayerRow, player_id)
    if row is None:
        raise ValueError(f"Player {player_id} not found")
    if row.coins < amount:
        raise ValueError("Insufficient coins")
    row.coins -= amount
    self._db.flush()
    return _player_from_row(row)
```

### WebSocket backward compatibility

- Server adds `tasks` and `coupons` arrays to sync payload (always present after Phase 2 deploy).
- Client: `applySync` uses `if (sync.tasks) setTasks(sync.tasks)` — old cached bundles won't break.
- Existing Phase 1 WS clients ignore unknown keys.

### Existing DB volumes

Migration `004` must **backfill** `gift_items` for any household that already exists (not only new seeds). Without this, upgraded Pi installs have empty shop.

---

## Task 1: Migration + SQLAlchemy models

**Files:**
- Create: `server/alembic/versions/004_phase2_gifts.py`
- Modify: `server/app/storage/models.py`

- [ ] **Step 1: Add `GiftItemRow` and `CouponRow` to `models.py`**

```python
class GiftItemRow(Base):
    __tablename__ = "gift_items"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    household_id: Mapped[str] = mapped_column(ForeignKey("household.id"))
    slug: Mapped[str] = mapped_column(String(50))
    name: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(Text, default="")
    cost_coins: Mapped[int | None] = mapped_column(Integer, nullable=True)
    min_coins: Mapped[int | None] = mapped_column(Integer, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class CouponRow(Base):
    __tablename__ = "coupons"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    household_id: Mapped[str] = mapped_column(ForeignKey("household.id"))
    gift_item_id: Mapped[str] = mapped_column(ForeignKey("gift_items.id"))
    buyer_player_id: Mapped[str] = mapped_column(ForeignKey("players.id"))
    recipient_player_id: Mapped[str] = mapped_column(ForeignKey("players.id"))
    title: Mapped[str] = mapped_column(String(200))
    cost_coins: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(20), default="open")
    purchased_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    redeemed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
```

- [ ] **Step 2: Write migration `004_phase2_gifts.py`**

Follow pattern from `003_drop_player_pin_hash.py`. In `upgrade()`:
1. `op.create_table` for both tables
2. `op.create_index("ix_gift_items_household_slug", "gift_items", ["household_id", "slug"], unique=True)
3. Backfill loop: `SELECT id FROM household` → insert 3 gift rows per household using `uuid.uuid4()`

- [ ] **Step 3: Run migration locally**

```bash
cd server && alembic upgrade head
```

Expected: `Running upgrade 003 -> 004`

- [ ] **Step 4: Commit**

```bash
git add server/app/storage/models.py server/alembic/versions/004_phase2_gifts.py
git commit -m "feat: add gift_items and coupons schema (Phase 2 migration)"
```

---

## Task 2: Repository protocols + SQLite implementations

**Files:**
- Modify: `server/app/storage/repositories/protocols.py`
- Modify: `server/app/storage/repositories/sqlite.py`
- Modify: `server/app/storage/repositories/__init__.py`

- [ ] **Step 1: Add dataclasses and protocols to `protocols.py`**

```python
@dataclass
class GiftItem:
    id: str
    household_id: str
    slug: str
    name: str
    description: str
    cost_coins: int | None
    min_coins: int | None
    is_active: bool

@dataclass
class Coupon:
    id: str
    household_id: str
    gift_item_id: str
    buyer_player_id: str
    recipient_player_id: str
    title: str
    cost_coins: int
    status: str
    purchased_at: datetime
    redeemed_at: datetime | None = None

class TaskRepository(Protocol):
    # existing list_active, get_by_id, plus:
    def create(self, *, household_id, name, category, default_xp, default_coins,
               allowed_sources, created_by_player_id) -> Task: ...
    def update(self, task_id: str, **fields) -> Task: ...

class GiftItemRepository(Protocol):
    def list_active(self, household_id: str) -> list[GiftItem]: ...
    def get_by_id(self, item_id: str) -> GiftItem | None: ...

class CouponRepository(Protocol):
    def create(self, coupon: Coupon) -> Coupon: ...
    def get_by_id(self, coupon_id: str) -> Coupon | None: ...
    def list_for_household(self, household_id: str, limit: int = 50, offset: int = 0) -> list[Coupon]: ...
    def mark_redeemed(self, coupon_id: str, redeemed_at: datetime) -> Coupon: ...

class PlayerRepository(Protocol):
    # existing methods, plus:
    def deduct_coins(self, player_id: str, amount: int) -> Player: ...

class TaskEventRepository(Protocol):
    # change list_recent signature:
    def list_recent(self, household_id: str, limit: int = 20, offset: int = 0) -> list[TaskEvent]: ...
```

- [ ] **Step 2: Implement in `sqlite.py`**

`SqliteTaskRepository.create` inserts `TaskRow` with `created_by_player_id`.
`SqliteTaskRepository.update` loads row, applies only provided keys (`name`, `default_xp`, `default_coins`, `is_active`), flushes.
`SqliteTaskEventRepository.list_recent` adds `.offset(offset)` before `.limit(limit)`.
Implement `SqliteGiftItemRepository`, `SqliteCouponRepository`, `deduct_coins`.

- [ ] **Step 3: Wire `Repositories` dataclass**

```python
@dataclass
class Repositories:
    players: PlayerRepository
    tasks: TaskRepository
    events: TaskEventRepository
    household: HouseholdRepository
    sessions: SessionRepository
    gift_items: GiftItemRepository
    coupons: CouponRepository
```

- [ ] **Step 4: Commit**

```bash
git commit -m "feat: repository layer for gifts, coupons, task CRUD"
```

---

## Task 3: Engine — `create_task` and `update_task` (TDD)

**Files:**
- Modify: `server/app/engine/game.py`
- Create: `server/tests/test_engine_phase2.py`
- Modify: `server/tests/conftest.py` (no gift rows needed yet)

- [ ] **Step 1: Write failing tests**

```python
# server/tests/test_engine_phase2.py
def test_create_task(repos):
    repositories, session, h = repos
    player = repositories.players.get_by_id(h.player1_id)
    engine = GameEngine(repositories)
    task = engine.create_task(
        player=player,
        name="Take out trash",
        category="cleaning",
        default_xp=8,
        default_coins=5,
    )
    session.commit()
    assert task.name == "Take out trash"
    assert task.is_active is True
    listed = repositories.tasks.list_active(h.household_id)
    assert any(t.id == task.id for t in listed)

def test_create_task_rejects_invalid_category(repos):
    repositories, session, h = repos
    player = repositories.players.get_by_id(h.player1_id)
    engine = GameEngine(repositories)
    with pytest.raises(ValueError, match="Invalid category"):
        engine.create_task(player=player, name="X", category="laundry",
                           default_xp=1, default_coins=1)

def test_update_task_rewards(repos):
    repositories, session, h = repos
    player = repositories.players.get_by_id(h.player1_id)
    task = repositories.tasks.get_by_id(h.dishes_task_id)
    engine = GameEngine(repositories)
    updated = engine.update_task(player=player, task=task, default_xp=99)
    session.commit()
    assert updated.default_xp == 99
```

- [ ] **Step 2: Run tests — expect FAIL**

```bash
cd server && pytest tests/test_engine_phase2.py::test_create_task -v
```

- [ ] **Step 3: Implement `create_task` / `update_task` in `game.py`**

```python
VALID_CATEGORIES = frozenset({"cleaning", "cooking", "pet_care", "other"})

def create_task(self, *, player, name, category, default_xp, default_coins) -> Task:
    name = name.strip()
    if not name or len(name) > 100:
        raise ValueError("Invalid task name")
    if category not in VALID_CATEGORIES:
        raise ValueError("Invalid category")
    if default_xp < 0 or default_coins < 0:
        raise ValueError("Rewards must be non-negative")
    return self._repos.tasks.create(
        household_id=player.household_id,
        name=name,
        category=category,
        default_xp=default_xp,
        default_coins=default_coins,
        allowed_sources="both",
        created_by_player_id=player.id,
    )

def update_task(self, *, player, task, name=None, default_xp=None,
                default_coins=None, is_active=None) -> Task:
    if task.household_id != player.household_id:
        raise ValueError("Task does not belong to household")
    fields = {}
    if name is not None:
        name = name.strip()
        if not name:
            raise ValueError("Invalid task name")
        fields["name"] = name
    if default_xp is not None:
        if default_xp < 0:
            raise ValueError("Rewards must be non-negative")
        fields["default_xp"] = default_xp
    if default_coins is not None:
        if default_coins < 0:
            raise ValueError("Rewards must be non-negative")
        fields["default_coins"] = default_coins
    if is_active is not None:
        fields["is_active"] = is_active
    if not fields:
        raise ValueError("No fields to update")
    return self._repos.tasks.update(task.id, **fields)
```

- [ ] **Step 4: Run tests — expect PASS**

```bash
cd server && pytest tests/test_engine_phase2.py -v -k "create_task or update_task"
```

- [ ] **Step 5: Commit**

---

## Task 4: Engine — `purchase_gift` and `redeem_coupon` (TDD)

**Files:**
- Modify: `server/app/engine/game.py`
- Modify: `server/tests/conftest.py`
- Modify: `server/tests/test_engine_phase2.py`

- [ ] **Step 1: Extend `conftest.py` `_seed` with gift catalog**

Add three `GiftItemRow` entries for `hh-1`. Extend `TestHousehold` with `restaurant_item_id`, `custom_item_id`.

Add helper:

```python
def grant_coins(repos, player_id: str, amount: int, session) -> None:
    player = repos.players.get_by_id(player_id)
    new_level, new_progress = apply_level_progress(player.level, player.level_progress_xp, 0)
    repos.players.update_stats(player_id, xp_delta=0, coins_delta=amount,
                               level=new_level, level_progress_xp=new_progress)
    session.commit()
```

- [ ] **Step 2: Write failing purchase/redeem tests**

```python
def test_purchase_gift_deducts_coins_and_creates_coupon(repos):
    repositories, session, h = repos
    grant_coins(repositories, h.player1_id, 500, session)
    buyer = repositories.players.get_by_id(h.player1_id)
    recipient = repositories.players.get_by_id(h.player2_id)
    item = repositories.gift_items.get_by_id(h.restaurant_item_id)
    engine = GameEngine(repositories)
    coupon, updated_buyer = engine.purchase_gift(
        buyer=buyer, item=item, recipient=recipient)
    session.commit()
    assert coupon.status == "open"
    assert coupon.recipient_player_id == h.player2_id
    assert updated_buyer.coins == 0

def test_purchase_gift_insufficient_coins(repos):
    # buyer has 0 coins → ValueError("Insufficient coins")

def test_purchase_gift_cannot_gift_self(repos):
    # buyer == recipient → ValueError("Cannot purchase gift for yourself")

def test_redeem_coupon(recos):
    # purchase then redeem as recipient → status redeemed

def test_redeem_coupon_wrong_player(repos):
    # buyer tries redeem → ValueError
```

- [ ] **Step 3: Implement `purchase_gift` and `redeem_coupon`**

```python
def purchase_gift(self, *, buyer, item, recipient, custom_title=None, cost_coins=None):
    if buyer.id == recipient.id:
        raise ValueError("Cannot purchase gift for yourself")
    if buyer.household_id != recipient.household_id:
        raise ValueError("Recipient not in household")
    if not item.is_active:
        raise ValueError("Gift item not available")
    if item.slug == "custom":
        title = (custom_title or "").strip()
        if not title:
            raise ValueError("Custom gift requires a title")
        price = cost_coins
        if price is None or price < (item.min_coins or 0):
            raise ValueError("Custom gift below minimum cost")
    else:
        title = item.name
        price = item.cost_coins
        if price is None:
            raise ValueError("Gift item has no price")
    updated_buyer = self._repos.players.deduct_coins(buyer.id, price)
    coupon = Coupon(
        id=str(uuid.uuid4()),
        household_id=buyer.household_id,
        gift_item_id=item.id,
        buyer_player_id=buyer.id,
        recipient_player_id=recipient.id,
        title=title,
        cost_coins=price,
        status="open",
        purchased_at=utc_now(),
    )
    saved = self._repos.coupons.create(coupon)
    return saved, updated_buyer

def redeem_coupon(self, *, player, coupon) -> Coupon:
    if coupon.status != "open":
        raise ValueError("Coupon already redeemed")
    if coupon.recipient_player_id != player.id:
        raise ValueError("Only the recipient can redeem this coupon")
    return self._repos.coupons.mark_redeemed(coupon.id, utc_now())
```

- [ ] **Step 4: Run tests — expect PASS**

```bash
cd server && pytest tests/test_engine_phase2.py -v
```

- [ ] **Step 5: Commit**

---

## Task 5: Task API routes (TDD)

**Files:**
- Modify: `server/app/api/schemas.py`
- Modify: `server/app/api/routes/tasks.py`
- Create: `server/tests/test_tasks_crud.py`

- [ ] **Step 1: Add Pydantic schemas**

```python
class TaskCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    category: str
    default_xp: int = Field(ge=0)
    default_coins: int = Field(ge=0)

class TaskUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    default_xp: int | None = Field(default=None, ge=0)
    default_coins: int | None = Field(default=None, ge=0)
    is_active: bool | None = None
```

- [ ] **Step 2: Write failing API test**

```python
def test_create_task_api(client):
    switch(client, client.household.player1_id)
    r = client.post("/api/v1/tasks", json={
        "name": "Take out trash", "category": "cleaning",
        "default_xp": 8, "default_coins": 5,
    })
    assert r.status_code == 200
    assert r.json()["name"] == "Take out trash"
    listed = client.get("/api/v1/tasks").json()
    assert any(t["name"] == "Take out trash" for t in listed)
```

- [ ] **Step 3: Add routes to `tasks.py`**

```python
@router.post("", response_model=TaskPublic)
async def create_task(body: TaskCreateRequest, player: Player = Depends(get_current_player), ...):
    engine = GameEngine(repos)
    try:
        task = engine.create_task(player=player, name=body.name, ...)
    except ValueError as exc:
        raise HTTPException(400, detail=str(exc)) from exc
    db.commit()
    await broadcast_household_sync(player.household_id, db)
    return task_public(task)

@router.patch("/{task_id}", response_model=TaskPublic)
async def update_task(task_id: str, body: TaskUpdateRequest, ...):
    # load task, 404 if missing, engine.update_task, commit, broadcast
```

- [ ] **Step 4: Run tests**

```bash
cd server && pytest tests/test_tasks_crud.py -v
```

- [ ] **Step 5: Commit**

---

## Task 6: Shop + coupon API routes (TDD)

**Files:**
- Create: `server/app/api/routes/shop.py`
- Create: `server/app/api/routes/coupons.py`
- Modify: `server/app/api/router.py`
- Modify: `server/app/api/schemas.py`, `serializers.py`
- Create: `server/tests/test_shop.py`

- [ ] **Step 1: Write failing shop tests** (per AUTO_TESTS.md: purchase, insufficient coins, self-purchase, redeem, double-redeem, wrong player)

- [ ] **Step 2: Implement `shop.py`**

```python
router = APIRouter(prefix="/shop", tags=["shop"])

@router.get("/items")
def list_items(household_id: str = Depends(get_household_id), repos=Depends(get_repositories)):
    return [gift_item_public(i) for i in repos.gift_items.list_active(household_id)]

@router.post("/purchase")
async def purchase(body: PurchaseRequest, player=Depends(get_current_player), ...):
    item = repos.gift_items.get_by_id(body.item_id)
    recipient = repos.players.get_by_id(body.recipient_player_id)
    # 404 checks, engine.purchase_gift, commit, broadcast
    return {"coupon": coupon_public(coupon), "player": player_public(updated_buyer)}
```

- [ ] **Step 3: Implement `coupons.py`**

```python
@router.get("")
def list_coupons(player=Depends(get_current_player), repos=Depends(get_repositories)):
    return [coupon_public(c) for c in repos.coupons.list_for_household(player.household_id)]

@router.post("/{coupon_id}/redeem")
async def redeem(coupon_id: str, player=Depends(get_current_player), ...):
    # engine.redeem_coupon; broadcast
```

- [ ] **Step 4: Register in `router.py`**

```python
from app.api.routes import shop, coupons
api_router.include_router(shop.router)
api_router.include_router(coupons.router)
```

- [ ] **Step 5: Run tests**

```bash
cd server && pytest tests/test_shop.py tests/test_errors.py -v
```

- [ ] **Step 6: Commit**

---

## Task 7: Events pagination + seed script

**Files:**
- Modify: `server/app/api/routes/events.py`
- Modify: `scripts/seed_household.py`
- Modify: `server/tests/test_tasks_and_events.py`

- [ ] **Step 1: Add query params to `list_events`**

```python
@router.get("")
def list_events(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    player: Player = Depends(get_current_player),
    repos: Repositories = Depends(get_repositories),
):
    events = repos.events.list_recent(player.household_id, limit=limit, offset=offset)
    return [event_public(e) for e in events]
```

- [ ] **Step 2: Extend `seed_household.py`** — insert `GIFT_ITEMS` in same idempotent first-run block as tasks.

- [ ] **Step 3: Add pagination test**

```python
def test_events_pagination(client):
    switch(client, client.household.player1_id)
    # complete 3 tasks
    r = client.get("/api/v1/events?limit=2&offset=0")
    assert len(r.json()) == 2
```

- [ ] **Step 4: Commit**

---

## Task 8: WebSocket sync extension

**Files:**
- Modify: `server/app/api/serializers.py`
- Modify: `web/src/useHouseholdSync.ts`
- Modify: `web/src/hooks/useHouseholdState.ts` (created in Task 9, but server side now)

- [ ] **Step 1: Extend `build_household_sync`**

```python
def build_household_sync(repos: Repositories, household_id: str) -> dict:
    ...
    tasks = repos.tasks.list_active(household_id)
    coupons = repos.coupons.list_for_household(household_id, limit=50)
    return {
        "type": "household_sync",
        "household": ...,
        "players": ...,
        "events": ...,
        "tasks": [task_public(t).model_dump() for t in tasks],
        "coupons": [coupon_public(c).model_dump() for c in coupons],
    }
```

- [ ] **Step 2: Verify broadcast already called** from task complete/rollback routes; add to new task/shop/coupon routes.

- [ ] **Step 3: Commit**

---

## Task 9: Frontend — router shell + shared state

**Files:**
- Modify: `web/package.json`
- Create: `web/src/hooks/useHouseholdState.ts`
- Modify: `web/src/api.ts`
- Modify: `web/src/App.tsx`
- Create: `web/src/components/BottomNav.tsx`

- [ ] **Step 1: Install router**

```bash
cd web && npm install react-router-dom@^6
```

- [ ] **Step 2: Extend `api.ts`**

Add types `GiftItem`, `Coupon`. Add methods + error helper:

```typescript
async function parseApiError(response: Response): Promise<string> {
  const text = await response.text();
  try {
    const json = JSON.parse(text);
    return typeof json.detail === "string" ? json.detail : text;
  } catch {
    return text || response.statusText;
  }
}

// Use in api() catch: throw new Error(await parseApiError(response))
```

Add: `createTask`, `updateTask`, `shopItems`, `purchaseGift`, `coupons`, `redeemCoupon`, `events({ limit, offset })`.

- [ ] **Step 3: Create `useHouseholdState.ts`**

Extract bootstrap, `refreshDashboard`, `applySync` from current `App.tsx`. State: `players`, `me`, `household`, `tasks`, `events`, `coupons`, `loading`, `error`.

- [ ] **Step 4: Refactor `App.tsx` to router shell**

```tsx
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";

export default function App() {
  const state = useHouseholdState();
  if (state.bootstrapping) return <Loading />;
  if (!state.me) return <Error />;

  return (
    <BrowserRouter>
      <div className="app">
        <PlayerPicker ... />
        <Routes>
          <Route path="/" element={<DashboardView {...state} />} />
          <Route path="/tasks" element={<TasksView {...state} />} />
          <Route path="/shop" element={<ShopView {...state} />} />
          <Route path="/coupons" element={<CouponsView {...state} />} />
          <Route path="/history" element={<HistoryView {...state} />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
        <BottomNav />
      </div>
    </BrowserRouter>
  );
}
```

- [ ] **Step 5: Add `BottomNav.tsx`** — links: Home, Tasks, Shop, History. Active state via `useLocation()`.

- [ ] **Step 6: Update `App.recentActivity.test.tsx`** — wrap render in `<MemoryRouter>`.

- [ ] **Step 7: Commit**

---

## Task 10: Frontend views — Tasks, Shop, Coupons, History

**Files:**
- Create: `web/src/views/DashboardView.tsx` (move existing dashboard JSX from App)
- Create: `web/src/views/TasksView.tsx`
- Create: `web/src/views/ShopView.tsx`
- Create: `web/src/views/CouponsView.tsx`
- Create: `web/src/views/HistoryView.tsx`
- Create: `web/src/components/TaskForm.tsx`
- Modify: `web/src/styles.css`

### TasksView

- List active tasks with XP/coin badges
- Tap row → inline edit via `TaskForm`
- "Add task" button → form with name, category `<select>`, XP, coins
- Deactivate: `updateTask(id, { is_active: false })` with `window.confirm`

### ShopView

- `shopItems()` on mount (or from shared state)
- Recipient picker: all players except `me` (N-player safe)
- Fixed-price cards: disabled when `me.coins < item.cost_coins`
- Custom card: title input + coin amount input (min 100), calls `purchaseGift({ item_id, recipient_player_id, custom_title, cost_coins })`
- Link to `/coupons` in header

### CouponsView

- Split list into three sections by filtering `coupons` array:
  - **For you:** `recipient_player_id === me.id && status === "open"` → Redeem button
  - **You gifted:** `buyer_player_id === me.id && status === "open"`
  - **Redeemed:** `status === "redeemed"`
- Show title, cost, buyer/recipient names, purchased date

### HistoryView

- Initial load: `events({ limit: 50, offset: 0 })`
- "Load more" increments offset by 50, appends to local list
- Each row: player name, task name, timestamp, Undo (same handler as dashboard)
- Empty state message when no events

- [ ] **Step 1: Implement views one at a time, manually smoke-test in `npm run dev`**
- [ ] **Step 2: Add `ShopView.test.tsx`** — purchase button disabled when coins insufficient
- [ ] **Step 3: Add `CouponsView.test.tsx`** — redeem only for recipient
- [ ] **Step 4: Commit each view separately**

---

## Task 11: Ops, smoke test, docs

**Files:**
- Modify: `scripts/pi_smoke.sh`
- Create: `docs/PHASE2_COMPLETE.md`
- Modify: `docs/SYSTEM_DESIGN.md` (tick Phase 2 checkboxes)

- [ ] **Step 1: Extend `pi_smoke.sh`**

```sh
echo "==> Shop items"
curl -sf "$BASE/api/v1/shop/items" | grep -q 'Restaurant night'
```

- [ ] **Step 2: Full test suite**

```bash
cd server && pytest
cd web && npm test
```

Expected: all Phase 1 (29) + Phase 2 tests pass.

- [ ] **Step 3: Write `docs/PHASE2_COMPLETE.md`** mirroring Phase 1 format.

- [ ] **Step 4: Tick SYSTEM_DESIGN §17 Phase 2 items.**

- [ ] **Step 5: Commit**

---

## Self-review (spec coverage)

| MVP §2 requirement | Task |
|--------------------|------|
| `POST /api/v1/tasks` | Task 5 |
| `PATCH /api/v1/tasks/{id}` | Task 5 |
| Gift catalog (restaurant, flowers, custom) | Task 1, 7 |
| Purchase deducts coins, creates coupon | Task 4, 6 |
| Coupon list + redeem | Task 6 |
| Shop + coupons UI | Task 10 |
| Activity history UI | Task 10 (HistoryView) + dashboard recent kept |
| Error: insufficient coins | Task 4, 6 |
| Error: cannot redeem twice | Task 4, 6 |
| Either player adds task | Task 5 (any authenticated player) |
| N players (not hardcoded partner) | Shop recipient picker lists all other players |
| Existing DB upgrade | Task 1 migration backfill |
| Pi deploy smoke | Task 11 |

**Out of scope (confirmed):** soft rollback audit, household DB cozy_meter, Playwright E2E, IoT.

---

## Definition of done (demo script)

1. Alex completes chores → 500+ coins
2. Alex opens Shop → buys Restaurant night for Sam → coins drop, coupon created
3. Sam switches → Coupons → Redeem
4. Either player adds "Take out trash" → both see it in quick chores (WS sync)
5. History shows paginated events; dashboard still shows recent 20
6. `pytest` + `npm test` green
7. `docker compose up --build` migrates existing volume; `pi_smoke.sh` passes

---

## Execution handoff

**Plan saved to:** `docs/superpowers/plans/2026-06-30-phase-2-gifts-tasks-history.md`

**Two execution options:**

1. **Subagent-Driven (recommended)** — fresh subagent per task (Tasks 1–11), review between tasks. Use `superpowers:subagent-driven-development`.

2. **Inline Execution** — implement task-by-task in one session with checkpoints. Use `superpowers:executing-plans`.

**Which approach?**
