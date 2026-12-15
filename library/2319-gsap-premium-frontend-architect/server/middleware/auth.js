import crypto from "node:crypto";
import jwt from "jsonwebtoken";
import { env } from "../env.js";
import { get, run } from "../db/pool.js";
import { ensureCompany, getMembership, ROLE_RANK } from "../lib/company.js";

export const COOKIE_NAME = "nexus_token";

export function signToken(userId, days = 7) {
  return jwt.sign({ sub: String(userId) }, env.jwtSecret, { expiresIn: `${days}d` });
}

export function setAuthCookie(res, token, days = 7) {
  res.cookie(COOKIE_NAME, token, {
    httpOnly: true,
    sameSite: env.crossSiteCookies ? "none" : "lax",
    secure: env.crossSiteCookies,
    maxAge: days * 24 * 60 * 60 * 1000,
  });
}

export async function requireAuth(req, res, next) {
  const token = req.cookies[COOKIE_NAME];
  if (!token) return res.status(401).json({ error: "Não autenticado." });
  try {
    const payload = jwt.verify(token, env.jwtSecret);
    req.userId = Number(payload.sub);
    req.companyId = await ensureCompany(req.userId);
    const membership = await getMembership(req.companyId, req.userId);
    req.companyRole = membership?.role ?? "owner";
    next();
  } catch {
    res.status(401).json({ error: "Sessão expirada. Entre novamente." });
  }
}

export function requireCompanyRole(minRole) {
  const minRank = ROLE_RANK[minRole];
  return (req, res, next) => {
    const rank = ROLE_RANK[req.companyRole] ?? 0;
    if (rank < minRank) {
      return res.status(403).json({
        error: `Seu papel (${req.companyRole}) não tem permissão para esta ação.`,
      });
    }
    next();
  };
}

export async function requireAdmin(req, res, next) {
  const user = await get("SELECT role FROM users WHERE id = ?", [req.userId]);
  if (!user || user.role !== "admin") {
    return res.status(403).json({ error: "Acesso restrito ao administrador." });
  }
  next();
}

export function hashApiKey(rawKey) {
  return crypto.createHash("sha256").update(rawKey).digest("hex");
}

/* Autenticação via chave — usada apenas pela API pública /api/v1/* */
export async function requireApiKey(req, res, next) {
  const header = req.headers.authorization ?? "";
  const rawKey = header.startsWith("Bearer ") ? header.slice(7).trim() : "";
  if (!rawKey.startsWith("nx_live_")) {
    return res.status(401).json({ error: "Informe a chave em Authorization: Bearer nx_live_..." });
  }

  const record = await get("SELECT * FROM api_keys WHERE key_hash = ?", [hashApiKey(rawKey)]);
  if (!record) {
    return res.status(401).json({ error: "Chave de API inválida ou revogada." });
  }

  await run("UPDATE api_keys SET last_used_at = ? WHERE id = ?", [new Date().toISOString(), record.id]);
  req.companyId = record.company_id;
  next();
}
