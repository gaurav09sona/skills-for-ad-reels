import { Router } from "express";
import { all, get, insert, run } from "../db/pool.js";
import { requireAuth, requireCompanyRole } from "../middleware/auth.js";
import { logActivity } from "../lib/activity.js";

function validateProduct(body) {
  const errors = {};
  const { name, sku, price, stock, min_stock: minStock } = body ?? {};

  if (typeof name !== "string" || name.trim().length < 2) {
    errors.name = "Informe o nome do produto.";
  }
  const numericPrice = Number(price);
  if (!Number.isFinite(numericPrice) || numericPrice < 0) {
    errors.price = "Informe um preço válido.";
  }
  const numericStock = Number(stock);
  if (!Number.isInteger(numericStock) || numericStock < 0) {
    errors.stock = "Estoque deve ser um número inteiro ≥ 0.";
  }
  const numericMin = Number(minStock ?? 0);
  if (!Number.isInteger(numericMin) || numericMin < 0) {
    errors.min_stock = "Mínimo deve ser um número inteiro ≥ 0.";
  }

  return {
    errors,
    data: {
      name: typeof name === "string" ? name.trim() : "",
      sku: typeof sku === "string" ? sku.trim() : "",
      price: numericPrice,
      stock: numericStock,
      min_stock: numericMin,
    },
  };
}

export const productsRouter = Router();

productsRouter.get("/products", requireAuth, async (req, res) => {
  const rows = await all(
    "SELECT id, name, sku, price, stock, min_stock, created_at FROM products WHERE company_id = ? ORDER BY created_at DESC",
    [req.companyId]
  );
  res.json({ products: rows });
});

productsRouter.post("/products", requireAuth, requireCompanyRole("finance"), async (req, res) => {
  const { errors, data } = validateProduct(req.body);
  if (Object.keys(errors).length > 0) {
    return res.status(422).json({ errors });
  }

  const id = await insert(
    `INSERT INTO products (user_id, created_by, company_id, name, sku, price, stock, min_stock, created_at)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?) RETURNING id`,
    [req.userId, req.userId, req.companyId, data.name, data.sku, data.price, data.stock, data.min_stock, new Date().toISOString()]
  );

  await logActivity(req.userId, req.companyId, "Produto cadastrado", data.name);
  const row = await get("SELECT id, name, sku, price, stock, min_stock, created_at FROM products WHERE id = ?", [id]);
  res.status(201).json({ product: row });
});

productsRouter.patch("/products/:id", requireAuth, requireCompanyRole("finance"), async (req, res) => {
  const id = Number(req.params.id);
  const { errors, data } = validateProduct(req.body);
  if (Object.keys(errors).length > 0) {
    return res.status(422).json({ errors });
  }

  const result = await run(
    `UPDATE products SET name = ?, sku = ?, price = ?, stock = ?, min_stock = ?
     WHERE id = ? AND company_id = ?`,
    [data.name, data.sku, data.price, data.stock, data.min_stock, id, req.companyId]
  );

  if (result.changes === 0) {
    return res.status(404).json({ error: "Produto não encontrado." });
  }

  await logActivity(req.userId, req.companyId, "Produto atualizado", data.name);
  const row = await get("SELECT id, name, sku, price, stock, min_stock, created_at FROM products WHERE id = ?", [id]);
  res.json({ product: row });
});

productsRouter.delete("/products/:id", requireAuth, requireCompanyRole("finance"), async (req, res) => {
  const id = Number(req.params.id);
  const result = await run("DELETE FROM products WHERE id = ? AND company_id = ?", [id, req.companyId]);

  if (result.changes === 0) {
    return res.status(404).json({ error: "Produto não encontrado." });
  }
  await logActivity(req.userId, req.companyId, "Produto excluído", `#${id}`);
  res.json({ ok: true });
});
