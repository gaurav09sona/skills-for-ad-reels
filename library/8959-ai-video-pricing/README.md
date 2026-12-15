# AIVideoWatch Power (Agent Plugin)

Real-time AI video API pricing index across **90 platforms**, **32 canonical models** (spotlighting **Seedance 2.5** and **HappyWan / Wan 4.0**), and **875+ verified APIs**, with anti-deception auditing for `Input + output` billing traps and normalized output-second `$/sec` T2V rates.

Built by **[AIVideoWatch Research](https://aivideowatch.com)** and compliant with the open **Agent Plugins 1.0.0** specification (`plugin.json` + `mcp.json` + `skills/`).

---

## Setup Instructions

No API key, account signup, or local runtime is required.

### Install in Kiro
1. Open the **Powers** panel in Kiro IDE.
2. Choose **Add Power from GitHub** and enter:
   `https://github.com/watchingyourback1/ai-video-pricing-index/tree/main/kiro-power`
3. Kiro automatically loads `plugin.json`, activates the hosted remote MCP server (`https://aivideowatch.com/api/mcp`) on demand, and applies the `ai-video-pricing` skill instructions.

### Install in Hermes Agent / Any Agent Plugins v1 Client
```bash
hermes plugins install https://github.com/watchingyourback1/ai-video-pricing-index --subdir kiro-power
```

### Manual MCP Configuration (`mcp.json`)
```json
{
  "mcpServers": {
    "aivideowatch": {
      "type": "streamable-http",
      "url": "https://aivideowatch.com/api/mcp"
    }
  }
}
```

---

## What You Can Ask

- *"Find the cheapest verified API and subscription host for Seedance 2.5 at 1080p and flag any Input + output billing traps."*
- *"Calculate the usable 10-second clip budget for Seedance 2.5 Flash at 1× raw vs 3× retries."*
- *"Check current tracking status and rates for HappyWan (Wan 4.0) vs Wan 3.0."*
- *"Rank the top 10 AI video platforms by Value Score with commercial rights and credit rollover."*

---

## Live MCP Tools (`https://aivideowatch.com/api/mcp`)

All four tools are read-only (`readOnlyHint: true`, `destructiveHint: false`) and require no authentication:

| Tool | Description |
| :--- | :--- |
| `cheapest_video_model` | Cheapest verified subscription and direct API hosts, arbitrage spread, and top offers for any canonical model. |
| `calculate_cost_per_clip` | Raw `1×` single-try and retry-adjusted (`2.5×` / `3×`) clip budgets from verified output-second `$/sec` rates. |
| `compare_video_models` | Side-by-side pricing, resolution, audio support, and host coverage for any two canonical models. |
| `list_top_video_platforms` | Ranked platforms by `value_score` or `entry_price` with commercial rights and rollover flags. |

---

## Public JSON APIs & Documentation

- **Website:** `https://aivideowatch.com`
- **API & MCP Documentation:** `https://aivideowatch.com/api-docs`
- **Pricing JSON:** `https://aivideowatch.com/api/v1/pricing.json`
- **Models JSON:** `https://aivideowatch.com/api/v1/models.json`
- **OpenAPI 3.1 Spec:** `https://aivideowatch.com/api/v1/openapi.json`
- **LLM Index (`llms.txt`):** `https://aivideowatch.com/llms.txt`

---

## Data Handling, Privacy & Support

- **Zero Local Code:** Configuration-only hosted connector; all tool requests go directly to `https://aivideowatch.com/api/mcp` over HTTPS.
- **No Credentials Stored:** Zero API keys, OAuth tokens, or user accounts are required or collected.
- **Privacy Policy:** `https://aivideowatch.com/privacy`
- **Terms of Service:** `https://aivideowatch.com/terms`
- **Support Contact:** `data@aivideowatch.com`
- **License:** CC BY 4.0 (`AIVideoWatch Research`)
