import { config } from "dotenv";
import path from "node:path";
import { fileURLToPath } from "node:url";

// dotenv/config carrega ".env" relativo ao cwd do processo — como os
// scripts do npm rodam a partir da raiz do projeto, isso silenciosamente
// ignorava server/.env. Resolvendo o caminho a partir deste arquivo em vez
// de confiar no cwd.
const __dirname = path.dirname(fileURLToPath(import.meta.url));
config({ path: path.join(__dirname, ".env") });

const required = ["DATABASE_URL"];
const missing = required.filter((key) => !process.env[key]);
if (missing.length > 0 && process.env.NODE_ENV !== "test") {
  console.warn(
    `[env] Variáveis ausentes: ${missing.join(", ")}. ` +
      "Configure server/.env (veja server/.env.example) ou as variáveis de ambiente da plataforma de deploy."
  );
}

/* CORS_ORIGIN aceita uma lista separada por vírgula — ex.: "https://app.vercel.app,https://meudominio.com" */
const corsOrigins = (process.env.CORS_ORIGIN ?? "")
  .split(",")
  .map((origin) => origin.trim())
  .filter(Boolean);

export const env = {
  nodeEnv: process.env.NODE_ENV ?? "development",
  port: Number(process.env.PORT ?? 3001),
  appUrl: process.env.APP_URL ?? "http://localhost:5173",
  databaseUrl: process.env.DATABASE_URL ?? "",
  jwtSecret: process.env.JWT_SECRET ?? "nexus-dev-secret-troque-em-producao",
  resendApiKey: process.env.RESEND_API_KEY ?? "",
  resendFrom: process.env.RESEND_FROM ?? "Nexus <onboarding@resend.dev>",
  corsOrigins,
  // Em produção o front-end normalmente fica em outro domínio (ex.: Vercel) —
  // cookies cross-site exigem SameSite=None + Secure. Em dev (mesma origem
  // via proxy do Vite) usamos Lax, que não precisa de HTTPS.
  crossSiteCookies: corsOrigins.length > 0,
};
