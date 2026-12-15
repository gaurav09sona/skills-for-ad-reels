import { Router } from "express";
import crypto from "node:crypto";
import { env } from "../env.js";
import { all, get, insert, run } from "../db/pool.js";
import { requireAuth, requireCompanyRole, hashApiKey } from "../middleware/auth.js";
import { getMembership, ROLE_RANK } from "../lib/company.js";
import { logActivity } from "../lib/activity.js";
import { sendEmail, teamInviteEmailHtml } from "../lib/email.js";
import { EMAIL_REGEX } from "../lib/validate.js";
import { WEBHOOK_EVENTS, sendTestPing } from "../lib/webhooks.js";

export const companiesRouter = Router();

/* ================================== Empresas ================================= */

companiesRouter.get("/companies", requireAuth, async (req, res) => {
  const rows = await all(
    `SELECT c.id, c.name, c.accent_color, c.logo_data, c.approval_threshold, c.created_at, m.role
     FROM companies c
     JOIN company_members m ON m.company_id = c.id
     WHERE m.user_id = ? AND m.status = 'active'
     ORDER BY c.id`,
    [req.userId]
  );
  res.json({ companies: rows, active_company_id: req.companyId });
});

companiesRouter.get("/companies/summary", requireAuth, async (req, res) => {
  const companies = await all(
    `SELECT c.id, c.name FROM companies c
     JOIN company_members m ON m.company_id = c.id
     WHERE m.user_id = ? AND m.status = 'active'
     ORDER BY c.id`,
    [req.userId]
  );

  const summary = [];
  for (const company of companies) {
    const revenue = (
      await get(
        "SELECT COALESCE(SUM(value), 0) AS total FROM transactions WHERE company_id = ? AND type IN ('Venda', 'Serviço')",
        [company.id]
      )
    ).total;
    const expenses = (
      await get("SELECT COALESCE(SUM(value), 0) AS total FROM transactions WHERE company_id = ? AND type = 'Compra'", [
        company.id,
      ])
    ).total;
    const clients = (await get("SELECT COUNT(*) AS n FROM clients WHERE company_id = ?", [company.id])).n;

    summary.push({ id: company.id, name: company.name, revenue, expenses, clients });
  }

  res.json({ summary });
});

companiesRouter.post("/companies", requireAuth, async (req, res) => {
  const { name } = req.body ?? {};
  if (typeof name !== "string" || name.trim().length < 2) {
    return res.status(422).json({ errors: { name: "Informe o nome da empresa." } });
  }
  const now = new Date().toISOString();
  const companyId = await insert("INSERT INTO companies (user_id, name, created_at) VALUES (?, ?, ?) RETURNING id", [
    req.userId,
    name.trim(),
    now,
  ]);
  await run(
    "INSERT INTO company_members (company_id, user_id, role, status, created_at) VALUES (?, ?, 'owner', 'active', ?)",
    [companyId, req.userId, now]
  );
  await run("UPDATE users SET active_company_id = ? WHERE id = ?", [companyId, req.userId]);
  await logActivity(req.userId, companyId, "Empresa criada", name.trim());
  const row = await get(
    "SELECT id, name, accent_color, logo_data, approval_threshold, created_at FROM companies WHERE id = ?",
    [companyId]
  );
  res.status(201).json({ company: { ...row, role: "owner" }, active_company_id: companyId });
});

companiesRouter.post("/companies/:id/activate", requireAuth, async (req, res) => {
  const id = Number(req.params.id);
  const membership = await getMembership(id, req.userId);
  if (!membership) return res.status(404).json({ error: "Empresa não encontrada." });

  await run("UPDATE users SET active_company_id = ? WHERE id = ?", [id, req.userId]);
  const company = await get("SELECT name FROM companies WHERE id = ?", [id]);
  await logActivity(req.userId, id, "Empresa ativada", company?.name ?? "");
  res.json({ active_company_id: id });
});

