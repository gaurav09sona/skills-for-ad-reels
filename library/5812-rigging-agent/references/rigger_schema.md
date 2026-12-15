# Rigger Schema Reference

## Required fields

- `company` — legal or doing-business-as name
- `city` — service base city

## Strongly recommended

- `state` — two-letter US state or province
- `phone` — primary dispatch line
- `equipment_types` — array of enum values (see below)

## Optional

- `id` — auto-generated as `<company-slug>-<city-slug>`; override only if you have a reason
- `contact_name`, `email`, `website`, `postal`
- `service_radius_miles` — default 250
- `capabilities` — free-form array; common values listed below
- `last_used_date`, `last_used_load`, `rating` (1-5)
- `notes` — dealer's own observations (the most valuable field over time)
- `history` — auto-populated by `log_use()` in add_rigger.py
- `source` — `"personal"` (default) or `"web"` (added from a web search)
- `added_at`, `updated_at` — auto-populated

## `equipment_types` enum

| Value | Meaning |
|---|---|
| `injection_molding` | IMMs (Krauss-Maffei, Engel, Haitian, Arburg, Toshiba, etc.) |
| `cnc` | Machining centers, lathes, mills, EDM |
| `presses` | Stamping, hydraulic, mechanical presses |
| `extrusion` | Extruders, extrusion lines |
| `blow_molding` | Blow molders |
| `robots` | Industrial robots (Fanuc, ABB, KUKA, Yaskawa) |
| `heavy_general` | Generalist heavy industrial mover |

## Common `capabilities`

- `crane_to_50t`, `crane_50_100t`, `crane_100t_plus`
- `dock_high`, `forklift_to_25k`, `forklift_25k_plus`
- `millwright` — can disassemble/reassemble
- `disassembly` — teardown without reassembly
- `trucking_partner` — has a trucking partner they hand off to
- `crating` — can crate for export
- `international` — handles cross-border / overseas
