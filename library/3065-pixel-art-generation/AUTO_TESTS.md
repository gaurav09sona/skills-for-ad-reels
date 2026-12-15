# BoringLife — Automated Tests

> **Status:** Living document  
> **Scope:** What we test automatically, how tests are organized, and how to run them.

---

## 1. Goals

Automated tests exist to:

1. **Protect game rules** — XP, coins, cozy meter, and rollbacks must stay correct as you change Python code.
2. **Catch regressions early** — especially in the API and storage layer before deploying to the Pi.
3. **Document behavior** — tests show how the system is supposed to work (readable examples).
4. **Support learning** — you write Python tests; they are a safe place to experiment with the engine and repositories.

Tests are **not** meant to cover every UI pixel or every ESP32 hardware edge case in Phase 1. We add depth per phase (see §6).

---

## 2. Test pyramid

```
                    ┌─────────────┐
                    │  E2E (web)  │  Playwright — Phase 4+, AI-maintained
                    ├─────────────┤
                    │ MQTT / IoT  │  Python simulator + broker — Phase 3
                    ├─────────────┤
                    │ API / integ │  FastAPI TestClient + in-memory SQLite
                    ├─────────────┤
                    │ Unit        │  Game engine, pure functions — you write
                    └─────────────┘
```

| Layer | Speed | Depends on | Owner |
|-------|-------|------------|-------|
| **Unit** | Fastest | Nothing external | You (Python) |
| **Integration / API** | Fast | In-memory DB | You (Python) |
| **MQTT** | Medium | Mosquitto (Docker or embedded) | You (Python) |
| **E2E** | Slowest | Full stack running | AI (Playwright) — you review |
| **Firmware** | On device / QEMU | ESP32-C3 hardware | You (C/C++) — manual + later unit tests |

**Rule:** Prefer many fast unit/API tests over few slow E2E tests. Game logic belongs in `server/app/engine/` and should be testable without HTTP.

---

## 3. Current layout

```
server/
├── pytest.ini
├── tests/
│   ├── conftest.py                 # Shared DB seed, client + repos fixtures
│   ├── test_engine.py              # Unit: level curve, engine complete/rollback/IoT/cap
│   ├── test_health_and_public.py   # /health, /ready, players, household, tasks
│   ├── test_auth.py                # switch, me, logout, both players
│   ├── test_tasks_and_events.py    # complete, accumulate, events, rollback
│   └── test_errors.py              # 401/400/404 error paths
└── requirements.txt
```

Future additions (not yet present):

```
server/tests/
├── conftest.py             # Shared fixtures (client, repos, seed data)
├── test_repositories.py    # SQLite repo behavior
├── test_mqtt_ingest.py     # Phase 3
web/e2e/                    # Phase 4 — Playwright
iot/firmware/test/          # Phase 3+ — C unit tests (optional)
```

---

## 4. What exists today

**29 tests** — all Phase 1 success and error flows.

### 4.1 Shared fixture (`conftest.py`)

Each test gets a fresh in-memory household:

| Entity | Details |
|--------|---------|
| Household | “Test Home”, cozy meter 50 |
| Alex (`pl-1`) | sort_order 0 |
| Sam (`pl-2`) | sort_order 1 |
| Dishes | 10 XP, 5 coins, web + IoT |
| Cooking | 40 XP, 15 coins, web + IoT |
| Cat litter | 10 XP, 10 coins, **IoT only** |

Helpers: `switch()`, `logout()`.

### 4.2 Health & public — `test_health_and_public.py`

| Test | Verifies |
|------|----------|
| `test_health` | `GET /health` → 200 |
| `test_ready` | `GET /ready` → 200 |
| `test_list_players` | Two players, sort order |
| `test_get_household` | Name and cozy meter |
| `test_list_tasks` | Three tasks, IoT-only flag |

No authentication required.

### 4.3 Auth — `test_auth.py`

| Test | Verifies |
|------|----------|
| `test_switch_returns_player` | `POST /auth/switch` body |
| `test_me_returns_logged_in_player` | `GET /auth/me` with session |
| `test_logout_clears_session` | `POST /auth/logout` → `/me` is 401 |
| `test_both_players_can_switch_separately` | Alex then Sam |

### 4.4 Tasks & events — `test_tasks_and_events.py`

