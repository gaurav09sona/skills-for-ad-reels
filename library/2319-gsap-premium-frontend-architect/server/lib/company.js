import { all, get, insert, run } from "../db/pool.js";

export const ROLE_RANK = { viewer: 0, sales: 1, finance: 2, admin: 3, owner: 4 };

export async function getMembership(companyId, userId) {
  return get(
    "SELECT * FROM company_members WHERE company_id = ? AND user_id = ? AND status = 'active'",
    [companyId, userId]
  );
}

/* Garante que o usuário tem uma empresa ativa (via membership), criando a
   primeira empresa ("Principal") se ele ainda não tiver nenhuma */
export async function ensureCompany(userId) {
  const user = await get("SELECT active_company_id FROM users WHERE id = ?", [userId]);

  let companyId = user?.active_company_id;
  if (companyId && (await getMembership(companyId, userId))) {
    return companyId;
  }

  const firstMembership = await get(
    "SELECT company_id FROM company_members WHERE user_id = ? AND status = 'active' ORDER BY id LIMIT 1",
    [userId]
  );

  const now = new Date().toISOString();

  if (firstMembership) {
    companyId = firstMembership.company_id;
  } else {
    companyId = await insert(
      "INSERT INTO companies (user_id, name, created_at) VALUES (?, ?, ?) RETURNING id",
      [userId, "Principal", now]
    );
    await run(
      "INSERT INTO company_members (company_id, user_id, role, status, created_at) VALUES (?, ?, 'owner', 'active', ?)",
      [companyId, userId, now]
    );
  }

  await run("UPDATE users SET active_company_id = ? WHERE id = ?", [companyId, userId]);
  return companyId;
}

/* Anexa convites pendentes com o e-mail do usuário assim que ele existe */
export async function attachPendingInvites(userId, email) {
  const pending = await all(
    "SELECT * FROM company_members WHERE invited_email = ? AND status = 'pending'",
    [email.toLowerCase()]
  );

  for (const invite of pending) {
    await run("UPDATE company_members SET user_id = ?, status = 'active' WHERE id = ?", [userId, invite.id]);
  }
  return pending.length;
}

/* Gera transações a partir de templates recorrentes vencidos (chamado sob demanda) */
export async function runRecurringTemplates(companyId) {
  const today = new Date();
  const day = today.getDate();
  const monthKey = `${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, "0")}`;

  const templates = await all(
    "SELECT * FROM recurring_templates WHERE company_id = ? AND active = 1",
    [companyId]
  );

  for (const template of templates) {
    const lastMonthKey = template.last_generated_at?.slice(0, 7);
    const effectiveDay = Math.min(template.day_of_month, 28);
    if (lastMonthKey === monthKey) continue;
    if (day < effectiveDay) continue;

    const createdAt = new Date(
      today.getFullYear(),
      today.getMonth(),
      effectiveDay,
      9
    ).toISOString();

    await insert(
      `INSERT INTO transactions (user_id, created_by, company_id, name, type, value, status, category, due_date, recurring_id, created_at)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?) RETURNING id`,
      [
        template.created_by,
        template.created_by,
        companyId,
        template.name,
        template.type,
        template.value,
        template.status,
        template.category,
        null,
        template.id,
        createdAt,
      ]
    );

    await run("UPDATE recurring_templates SET last_generated_at = ? WHERE id = ?", [
      today.toISOString(),
      template.id,
    ]);
  }
}
