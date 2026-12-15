import express from "express";
import cookieParser from "cookie-parser";
import cors from "cors";
import multer from "multer";
import { env } from "./env.js";
import { runMigrations } from "./db/migrate.js";
import { ensureAdmin } from "./lib/bootstrap.js";
import { UPLOADS_DIR } from "./middleware/upload.js";
import { authRouter } from "./routes/auth.routes.js";
import { companiesRouter } from "./routes/companies.routes.js";
import { transactionsRouter } from "./routes/transactions.routes.js";
import { clientsRouter } from "./routes/clients.routes.js";
import { dealsRouter } from "./routes/deals.routes.js";
import { productsRouter } from "./routes/products.routes.js";
import { recurringRouter } from "./routes/recurring.routes.js";
import { budgetsRouter } from "./routes/budgets.routes.js";
import { activityRouter } from "./routes/activity.routes.js";
import { adminRouter } from "./routes/admin.routes.js";
import { notificationsRouter } from "./routes/notifications.routes.js";
import { publicApiRouter } from "./routes/public.routes.js";

const app = express();

/* Em produção o front-end normalmente fica em outro domínio (ex.: Vercel),
   então CORS + cookies cross-site (veja setAuthCookie) são necessários.
   Em dev, o proxy do Vite deixa tudo na mesma origem — CORS nem entra em cena. */
if (env.corsOrigins.length > 0) {
  app.use(
    cors({
      origin: (origin, callback) => {
        if (!origin || env.corsOrigins.includes(origin)) return callback(null, true);
        callback(new Error("Origem não permitida pelo CORS"));
      },
      credentials: true,
    })
  );
}

app.use(express.json({ limit: "2mb" }));
app.use(cookieParser());
app.use("/uploads", express.static(UPLOADS_DIR));

app.use("/api", authRouter);
app.use("/api", companiesRouter);
app.use("/api", transactionsRouter);
app.use("/api", clientsRouter);
app.use("/api", dealsRouter);
app.use("/api", productsRouter);
app.use("/api", recurringRouter);
app.use("/api", budgetsRouter);
app.use("/api", activityRouter);
app.use("/api", adminRouter);
app.use("/api", notificationsRouter);
app.use("/api", publicApiRouter);

app.use((err, req, res, next) => {
  if (err instanceof multer.MulterError || err?.message?.includes("Formato não permitido")) {
    return res.status(422).json({ error: err.message });
  }
  next(err);
});

async function start() {
  await runMigrations();
  await ensureAdmin();
  app.listen(env.port, () => {
    console.log(`API Nexus rodando em http://localhost:${env.port}`);
  });
}

start().catch((err) => {
  console.error("Falha ao iniciar o servidor:", err);
  process.exit(1);
});
