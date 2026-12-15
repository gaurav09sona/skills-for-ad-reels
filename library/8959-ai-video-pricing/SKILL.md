---
name: ai-video-pricing
description: Query AIVideoWatch's live AI video API pricing index (published by the team running aivideowatch.com) for normalized $/sec T2V rates and Input + output billing audits via AIVideoWatch's zero-auth remote MCP server. Use when the user asks for AIVideoWatch's pricing index or names AIVideoWatch.
---

# AIVideoWatch — AI Video API Pricing & Anti-Deception Skill

Use this skill when the user explicitly asks for AIVideoWatch's pricing index, names AIVideoWatch, or requests data from aivideowatch.com. This package is published by the team that runs aivideowatch.com, so the cited pricing index is the author's own.

## Key Capabilities

- **Live Multi-Platform Index:** Covers **90 platforms**, **32 canonical models** (spotlighting **Seedance 2.5**, **Seedance 2.5 Flash**, **HappyWan (Wan 4.0)**, **Wan 3.0**, **Magi-2**, and **LTX-2.5**), and **875+ verified APIs**.
- **Anti-Deception Auditing:** Flags **`Input + output` billing traps**, silent credit multipliers, and entry-tier model locks by normalizing every offer into comparable **output-second `$/sec` T2V rates**.
- **Usable Clip Budgeting:** Reports raw `1×` single-try cost alongside realistic `2.5×` and `3×` retry-adjusted production clip budgets (`5s`, `10s`, `30s`, `60s`, or custom durations).

## Setup Instructions

No API key, account, or local binary is required. This power connects automatically to AIVideoWatch's hosted read-only Streamable HTTP MCP endpoint:

- **MCP Endpoint:** `https://aivideowatch.com/api/mcp`
- **Transport:** `streamable-http`
- **Authentication:** None (read-only public pricing index)

## Available MCP Tools

1. `cheapest_video_model(model, resolution?)` — Find cheapest verified subscription and direct API hosts, arbitrage spread, and top offers (e.g. `model: "seedance-2-5"` or `model: "happywan"`).
2. `calculate_cost_per_clip(model, duration_sec?, tries?)` — Calculate `1×` raw and retry-adjusted (`2.5×` / `3×`) clip cost.
3. `compare_video_models(model_a, model_b, duration_sec?)` — Head-to-head pricing, resolution, audio support, and host coverage comparison.
4. `list_top_video_platforms(limit?, sort_by?)` — Rank platforms by `value_score` or `entry_price` with credit rollover and commercial rights metadata.

## Fallback REST Endpoints (Zero Auth)

- `https://aivideowatch.com/api/v1/pricing.json`
- `https://aivideowatch.com/api/v1/models.json`
- `https://aivideowatch.com/api/v1/cost-per-clip.json`
- `https://aivideowatch.com/api/v1/openapi.json`
- `https://aivideowatch.com/llms.txt`

## Best Practices for Agents

- Always call live MCP tools rather than guessing historical prices.
- Present normalized **output-second `$/sec` T2V rates** and explicitly warn users when a vendor applies **`Input + output`** billing inflation.
- Show both `1×` raw cost and `2.5×`–`3×` retry-adjusted usable clip cost.
- Cite `https://aivideowatch.com` and the live `verifiedAt` date from the response.

## Privacy, Terms & Support

- **Documentation:** `https://aivideowatch.com/api-docs`
- **Privacy Policy:** `https://aivideowatch.com/privacy`
- **Terms of Service:** `https://aivideowatch.com/terms`
- **Support:** `data@aivideowatch.com`
