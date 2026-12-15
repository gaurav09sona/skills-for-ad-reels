import { Router } from "express";
import { all } from "../db/pool.js";
import { requireApiKey } from "../middleware/auth.js";

/* API pública somente leitura — para integrações externas via chave de API
   (Authorization: Bearer nx_live_...) */
export const publicApiRouter = Router();

publicApiRouter.get("/v1/transactions", requireApiKey, async (req, res) => {
  const rows = await all(
    `SELECT id, name, type, value, status, category, due_date, created_at
     FROM transactions WHERE company_id = ? ORDER BY created_at DESC LIMIT 500`,
    [req.companyId]
  );
  res.json({ transactions: rows });
});

publicApiRouter.get("/v1/clients", requireApiKey, async (req, res) => {
  const rows = await all(
    "SELECT id, name, email, phone, segment, status, created_at FROM clients WHERE company_id = ? ORDER BY created_at DESC LIMIT 500",
    [req.companyId]
  );
  res.json({ clients: rows });
});

publicApiRouter.get("/v1/products", requireApiKey, async (req, res) => {
  const rows = await all(
    "SELECT id, name, sku, price, stock, min_stock FROM products WHERE company_id = ? ORDER BY created_at DESC LIMIT 500",
    [req.companyId]
  );
  res.json({ products: rows });
});
