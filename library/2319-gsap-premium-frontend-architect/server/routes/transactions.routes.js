import { Router } from "express";
import fs from "node:fs";
import path from "node:path";
import { all, get, insert, run } from "../db/pool.js";
import { requireAuth, requireCompanyRole } from "../middleware/auth.js";
import { rateLimitByUser } from "../middleware/rateLimit.js";
import { upload, UPLOADS_DIR } from "../middleware/upload.js";
import { ROLE_RANK, runRecurringTemplates } from "../lib/company.js";
import { logActivity } from "../lib/activity.js";
import { triggerWebhooks } from "../lib/webhooks.js";
import { notifyCompanyRole, notifyUsers } from "../lib/notify.js";
import { sendEmail, paymentReminderEmailHtml } from "../lib/email.js";
import { validateDueDate } from "../lib/validate.js";

export const TYPES = ["Venda", "Compra", "Serviço"];
export const STATUSES = ["Pago", "Agendado", "Pendente"];
export const TX_FIELDS =
  "id, name, type, value, status, category, due_date, needs_approval, approved_by, approved_at, attachment_path, attachment_name, recurring_id, created_by, created_at";

export const transactionsRouter = Router();

transactionsRouter.get("/transactions", requireAuth, async (req, res) => {
  await runRecurringTemplates(req.companyId);
  const rows = await all(`SELECT ${TX_FIELDS} FROM transactions WHERE company_id = ? ORDER BY created_at DESC`, [
    req.companyId,
  ]);
  res.json({ transactions: rows });
});

transactionsRouter.post("/transactions", requireAuth, requireCompanyRole("sales"), async (req, res) => {
  const {
    name,
    type,
    value,
    status,
    category,
    due_date: dueDateRaw,
    product_id: productId,
    quantity,
  } = req.body ?? {};
  const errors = {};

  if (typeof name !== "string" || name.trim().length < 2) {
    errors.name = "Informe o cliente ou fornecedor.";
  }
  if (!TYPES.includes(type)) {
    errors.type = "Tipo inválido.";
  }
  const finalStatus = status ?? "Pendente";
  if (!STATUSES.includes(finalStatus)) {
    errors.status = "Status inválido.";
  }
  const due = validateDueDate(dueDateRaw);
  if (!due.ok) errors.due_date = "Data de vencimento inválida (use AAAA-MM-DD).";

  let product = null;
  let qty = 0;
  let numericValue = Number(value);

  if (productId != null && productId !== "") {
    qty = Number(quantity);
    if (!Number.isInteger(qty) || qty < 1) {
      errors.quantity = "Quantidade deve ser um inteiro ≥ 1.";
    }
    product = await get("SELECT * FROM products WHERE id = ? AND company_id = ?", [Number(productId), req.companyId]);
    if (!product) {
      errors.product = "Produto não encontrado.";
    } else if (type === "Venda" && qty > product.stock) {
      errors.quantity = `Estoque insuficiente (disponível: ${product.stock}).`;
    }
    if (product && !errors.quantity) {
      numericValue = product.price * qty;
    }
  }

  if (!Number.isFinite(numericValue) || numericValue <= 0) {
    errors.value = "Informe um valor maior que zero.";
  }

  if (Object.keys(errors).length > 0) {
    return res.status(422).json({ errors });
  }

  const company = await get("SELECT approval_threshold FROM companies WHERE id = ?", [req.companyId]);
  const needsApproval =
    company.approval_threshold > 0 &&
    numericValue >= company.approval_threshold &&
    ROLE_RANK[req.companyRole] < ROLE_RANK.admin
      ? 1
      : 0;

  const id = await insert(
    `INSERT INTO transactions (user_id, created_by, company_id, name, type, value, status, category, due_date, needs_approval, created_at)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?) RETURNING id`,
    [
      req.userId,
      req.userId,
      req.companyId,
      name.trim(),
      type,
      numericValue,
      finalStatus,
      typeof category === "string" ? category.trim() : "",
      due.value,
      needsApproval,
      new Date().toISOString(),
    ]
  );

  let updatedProduct = null;
  if (product) {
    const nextStock = type === "Venda" ? product.stock - qty : product.stock + qty;
    await run("UPDATE products SET stock = ? WHERE id = ?", [Math.max(0, nextStock), product.id]);
    updatedProduct = await get("SELECT id, name, sku, price, stock, min_stock, created_at FROM products WHERE id = ?", [
      product.id,
    ]);
  }

  await logActivity(req.userId, req.companyId, "Transação criada", `#${id} ${type} de ${name.trim()}`);
  const row = await get(`SELECT ${TX_FIELDS} FROM transactions WHERE id = ?`, [id]);
  triggerWebhooks(req.companyId, "transaction.created", row);
  if (finalStatus === "Pago") triggerWebhooks(req.companyId, "transaction.paid", row);
  if (needsApproval) {
    await notifyCompanyRole(req.companyId, "admin", req.userId, {
      type: "approval",
      title: `Aprovação pendente: ${type} de ${name.trim()} (#${id})`,
      link: "/dashboard",
    });
  }
  res.status(201).json({ transaction: row, product: updatedProduct });
});

