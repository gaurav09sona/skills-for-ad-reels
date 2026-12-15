import { Router } from "express";
import bcrypt from "bcryptjs";
import jwt from "jsonwebtoken";
import crypto from "node:crypto";
import { TOTP, Secret } from "otpauth";
import QRCode from "qrcode";
import { env } from "../env.js";
import { get, insert, run } from "../db/pool.js";
import { requireAuth, signToken, setAuthCookie, COOKIE_NAME } from "../middleware/auth.js";
import { rateLimit, rateLimitByUser } from "../middleware/rateLimit.js";
import { ensureCompany, attachPendingInvites } from "../lib/company.js";
import { logActivity } from "../lib/activity.js";
import { sendEmail, verificationEmailHtml, passwordResetEmailHtml } from "../lib/email.js";
import { seedClients, seedDeals, seedProducts, seedTransactions } from "../db/seed.js";
import { EMAIL_REGEX } from "../lib/validate.js";

function publicUser(row) {
  return {
    id: row.id,
    name: row.name,
    email: row.email,
    company: row.company,
    role: row.role ?? "user",
    monthly_goal: row.monthly_goal ?? 0,
    is_demo: Boolean(row.is_demo),
    totp_enabled: Boolean(row.totp_enabled),
    email_digest: Boolean(row.email_digest),
    email_verified: Boolean(row.email_verified),
  };
}

function generateVerificationCode() {
  return String(crypto.randomInt(0, 1_000_000)).padStart(6, "0");
}

async function issueVerificationCode(userId, email, name) {
  const code = generateVerificationCode();
  const expires = new Date(Date.now() + 15 * 60 * 1000).toISOString();
  await run("DELETE FROM email_verifications WHERE user_id = ?", [userId]);
  await insert(
    "INSERT INTO email_verifications (user_id, code, expires_at, created_at) VALUES (?, ?, ?, ?) RETURNING id",
    [userId, code, expires, new Date().toISOString()]
  );

  await sendEmail({
    to: email,
    subject: `${code} é o seu código de verificação — Nexus`,
    html: verificationEmailHtml(name, code),
    consoleFallback: `Código: ${code} (válido por 15 minutos)\n  Confirme em: ${env.appUrl}/validation`,
  });
}

const loginLimiter = rateLimit(8, 15 * 60 * 1000);
const registerLimiter = rateLimit(12, 60 * 60 * 1000);
const forgotLimiter = rateLimit(5, 60 * 60 * 1000);
const verifyEmailLimiter = rateLimitByUser(8, 15 * 60 * 1000);

export const authRouter = Router();

authRouter.post("/auth/register", registerLimiter, async (req, res) => {
  const { name, email, password, company } = req.body ?? {};
  const errors = {};

  if (typeof name !== "string" || name.trim().length < 2) {
    errors.name = "Informe seu nome completo.";
  }
  if (typeof email !== "string" || !EMAIL_REGEX.test(email.trim())) {
    errors.email = "Informe um e-mail válido.";
  }
  if (typeof password !== "string" || password.length < 8) {
    errors.password = "A senha precisa de pelo menos 8 caracteres.";
  } else if (!/[a-zA-Z]/.test(password) || !/\d/.test(password)) {
    errors.password = "Use letras e números na senha.";
  }

  if (Object.keys(errors).length > 0) {
    return res.status(422).json({ errors });
  }

  const normalizedEmail = email.trim().toLowerCase();
  const existing = await get("SELECT id FROM users WHERE email = ?", [normalizedEmail]);
  if (existing) {
    return res.status(409).json({ errors: { email: "Este e-mail já está cadastrado." } });
  }

  const hash = await bcrypt.hash(password, 10);
  const userId = await insert(
    "INSERT INTO users (name, email, password_hash, company, email_verified, created_at) VALUES (?, ?, ?, ?, 0, ?) RETURNING id",
    [name.trim(), normalizedEmail, hash, (company ?? "").trim(), new Date().toISOString()]
  );

  // Contas novas começam zeradas — o usuário constrói os próprios dados
  const acceptedInvites = await attachPendingInvites(userId, normalizedEmail);
  const companyId = await ensureCompany(userId);
  await logActivity(userId, companyId, "Conta criada", normalizedEmail);
  if (acceptedInvites > 0) {
    await logActivity(userId, companyId, "Convites aceitos automaticamente", String(acceptedInvites));
  }

  setAuthCookie(res, signToken(userId));
  issueVerificationCode(userId, normalizedEmail, name.trim()).catch((err) =>
    console.warn("Falha ao enviar código de verificação:", err)
  );
  const user = await get("SELECT * FROM users WHERE id = ?", [userId]);
  res.status(201).json({ user: publicUser(user) });
});

