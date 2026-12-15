import { run } from "../db/pool.js";

export async function logActivity(userId, companyId, action, detail = "") {
  await run(
    "INSERT INTO activity_log (user_id, company_id, action, detail, created_at) VALUES (?, ?, ?, ?, ?)",
    [userId, companyId ?? null, action, detail, new Date().toISOString()]
  );
}