/* Importação de CSV (linhas já normalizadas pelo cliente) */
transactionsRouter.post("/transactions/import", requireAuth, requireCompanyRole("sales"), async (req, res) => {
  const { rows } = req.body ?? {};
  if (!Array.isArray(rows) || rows.length === 0) {
    return res.status(422).json({ error: "Nenhuma linha para importar." });
  }
  if (rows.length > 500) {
    return res.status(422).json({ error: "Limite de 500 linhas por importação." });
  }

  let imported = 0;
  let skipped = 0;

  for (const row of rows) {
    const name = typeof row?.name === "string" ? row.name.trim() : "";
    const type = TYPES.includes(row?.type) ? row.type : null;
    const value = Number(row?.value);
    const status = STATUSES.includes(row?.status) ? row.status : "Pago";
    const category = typeof row?.category === "string" ? row.category.trim() : "";
    const due = validateDueDate(row?.due_date);
    let createdAt = new Date().toISOString();
    if (typeof row?.date === "string" && !Number.isNaN(Date.parse(row.date))) {
      createdAt = new Date(row.date).toISOString();
    }

    if (name.length < 2 || !type || !Number.isFinite(value) || value <= 0 || !due.ok) {
      skipped += 1;
      continue;
    }

    await insert(
      `INSERT INTO transactions (user_id, created_by, company_id, name, type, value, status, category, due_date, created_at)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?) RETURNING id`,
      [req.userId, req.userId, req.companyId, name, type, value, status, category, due.value, createdAt]
    );
    imported += 1;
  }

  await logActivity(req.userId, req.companyId, "Importação CSV", `${imported} importadas, ${skipped} ignoradas`);
  res.json({ imported, skipped });
});

transactionsRouter.patch("/transactions/:id", requireAuth, requireCompanyRole("sales"), async (req, res) => {
  const id = Number(req.params.id);
  const { status } = req.body ?? {};

  if (!STATUSES.includes(status)) {
    return res.status(422).json({ error: "Status inválido." });
  }

  const before = await get("SELECT status FROM transactions WHERE id = ? AND company_id = ?", [id, req.companyId]);
  if (!before) {
    return res.status(404).json({ error: "Transação não encontrada." });
  }

  await run("UPDATE transactions SET status = ? WHERE id = ? AND company_id = ?", [status, id, req.companyId]);

  await logActivity(req.userId, req.companyId, "Status alterado", `#${id} → ${status}`);
  const row = await get(`SELECT ${TX_FIELDS} FROM transactions WHERE id = ?`, [id]);
  if (status === "Pago" && before.status !== "Pago") {
    triggerWebhooks(req.companyId, "transaction.paid", row);
  }
  res.json({ transaction: row });
});

transactionsRouter.post("/transactions/:id/approve", requireAuth, requireCompanyRole("admin"), async (req, res) => {
  const id = Number(req.params.id);
  const result = await run(
    "UPDATE transactions SET needs_approval = 0, approved_by = ?, approved_at = ? WHERE id = ? AND company_id = ?",
    [req.userId, new Date().toISOString(), id, req.companyId]
  );
  if (result.changes === 0) {
    return res.status(404).json({ error: "Transação não encontrada." });
  }
  await logActivity(req.userId, req.companyId, "Transação aprovada", `#${id}`);
  const row = await get(`SELECT ${TX_FIELDS} FROM transactions WHERE id = ?`, [id]);
  res.json({ transaction: row });
});

