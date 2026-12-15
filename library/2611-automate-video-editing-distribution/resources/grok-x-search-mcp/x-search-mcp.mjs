#!/usr/bin/env node
/**
 * Minimal stdio MCP server exposing xAI's x_search as an MCP tool,
 * plus x_post_stats: free engagement checks (likes/replies/verified)
 * via X's public syndication endpoint — no login, no LLM tokens.
 * Lets any MCP client (pi, Claude, Codex...) do real-time X search.
 * Requires XAI_API_KEY (x_search only; x_post_stats needs no key).
 */
import readline from "node:readline";

const KEY = process.env.XAI_API_KEY;
const MODEL = process.env.XAI_SEARCH_MODEL || "grok-4.6";

const TOOL = {
  name: "x_search",
  description:
    "Search X (Twitter) in real time via xAI. Use for breaking news, product launches, and what people are saying right now. Returns a synthesised answer grounded in real posts.",
  inputSchema: {
    type: "object",
    properties: {
      query: { type: "string", description: "What to find on X" },
      from_date: { type: "string", description: "YYYY-MM-DD (optional)" },
      to_date: { type: "string", description: "YYYY-MM-DD (optional)" },
      handles: {
        type: "array", items: { type: "string" },
        description: "Restrict to these X handles, max 20 (optional)"
      }
    },
    required: ["query"]
  }
};

const STATS_TOOL = {
  name: "x_post_stats",
  description:
    "Check that X posts really exist and get their engagement (likes, replies, author, verified badge) WITHOUT tokens or login. Use on every URL you plan to cite: a 404 means the URL is wrong or fabricated; near-zero engagement means weak evidence. View counts are not available here — report the views x_search showed you, or 'not shown'.",
  inputSchema: {
    type: "object",
    properties: {
      urls: {
        type: "array", items: { type: "string" }, maxItems: 20,
        description: "X post URLs (x.com or twitter.com /status/ links)"
      }
    },
    required: ["urls"]
  }
};

function syndicationToken(id) {
  const n = (Number(id) / 1e15) * Math.PI;
  return n.toString(36).replace(/(0+|\.)/g, "");
}

async function postStats({ urls }) {
  const out = [];
  for (const url of (urls ?? []).slice(0, 20)) {
    const m = String(url).match(/(?:x|twitter)\.com\/([^/]+)\/status\/(\d+)(?:[/?#]|$)/);
    if (!m) { out.push({ url, ok: false, error: "not an X post URL" }); continue; }
    const id = m[2];
    try {
      const r = await fetch(
        `https://cdn.syndication.twimg.com/tweet-result?id=${id}&token=${syndicationToken(id)}`,
        { headers: { "User-Agent": "Mozilla/5.0" } }
      );
      if (!r.ok) { out.push({ url, ok: false, error: `HTTP ${r.status} — post not found; URL may be fabricated` }); continue; }
      const d = await r.json();
      out.push({
        url, ok: true,
        author: `${d.user?.name ?? "?"} (@${d.user?.screen_name ?? "?"})`,
        blue_verified: !!d.user?.is_blue_verified,
        likes: d.favorite_count ?? 0,
        replies: d.conversation_count ?? 0,
        created_at: d.created_at ?? null,
        text_preview: (d.text ?? "").slice(0, 120)
      });
    } catch (e) {
      out.push({ url, ok: false, error: String(e).slice(0, 120) });
    }
  }
  return JSON.stringify(out, null, 1);
}

async function runSearch({ query, from_date, to_date, handles }) {
  if (!KEY) return "ERROR: XAI_API_KEY not set.";
  const tool = { type: "x_search" };
  if (from_date) tool.from_date = from_date;
  if (to_date) tool.to_date = to_date;
  if (handles?.length) tool.allowed_x_handles = handles.slice(0, 20);

  const r = await fetch("https://api.x.ai/v1/responses", {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${KEY}` },
    body: JSON.stringify({ model: MODEL, input: query, tools: [tool] })
  });
  const d = await r.json();
  if (d.error) return `ERROR: ${JSON.stringify(d.error)}`;
  let text = "";
  for (const o of d.output ?? [])
    if (o.type === "message")
      for (const c of o.content ?? []) text += c.text ?? "";
  const u = d.usage ?? {};
  const cost = (u.cost_in_usd_ticks ?? 0) / 1e10;
  const calls = u.server_side_tool_usage_details?.x_search_calls ?? 0;
  return `${text.trim()}\n\n---\n[x_search calls: ${calls} | cost: $${cost.toFixed(4)}]`;
}

const send = (m) => process.stdout.write(JSON.stringify(m) + "\n");

readline.createInterface({ input: process.stdin }).on("line", async (line) => {
  let msg; try { msg = JSON.parse(line); } catch { return; }
  const { id, method, params } = msg;
  if (method === "initialize")
    return send({ jsonrpc: "2.0", id, result: {
      protocolVersion: "2024-11-05",
      capabilities: { tools: {} },
      serverInfo: { name: "x-search", version: "1.1.0" }
    }});
  if (method === "notifications/initialized") return;
  if (method === "tools/list")
    return send({ jsonrpc: "2.0", id, result: { tools: [TOOL, STATS_TOOL] } });
  if (method === "tools/call") {
    if (params?.name !== "x_search" && params?.name !== "x_post_stats")
      return send({ jsonrpc: "2.0", id, error: { code: -32601, message: "Unknown tool" } });
    try {
      const out = params.name === "x_post_stats"
        ? await postStats(params.arguments ?? {})
        : await runSearch(params.arguments ?? {});
      return send({ jsonrpc: "2.0", id, result: { content: [{ type: "text", text: out }] } });
    } catch (e) {
      return send({ jsonrpc: "2.0", id, result: { content: [{ type: "text", text: `ERROR: ${e}` }], isError: true } });
    }
  }
  if (id !== undefined)
    send({ jsonrpc: "2.0", id, error: { code: -32601, message: `Unknown method ${method}` } });
});
