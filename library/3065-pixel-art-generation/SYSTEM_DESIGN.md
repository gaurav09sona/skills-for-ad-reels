# BoringLife — System Design (v0.2)

> **Status:** Decisions locked (prototype)  
> **Purpose:** High-level blueprint for a cooperative household task RPG that runs on a local server, integrates with IoT devices via MQTT, and deploys via Docker on Raspberry Pi 5.

---

## 1. Vision

**BoringLife** turns everyday household chores into a cooperative RPG for two adults (prototype), designed to scale to more household members without redesign. Each person has an avatar that earns experience and in-game currency by completing real tasks—logged via the web UI or physical ESP32-C3 buttons.

The house shares a **cozy meter** that rises with collective effort. Coins are spent on **perks**—self-service rewards that can grant instant game benefits (XP boost, skip a turn) or delegate a real-world favor to a partner (restaurant night, flowers)—not on competition or shaming.

The project serves two goals:

1. **Product:** Make domestic work visible, appreciated, and fun—together, not against each other.
2. **Learning:** Practice software architecture, Python, C/C++ (IoT firmware), and DevOps. JavaScript (React) is used only where the web requires it; you write Python and C/C++, and review JS for obvious mistakes only.

---

## 2. Locked Decisions (prototype)

| Topic | Decision |
|-------|----------|
| **Players** | 2 adults in prototype; data model and UI must add more players without schema changes |
| **Social model** | Fully cooperative; no leaderboards or XP races |
| **House goal** | Shared **cozy meter**; collective progress |
| **Economy** | Coins buy **perks** — instant game effects or delegate one-time tasks to a partner |
| **Tasks** | Seeded defaults + players can add new tasks in-game |
| **Rewards** | Each task has configurable **XP** and **coins**; defaults provided, household can edit |
| **Name** | **BoringLife** |
| **Backend** | **Python** (FastAPI) — you write and learn this |
| **Frontend** | **React** SPA — AI-maintained; you review only |
| **Firmware** | **C/C++** on **ESP32-C3** — you write and learn this |
| **Database** | **SQLite**, file on local volume; hidden behind a **storage abstraction** so the DB can be swapped later without touching game logic or API contracts |
| **IoT transport** | **MQTT** via broker in Docker (Mosquitto) |
| **Server host** | **Raspberry Pi 5**, app + broker in **Docker Compose** |
| **Auth** | **Player switch** on trusted home LAN (session cookie; no passwords in v1) |
| **Network** | **HTTP** on trusted home Wi-Fi (no TLS in v1) |
| **Clients** | Responsive web: phones, tablets, computers |
| **Task logging** | **One tap** only; no photos |
| **Mistakes** | Any action can be **rolled back** (void event, reverse XP/coins) |
| **IoT offline** | Device **queues events** locally when broker/server unreachable; replays on reconnect |

---

## 3. Design Principles

| Principle | Meaning |
|-----------|---------|
| **Local-first** | All data on the Pi; no cloud dependency. Internet optional. |
| **Single source of truth** | Server owns game state; web and IoT only emit events. |
| **Event-driven tasks** | A completed chore is an immutable *event*; rollback changes status and reverses ledger entries. |
| **Storage abstraction** | Game engine talks to repositories (interfaces), not SQL directly. |
| **Extensible household** | Player count is data, not hard-coded (prototype seeds 2). |
| **Cooperative tone** | Celebrate shared wins; perks are self-care and mutual favors, not scorekeeping. |
| **Pi-friendly** | ARM64 images, SQLite WAL, modest memory footprint. |
| **Your code, your learning** | Python + C/C++ are first-class; React is a thin client maintained with AI assistance. |

---

## 4. Users & Roles

### 4.1 Household members (players)

- Tap their avatar to switch active player (session cookie).
- Manage avatar (later phases).
- Log tasks (one tap).
- Add/edit tasks (name, XP, coin defaults).
- Browse perk shop; purchase perks for yourself (deducts coins; adds to your inventory).
- Use perks: instant effects apply immediately; delegate perks spawn a one-time task for a partner.
- Roll back own recent events (or request partner approval—TBD in MVP).
- View cozy meter, activity feed, coin/XP balance.

### 4.2 Household setup (either player initially)