const remindLimiter = rateLimitByUser(20, 60 * 60 * 1000);

transactionsRouter.post(
  "/transactions/:id/remind",
  requireAuth,
  requireCompanyRole("sales"),
  remindLimiter,
  async (req, res) => {
    const id = Number(req.params.id);
    const tx = await get("SELECT * FROM transactions WHERE id = ? AND company_id = ?", [id, req.companyId]);
    if (!tx) return res.status(404).json({ error: "Transação não encontrada." });
    if (tx.status === "Pago") {
      return res.status(422).json({ error: "Esta transação já está paga." });
    }

    const client = await get("SELECT email FROM clients WHERE company_id = ? AND name = ? AND email != ''", [
      req.companyId,
      tx.name,
    ]);
    if (!client) {
      return res.status(422).json({ error: "Nenhum cliente com e-mail cadastrado para este nome." });
    }

    const company = await get("SELECT name FROM companies WHERE id = ?", [req.companyId]);
    const dueLabel = tx.due_date
      ? `com vencimento em ${new Date(`${tx.due_date}T00:00:00`).toLocaleDateString("pt-BR")}`
      : "em aberto";
    const valueFormatted = `R$ ${tx.value.toLocaleString("pt-BR", { minimumFractionDigits: 2 })}`;

    await sendEmail({
      to: client.email,
      subject: `Lembrete de pagamento — ${valueFormatted}`,
      html: paymentReminderEmailHtml(tx.name, company?.name || "Nexus", valueFormatted, dueLabel),
      consoleFallback: `Cobrança de ${valueFormatted} para ${tx.name} (${client.email}).`,
    });

    await logActivity(req.userId, req.companyId, "Lembrete de cobrança enviado", `#${id} → ${client.email}`);
    res.json({ ok: true });
  }
);

transactionsRouter.post("/transactions/bulk-status", requireAuth, requireCompanyRole("sales"), async (req, res) => {
  const { ids, status } = req.body ?? {};
  if (!Array.isArray(ids) || ids.length === 0 || !STATUSES.includes(status)) {
    return res.status(422).json({ error: "Informe IDs e um status válido." });
  }
  let changed = 0;
  for (const rawId of ids.slice(0, 200)) {
    const numericId = Number(rawId);
    const before =
      status === "Pago"
        ? await get("SELECT status FROM transactions WHERE id = ? AND company_id = ?", [numericId, req.companyId])
        : null;
    const result = await run("UPDATE transactions SET status = ? WHERE id = ? AND company_id = ?", [
      status,
      numericId,
      req.companyId,
    ]);
    changed += result.changes;
    if (result.changes > 0 && before && before.status !== "Pago") {
      const row = await get(`SELECT ${TX_FIELDS} FROM transactions WHERE id = ?`, [numericId]);
      triggerWebhooks(req.companyId, "transaction.paid", row);
    }
  }
  await logActivity(req.userId, req.companyId, "Status em massa", `${changed} → ${status}`);
  res.json({ changed });
});

transactionsRouter.post("/transactions/bulk-delete", requireAuth, requireCompanyRole("finance"), async (req, res) => {
  const { ids } = req.body ?? {};
  if (!Array.isArray(ids) || ids.length === 0) {
    return res.status(422).json({ error: "Informe os IDs a excluir." });
  }
  let changed = 0;
  for (const rawId of ids.slice(0, 200)) {
    const result = await run("DELETE FROM transactions WHERE id = ? AND company_id = ?", [Number(rawId), req.companyId]);
    changed += result.changes;
  }
  await logActivity(req.userId, req.companyId, "Exclusão em massa", `${changed} transações`);
  res.json({ changed });
});