companiesRouter.patch("/companies/:id", requireAuth, requireCompanyRole("admin"), async (req, res) => {
  const id = Number(req.params.id);
  if (id !== req.companyId) {
    return res.status(400).json({ error: "Ative esta empresa antes de editá-la." });
  }
  const { name, accent_color: accentColor, logo_data: logoData, approval_threshold: threshold } = req.body ?? {};
  const errors = {};

  if (typeof name !== "string" || name.trim().length < 2) {
    errors.name = "Informe o nome da empresa.";
  }
  if (accentColor && !/^#[0-9a-fA-F]{6}$/.test(accentColor)) {
    errors.accent_color = "Use uma cor hexadecimal, ex.: #38bdf8.";
  }
  if (typeof logoData === "string" && logoData.length > 300_000) {
    errors.logo_data = "Imagem muito grande — use um logo menor.";
  }
  const numericThreshold = Number(threshold ?? 0);
  if (!Number.isFinite(numericThreshold) || numericThreshold < 0) {
    errors.approval_threshold = "Informe um valor válido.";
  }

  if (Object.keys(errors).length > 0) {
    return res.status(422).json({ errors });
  }

  await run("UPDATE companies SET name = ?, accent_color = ?, logo_data = ?, approval_threshold = ? WHERE id = ?", [
    name.trim(),
    typeof accentColor === "string" ? accentColor : "",
    typeof logoData === "string" ? logoData : "",
    numericThreshold,
    id,
  ]);
  await logActivity(req.userId, id, "Empresa atualizada", name.trim());
  const row = await get(
    "SELECT id, name, accent_color, logo_data, approval_threshold, created_at FROM companies WHERE id = ?",
    [id]
  );
  res.json({ company: { ...row, role: req.companyRole } });
});

companiesRouter.get("/export", requireAuth, async (req, res) => {
  const companies = await all(
    `SELECT c.id, c.name FROM companies c
     JOIN company_members m ON m.company_id = c.id
     WHERE m.user_id = ? AND m.status = 'active'`,
    [req.userId]
  );

  const data = [];
  for (const company of companies) {
    data.push({
      company: company.name,
      transactions: await all(
        "SELECT name, type, value, status, category, due_date, created_at FROM transactions WHERE company_id = ? ORDER BY created_at",
        [company.id]
      ),
      clients: await all(
        "SELECT name, email, phone, segment, status, created_at FROM clients WHERE company_id = ? ORDER BY created_at",
        [company.id]
      ),
      products: await all(
        "SELECT name, sku, price, stock, min_stock, created_at FROM products WHERE company_id = ? ORDER BY created_at",
        [company.id]
      ),
    });
  }

  await logActivity(req.userId, req.companyId, "Backup exportado");
  res.setHeader("Content-Disposition", "attachment; filename=nexus-backup.json");
  res.json({ exported_at: new Date().toISOString(), companies: data });
});

/* ================================= Chaves de API ================================= */

companiesRouter.get("/api-keys", requireAuth, requireCompanyRole("admin"), async (req, res) => {
  const rows = await all(
    "SELECT id, name, key_prefix, last_used_at, created_at FROM api_keys WHERE company_id = ? ORDER BY created_at DESC",
    [req.companyId]
  );
  res.json({ keys: rows });
});

companiesRouter.post("/api-keys", requireAuth, requireCompanyRole("admin"), async (req, res) => {
  const { name } = req.body ?? {};
  if (typeof name !== "string" || name.trim().length < 2) {
    return res.status(422).json({ errors: { name: "Dê um nome para identificar esta chave." } });
  }

  const rawKey = `nx_live_${crypto.randomBytes(24).toString("hex")}`;
  const prefix = rawKey.slice(0, 12);
  const now = new Date().toISOString();

  const id = await insert(
    `INSERT INTO api_keys (company_id, name, key_hash, key_prefix, created_by, created_at)
     VALUES (?, ?, ?, ?, ?, ?) RETURNING id`,
    [req.companyId, name.trim(), hashApiKey(rawKey), prefix, req.userId, now]
  );

  await logActivity(req.userId, req.companyId, "Chave de API criada", name.trim());
  res.status(201).json({
    key: { id, name: name.trim(), key_prefix: prefix, created_at: now, last_used_at: null },
    // O valor completo só existe nesta resposta — não é recuperável depois.
    raw_key: rawKey,
  });
});

companiesRouter.delete("/api-keys/:id", requireAuth, requireCompanyRole("admin"), async (req, res) => {
  const result = await run("DELETE FROM api_keys WHERE id = ? AND company_id = ?", [
    Number(req.params.id),
    req.companyId,
  ]);
  if (result.changes === 0) {
    return res.status(404).json({ error: "Chave não encontrada." });
  }
  await logActivity(req.userId, req.companyId, "Chave de API revogada", `#${req.params.id}`);
  res.json({ ok: true });
});

