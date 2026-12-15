# Grok X Search MCP

A minimal stdio MCP server that exposes xAI's `x_search` as an ordinary MCP tool, so any MCP client
can search X (Twitter) in real time.

Grok Build ships with web search but **no X search**, and `x_search` is only available on xAI's
`/v1/responses` Agent Tools API. Two other routes are dead ends, both verified 2026-08-12:

- `search_parameters` on `/v1/chat/completions` returns **HTTP 410** — Live Search is deprecated;
- `tools: [{"type": "x_search"}]` on `/v1/chat/completions` returns **HTTP 422**.

This server wraps the working call in 81 lines with no dependencies.

## Install

```bash
mkdir -p ~/.local/share/x-search-mcp
curl -fsSL https://raw.githubusercontent.com/CutbackVideo/automate-video-editing-distribution/main/resources/grok-x-search-mcp/x-search-mcp.mjs \
  -o ~/.local/share/x-search-mcp/x-search-mcp.mjs
```

Grok Build:

```bash
grok mcp add xsearch node -- ~/.local/share/x-search-mcp/x-search-mcp.mjs
```

Claude Code, Codex, and other clients, in the usual `mcpServers` block:

```json
{ "mcpServers": { "xsearch": {
  "command": "node",
  "args": ["/absolute/path/to/x-search-mcp.mjs"]
}}}
```

## Configuration

| Variable | Required | Default |
|---|---|---|
| `XAI_API_KEY` | yes | — |
| `XAI_SEARCH_MODEL` | no | `grok-4.6` |

The key is read from the environment. **Do not put it in a config file.** Verified that Grok Build
passes the parent environment through to stdio MCP servers, so no `env` block is needed.

## Tools

### x_search
`x_search(query, from_date?, to_date?, handles?)`

- `query` — what to find on X;
- `from_date` / `to_date` — `YYYY-MM-DD`;
- `handles` — restrict to these X handles, maximum 20.

Returns a synthesised answer grounded in real posts, with the tool-call count and cost appended.

### x_post_stats

Free existence + engagement check for X post URLs. No API key, no LLM tokens — it hits X's
public syndication (embed) endpoint directly.

Input: `{ "urls": ["https://x.com/user/status/123..."] }` (max 20)

Per URL it returns `ok`, `author`, `blue_verified`, `likes`, `replies`, `created_at`, and a
text preview. `ok: false` with `HTTP 404` means the post does not exist — the primary signal
that a model fabricated the URL. View counts are not exposed by the endpoint; x_search
results include views, so report those from the search side.

Use it as a gate: check every URL you plan to cite, drop 404s and near-zero-engagement posts.

## Cost

`x_post_stats` is free.

Billed to xAI credits: $0.005 per `x_search` call plus tokens. Measured runs land at
**$0.10–0.17** per search. A full day of heavy development — 195 requests, 763K tokens,
28 X searches — cost **$1.04**.

Requires an xAI API key from https://console.x.ai with credit on the team. A SuperGrok or
X Premium subscription does **not** include API access.