transactionsRouter.delete("/transactions/:id", requireAuth, async (req, res) => {
  const id = Number(req.params.id);
  const tx = await get("SELECT created_by, attachment_path FROM transactions WHERE id = ? AND company_id = ?", [
    id,
    req.companyId,
  ]);
  if (!tx) return res.status(404).json({ error: "Transação não encontrada." });

  const canDelete = ROLE_RANK[req.companyRole] >= ROLE_RANK.finance || tx.created_by === req.userId;
  if (!canDelete) {
    return res.status(403).json({ error: "Você só pode excluir transações que criou." });
  }

  await run("DELETE FROM transactions WHERE id = ?", [id]);
  if (tx.attachment_path) {
    fs.rm(path.join(UPLOADS_DIR, path.basename(tx.attachment_path)), () => undefined);
  }
  await logActivity(req.userId, req.companyId, "Transação excluída", `#${id}`);
  res.json({ ok: true });
});

/* Comentários */

transactionsRouter.get("/transactions/:id/comments", requireAuth, async (req, res) => {
  const id = Number(req.params.id);
  const tx = await get("SELECT id FROM transactions WHERE id = ? AND company_id = ?", [id, req.companyId]);
  if (!tx) return res.status(404).json({ error: "Transação não encontrada." });

  const rows = await all(
    `SELECT tc.id, tc.body, tc.created_at, u.name AS user_name
     FROM transaction_comments tc JOIN users u ON u.id = tc.user_id
     WHERE tc.transaction_id = ? ORDER BY tc.created_at`,
    [id]
  );
  res.json({ comments: rows });
});

transactionsRouter.post("/transactions/:id/comments", requireAuth, async (req, res) => {
  const id = Number(req.params.id);
  const tx = await get("SELECT id, name, created_by FROM transactions WHERE id = ? AND company_id = ?", [
    id,
    req.companyId,
  ]);
  if (!tx) return res.status(404).json({ error: "Transação não encontrada." });

  const { body } = req.body ?? {};
  if (typeof body !== "string" || body.trim().length === 0) {
    return res.status(422).json({ error: "Escreva um comentário." });
  }
  if (body.trim().length > 1000) {
    return res.status(422).json({ error: "Comentário muito longo (máx. 1000 caracteres)." });
  }

  const commentId = await insert(
    "INSERT INTO transaction_comments (transaction_id, user_id, body, created_at) VALUES (?, ?, ?, ?) RETURNING id",
    [id, req.userId, body.trim(), new Date().toISOString()]
  );

  await logActivity(req.userId, req.companyId, "Comentário adicionado", `#${id}`);
  const row = await get(
    `SELECT tc.id, tc.body, tc.created_at, u.name AS user_name
     FROM transaction_comments tc JOIN users u ON u.id = tc.user_id WHERE tc.id = ?`,
    [commentId]
  );
  if (tx.created_by !== req.userId) {
    await notifyUsers([tx.created_by], req.companyId, {
      type: "comment",
      title: `Novo comentário em "${tx.name}" (#${id})`,
      link: "/dashboard",
    });
  }
  res.status(201).json({ comment: row });
});

/* Anexos */

transactionsRouter.post("/transactions/:id/attachment", requireAuth, upload.single("file"), async (req, res) => {
  const id = Number(req.params.id);
  const tx = await get("SELECT attachment_path FROM transactions WHERE id = ? AND company_id = ?", [
    id,
    req.companyId,
  ]);
  if (!tx) {
    if (req.file) fs.rm(req.file.path, () => undefined);
    return res.status(404).json({ error: "Transação não encontrada." });
  }
  if (!req.file) {
    return res.status(422).json({ error: "Envie um arquivo (imagem ou PDF, até 5MB)." });
  }

  if (tx.attachment_path) {
    fs.rm(path.join(UPLOADS_DIR, path.basename(tx.attachment_path)), () => undefined);
  }

  await run("UPDATE transactions SET attachment_path = ?, attachment_name = ? WHERE id = ?", [
    `/uploads/${req.file.filename}`,
    req.file.originalname,
    id,
  ]);

  await logActivity(req.userId, req.companyId, "Comprovante anexado", `#${id}`);
  const row = await get(`SELECT ${TX_FIELDS} FROM transactions WHERE id = ?`, [id]);
  res.json({ transaction: row });
});
