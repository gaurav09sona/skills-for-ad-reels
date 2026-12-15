import { Router } from "express";
import { all, get, insert, run } from "../db/pool.js";
import { requireAuth, requireCompanyRole } from "../middleware/auth.js";
import { logActivity } from "../lib/activity.js";

export const budgetsRouter = Router();

budgetsRouter.get("/budgets", requireAuth, async (req, res) => {
  const rows = await all("SELECT * FROM budgets WHERE company_id = ? ORDER BY category", [req.companyId]);
  res.json({ budgets: rows });
});

budgetsRouter.post("/budgets", requireAuth, requireCompanyRole("finance"), async (req, res) => {
  const { category, monthly_limit: limit } = req.body ?? {};
  const errors = {};
  if (typeof category !== "string" || category.trim().length < 2) {
    errors.category = "Informe a categoria.";
  }
  const numericLimit = Number(limit);
  if (!Number.isFinite(numericLimit) || numericLimit <= 0) {
    errors.monthly_limit = "Informe um teto maior que zero.";
  }
  if (Object.keys(errors).length > 0) return res.status(422).json({ errors });

  try {
    const id = await insert(
      "INSERT INTO budgets (company_id, category, monthly_limit, created_at) VALUES (?, ?, ?, ?) RETURNING id",
      [req.companyId, category.trim(), numericLimit, new Date().toISOString()]
    );
    await logActivity(req.userId, req.companyId, "Orçamento criado", category.trim());
    const row = await get("SELECT * FROM budgets WHERE id = ?", [id]);
    res.status(201).json({ budget: row });
  } catch {
    res.status(409).json({ errors: { category: "Já existe um orçamento para esta categoria." } });
  }
});

budgetsRouter.patch("/budgets/:id", requireAuth, requireCompanyRole("finance"), async (req, res) => {
  const id = Number(req.params.id);
  const numericLimit = Number(req.body?.monthly_limit);
  if (!Number.isFinite(numericLimit) || numericLimit <= 0) {
    return res.status(422).json({ errors: { monthly_limit: "Informe um teto maior que zero." } });
  }
  const result = await run("UPDATE budgets SET monthly_limit = ? WHERE id = ? AND company_id = ?", [
    numericLimit,
    id,
    req.companyId,
  ]);
  if (result.changes === 0) return res.status(404).json({ error: "Orçamento não encontrado." });
  await logActivity(req.userId, req.companyId, "Orçamento atualizado", `#${id}`);
  const row = await get("SELECT * FROM budgets WHERE id = ?", [id]);
  res.json({ budget: row });
});

budgetsRouter.delete("/budgets/:id", requireAuth, requireCompanyRole("finance"), async (req, res) => {
  const id = Number(req.params.id);
  const result = await run("DELETE FROM budgets WHERE id = ? AND company_id = ?", [id, req.companyId]);
  if (result.changes === 0) return res.status(404).json({ error: "Orçamento não encontrado." });
  await logActivity(req.userId, req.companyId, "Orçamento excluído", `#${id}`);
  res.json({ ok: true });
});