| Test | Verifies |
|------|----------|
| `test_complete_task_success` | XP, coins, cozy +2, event shape |
| `test_multiple_completions_accumulate` | Level 2 at 50 XP, cozy 54 |
| `test_list_events_after_completions` | Two confirmed events |
| `test_rollback_restores_rewards` | XP/coins/cozy restored |
| `test_other_player_can_rollback_event` | Sam rolls back Alex’s event |
| `test_events_list_shows_rolled_back_status` | History shows `rolled_back` |

### 4.6 Error paths — `test_errors.py`

| Test | Verifies |
|------|----------|
| `test_switch_unknown_player_returns_404` | Unknown player |
| `test_me_without_session_returns_401` | Unauthenticated `/me` |
| `test_complete_without_session_returns_401` | Unauthenticated complete |
| `test_complete_unknown_task_returns_404` | Missing task |
| `test_complete_iot_only_task_via_web_returns_400` | Web blocked for IoT task |
| `test_rollback_unknown_event_returns_404` | Missing event |
| `test_rollback_twice_returns_400` | Double rollback |
| `test_list_events_without_session_returns_401` | Unauthenticated events |

`test_duplicate_client_event_id_rejected` lives in `test_engine.py`.

### 4.7 Engine — `test_engine.py`

| Test | Verifies |
|------|----------|
| `test_level_from_xp` | Level curve formula |
| `test_complete_task_awards_rewards` | Engine + repos, web source |
| `test_complete_task_via_iot_source` | IoT-only task via `source="iot"` |
| `test_rollback_restores_player_and_cozy` | Engine rollback math |
| `test_cozy_meter_caps_at_max` | Cozy stays at 100 |
| `test_duplicate_client_event_id_rejected` | Second same IoT id fails |

**Formula under test:** `level = max(1, floor(sqrt(xp / 10)))`.

---

## 5. How to run tests

### Local (recommended while developing Python)

```bash
cd server
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest
```

Verbose / single file:

```bash
pytest -v
pytest tests/test_engine.py -v
pytest -k rollback -v
```

### Without activating venv

```bash
cd server && .venv/bin/pytest -q
```

### What we do *not* run in CI yet

- Docker Compose smoke test (manual: `cd docker && docker compose up --build`)
- Playwright E2E
- Firmware on hardware

---

## 6. Planned tests by phase

### Phase 1 (complete) — done / to add

| Area | Status |
|------|--------|
| All happy-path API flows | Done (20 tests) |
| Engine happy paths | Done (6 tests) |
| Error paths | Done (8 tests) — see `test_errors.py` |
| Configurable seed | Done — `docker/.env` |
| Pi smoke script | Done — `scripts/pi_smoke.sh` |

### Phase 2 — perks & custom tasks

| Area | Test ideas |
|------|------------|
| Create task | `POST /api/v1/tasks` appears in list |
| Edit rewards | `PATCH` changes `default_xp` / `default_coins` |
| Purchase perk | Buyer coins ↓, owned perk created for buyer |
| Insufficient coins | Purchase fails with clear error |
| Use instant perk | XP granted or skip-turn event recorded |
| Use delegate perk | One-time assigned task created for partner |
| Complete delegate task | Task auto-deactivates after completion |

### Phase 3 — MQTT & IoT

| Area | Test ideas |
|------|------------|
| MQTT ingest | Publish to `boringlife/household/{id}/events` → task event created |
| ACK | Server publishes ack with `client_event_id` |
| Button binding | Unknown `input_id` → ignored or error |
| Idempotency | Same `client_event_id` twice → one event |
| Offline queue | Simulator sends batch after “reconnect” |

Use a **test Mosquitto** instance (Docker service or `pytest` fixture starting broker on random port).

### Phase 4 — E2E & ops

| Area | Tool | Test ideas |
|------|------|------------|
| Web UI | Playwright | Pick player → tap chore → XP visible |
| Rollback UI | Playwright | Undo → history shows rolled back |
| Responsive | Playwright | Viewport phone size |
| Backup script | Shell in CI | `backup_db.sh` creates file |

---

## 7. Conventions (Python)

### 7.1 Naming

- Files: `test_<module>.py`
- Functions: `test_<behavior>_<expected_outcome>`  
  Example: `test_rollback_restores_cozy_meter`