- Add/remove players (beyond the initial 2).
- Pair IoT devices and map buttons.
- Roll back any event (dispute resolution).
- Edit default task rewards.

### 4.3 IoT devices

- ESP32-C3 firmware publishes MQTT messages; no game UI.
- Authenticated per device; bindings resolve button → `(task_id, player_id)`.
- Offline queue in device flash (NVS).

---

## 5. Core Concepts (Domain Model)

### 5.1 Household

- Players (2 seeded, N supported)
- Task catalog (seed + player-created)
- Devices + bindings
- Cozy meter state
- Settings (timezone, cozy meter rules)

### 5.2 Player

| Field | Description |
|-------|-------------|
| `id` | Stable UUID |
| `display_name` | Shown in UI |
| `xp`, `level` | Progression |
| `coins` | Spendable balance |
| `avatar` | Cosmetic config (JSON, expanded later) |
| `sort_order` | UI ordering when 3+ players |

**Extensibility:** New player = new row; button panels can add bindings per input index.

### 5.3 Task (template)

Player-created and seeded tasks share the same shape.

| Field | Description |
|-------|-------------|
| `id` | UUID |
| `name` | e.g. "Cat litter", "Laundry" |
| `category` | cleaning / cooking / pet_care / other |
| `default_xp`, `default_coins` | Reward defaults (editable by household) |
| `allowed_sources` | `web`, `iot`, or `both` |
| `created_by_player_id` | Nullable for seed tasks |
| `is_active` | Soft delete |

**Default seed tasks (v1):** laundry, cooking, cleaning, cat litter, dishes (exact list in `MVP.md`).

### 5.4 Task Event

| Field | Description |
|-------|-------------|
| `id` | UUID |
| `task_id`, `player_id` | Who did what |
| `source` | `web` \| `iot` \| `admin` |
| `device_id` | If IoT |
| `client_event_id` | Idempotency key from device or web |
| `timestamp` | When completed |
| `xp_awarded`, `coins_awarded` | Snapshot at confirm time |
| `status` | `confirmed` \| `rolled_back` |

**Confirm:** Immediately on create for one-tap flow.  
**Rollback:** Sets `rolled_back`, reverses XP/coins/cozy contribution; event stays in audit log.

### 5.5 Cozy Meter

Shared household resource (0–100 or similar).

- Increases when tasks are completed (amount may depend on task or flat rate).
- Decreases slowly over time if neglected (optional, Phase 2+).
- Visual centerpiece on dashboard; milestones unlock shop categories or flair (later).

### 5.6 Perk Shop & Owned Perks

**Perk item** (catalog): defines a purchasable perk with an effect type.

| Example | Cost (coins) | Effect type | Effect |
|---------|--------------|-------------|--------|
| XP boost | 100 | instant | Grants XP immediately |
| Skip turn | 150 | instant | Skip your turn on a chosen turn-based task |
| Restaurant night | 500 | delegate | Spawns one-time task for partner |
| Flowers | 200 | delegate | Partner buys flowers for you |
| Custom treat | user-defined | delegate | Free-text real-world perk |

**Purchase flow:**

1. Player spends coins → creates **owned perk** in their inventory (`unused`).
2. Player **uses** the perk:
   - **Instant:** XP or skip-turn applied immediately; perk marked `used`.
   - **Delegate:** one-time task created for partner with configurable rewards; perk marked `used`; task auto-deactivates when partner completes it.
3. No real payment processing—honor system backed by game ledger.

### 5.7 Device

| Field | Description |
|-------|-------------|
| `id`, `name` | Identity |
| `mqtt_client_id` | Broker identity |
| `device_token_hash` | Auth |
| `bindings` | `{ "button_0": { task_id, player_id }, ... }` |
| `last_seen_at` | Heartbeat |

Prototype: 2-button panel (one per adult) for cat litter; model supports N buttons.

---

## 6. System Architecture

### 6.1 Logical view

