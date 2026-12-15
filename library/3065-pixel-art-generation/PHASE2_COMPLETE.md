# Phase 2 — Complete

> Closed when: custom tasks, perk shop, owned perks, and paginated history ship; pytest + npm test pass; Pi smoke script includes shop check.

## Checklist

### Custom tasks
- [x] `POST /api/v1/tasks` — any player adds a task
- [x] `PATCH /api/v1/tasks/{id}` — edit name, XP, coins, deactivate
- [x] Tasks sync to all players via WebSocket

### Perk shop & owned perks
- [x] Perk catalog (XP boost, skip turn, restaurant night, flowers, custom treat)
- [x] Purchase deducts buyer coins; owned perk created for buyer
- [x] Perk list — unused and used
- [x] Use instant perks (XP, skip turn) or delegate perks (spawn one-time partner task)

### History
- [x] Dashboard keeps recent ~20 events with undo
- [x] Dedicated `/history` screen with paginated load-more

### UI
- [x] Multi-screen React app with bottom nav (Home, Tasks, Shop, Perks, History)
- [x] Shop + Perks views
- [x] Responsive (phone / tablet / desktop)

### Tests
- [x] Server: `cd server && pytest`
- [x] Web: `cd web && npm test`

### Pi deploy
- [x] `scripts/pi_smoke.sh` — health, players, switch, household, shop items
- [ ] **You:** copy `docker/env.template` → `docker/.env`, fill in your values
- [ ] **You:** `cd docker && docker compose up --build -d`
- [ ] **You:** open `http://<pi-ip>/` from phones

## Deploy / upgrade from Phase 1

Existing SQLite volumes upgrade automatically via Alembic migrations on next `docker compose up --build`. Migration `006` renames gift/coupon tables to perk_items/owned_perks.

```bash
cp docker/env.template docker/.env
# fill in HOUSEHOLD_NAME, PLAYER1_NAME, PLAYER2_NAME, etc.
cd docker && docker compose up --build -d
./scripts/pi_smoke.sh http://<pi-ip>
```

Re-seed only possible by wiping the volume:

```bash
cd docker && docker compose down -v && docker compose up --build -d
```

## Next: Phase 3

IoT (ESP32-C3 + MQTT ingest, device bindings) — see [MVP.md](MVP.md).