/* Verificação de e-mail por código de 6 dígitos */

authRouter.post("/auth/verify-email/send", requireAuth, verifyEmailLimiter, async (req, res) => {
  const user = await get("SELECT * FROM users WHERE id = ?", [req.userId]);
  if (user.email_verified) {
    return res.json({ ok: true, already_verified: true });
  }
  await issueVerificationCode(user.id, user.email, user.name);
  res.json({ ok: true });
});

authRouter.post("/auth/verify-email/confirm", requireAuth, verifyEmailLimiter, async (req, res) => {
  const { code } = req.body ?? {};
  const user = await get("SELECT * FROM users WHERE id = ?", [req.userId]);
  if (user.email_verified) {
    return res.json({ user: publicUser(user) });
  }
  if (typeof code !== "string" || !/^\d{6}$/.test(code.trim())) {
    return res.status(422).json({ error: "Informe os 6 dígitos do código." });
  }

  const verification = await get(
    "SELECT * FROM email_verifications WHERE user_id = ? ORDER BY created_at DESC LIMIT 1",
    [req.userId]
  );

  if (!verification || new Date(verification.expires_at) < new Date()) {
    return res.status(422).json({ error: "Código expirado. Solicite um novo." });
  }
  if (verification.attempts >= 5) {
    return res.status(422).json({ error: "Muitas tentativas. Solicite um novo código." });
  }
  if (verification.code !== code.trim()) {
    await run("UPDATE email_verifications SET attempts = attempts + 1 WHERE id = ?", [verification.id]);
    const remaining = Math.max(0, 4 - verification.attempts);
    return res.status(422).json({ error: `Código incorreto. ${remaining} tentativa(s) restante(s).` });
  }

  await run("UPDATE users SET email_verified = 1 WHERE id = ?", [req.userId]);
  await run("DELETE FROM email_verifications WHERE user_id = ?", [req.userId]);
  await logActivity(req.userId, req.companyId, "E-mail verificado");
  const updated = await get("SELECT * FROM users WHERE id = ?", [req.userId]);
  res.json({ user: publicUser(updated) });
});

authRouter.post("/auth/login", loginLimiter, async (req, res) => {
  const { email, password, remember } = req.body ?? {};

  if (typeof email !== "string" || typeof password !== "string" || !email || !password) {
    return res.status(422).json({ error: "Informe e-mail e senha." });
  }

  const user = await get("SELECT * FROM users WHERE email = ?", [email.trim().toLowerCase()]);

  const valid = user && (await bcrypt.compare(password, user.password_hash));
  if (!valid) {
    return res.status(401).json({ error: "E-mail ou senha incorretos." });
  }

  const days = remember ? 30 : 7;

  if (user.totp_enabled) {
    const challenge = jwt.sign({ pending2fa: user.id, days }, env.jwtSecret, { expiresIn: "5m" });
    return res.json({ requires_2fa: true, challenge });
  }

  setAuthCookie(res, signToken(user.id, days), days);
  await logActivity(user.id, user.active_company_id, "Login", remember ? "sessão de 30 dias" : "sessão de 7 dias");
  res.json({ user: publicUser(user) });
});