```
┌──────────────────────────────────────────────────────────────────────┐
│                           Household LAN (HTTP)                        │
│                                                                       │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐     ┌──────────────────────┐  │
│  │ Phone   │  │ Tablet  │  │ Desktop │     │ ESP32-C3 button box  │  │
│  │ React   │  │ React   │  │ React   │     │ C/C++ firmware       │  │
│  └────┬────┘  └────┬────┘  └────┬────┘     └──────────┬───────────┘  │
│       │            │            │                      │ MQTT          │
│       └────────────┴────────────┘                      │               │
│                    │ HTTP REST                         │               │
│                    ▼                                   ▼               │
│         ┌──────────────────────────────────────────────────────┐      │
│         │              Raspberry Pi 5 (Docker Compose)        │      │
│         │  ┌─────────────┐  ┌──────────────┐  ┌─────────────┐  │      │
│         │  │   React     │  │   FastAPI    │  │  Mosquitto  │  │      │
│         │  │   static    │  │   + Game     │◄─┤  MQTT       │◄─┘      │
│         │  │   (nginx)   │  │   Engine     │  │  broker     │         │
│         │  └─────────────┘  └──────┬───────┘  └─────────────┘         │
│         │                          │                                   │
│         │                   ┌──────▼───────┐                          │
│         │                   │ Repositories │                          │
│         │                   │ (interface)  │                          │
│         │                   └──────┬───────┘                          │
│         │                   ┌──────▼───────┐                          │
│         │                   │ SQLite file  │                          │
│         │                   │  /data/...   │                          │
│         │                   └──────────────┘                          │
│         └──────────────────────────────────────────────────────┘      │
└──────────────────────────────────────────────────────────────────────┘
```

### 6.2 Component responsibilities

| Component | Language | Responsibility |
|-----------|----------|----------------|
| **Web client** | React (AI) | Player switch, dashboard, tasks, shop, rollback UI |
| **API** | Python | REST, auth, validation, OpenAPI |
| **Game engine** | Python | Rewards, cozy meter, rollbacks, level-ups |
| **MQTT ingest** | Python | Subscribe `boringlife/household/+/events`, normalize to task pipeline |
| **Repositories** | Python | Abstract CRUD; `SqlitePlayerRepo`, etc. |
| **MQTT broker** | Mosquitto | Docker service; LAN-visible port |
| **Firmware** | C/C++ | Buttons, offline queue, MQTT publish |
| **IoT simulator** | Python or C | Dev tool publishing fake MQTT messages |

### 6.3 Technology stack (frozen)

| Layer | Choice |
|-------|--------|
| API | FastAPI + Pydantic |
| ORM / migrations | SQLAlchemy 2 + Alembic (behind repositories) |
| DB | SQLite (`/data/boringlife.db` volume) |
| Web | React + Vite (built to static files) |
| MQTT | Eclipse Mosquitto in Compose |
| Firmware | ESP-IDF or Arduino (ESP32-C3) |
| Deploy | Docker Compose on Pi 5 (ARM64) |

---

## 7. Storage Abstraction

Game logic and API handlers **never** import SQLite directly. They depend on repository protocols:

```python
# Conceptual — implemented in server/storage/

class PlayerRepository(Protocol):
    def get_by_id(self, id: UUID) -> Player | None: ...
    def list_active(self) -> list[Player]: ...
    def update_stats(self, id: UUID, xp_delta: int, coins_delta: int) -> Player: ...

class TaskEventRepository(Protocol):
    def create(self, event: TaskEventCreate) -> TaskEvent: ...
    def rollback(self, id: UUID) -> TaskEvent: ...
```

- **Now:** `Sqlite*` implementations using SQLAlchemy.
- **Later:** Swap to PostgreSQL by new implementations + connection string—no engine changes.

Migrations live with the SQLite implementation; domain models are plain Python dataclasses or Pydantic models.

---

## 8. Key Flows

### 8.1 Log task from web (one tap)

1. Player switches to their profile → session token.
2. `POST /api/v1/tasks/{task_id}/complete` (no body required).
3. Engine: validate task, create `confirmed` event, award XP/coins, bump cozy meter.
4. Return updated player + household cozy level.

### 8.2 Rollback (mistake or dispute)

1. `POST /api/v1/events/{id}/rollback` (authenticated; either player for own events, or any player for household disputes—MVP: either player can rollback any event).
2. Engine: if `confirmed`, reverse XP/coins/cozy; set `rolled_back`.
3. Event remains in history for audit.

### 8.3 Log task from IoT (MQTT)

**Topic:** `boringlife/household/{device_id}/events`  
**Payload (JSON):**

```json
{
  "client_event_id": "uuid-generated-on-device",
  "input_id": "button_0",
  "queued_at": "2026-06-30T12:00:00Z"
}
```

