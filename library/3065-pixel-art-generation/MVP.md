# BoringLife — MVP Scope

> **Phase 1 target:** Two adults can log in on their phones, complete chores with one tap, see XP/coins and the cozy meter, roll back mistakes, and (Phase 2) buy and use perks. IoT arrives in Phase 3.

This document is the build contract. Features not listed here wait for the next phase.

---

## Prototype assumptions

- **2 players** seeded at first run (names configurable in seed script).
- Architecture supports **N players** from day one (no hard-coded "player1/player2" in engine).
- **Cooperative only** — no rankings.
- **HTTP** on home Wi-Fi; **SQLite** on disk; **MQTT broker** container runs in Compose but ingest can land in Phase 3.

---

## Phase 1 — Web game loop (build first)

### 1.1 Infrastructure

| Item | Done when |
|------|-----------|
| Docker Compose on Pi 5 | `docker compose up` starts api + web + mosquitto |
| SQLite volume | `/data/boringlife.db` persists across restarts |
| Repository layer | Engine uses interfaces; no raw SQL in `engine/` |
| Alembic migrations | Schema versioned from first table |
| Health endpoints | `GET /health` returns 200 |
| Seed script | Creates 2 players, default tasks, starter perk catalog |

### 1.2 Authentication

| Item | Done when |
|------|-----------|
| Player picker | Login screen lists household members |
| Player switch | Tap avatar to set active player; session cookie |
| Session | Cookie or token; `GET /api/v1/auth/me` works |

### 1.3 Default task catalog

Seeded tasks (rewards are defaults—editable in Phase 2):

| Task | Category | Default XP | Default coins |
|------|----------|------------|---------------|
| Laundry | cleaning | 15 | 10 |
| Cooking | cooking | 20 | 15 |
| Cleaning | cleaning | 20 | 15 |
| Cat litter | pet_care | 10 | 10 |
| Dishes | cleaning | 10 | 8 |

| Item | Done when |
|------|-----------|
| List tasks | `GET /api/v1/tasks` |
| One-tap complete | `POST /api/v1/tasks/{id}/complete` awards XP + coins |
| Event log | Completion creates auditable event |

### 1.4 Progression

| Item | Done when |
|------|-----------|
| XP on complete | Added to player |
| Level curve | Simple formula documented in code (e.g. level = floor(sqrt(xp/10))) |
| Coins on complete | Added to player balance |
| Cozy meter | Household value increases on each completion (e.g. +2 per task, cap 100) |

### 1.5 Rollback

| Item | Done when |
|------|-----------|
| Rollback API | `POST /api/v1/events/{id}/rollback` |
| Reverse rewards | XP, coins, cozy meter adjusted |
| Audit | Rolled-back events visible in history, marked clearly |
| Permission | Either player may rollback any event (honor system) |

### 1.6 React UI (minimal, responsive)

| Screen | Done when |
|--------|-----------|
| Player picker | Tap avatar to switch active player |
| Dashboard | Cozy meter, coin/XP/level, quick-complete for each task |
| History | Last ~20 events with rollback button |
| Layout | Usable on phone and desktop browser |

**Explicitly out of Phase 1 UI:** shop, custom tasks, device admin, avatars.

### 1.7 Tests (Phase 1)

- Unit tests: reward calculation, rollback math, cozy meter bounds.
- API test: switch player → complete task → verify stats → rollback → verify reversal.

---

## Phase 2 — Economy & customization

### 2.1 Custom tasks

- `POST /api/v1/tasks` — any player adds a task.
- `PATCH /api/v1/tasks/{id}` — edit name, XP, coins, deactivate.

### 2.2 Perk shop

Starter catalog:

| Perk | Coins | Notes |
|------|-------|-------|
| XP boost | 100 | Instant XP |
| Skip turn | 150 | Skip your turn on a turn-based task |
| Restaurant night | 500 | Delegate: partner takes you out |
| Flowers | 200 | Delegate: partner buys flowers for you |
| Custom treat | 100+ | Free-text title, min 100 coins |

| Item | Done when |
|------|-----------|
| Purchase | Buyer coins deducted; owned perk created for buyer |
| Perk list | Player sees unused / used perks |
| Use instant | XP or skip-turn applied; perk marked used |
| Use delegate | One-time task created for partner; auto-removed after completion |
| UI | Shop + "My perks" screens |

---

## Phase 3 — IoT (ESP32-C3 + MQTT)

### 3.1 Broker integration

- Mosquitto configured with per-device MQTT users.
- Python subscriber on `boringlife/household/+/events`.
- ACK publisher on `boringlife/household/{device_id}/acks`.

### 3.2 Device management

- Register device in web UI → receive credentials.
- Map `button_0`, `button_1`, … to `(player_id, task_id)`.

### 3.3 Firmware (C/C++)

- Wi-Fi + MQTT connect.
- Button press → JSON event with `client_event_id`.
- **Offline queue** in NVS; drain on reconnect when ACK received.
- LED blink on ACK.

### 3.4 Simulator

- Python script publishes fake button events for dev without hardware.

**Prototype device:** 2-button cat litter panel (one button per adult).

---

## Phase 4 — Polish (later)

- Avatar cosmetics (coins sink, no competition).
- Cozy meter decay or milestone celebrations.
- `backup_db.sh` documented for Pi.
- PWA install prompt (optional).

---

## Definition of done — Phase 1 demo

1. Open `http://<pi-ip>/` on two phones.
2. Each person taps their avatar to switch player.
3. Person A taps "Dishes" → sees +XP, +coins, cozy meter rise.
4. Person B sees updated cozy meter on refresh (or live poll).
5. Person A rolls back dishes → balances and cozy meter restore.
6. Restart Docker → data still there.

---

## Code ownership (reminder)

| Area | Who writes |
|------|------------|
| `server/` Python | You (with AI help) |
| `iot/firmware/` C/C++ | You |
| `iot/simulator/` Python | You |
| `web/` React | AI generates; you review for obvious issues |
| `docker/` | Shared |

---

## Next action

Scaffold Phase 0: repo layout, Docker Compose, FastAPI hello + SQLite repository stub, React login shell, `README` with Pi setup steps.

---

*MVP version: 1.0 — aligned with SYSTEM_DESIGN v0.2*
