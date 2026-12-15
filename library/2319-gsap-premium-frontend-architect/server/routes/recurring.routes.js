import { Router } from "express";
import { all, get, insert, run } from "../db/pool.js";
import { requireAuth, requireCompanyRole } from "../middleware/auth.js";
import { logActivity } from "../lib/activity.js";
import { TYPES, STATUSES } from "./transactions.routes.js";

function validateRecurring(body) {
  const errors = {};
  const { name, type, value, category, status, day_of_month: day } = body ?? {};

  if (typeof name !== "string" || name.trim().length < 2) {
    errors.name = "Informe o nome.";
  }
  if (!TYPES.includes(type)) errors.type = "Tipo inválido.";
  const numericValue = Number(value);
  if (!Number.isFinite(numericValue) || numericValue <= 0) {
    errors.value = "Informe um valor maior que zero.";
  }
  const numericDay = Number(day);
  if (!Number.isInteger(numericDay) || numericDay < 1 || numericDay > 28) {
    errors.day_of_month = "Escolha um dia entre 1 e 28.";
  }
  const finalStatus = STATUSES.includes(status) ? status : "Pendente";

  return {
    errors,
    data: {
      name: typeof name === "string" ? name.trim() : "",
      type,
      value: numericValue,
      category: typeof category === "string" ? category.trim() : "",
      status: finalStatus,
      day_of_month: numericDay,
    },
  };
}

export const recurringRouter = Router();

recurringRouter.get("/recurring", requireAuth, async (req, res) => {
  const rows = await all("SELECT * FROM recurring_templates WHERE company_id = ? ORDER BY created_at DESC", [
    req.companyId,
  ]);
  res.json({ recurring: rows });
});

recurringRouter.post("/recurring", requireAuth, requireCompanyRole("finance"), async (req, res) => {
  const { errors, data } = validateRecurring(req.body);
  if (Object.keys(errors).length > 0) return res.status(422).json({ errors });

  const id = await insert(
    `INSERT INTO recurring_templates (company_id, created_by, name, type, value, category, status, day_of_month, active, created_at)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1, ?) RETURNING id`,
    [req.companyId, req.userId, data.name, data.type, data.value, data.category, data.status, data.day_of_month, new Date().toISOString()]
  );

  await logActivity(req.userId, req.companyId, "Recorrência criada", data.name);
  const row = await get("SELECT * FROM recurring_templates WHERE id = ?", [id]);
  res.status(201).json({ recurring: row });
});

recurringRouter.patch("/recurring/:id", requireAuth, requireCompanyRole("finance"), async (req, res) => {
  const id = Number(req.params.id);
  const existing = await get("SELECT id FROM recurring_templates WHERE id = ? AND company_id = ?", [id, req.companyId]);
  if (!existing) return res.status(404).json({ error: "Recorrência não encontrada." });

  if (typeof req.body?.active === "boolean" && Object.keys(req.body).length === 1) {
    await run("UPDATE recurring_templates SET active = ? WHERE id = ?", [req.body.active ? 1 : 0, id]);
    await logActivity(req.userId, req.companyId, "Recorrência atualizada", req.body.active ? "ativada" : "pausada");
    const row = await get("SELECT * FROM recurring_templates WHERE id = ?", [id]);
    return res.json({ recurring: row });
  }

  const { errors, data } = validateRecurring(req.body);
  if (Object.keys(errors).length > 0) return res.status(422).json({ errors });

  await run(
    `UPDATE recurring_templates SET name = ?, type = ?, value = ?, category = ?, status = ?, day_of_month = ?
     WHERE id = ?`,
    [data.name, data.type, data.value, data.category, data.status, data.day_of_month, id]
  );

  await logActivity(req.userId, req.companyId, "Recorrência atualizada", data.name);
  const row = await get("SELECT * FROM recurring_templates WHERE id = ?", [id]);
  res.json({ recurring: row });
});

recurringRouter.delete("/recurring/:id", requireAuth, requireCompanyRole("finance"), async (req, res) => {
  const id = Number(req.params.id);
  const result = await run("DELETE FROM recurring_templates WHERE id = ? AND company_id = ?", [id, req.companyId]);
  if (result.changes === 0) return res.status(404).json({ error: "Recorrência não encontrada." });
  await logActivity(req.userId, req.companyId, "Recorrência excluída", `#${id}`);
  res.json({ ok: true });
});