/* ================================== Webhooks =================================== */

companiesRouter.get("/webhooks", requireAuth, requireCompanyRole("admin"), async (req, res) => {
  const rows = await all(
    "SELECT id, url, events, last_triggered_at, last_status, created_at FROM webhooks WHERE company_id = ? ORDER BY created_at DESC",
    [req.companyId]
  );
  res.json({ webhooks: rows.map((row) => ({ ...row, events: row.events ? row.events.split(",") : [] })) });
});

companiesRouter.post("/webhooks", requireAuth, requireCompanyRole("admin"), async (req, res) => {
  const { url, events } = req.body ?? {};
  const errors = {};

  let parsedUrl;
  try {
    parsedUrl = new URL(typeof url === "string" ? url : "");
    if (!["http:", "https:"].includes(parsedUrl.protocol)) throw new Error();
  } catch {
    errors.url = "Informe uma URL válida (http:// ou https://).";
  }

  const selectedEvents = Array.isArray(events) ? events.filter((e) => WEBHOOK_EVENTS.includes(e)) : [];
  if (selectedEvents.length === 0) {
    errors.events = "Selecione ao menos um evento.";
  }

  if (Object.keys(errors).length > 0) {
    return res.status(422).json({ errors });
  }

  const secret = `whsec_${crypto.randomBytes(24).toString("hex")}`;
  const id = await insert(
    "INSERT INTO webhooks (company_id, url, secret, events, created_by, created_at) VALUES (?, ?, ?, ?, ?, ?) RETURNING id",
    [req.companyId, parsedUrl.toString(), secret, selectedEvents.join(","), req.userId, new Date().toISOString()]
  );

  await logActivity(req.userId, req.companyId, "Webhook criado", parsedUrl.toString());
  const row = await get(
    "SELECT id, url, events, last_triggered_at, last_status, created_at FROM webhooks WHERE id = ?",
    [id]
  );
  res.status(201).json({ webhook: { ...row, events: row.events.split(",") }, secret });
});

companiesRouter.post("/webhooks/:id/test", requireAuth, requireCompanyRole("admin"), async (req, res) => {
  const hook = await get("SELECT * FROM webhooks WHERE id = ? AND company_id = ?", [
    Number(req.params.id),
    req.companyId,
  ]);
  if (!hook) return res.status(404).json({ error: "Webhook não encontrado." });
  const result = await sendTestPing(hook);
  res.json(result);
});

companiesRouter.delete("/webhooks/:id", requireAuth, requireCompanyRole("admin"), async (req, res) => {
  const result = await run("DELETE FROM webhooks WHERE id = ? AND company_id = ?", [
    Number(req.params.id),
    req.companyId,
  ]);
  if (result.changes === 0) {
    return res.status(404).json({ error: "Webhook não encontrado." });
  }
  await logActivity(req.userId, req.companyId, "Webhook removido", `#${req.params.id}`);
  res.json({ ok: true });
});

/* ================================== Equipe ==================================== */

companiesRouter.get("/companies/:id/members", requireAuth, async (req, res) => {
  const id = Number(req.params.id);
  if (!(await getMembership(id, req.userId))) {
    return res.status(403).json({ error: "Você não faz parte desta empresa." });
  }
  const rows = await all(
    `SELECT m.id, m.role, m.status, m.invited_email, m.created_at,
            u.id AS user_id, u.name AS user_name, u.email AS user_email
     FROM company_members m
     LEFT JOIN users u ON u.id = m.user_id
     WHERE m.company_id = ?
     ORDER BY CASE m.role WHEN 'owner' THEN 0 WHEN 'admin' THEN 1 WHEN 'finance' THEN 2 WHEN 'sales' THEN 3 ELSE 4 END, m.created_at`,
    [id]
  );
  res.json({ members: rows });
});

