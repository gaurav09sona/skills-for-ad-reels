# Phase 1 — Complete

> Closed when: happy + error tests pass, seed is configurable, Pi smoke script succeeds.

## Checklist

### Infrastructure
- [x] Docker Compose: api + web + mosquitto
- [x] SQLite volume persists data
- [x] Repository layer (no SQL in engine)
- [x] Alembic migrations
- [x] Health endpoints
- [x] Configurable seed (`docker/.env`)

### Game loop
- [x] Player switch, session, logout
- [x] List players, tasks, household (public)
- [x] One-tap task complete
- [x] XP, coins, level curve, cozy meter (cap 100)
- [x] Rollback (either player)
- [x] Cat litter seeded as IoT-only (web complete returns 400)

### UI
- [x] Login, dashboard, history with undo
- [x] Responsive (phone / tablet / desktop)

### Tests (`cd server && pytest`)
- [x] 29 tests, no warnings

### Pi deploy
- [x] `scripts/pi_smoke.sh` — health, players, switch, household
- [ ] **You:** copy `docker/env.template` → `docker/.env`, fill in your values
- [ ] **You:** `cd docker && docker compose up --build -d`
- [ ] **You:** open `http://<pi-ip>/` from phones

## Personalize before first run

```bash
cp docker/env.template docker/.env
# fill in HOUSEHOLD_NAME, PLAYER1_NAME, PLAYER2_NAME, etc.
cd docker && docker compose up --build -d
```

Re-seed only possible by wiping the volume:

```bash
cd docker && docker compose down -v && docker compose up --build -d
```

## Next: Phase 2

Custom tasks, perk shop, owned perks — see [MVP.md](MVP.md).