### 7.2 Unit vs API

| Put in unit test when… | Put in API test when… |
|------------------------|------------------------|
| Testing pure logic in `engine/` | Testing HTTP status codes, cookies, JSON shape |
| No database needed | Full request → response path matters |
| Testing edge cases of formulas | Testing auth/session behavior |

**Example:** Rollback math can be unit-tested on `GameEngine` with mock repositories later; today it is covered indirectly via `test_complete_and_rollback`.

### 7.3 Fixtures

When tests grow, extract shared setup to `conftest.py`:

- `db_session` — in-memory SQLite session
- `repos` — `build_repositories(session)`
- `client` — TestClient with overrides (current `test_api.py` pattern)
- `seed_household` — two players, five tasks (mirror production seed)

### 7.4 Database in tests

- **Never** use the production `/data/boringlife.db` file.
- Use in-memory SQLite or a temp file deleted after the test run.
- `Base.metadata.create_all()` is enough for API tests; Alembic migrations are validated separately (manual or future migration test).

### 7.5 Assertions

- Prefer asserting **observable outcomes**: XP, coins, cozy meter, `status` field.
- Avoid testing internal private functions unless logic is complex and isolated.

---

## 8. MQTT & firmware testing (Phase 3)

### 8.1 Python MQTT tests

1. Start Mosquitto (fixture or `docker compose up mosquitto`).
2. Run API with MQTT subscriber enabled.
3. Publish JSON payload (same format as ESP32 firmware):

```json
{
  "client_event_id": "550e8400-e29b-41d4-a716-446655440000",
  "input_id": "button_0",
  "queued_at": "2026-06-30T12:00:00Z"
}
```

4. Assert DB event + ACK message on `boringlife/household/{device_id}/acks`.

`iot/simulator/simulate_button.py` will double as a manual test tool and a library for automated MQTT tests.

### 8.2 Firmware (C/C++)

Not automated in Phase 1. Later options:

- **On-device:** press button → check MQTT message with serial log
- **Host tests:** pure C functions (debounce, queue serialize/deserialize) with Unity or Google Test
- **Hardware-in-loop:** optional; not required for household scale

---

## 9. Web E2E (Phase 4)

React tests stay minimal. **Playwright** drives a real browser against `http://localhost/`:

```bash
# Future — not set up yet
cd web
npx playwright install
npx playwright test
```

Prerequisites: `docker compose up` (or `npm run dev` + API on 8080).

AI maintains Playwright specs; you review that scenarios match real usage (switch player, complete, undo).

---

## 10. CI (future)

Target pipeline when the repo is on GitHub (or similar):

```yaml
# Conceptual
jobs:
  test-server:
  - cd server && pip install -r requirements.txt && pytest
  # Optional: build Docker api image
```

Not configured yet. Running `pytest` locally before Pi deploy is the current gate.

---

## 11. What to test when you change code

| You changed… | Run at minimum… |
|--------------|-----------------|
| `app/engine/game.py` | `pytest tests/test_engine.py` + `test_api.py` |
| `app/api/routes/*` | `pytest tests/test_api.py` |
| `app/storage/repositories/*` | `pytest` (+ add `test_repositories.py` if behavior is non-trivial) |
| Alembic migration | Manual: fresh DB `alembic upgrade head` + seed + smoke switch |
| React UI only | Manual browser check; later Playwright |
| ESP32 firmware | Simulator MQTT publish + manual button test |

---

## 12. Anti-patterns (avoid)

- **Testing implementation details** — e.g. asserting a specific SQL query string.
- **Shared mutable DB file** — tests flaking because order matters.
- **Sleep in tests** — use polling or MQTT callbacks with timeouts.
- **100% coverage goal** — focus on game rules and money/XP paths.
- **Duplicating game logic in tests** — expected values should come from constants or documented formulas, not a copy of production code.

---

## 13. Related docs

- [SYSTEM_DESIGN.md](SYSTEM_DESIGN.md) — §15 Testing Strategy (summary)
- [MVP.md](MVP.md) — Phase 1 test checklist
- [README.md](../README.md) — Quick `pytest` command

---

*Document version: 1.2 — 29 tests (Phase 1 complete).*
