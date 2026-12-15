import { Router } from "express";
import { all, get, insert, run } from "../db/pool.js";
import { requireAuth, requireCompanyRole } from "../middleware/auth.js";
import { logActivity } from "../lib/activity.js";
import { triggerWebhooks } from "../lib/webhooks.js";
import { notifyCompanyRole } from "../lib/notify.js";
import { validateDueDate } from "../lib/validate.js";
import { TX_FIELDS } from "./transactions.routes.js";

const DEAL_STAGES = ["Novo", "Contato", "Proposta", "Negociação", "Ganho", "Perdido"];
const DEAL_FIELDS =
  "id, title, client_name, value, stage, notes, expected_close_date, won_transaction_id, created_by, created_at, updated_at";

export const dealsRouter = Router();

dealsRouter.get("/deals", requireAuth, async (req, res) => {
  const rows = await all(`SELECT ${DEAL_FIELDS} FROM deals WHERE company_id = ? ORDER BY updated_at DESC`, [
    req.companyId,
  ]);
  res.json({ deals: rows });
});

dealsRouter.post("/deals", requireAuth, requireCompanyRole("sales"), async (req, res) => {
  const { title, client_name: clientName, value, stage, notes, expected_close_date: closeDate } = req.body ?? {};
  const errors = {};

  if (typeof title !== "string" || title.trim().length < 2) {
    errors.title = "Informe um título para a negociação.";
  }
  const numericValue = Number(value ?? 0);
  if (!Number.isFinite(numericValue) || numericValue < 0) {
    errors.value = "Informe um valor válido.";
  }
  const finalStage = DEAL_STAGES.includes(stage) ? stage : "Novo";
  const due = validateDueDate(closeDate);
  if (!due.ok) errors.expected_close_date = "Data inválida (use AAAA-MM-DD).";

  if (Object.keys(errors).length > 0) {
    return res.status(422).json({ errors });
  }

  const now = new Date().toISOString();
  const id = await insert(
    `INSERT INTO deals (company_id, created_by, title, client_name, value, stage, notes, expected_close_date, created_at, updated_at)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?) RETURNING id`,
    [
      req.companyId,
      req.userId,
      title.trim(),
      typeof clientName === "string" ? clientName.trim() : "",
      numericValue,
      finalStage,
      typeof notes === "string" ? notes.trim() : "",
      due.value,
      now,
      now,
    ]
  );

  await logActivity(req.userId, req.companyId, "Negociação criada", `#${id} ${title.trim()}`);
  const row = await get(`SELECT ${DEAL_FIELDS} FROM deals WHERE id = ?`, [id]);
  res.status(201).json({ deal: row });
});

dealsRouter.patch("/deals/:id", requireAuth, requireCompanyRole("sales"), async (req, res) => {
  const id = Number(req.params.id);
  const deal = await get("SELECT * FROM deals WHERE id = ? AND company_id = ?", [id, req.companyId]);
  if (!deal) return res.status(404).json({ error: "Negociação não encontrada." });

  const { title, client_name: clientName, value, stage, notes, expected_close_date: closeDate } = req.body ?? {};
  const errors = {};

  const nextTitle = title !== undefined ? title : deal.title;
  if (typeof nextTitle !== "string" || nextTitle.trim().length < 2) {
    errors.title = "Informe um título para a negociação.";
  }
  const nextValue = value !== undefined ? Number(value) : deal.value;
  if (!Number.isFinite(nextValue) || nextValue < 0) {
    errors.value = "Informe um valor válido.";
  }
  const nextStage = stage !== undefined ? stage : deal.stage;
  if (!DEAL_STAGES.includes(nextStage)) {
    errors.stage = "Etapa inválida.";
  }
  const due = closeDate !== undefined ? validateDueDate(closeDate) : { ok: true, value: deal.expected_close_date };
  if (!due.ok) errors.expected_close_date = "Data inválida (use AAAA-MM-DD).";

  if (Object.keys(errors).length > 0) {
    return res.status(422).json({ errors });
  }

  const nextClientName = clientName !== undefined ? String(clientName).trim() : deal.client_name;
  const nextNotes = notes !== undefined ? String(notes).trim() : deal.notes;

  await run(
    `UPDATE deals SET title = ?, client_name = ?, value = ?, stage = ?, notes = ?, expected_close_date = ?, updated_at = ?
     WHERE id = ?`,
    [nextTitle.trim(), nextClientName, nextValue, nextStage, nextNotes, due.value, new Date().toISOString(), id]
  );

  // Ganhar uma negociação gera automaticamente uma transação de venda pendente,
  // uma única vez (won_transaction_id evita duplicar em edições seguintes)
  let createdTransaction = null;
  if (nextStage === "Ganho" && !deal.won_transaction_id) {
    const txId = await insert(
      `INSERT INTO transactions (user_id, created_by, company_id, name, type, value, status, category, created_at)
       VALUES (?, ?, ?, ?, 'Venda', ?, 'Pendente', 'Negociação', ?) RETURNING id`,
      [req.userId, req.userId, req.companyId, nextClientName || nextTitle.trim(), nextValue, new Date().toISOString()]
    );
    await run("UPDATE deals SET won_transaction_id = ? WHERE id = ?", [txId, id]);
    createdTransaction = await get(`SELECT ${TX_FIELDS} FROM transactions WHERE id = ?`, [txId]);
    await logActivity(req.userId, req.companyId, "Negociação ganha", `#${id} → transação #${txId}`);
  } else {
    await logActivity(req.userId, req.companyId, "Negociação atualizada", `#${id} → ${nextStage}`);
  }

  const row = await get(`SELECT ${DEAL_FIELDS} FROM deals WHERE id = ?`, [id]);
  if (createdTransaction) {
    triggerWebhooks(req.companyId, "deal.won", row);
    await notifyCompanyRole(req.companyId, "admin", req.userId, {
      type: "deal-won",
      title: `Negociação ganha: ${row.title} (${nextClientName || row.title})`,
      link: "/dashboard",
    });
  }
  res.json({ deal: row, transaction: createdTransaction });
});

dealsRouter.delete("/deals/:id", requireAuth, requireCompanyRole("sales"), async (req, res) => {
  const id = Number(req.params.id);
  const result = await run("DELETE FROM deals WHERE id = ? AND company_id = ?", [id, req.companyId]);
  if (result.changes === 0) return res.status(404).json({ error: "Negociação não encontrada." });
  await logActivity(req.userId, req.companyId, "Negociação excluída", `#${id}`);
  res.json({ ok: true });
});
