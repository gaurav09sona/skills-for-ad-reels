import { Router } from "express";
import { all, get, run } from "../db/pool.js";
import { requireAuth } from "../middleware/auth.js";

export const notificationsRouter = Router();

notificationsRouter.get("/notifications", requireAuth, async (req, res) => {
  const rows = await all(
    "SELECT id, type, title, link, read_at, created_at FROM notifications WHERE user_id = ? ORDER BY created_at DESC LIMIT 30",
    [req.userId]
  );
  const unread = (
    await get("SELECT COUNT(*) AS n FROM notifications WHERE user_id = ? AND read_at IS NULL", [req.userId])
  ).n;
  res.json({ notifications: rows, unread });
});

notificationsRouter.post("/notifications/:id/read", requireAuth, async (req, res) => {
  const result = await run("UPDATE notifications SET read_at = ? WHERE id = ? AND user_id = ? AND read_at IS NULL", [
    new Date().toISOString(),
    Number(req.params.id),
    req.userId,
  ]);
  if (result.changes === 0) {
    return res.status(404).json({ error: "Notificação não encontrada." });
  }
  res.json({ ok: true });
});

notificationsRouter.post("/notifications/read-all", requireAuth, async (req, res) => {
  await run("UPDATE notifications SET read_at = ? WHERE user_id = ? AND read_at IS NULL", [
    new Date().toISOString(),
    req.userId,
  ]);
  res.json({ ok: true });
});