authRouter.post("/auth/2fa/verify", loginLimiter, async (req, res) => {
  const { challenge, code } = req.body ?? {};
  if (typeof challenge !== "string" || typeof code !== "string") {
    return res.status(422).json({ error: "Informe o código de verificação." });
  }

  let payload;
  try {
    payload = jwt.verify(challenge, env.jwtSecret);
  } catch {
    return res.status(401).json({ error: "Sessão de login expirada. Entre novamente." });
  }
  if (!payload.pending2fa) {
    return res.status(401).json({ error: "Desafio inválido." });
  }

  const user = await get("SELECT * FROM users WHERE id = ?", [payload.pending2fa]);
  if (!user || !user.totp_secret) {
    return res.status(401).json({ error: "Usuário não encontrado." });
  }

  const totp = new TOTP({ issuer: "Nexus", label: user.email, secret: Secret.fromBase32(user.totp_secret) });
  const delta = totp.validate({ token: code.trim(), window: 1 });
  if (delta === null) {
    return res.status(401).json({ error: "Código incorreto." });
  }

  const days = payload.days ?? 7;
  setAuthCookie(res, signToken(user.id, days), days);
  await logActivity(user.id, user.active_company_id, "Login com 2FA");
  res.json({ user: publicUser(user) });
});

/* Conta demo: criada na hora, com dados de exemplo */
authRouter.post("/auth/demo", async (req, res) => {
  const suffix = crypto.randomBytes(4).toString("hex");
  const email = `demo-${suffix}@nexus.demo`;
  const hash = bcrypt.hashSync(crypto.randomBytes(12).toString("hex"), 8);

  const userId = await insert(
    "INSERT INTO users (name, email, password_hash, company, is_demo, monthly_goal, created_at) VALUES (?, ?, ?, ?, 1, 500000, ?) RETURNING id",
    ["Visitante", email, hash, "Empresa Demo", new Date().toISOString()]
  );

  const companyId = await ensureCompany(userId);
  await seedTransactions(userId, companyId);
  await seedClients(userId, companyId);
  await seedProducts(userId, companyId);
  await seedDeals(userId, companyId);
  await logActivity(userId, companyId, "Conta demo criada", email);

  setAuthCookie(res, signToken(userId, 1), 1);
  const user = await get("SELECT * FROM users WHERE id = ?", [userId]);
  res.status(201).json({ user: publicUser(user) });
});

authRouter.post("/auth/logout", (req, res) => {
  res.clearCookie(COOKIE_NAME);
  res.json({ ok: true });
});

authRouter.get("/auth/me", requireAuth, async (req, res) => {
  const user = await get("SELECT * FROM users WHERE id = ?", [req.userId]);
  if (!user) return res.status(401).json({ error: "Usuário não encontrado." });
  res.json({ user: publicUser(user) });
});

authRouter.patch("/auth/me", requireAuth, async (req, res) => {
  const { name, company, monthly_goal: monthlyGoal, email_digest: emailDigest } = req.body ?? {};
  if (typeof name !== "string" || name.trim().length < 2) {
    return res.status(422).json({ errors: { name: "Informe um nome válido." } });
  }
  const goal = Number(monthlyGoal ?? 0);
  if (!Number.isFinite(goal) || goal < 0) {
    return res.status(422).json({ errors: { monthly_goal: "Informe uma meta válida (ou 0 para desativar)." } });
  }
  await run("UPDATE users SET name = ?, company = ?, monthly_goal = ?, email_digest = ? WHERE id = ?", [
    name.trim(),
    typeof company === "string" ? company.trim() : "",
    goal,
    emailDigest ? 1 : 0,
    req.userId,
  ]);
  await logActivity(req.userId, req.companyId, "Perfil atualizado");
  const user = await get("SELECT * FROM users WHERE id = ?", [req.userId]);
  res.json({ user: publicUser(user) });
});

/* Recuperação de senha (o "e-mail" é registrado no console do servidor sem RESEND_API_KEY) */