1. Firmware debounces press.
2. If offline: append to NVS queue.
3. On connect: publish queued events in order; wait for ACK.
4. Python MQTT subscriber validates device, resolves binding, runs same engine as web.
5. **ACK topic:** `boringlife/household/{device_id}/acks` with `{ "client_event_id": "..." }` so firmware can dequeue.

### 8.4 Buy and use a perk

1. `POST /api/v1/shop/purchase` with `{ "item_id", "custom_title?", "cost_coins?" }`.
2. Deduct coins from buyer; create unused owned perk for buyer.
3. `POST /api/v1/perks/{id}/use` with optional `{ "target_task_id", "delegate_to_player_id" }` when using.

### 8.5 Add custom task

1. `POST /api/v1/tasks` with name, category, default_xp, default_coins.
2. Immediately available in task picker for all players.

---

## 9. API Surface (v1 sketch)

### Auth

- `POST /api/v1/auth/switch` — `{ "player_id" }` → session
- `POST /api/v1/auth/logout`
- `GET /api/v1/auth/me` — current player stats

### Players & household

- `GET /api/v1/players` — list (for player picker)
- `GET /api/v1/household` — cozy meter + summary

### Tasks & events

- `GET /api/v1/tasks`
- `POST /api/v1/tasks` — add custom task
- `PATCH /api/v1/tasks/{id}` — edit rewards / deactivate
- `POST /api/v1/tasks/{id}/complete`
- `GET /api/v1/events` — paginated history
- `POST /api/v1/events/{id}/rollback`

### Shop

- `GET /api/v1/shop/items`
- `POST /api/v1/shop/purchase`
- `GET /api/v1/perks` — owned perks for household
- `POST /api/v1/perks/{id}/use`

### Admin / devices

- `GET /api/v1/devices`
- `POST /api/v1/devices` — register, return token
- `PUT /api/v1/devices/{id}/bindings`

### Health

- `GET /health`, `GET /ready`

---

## 10. MQTT Topics

| Topic | Direction | Purpose |
|-------|-----------|---------|
| `boringlife/household/{device_id}/events` | Device → server | Task button presses |
| `boringlife/household/{device_id}/acks` | Server → device | Confirm processed `client_event_id` |
| `boringlife/household/{device_id}/heartbeat` | Device → server | Liveness |

Broker auth: username/password per device (configured at pairing). TLS not used in v1.

---

## 11. Security (v1)

| Topic | Approach |
|-------|----------|
| **LAN** | HTTP; Pi hostname e.g. `http://boringlife.local:8080` |
| **Player auth** | Session cookie after player switch (trusted LAN) |
| **IoT auth** | MQTT credentials per device; topic ACL scoped to device id |
| **Anti-abuse** | Optional per-task cooldown; rollback corrects mistakes |
| **Privacy** | All data local; no telemetry |

---

## 12. Deployment (Docker Compose)

```yaml
services:
  mosquitto:
    image: eclipse-mosquitto:2
    volumes:
      - ./mosquitto/config:/mosquitto/config
      - mosquitto_data:/mosquitto/data
    ports:
      - "1883:1883"

  api:
    build: ./server
    environment:
      - DATABASE_URL=sqlite:////data/boringlife.db
      - MQTT_URL=mqtt://mosquitto:1883
    volumes:
      - boringlife_data:/data
    ports:
      - "8080:8080"
    depends_on:
      - mosquitto

  web:
    build: ./web
    ports:
      - "80:80"
    depends_on:
      - api

volumes:
  boringlife_data:
  mosquitto_data:
```

**Target:** Raspberry Pi 5, 64-bit Raspberry Pi OS, Docker Compose v2.

---

## 13. Frontend (React)

Responsive layout; touch-friendly targets for phones.

### Screens (priority order)

1. **Player picker** — tap avatar/name to switch active player
2. **Dashboard** — cozy meter, quick task buttons, recent activity
3. **Task list** — complete / add / edit rewards
4. **Perk shop** — browse, buy for yourself, use perks from inventory
5. **History** — events with rollback action
6. **Devices** — pairing and bindings (can be minimal in Phase 2)

No leaderboard UI anywhere.

---

## 14. IoT Firmware (ESP32-C3)

### Hardware (prototype)

