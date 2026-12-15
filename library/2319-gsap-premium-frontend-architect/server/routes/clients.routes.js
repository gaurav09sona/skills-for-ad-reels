import { Router } from "express";
import crypto from "node:crypto";
import { all, get, insert, run } from "../db/pool.js";
import { requireAuth, requireCompanyRole } from "../middleware/auth.js";
import { logActivity } from "../lib/activity.js";
import { triggerWebhooks } from "../lib/webhooks.js";
import { EMAIL_REGEX } from "../lib/validate.js";

const CLIENT_STATUSES = ["Ativo", "Inativo"];

function validateClient(body) {
  const errors = {};
  const { name, email, phone, segment, status } = body ?? {};

  if (typeof name !== "string" || name.trim().length < 2) {
    errors.name = "Informe o nome do cliente.";
  }
  if (email && (typeof email !== "string" || !EMAIL_REGEX.test(email.trim()))) {
    errors.email = "Informe um e-mail válido ou deixe em branco.";
  }
  if (status && !CLIENT_STATUSES.includes(status)) {
    errors.status = "Status inválido.";
  }

  return {
    errors,
    data: {
      name: typeof name === "string" ? name.trim() : "",
      email: typeof email === "string" ? email.trim() : "",
      phone: typeof phone === "string" ? phone.trim() : "",
      segment: typeof segment === "string" ? segment.trim() : "",
      status: CLIENT_STATUSES.includes(status) ? status : "Ativo",
    },
  };
}

export const clientsRouter = Router();

clientsRouter.get("/clients", requireAuth, async (req, res) => {
  // Duas tabelas derivadas pré-agregadas em vez de dois LEFT JOIN diretos —
  // evita multiplicar linhas (uma transação × um compartilhamento por cliente).
  const rows = await all(
    `SELECT c.id, c.name, c.email, c.phone, c.segment, c.status, c.created_at,
            COALESCE(rev.revenue, 0) AS revenue,
            cs.token AS share_token
     FROM clients c
     LEFT JOIN (
       SELECT company_id, name, SUM(value) FILTER (WHERE type IN ('Venda', 'Serviço')) AS revenue
       FROM transactions GROUP BY company_id, name
     ) rev ON rev.company_id = c.company_id AND rev.name = c.name
     LEFT JOIN client_shares cs ON cs.client_id = c.id
     WHERE c.company_id = ?
     ORDER BY c.created_at DESC`,
    [req.companyId]
  );
  res.json({ clients: rows });
});

clientsRouter.post("/clients", requireAuth, requireCompanyRole("sales"), async (req, res) => {
  const { errors, data } = validateClient(req.body);
  if (Object.keys(errors).length > 0) {
    return res.status(422).json({ errors });
  }

  const id = await insert(
    `INSERT INTO clients (user_id, created_by, company_id, name, email, phone, segment, status, created_at)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?) RETURNING id`,
    [req.userId, req.userId, req.companyId, data.name, data.email, data.phone, data.segment, data.status, new Date().toISOString()]
  );

  await logActivity(req.userId, req.companyId, "Cliente cadastrado", data.name);
  const row = await get("SELECT *, 0 AS revenue FROM clients WHERE id = ?", [id]);
  triggerWebhooks(req.companyId, "client.created", row);
  res.status(201).json({ client: row });
});

clientsRouter.post("/clients/import", requireAuth, requireCompanyRole("sales"), async (req, res) => {
  const { rows } = req.body ?? {};
  if (!Array.isArray(rows) || rows.length === 0) {
    return res.status(422).json({ error: "Nenhuma linha para importar." });
  }
  if (rows.length > 500) {
    return res.status(422).json({ error: "Limite de 500 linhas por importação." });
  }

  let imported = 0;
  let skipped = 0;
  const now = new Date().toISOString();

  for (const row of rows) {
    const name = typeof row?.name === "string" ? row.name.trim() : "";
    const email = typeof row?.email === "string" ? row.email.trim() : "";
    if (name.length < 2 || (email && !EMAIL_REGEX.test(email))) {
      skipped += 1;
      continue;
    }
    await insert(
      `INSERT INTO clients (user_id, created_by, company_id, name, email, phone, segment, status, created_at)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?) RETURNING id`,
      [
        req.userId,
        req.userId,
        req.companyId,
        name,
        email,
        typeof row?.phone === "string" ? row.phone.trim() : "",
        typeof row?.segment === "string" ? row.segment.trim() : "",
        CLIENT_STATUSES.includes(row?.status) ? row.status : "Ativo",
        now,
      ]
    );
    imported += 1;
  }

  await logActivity(req.userId, req.companyId, "Importação de clientes", `${imported} importados, ${skipped} ignorados`);
  res.json({ imported, skipped });
});

clientsRouter.patch("/clients/:id", requireAuth, requireCompanyRole("sales"), async (req, res) => {
  const id = Number(req.params.id);
  const { errors, data } = validateClient(req.body);
  if (Object.keys(errors).length > 0) {
    return res.status(422).json({ errors });
  }

  const result = await run(
    `UPDATE clients SET name = ?, email = ?, phone = ?, segment = ?, status = ?
     WHERE id = ? AND company_id = ?`,
    [data.name, data.email, data.phone, data.segment, data.status, id, req.companyId]
  );

  if (result.changes === 0) {
    return res.status(404).json({ error: "Cliente não encontrado." });
  }

  await logActivity(req.userId, req.companyId, "Cliente atualizado", data.name);
  const row = await get(
    `SELECT c.*,
            COALESCE(rev.revenue, 0) AS revenue,
            cs.token AS share_token
     FROM clients c
     LEFT JOIN (
       SELECT company_id, name, SUM(value) FILTER (WHERE type IN ('Venda', 'Serviço')) AS revenue
       FROM transactions GROUP BY company_id, name
     ) rev ON rev.company_id = c.company_id AND rev.name = c.name
     LEFT JOIN client_shares cs ON cs.client_id = c.id
     WHERE c.id = ?`,
    [id]
  );
  res.json({ client: row });
});