authRouter.post("/auth/forgot", forgotLimiter, async (req, res) => {
  const { email } = req.body ?? {};
  if (typeof email !== "string" || !EMAIL_REGEX.test(email.trim())) {
    return res.status(422).json({ error: "Informe um e-mail válido." });
  }

  const user = await get("SELECT id, name, email, active_company_id FROM users WHERE email = ?", [
    email.trim().toLowerCase(),
  ]);

  if (user) {
    const token = crypto.randomBytes(24).toString("hex");
    const expires = new Date(Date.now() + 60 * 60 * 1000).toISOString();
    await run("DELETE FROM password_resets WHERE user_id = ?", [user.id]);
    await run("INSERT INTO password_resets (token, user_id, expires_at) VALUES (?, ?, ?)", [
      token,
      user.id,
      expires,
    ]);
    const link = `${env.appUrl}/redefinir?token=${token}`;
    sendEmail({
      to: user.email,
      subject: "Redefina sua senha — Nexus",
      html: passwordResetEmailHtml(user.name, link),
      consoleFallback: `Link: ${link}\n  (válido por 1 hora)`,
    }).catch((err) => console.warn("Falha ao enviar e-mail de recuperação:", err));
    await logActivity(user.id, user.active_company_id, "Recuperação de senha solicitada");
  }

  // Resposta idêntica com ou sem conta — não revela e-mails cadastrados
  res.json({ ok: true });
});

authRouter.post("/auth/reset", async (req, res) => {
  const { token, password } = req.body ?? {};
  if (typeof token !== "string" || !token) {
    return res.status(422).json({ error: "Token inválido." });
  }
  if (
    typeof password !== "string" ||
    password.length < 8 ||
    !/[a-zA-Z]/.test(password) ||
    !/\d/.test(password)
  ) {
    return res.status(422).json({ error: "A nova senha precisa de 8+ caracteres com letras e números." });
  }

  const reset = await get("SELECT * FROM password_resets WHERE token = ?", [token]);
  if (!reset || new Date(reset.expires_at) < new Date()) {
    return res.status(422).json({ error: "Link expirado ou inválido. Solicite outro." });
  }

  const hash = await bcrypt.hash(password, 10);
  await run("UPDATE users SET password_hash = ? WHERE id = ?", [hash, reset.user_id]);
  await run("DELETE FROM password_resets WHERE token = ?", [token]);
  await logActivity(reset.user_id, null, "Senha redefinida");
  res.json({ ok: true });
});

/* Autenticação de dois fatores (TOTP) */

authRouter.post("/auth/2fa/setup", requireAuth, async (req, res) => {
  const user = await get("SELECT * FROM users WHERE id = ?", [req.userId]);
  const secret = new Secret({ size: 20 });
  const totp = new TOTP({ issuer: "Nexus", label: user.email, secret });

  // Guardado como "pendente" até a confirmação com um código válido
  await run("UPDATE users SET totp_secret = ? WHERE id = ?", [secret.base32, req.userId]);

  const qrDataUrl = await QRCode.toDataURL(totp.toString());
  res.json({ secret: secret.base32, qr: qrDataUrl, otpauth_url: totp.toString() });
});

authRouter.post("/auth/2fa/confirm", requireAuth, async (req, res) => {
  const { code } = req.body ?? {};
  const user = await get("SELECT * FROM users WHERE id = ?", [req.userId]);
  if (!user.totp_secret) {
    return res.status(422).json({ error: "Inicie a configuração do 2FA primeiro." });
  }

  const totp = new TOTP({ issuer: "Nexus", label: user.email, secret: Secret.fromBase32(user.totp_secret) });
  const delta = totp.validate({ token: String(code ?? "").trim(), window: 1 });
  if (delta === null) {
    return res.status(422).json({ error: "Código incorreto. Confira o app autenticador." });
  }

  await run("UPDATE users SET totp_enabled = 1 WHERE id = ?", [req.userId]);
  await logActivity(req.userId, req.companyId, "2FA ativado");
  res.json({ ok: true });
});

authRouter.post("/auth/2fa/disable", requireAuth, async (req, res) => {
  const { code } = req.body ?? {};
  const user = await get("SELECT * FROM users WHERE id = ?", [req.userId]);
  if (!user.totp_enabled) return res.json({ ok: true });

  const totp = new TOTP({ issuer: "Nexus", label: user.email, secret: Secret.fromBase32(user.totp_secret) });
  const delta = totp.validate({ token: String(code ?? "").trim(), window: 1 });
  if (delta === null) {
    return res.status(422).json({ error: "Código incorreto." });
  }

  await run("UPDATE users SET totp_enabled = 0, totp_secret = NULL WHERE id = ?", [req.userId]);
  await logActivity(req.userId, req.companyId, "2FA desativado");
  res.json({ ok: true });
});
