import { Router } from "express";
import { all } from "../db/pool.js";
import { requireAuth } from "../middleware/auth.js";

export const activityRouter = Router();

activityRouter.get("/activity", requireAuth, async (req, res) => {
  const rows = await all(
    `SELECT a.id, a.action, a.detail, a.created_at, u.name AS user_name
     FROM activity_log a JOIN users u ON u.id = a.user_id
     WHERE a.company_id = ? OR (a.company_id IS NULL AND a.user_id = ?)
     ORDER BY a.created_at DESC LIMIT 150`,
    [req.companyId, req.userId]
  );
  res.json({ activity: rows });
});
