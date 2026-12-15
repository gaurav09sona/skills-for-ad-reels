import crypto from "node:crypto";
import { all, run } from "../db/pool.js";

export const WEBHOOK_EVENTS = ["transaction.created", "transaction.paid", "deal.won", "client.created"];

function sign(secret, body) {
  return `sha256=${crypto.createHmac("sha256", secret).update(body).digest("hex")}`;
}

/* Dispara webhooks de forma assíncrona (fire-and-forget) — nunca bloqueia a
   resposta da rota que originou o evento nem falha se o destino estiver fora do ar */
export async function triggerWebhooks(companyId, event, payload) {
  const hooks = (await all("SELECT * FROM webhooks WHERE company_id = ?", [companyId])).filter(
    (hook) => hook.events.split(",").includes(event)
  );
  if (hooks.length === 0) return;

  const body = JSON.stringify({ event, data: payload, timestamp: new Date().toISOString() });

  for (const hook of hooks) {
    fetch(hook.url, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Nexus-Signature": sign(hook.secret, body) },
      body,
    })
      .then((response) =>
        run("UPDATE webhooks SET last_triggered_at = ?, last_status = ? WHERE id = ?", [
          new Date().toISOString(),
          String(response.status),
          hook.id,
        ])
      )
      .catch(() =>
        run("UPDATE webhooks SET last_triggered_at = ?, last_status = ? WHERE id = ?", [
          new Date().toISOString(),
          "erro de conexão",
          hook.id,
        ])
      );
  }
}

/* Ping manual — igual ao disparo real, mas aguardado (para devolver o
   resultado na hora pra quem clicou em "Testar" na tela de configurações) */
export async function sendTestPing(hook) {
  const body = JSON.stringify({
    event: "test.ping",
    data: { message: "Ping de teste do Nexus" },
    timestamp: new Date().toISOString(),
  });

  try {
    const response = await fetch(hook.url, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Nexus-Signature": sign(hook.secret, body) },
      body,
      signal: AbortSignal.timeout(8000),
    });
    await run("UPDATE webhooks SET last_triggered_at = ?, last_status = ? WHERE id = ?", [
      new Date().toISOString(),
      String(response.status),
      hook.id,
    ]);
    return { ok: response.ok, status: response.status };
  } catch (err) {
    await run("UPDATE webhooks SET last_triggered_at = ?, last_status = ? WHERE id = ?", [
      new Date().toISOString(),
      "erro de conexão",
      hook.id,
    ]);
    return { ok: false, status: null, error: err.name === "TimeoutError" ? "tempo esgotado" : "erro de conexão" };
  }
}