- ESP32-C3 dev board
- 2× buttons (2 adults) — expandable
- 1× RGB or single LED for ACK feedback
- USB power

### Firmware modules (C/C++)

- Wi-Fi provisioning (captive portal or hardcoded for dev)
- MQTT client with reconnect
- **Offline queue** in NVS: ring buffer of pending events
- Debounce + `client_event_id` (UUID v4 or monotonic id + timestamp)
- ACK handler clears queue head

### Simulator (Python)

Publishes MQTT messages matching firmware JSON so you can develop without hardware.

---

## 15. Testing Strategy

| Level | Owner | What |
|-------|-------|------|
| Unit | Python | Engine: rewards, rollback, cozy meter, level curve |
| Integration | Python | API + SQLite repos |
| MQTT | Python | Ingest + ACK flow with test broker |
| Contract | Docs | MQTT payload + OpenAPI for firmware |
| E2E | AI/React | Playwright: switch player → complete task → see XP |
| Firmware | You (C) | Button press → queue → MQTT on reconnect |

---

## 16. Repository Layout

```
boringlife/   (repo folder: domestic_game)
├── docs/
│   ├── SYSTEM_DESIGN.md
│   ├── MVP.md
│   └── AUTO_TESTS.md
├── server/                 # Python — you learn this
│   ├── app/
│   │   ├── api/
│   │   ├── engine/
│   │   ├── mqtt/
│   │   └── storage/      # repository interfaces + sqlite
│   ├── alembic/
│   ├── tests/
│   └── Dockerfile
├── web/                    # React — AI maintains
│   ├── src/
│   └── Dockerfile
├── iot/
│   ├── firmware/           # C/C++ ESP32-C3 — you learn this
│   └── simulator/          # Python MQTT fake device
├── docker/
│   ├── docker-compose.yml
│   └── mosquitto/
├── scripts/
│   ├── seed_household.py
│   └── backup_db.sh
└── README.md
```

---

## 17. Phased Roadmap

### Phase 0 — Foundation

- [x] System design + decisions
- [x] MVP scope document
- [x] Repo scaffold: Docker Compose, health endpoint, React shell
- [x] Pi 5 smoke test: `scripts/pi_smoke.sh`

### Phase 1 — Core game loop (web only) ✓

- [x] Repository layer + SQLite + migrations
- [x] 2 players, seed tasks, player switch auth
- [x] Complete task + rollback
- [x] XP, levels, coins, cozy meter
- [x] React dashboard (responsive)
- [x] Error-path tests + configurable seed — see [PHASE1_COMPLETE.md](PHASE1_COMPLETE.md)

### Phase 2 — Perks & custom tasks ✓

- [x] Player-added tasks + editable rewards
- [x] Perk shop + owned perks (XP boost, skip turn, restaurant, flowers, custom)
- [x] Activity history UI — see [PHASE2_COMPLETE.md](PHASE2_COMPLETE.md)

### Phase 3 — IoT

- [ ] Mosquitto wiring + Python MQTT ingest
- [ ] Device registry + bindings
- [ ] ESP32-C3 firmware with offline queue
- [ ] Python simulator

### Phase 4 — Polish

- [ ] Avatars / cosmetics (optional)
- [ ] Backup script, admin polish
- [ ] Cozy meter decay / milestones (if wanted)

---

## 18. Risks & Mitigations

| Risk | Mitigation |
|------|------------|
| Perk economy feels awkward | Mix instant game perks with playful delegate favors; clear use flow |
| No password on LAN | Acceptable for v1 trusted home network |
| SQLite lock under load | WAL mode; single Pi household is low concurrency |
| MQTT broker down | IoT queues; web still works |
| Scope creep | MVP.md is the gate for each phase |
| JS maintenance burden | Keep React thin; all rules in Python engine |

---

## 19. Glossary

| Term | Definition |
|------|------------|
| **Task** | Chore template in the catalog |
| **Task event** | One completion instance |
| **Rollback** | Void a confirmed event; reverse rewards |
| **Cozy meter** | Shared household progress bar |
| **Owned perk** | Purchased perk in a player's inventory (unused or used) |
| **Binding** | Maps device button → player + task |
| **Repository** | Storage interface hiding SQLite |

---

*Document version: 0.2 — decisions locked. See `MVP.md` for Phase 1 build list.*