companiesRouter.post("/companies/:id/members", requireAuth, requireCompanyRole("admin"), async (req, res) => {
  const id = Number(req.params.id);
  if (id !== req.companyId) {
    return res.status(400).json({ error: "Ative esta empresa antes de convidar." });
  }
  const { email, role } = req.body ?? {};
  const errors = {};

  if (typeof email !== "string" || !EMAIL_REGEX.test(email.trim())) {
    errors.email = "Informe um e-mail válido.";
  }
  const allowedRoles = ["admin", "finance", "sales", "viewer"];
  if (!allowedRoles.includes(role)) {
    errors.role = "Papel inválido.";
  }

  if (Object.keys(errors).length > 0) {
    return res.status(422).json({ errors });
  }

  const normalizedEmail = email.trim().toLowerCase();
  const existingUser = await get("SELECT id, name FROM users WHERE email = ?", [normalizedEmail]);

  const alreadyMember = existingUser
    ? await get("SELECT id FROM company_members WHERE company_id = ? AND user_id = ?", [id, existingUser.id])
    : await get(
        "SELECT id FROM company_members WHERE company_id = ? AND invited_email = ? AND status = 'pending'",
        [id, normalizedEmail]
      );

  if (alreadyMember) {
    return res.status(409).json({ errors: { email: "Esta pessoa já faz parte da equipe." } });
  }

  const memberId = await insert(
    `INSERT INTO company_members (company_id, user_id, invited_email, role, status, invited_by, created_at)
     VALUES (?, ?, ?, ?, ?, ?, ?) RETURNING id`,
    [
      id,
      existingUser?.id ?? null,
      normalizedEmail,
      role,
      existingUser ? "active" : "pending",
      req.userId,
      new Date().toISOString(),
    ]
  );

  const company = await get("SELECT name FROM companies WHERE id = ?", [id]);
  const inviter = await get("SELECT name FROM users WHERE id = ?", [req.userId]);
  const roleLabels = { admin: "Administrador", finance: "Financeiro", sales: "Vendas", viewer: "Visualizador" };
  sendEmail({
    to: normalizedEmail,
    subject: `${inviter.name} te convidou para ${company.name} — Nexus`,
    html: teamInviteEmailHtml(inviter.name, company.name, roleLabels[role] ?? role, env.appUrl),
    consoleFallback:
      `Convite para "${company.name}" como ${role}.` +
      (existingUser ? "" : ` A pessoa entra automaticamente ao criar conta com este e-mail (${env.appUrl}/cadastro).`),
  }).catch((err) => console.warn("Falha ao enviar e-mail de convite:", err));
  await logActivity(req.userId, id, "Membro convidado", `${normalizedEmail} (${role})`);

  const row = await get(
    `SELECT m.id, m.role, m.status, m.invited_email, m.created_at,
            u.id AS user_id, u.name AS user_name, u.email AS user_email
     FROM company_members m LEFT JOIN users u ON u.id = m.user_id WHERE m.id = ?`,
    [memberId]
  );
  res.status(201).json({ member: row });
});

companiesRouter.patch("/companies/:id/members/:memberId", requireAuth, requireCompanyRole("admin"), async (req, res) => {
  const id = Number(req.params.id);
  const memberId = Number(req.params.memberId);
  const { role } = req.body ?? {};
  const allowedRoles = ["admin", "finance", "sales", "viewer"];
  if (!allowedRoles.includes(role)) {
    return res.status(422).json({ errors: { role: "Papel inválido." } });
  }

  const member = await get("SELECT * FROM company_members WHERE id = ? AND company_id = ?", [memberId, id]);
  if (!member) return res.status(404).json({ error: "Membro não encontrado." });
  if (member.role === "owner") {
    return res.status(422).json({ error: "Não é possível alterar o papel do proprietário." });
  }

  await run("UPDATE company_members SET role = ? WHERE id = ?", [role, memberId]);
  await logActivity(req.userId, id, "Papel de membro alterado", `#${memberId} → ${role}`);
  res.json({ ok: true });
});

companiesRouter.delete("/companies/:id/members/:memberId", requireAuth, async (req, res) => {
  const id = Number(req.params.id);
  const memberId = Number(req.params.memberId);
  const member = await get("SELECT * FROM company_members WHERE id = ? AND company_id = ?", [memberId, id]);
  if (!member) return res.status(404).json({ error: "Membro não encontrado." });
  if (member.role === "owner") {
    return res.status(422).json({ error: "O proprietário não pode ser removido." });
  }

  const isSelf = member.user_id === req.userId;
  if (!isSelf && ROLE_RANK[req.companyRole] < ROLE_RANK.admin) {
    return res.status(403).json({ error: "Apenas administradores podem remover membros." });
  }

  await run("DELETE FROM company_members WHERE id = ?", [memberId]);
  await logActivity(req.userId, id, isSelf ? "Saiu da empresa" : "Membro removido", `#${memberId}`);
  res.json({ ok: true });
});
