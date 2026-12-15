import { Router } from "express";
import { env } from "../env.js";
import { all, get, run } from "../db/pool.js";
import { requireAuth, requireAdmin } from "../middleware/auth.js";
import { logActivity } from "../lib/activity.js";
import { ensureCompany } from "../lib/company.js";
import { sendEmail, weeklyDigestEmailHtml } from "../lib/email.js";

export const adminRouter = Router();

adminRouter.get("/admin/stats", requireAuth, requireAdmin, async (req, res) => {
  const users = (await get("SELECT COUNT(*) AS n FROM users WHERE is_demo = 0")).n;
  const transactions = (await get("SELECT COUNT(*) AS n FROM transactions")).n;
  const clients = (await get("SELECT COUNT(*) AS n FROM clients")).n;
  const products = (await get("SELECT COUNT(*) AS n FROM products")).n;
  const revenue = (
    await get("SELECT COALESCE(SUM(value), 0) AS total FROM transactions WHERE type IN ('Venda', 'Serviço')")
  ).total;

  res.json({ stats: { users, transactions, clients, products, revenue } });
});

adminRouter.get("/admin/users", requireAuth, requireAdmin, async (req, res) => {
  // Duas tabelas derivadas pré-agregadas (em vez de um LEFT JOIN direto nas
  // duas ao mesmo tempo) para não multiplicar linhas — cada usuário pode ter
  // N transações e M clientes, e um JOIN duplo faria N×M linhas por usuário.
  const rows = await all(
    `SELECT u.id, u.name, u.email, u.company, u.role, u.is_demo, u.created_at,
            COALESCE(tx.tx_count, 0) AS tx_count,
            COALESCE(cl.client_count, 0) AS client_count,
            COALESCE(tx.revenue, 0) AS revenue
     FROM users u
     LEFT JOIN (
       SELECT user_id, COUNT(*) AS tx_count,
              SUM(value) FILTER (WHERE type IN ('Venda', 'Serviço')) AS revenue
       FROM transactions GROUP BY user_id
     ) tx ON tx.user_id = u.id
     LEFT JOIN (
       SELECT user_id, COUNT(*) AS client_count FROM clients GROUP BY user_id
     ) cl ON cl.user_id = u.id
     ORDER BY u.created_at DESC`
  );
  res.json({ users: rows });
});

adminRouter.get("/admin/activity", requireAuth, requireAdmin, async (req, res) => {
  const rows = await all(
    `SELECT a.id, a.action, a.detail, a.created_at, u.name AS user_name, u.email AS user_email
     FROM activity_log a
     JOIN users u ON u.id = a.user_id
     ORDER BY a.created_at DESC
     LIMIT 150`
  );
  res.json({ activity: rows });
});

adminRouter.delete("/admin/users/:id", requireAuth, requireAdmin, async (req, res) => {
  const id = Number(req.params.id);
  if (id === req.userId) {
    return res.status(422).json({ error: "Você não pode excluir a própria conta." });
  }
  const target = await get("SELECT role FROM users WHERE id = ?", [id]);
  if (!target) {
    return res.status(404).json({ error: "Usuário não encontrado." });
  }
  if (target.role === "admin") {
    return res.status(422).json({ error: "Não é possível excluir outro administrador." });
  }

  await run("DELETE FROM users WHERE id = ?", [id]);
  await logActivity(req.userId, null, "Usuário excluído pelo admin", `#${id}`);
  res.json({ ok: true });
});

/* Disparo manual do resumo semanal por e-mail (simulado no console sem RESEND_API_KEY) */
adminRouter.post("/admin/send-digests", requireAuth, requireAdmin, async (req, res) => {
  const optedIn = await all("SELECT id, name, email FROM users WHERE email_digest = 1");

  for (const user of optedIn) {
    const companyId = await ensureCompany(user.id);
    const revenue = (
      await get(
        `SELECT COALESCE(SUM(value), 0) AS total FROM transactions
         WHERE company_id = ? AND type IN ('Venda', 'Serviço')
           AND created_at >= ?`,
        [companyId, new Date(Date.now() - 7 * 86400000).toISOString()]
      )
    ).total;
    const revenueFormatted = `R$ ${revenue.toLocaleString("pt-BR")}`;
    await sendEmail({
      to: user.email,
      subject: `Seu resumo semanal: ${revenueFormatted} — Nexus`,
      html: weeklyDigestEmailHtml(user.name, revenueFormatted, env.appUrl),
      consoleFallback: `Receita nos últimos 7 dias: ${revenueFormatted}.`,
    }).catch((err) => console.warn(`Falha ao enviar digest para ${user.email}:`, err));
  }

  res.json({ sent: optedIn.length });
});
