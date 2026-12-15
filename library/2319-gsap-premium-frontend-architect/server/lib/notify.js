import { all, run } from "../db/pool.js";
import { ROLE_RANK } from "./company.js";

export async function notifyUsers(userIds, companyId, { type, title, link }) {
  const now = new Date().toISOString();
  for (const userId of userIds) {
    await run(
      "INSERT INTO notifications (company_id, user_id, type, title, link, created_at) VALUES (?, ?, ?, ?, ?, ?)",
      [companyId, userId, type, title, link ?? null, now]
    );
  }
}

/* Notifica todos os membros ativos da empresa com papel >= minRole, exceto
   quem disparou a ação (não faz sentido notificar o próprio autor) */
export async function notifyCompanyRole(companyId, minRole, excludeUserId, payload) {
  const members = await all(
    "SELECT user_id, role FROM company_members WHERE company_id = ? AND status = 'active' AND user_id IS NOT NULL",
    [companyId]
  );
  const minRank = ROLE_RANK[minRole];
  const targets = members
    .filter((m) => ROLE_RANK[m.role] >= minRank && m.user_id !== excludeUserId)
    .map((m) => m.user_id);
  await notifyUsers(targets, companyId, payload);
}
