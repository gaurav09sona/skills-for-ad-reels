import bcrypt from "bcryptjs";
import { get, insert, run } from "../db/pool.js";
import { ensureCompany } from "./company.js";
import { seedClients, seedDeals, seedProducts, seedTransactions } from "../db/seed.js";

export const ADMIN_EMAIL = "cvdinizramos@gmail.com";

/* Garante a conta de administrador na primeira inicialização, com dados de
   exemplo — idempotente, roda toda vez que o servidor sobe */
export async function ensureAdmin() {
  const existing = await get("SELECT id, role FROM users WHERE email = ?", [ADMIN_EMAIL]);

  if (existing) {
    if (existing.role !== "admin") {
      await run("UPDATE users SET role = 'admin' WHERE id = ?", [existing.id]);
    }
    return;
  }

  const hash = bcrypt.hashSync("Admin@123", 10);
  const adminId = await insert(
    "INSERT INTO users (name, email, password_hash, company, role, created_at) VALUES (?, ?, ?, ?, 'admin', ?) RETURNING id",
    ["Administrador", ADMIN_EMAIL, hash, "Nexus", new Date().toISOString()]
  );

  const companyId = await ensureCompany(adminId);
  await seedTransactions(adminId, companyId);
  await seedClients(adminId, companyId);
  await seedProducts(adminId, companyId);
  await seedDeals(adminId, companyId);
  console.log(`Conta admin criada: ${ADMIN_EMAIL}`);
}