clientsRouter.delete("/clients/:id", requireAuth, requireCompanyRole("sales"), async (req, res) => {
  const id = Number(req.params.id);
  const result = await run("DELETE FROM clients WHERE id = ? AND company_id = ?", [id, req.companyId]);

  if (result.changes === 0) {
    return res.status(404).json({ error: "Cliente não encontrado." });
  }
  await logActivity(req.userId, req.companyId, "Cliente excluído", `#${id}`);
  res.json({ ok: true });
});

/* Notas internas */

clientsRouter.get("/clients/:id/notes", requireAuth, async (req, res) => {
  const id = Number(req.params.id);
  const client = await get("SELECT id FROM clients WHERE id = ? AND company_id = ?", [id, req.companyId]);
  if (!client) return res.status(404).json({ error: "Cliente não encontrado." });

  const rows = await all(
    `SELECT cn.id, cn.body, cn.created_at, u.name AS user_name
     FROM client_notes cn JOIN users u ON u.id = cn.user_id
     WHERE cn.client_id = ? ORDER BY cn.created_at`,
    [id]
  );
  res.json({ notes: rows });
});

clientsRouter.post("/clients/:id/notes", requireAuth, async (req, res) => {
  const id = Number(req.params.id);
  const client = await get("SELECT id FROM clients WHERE id = ? AND company_id = ?", [id, req.companyId]);
  if (!client) return res.status(404).json({ error: "Cliente não encontrado." });

  const { body } = req.body ?? {};
  if (typeof body !== "string" || body.trim().length === 0) {
    return res.status(422).json({ error: "Escreva uma nota." });
  }
  if (body.trim().length > 2000) {
    return res.status(422).json({ error: "Nota muito longa (máx. 2000 caracteres)." });
  }

  const noteId = await insert(
    "INSERT INTO client_notes (client_id, user_id, body, created_at) VALUES (?, ?, ?, ?) RETURNING id",
    [id, req.userId, body.trim(), new Date().toISOString()]
  );

  await logActivity(req.userId, req.companyId, "Nota adicionada ao cliente", `#${id}`);
  const row = await get(
    `SELECT cn.id, cn.body, cn.created_at, u.name AS user_name
     FROM client_notes cn JOIN users u ON u.id = cn.user_id WHERE cn.id = ?`,
    [noteId]
  );
  res.status(201).json({ note: row });
});

/* Portal do cliente — link público somente leitura com o histórico dele */

clientsRouter.post("/clients/:id/share", requireAuth, requireCompanyRole("sales"), async (req, res) => {
  const clientId = Number(req.params.id);
  const client = await get("SELECT id, name FROM clients WHERE id = ? AND company_id = ?", [clientId, req.companyId]);
  if (!client) return res.status(404).json({ error: "Cliente não encontrado." });

  const existing = await get("SELECT token FROM client_shares WHERE client_id = ?", [clientId]);
  if (existing) {
    return res.json({ token: existing.token });
  }

  const token = crypto.randomBytes(12).toString("hex");
  await run(
    "INSERT INTO client_shares (client_id, company_id, token, created_by, created_at) VALUES (?, ?, ?, ?, ?)",
    [clientId, req.companyId, token, req.userId, new Date().toISOString()]
  );

  await logActivity(req.userId, req.companyId, "Portal do cliente criado", client.name);
  res.status(201).json({ token });
});

clientsRouter.delete("/clients/:id/share", requireAuth, requireCompanyRole("sales"), async (req, res) => {
  const clientId = Number(req.params.id);
  await run("DELETE FROM client_shares WHERE client_id = ? AND company_id = ?", [clientId, req.companyId]);
  await logActivity(req.userId, req.companyId, "Portal do cliente revogado", `#${clientId}`);
  res.json({ ok: true });
});

/* Rota pública — sem autenticação, escopada só pelo token */
clientsRouter.get("/public/portal/:token", async (req, res) => {
  const share = await get("SELECT * FROM client_shares WHERE token = ?", [req.params.token]);
  if (!share) return res.status(404).json({ error: "Link inválido ou revogado." });

  const client = await get("SELECT name FROM clients WHERE id = ?", [share.client_id]);
  const company = await get("SELECT name, logo_data, accent_color FROM companies WHERE id = ?", [share.company_id]);
  if (!client || !company) return res.status(404).json({ error: "Link inválido ou revogado." });

  const transactions = await all(
    `SELECT type, value, status, created_at FROM transactions
     WHERE company_id = ? AND name = ? AND type IN ('Venda', 'Serviço')
     ORDER BY created_at DESC LIMIT 100`,
    [share.company_id, client.name]
  );

  const totalPaid = transactions.filter((t) => t.status === "Pago").reduce((sum, t) => sum + t.value, 0);

  res.json({
    client: { name: client.name },
    company: { name: company.name, logo_data: company.logo_data, accent_color: company.accent_color },
    transactions,
    totalPaid,
  });
});
