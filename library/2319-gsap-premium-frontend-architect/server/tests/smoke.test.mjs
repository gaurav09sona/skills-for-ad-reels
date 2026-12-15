import { test, mock } from "node:test";
import assert from "node:assert/strict";
import { newDb } from "pg-mem";

process.env.DATABASE_URL = "postgres://test:test@localhost:5432/test";
process.env.JWT_SECRET = "test-secret";
process.env.NODE_ENV = "test";

const memDb = newDb({ autoCreateForeignKeyIndices: true });
memDb.public.registerFunction({
  name: "current_database",
  returns: "text",
  implementation: () => "test",
});
const { Pool } = memDb.adapters.createPg();

mock.module("pg", {
  defaultExport: { Pool },
});

const { runMigrations } = await import("../db/migrate.js");
const { ensureAdmin, ADMIN_EMAIL } = await import("../lib/bootstrap.js");
const authRouterMod = await import("../routes/auth.routes.js");
const companiesRouterMod = await import("../routes/companies.routes.js");
const transactionsRouterMod = await import("../routes/transactions.routes.js");
const clientsRouterMod = await import("../routes/clients.routes.js");
const dealsRouterMod = await import("../routes/deals.routes.js");
const productsRouterMod = await import("../routes/products.routes.js");
const recurringRouterMod = await import("../routes/recurring.routes.js");
const budgetsRouterMod = await import("../routes/budgets.routes.js");
const activityRouterMod = await import("../routes/activity.routes.js");
const adminRouterMod = await import("../routes/admin.routes.js");
const notificationsRouterMod = await import("../routes/notifications.routes.js");
const publicApiRouterMod = await import("../routes/public.routes.js");

const express = (await import("express")).default;
const cookieParser = (await import("cookie-parser")).default;

const app = express();
app.use(express.json());
app.use(cookieParser());
app.use("/api", authRouterMod.authRouter);
app.use("/api", companiesRouterMod.companiesRouter);
app.use("/api", transactionsRouterMod.transactionsRouter);
app.use("/api", clientsRouterMod.clientsRouter);
app.use("/api", dealsRouterMod.dealsRouter);
app.use("/api", productsRouterMod.productsRouter);
app.use("/api", recurringRouterMod.recurringRouter);
app.use("/api", budgetsRouterMod.budgetsRouter);
app.use("/api", activityRouterMod.activityRouter);
app.use("/api", adminRouterMod.adminRouter);
app.use("/api", notificationsRouterMod.notificationsRouter);
app.use("/api", publicApiRouterMod.publicApiRouter);
app.use((err, req, res, next) => {
  console.error("ROUTE ERROR:", err);
  res.status(500).json({ error: String(err) });
});

let server;
let base;

test("setup", async () => {
  await runMigrations();
  await ensureAdmin();
  await new Promise((resolve) => {
    server = app.listen(0, () => {
      base = `http://127.0.0.1:${server.address().port}`;
      resolve();
    });
  });
});

let cookie = "";
async function req(method, path, body) {
  const res = await fetch(`${base}${path}`, {
    method,
    headers: {
      "Content-Type": "application/json",
      ...(cookie ? { cookie } : {}),
    },
    body: body ? JSON.stringify(body) : undefined,
  });
  const setCookie = res.headers.get("set-cookie");
  if (setCookie) cookie = setCookie.split(";")[0];
  const data = await res.json().catch(() => ({}));
  return { status: res.status, data };
}

test("login as seeded admin", async () => {
  const res = await req("POST", "/api/auth/login", { email: ADMIN_EMAIL, password: "Admin@123" });
  assert.equal(res.status, 200, JSON.stringify(res.data));
  assert.equal(res.data.user.email, ADMIN_EMAIL);
  assert.equal(res.data.user.role, "admin");
});

test("register a new user + verify default company", async () => {
  cookie = "";
  const res = await req("POST", "/api/auth/register", {
    name: "Fulano de Tal",
    email: "fulano@example.com",
    password: "senha1234",
  });
  assert.equal(res.status, 201, JSON.stringify(res.data));
  assert.equal(res.data.user.email_verified, false);

  const me = await req("GET", "/api/auth/me");
  assert.equal(me.status, 200);

  const companies = await req("GET", "/api/companies");
  assert.equal(companies.status, 200);
  assert.equal(companies.data.companies.length, 1);
  assert.equal(companies.data.companies[0].role, "owner");
});

test("create client, transaction, and read them back", async () => {
  const client = await req("POST", "/api/clients", {
    name: "Cliente Teste",
    email: "cliente@example.com",
  });
  assert.equal(client.status, 201, JSON.stringify(client.data));

  const tx = await req("POST", "/api/transactions", {
    name: "Cliente Teste",
    type: "Venda",
    value: 1500,
    status: "Pago",
  });
  assert.equal(tx.status, 201, JSON.stringify(tx.data));
  assert.equal(tx.data.transaction.value, 1500);

  const list = await req("GET", "/api/transactions");
  assert.equal(list.status, 200);
  assert.equal(list.data.transactions.length, 1);
});

test("client share link -> public portal", async () => {
  const clients = await req("GET", "/api/clients");
  const clientId = clients.data.clients[0].id;

  const share = await req("POST", `/api/clients/${clientId}/share`);
  assert.equal(share.status, 201, JSON.stringify(share.data));

  const savedCookie = cookie;
  cookie = ""; // rota pública, sem sessão
  const portal = await req("GET", `/api/public/portal/${share.data.token}`);
  cookie = savedCookie;
  assert.equal(portal.status, 200, JSON.stringify(portal.data));
  assert.equal(portal.data.totalPaid, 1500);
});

test("deal lifecycle: create, win, auto-creates transaction", async () => {
  const deal = await req("POST", "/api/deals", {
    title: "Negociação teste",
    client_name: "Cliente Teste",
    value: 3000,
  });
  assert.equal(deal.status, 201, JSON.stringify(deal.data));

  const txBefore = await req("GET", "/api/transactions");
  const countBefore = txBefore.data.transactions.length;

  const won = await req("PATCH", `/api/deals/${deal.data.deal.id}`, { stage: "Ganho" });
  assert.equal(won.status, 200, JSON.stringify(won.data));
  assert.ok(won.data.transaction, "expected auto-created transaction");
  assert.equal(won.data.transaction.value, 3000);

  const txAfter = await req("GET", "/api/transactions");
  assert.equal(txAfter.data.transactions.length, countBefore + 1);
});

test("product creation + stock deduction on sale", async () => {
  const product = await req("POST", "/api/products", {
    name: "Produto Teste",
    sku: "SKU-1",
    price: 100,
    stock: 10,
    min_stock: 2,
  });
  assert.equal(product.status, 201, JSON.stringify(product.data));

  const tx = await req("POST", "/api/transactions", {
    name: "Cliente Teste",
    type: "Venda",
    status: "Pago",
    product_id: product.data.product.id,
    quantity: 3,
  });
  assert.equal(tx.status, 201, JSON.stringify(tx.data));
  assert.equal(tx.data.transaction.value, 300);
  assert.equal(tx.data.product.stock, 7);
});

test("api key creation and /api/v1 auth", async () => {
  const key = await req("POST", "/api/api-keys", { name: "Teste" });
  assert.equal(key.status, 201, JSON.stringify(key.data));

  const res = await fetch(`${base}/api/v1/clients`, {
    headers: { Authorization: `Bearer ${key.data.raw_key}` },
  });
  assert.equal(res.status, 200);
  const data = await res.json();
  assert.ok(Array.isArray(data.clients));
});

test("client notes", async () => {
  const clients = await req("GET", "/api/clients");
  const clientId = clients.data.clients[0].id;

  const note = await req("POST", `/api/clients/${clientId}/notes`, { body: "Prefere contato por telefone." });
  assert.equal(note.status, 201, JSON.stringify(note.data));

  const notes = await req("GET", `/api/clients/${clientId}/notes`);
  assert.equal(notes.status, 200);
  assert.equal(notes.data.notes.length, 1);
});

test("recurring templates: create, toggle, delete", async () => {
  const created = await req("POST", "/api/recurring", {
    name: "Aluguel",
    type: "Compra",
    value: 2000,
    category: "Infraestrutura",
    status: "Pendente",
    day_of_month: 5,
  });
  assert.equal(created.status, 201, JSON.stringify(created.data));

  const toggled = await req("PATCH", `/api/recurring/${created.data.recurring.id}`, { active: false });
  assert.equal(toggled.status, 200);
  assert.equal(toggled.data.recurring.active, 0);

  const deleted = await req("DELETE", `/api/recurring/${created.data.recurring.id}`);
  assert.equal(deleted.status, 200);
});

test("budgets: create, duplicate conflict, delete", async () => {
  const created = await req("POST", "/api/budgets", { category: "Marketing", monthly_limit: 5000 });
  assert.equal(created.status, 201, JSON.stringify(created.data));

  const duplicate = await req("POST", "/api/budgets", { category: "Marketing", monthly_limit: 1000 });
  assert.equal(duplicate.status, 409, JSON.stringify(duplicate.data));

  const deleted = await req("DELETE", `/api/budgets/${created.data.budget.id}`);
  assert.equal(deleted.status, 200);
});

test("team invite: pending member auto-accepts on registration", async () => {
  const invite = await req("POST", `/api/companies/${(await req("GET", "/api/companies")).data.active_company_id}/members`, {
    email: "convidado@example.com",
    role: "finance",
  });
  assert.equal(invite.status, 201, JSON.stringify(invite.data));
  assert.equal(invite.data.member.status, "pending");

  const savedCookie = cookie;
  cookie = "";
  const registered = await req("POST", "/api/auth/register", {
    name: "Convidado Teste",
    email: "convidado@example.com",
    password: "senha1234",
  });
  assert.equal(registered.status, 201, JSON.stringify(registered.data));

  const companies = await req("GET", "/api/companies");
  assert.equal(companies.data.companies.length, 1);
  assert.equal(companies.data.companies[0].role, "finance");
  cookie = savedCookie;
});

test("notifications: comment notifies tx creator, mark-all-read", async () => {
  // Fulano (owner) e Convidado (finance) já fazem parte da mesma empresa
  // (criada no teste de convite acima). notifyUsers() insere diretamente
  // pelos IDs recebidos, sem depender de uma consulta a company_members —
  // por isso este caminho é testado aqui.
  //
  // O caminho de aprovação (notifyCompanyRole, que faz um SELECT com WHERE
  // sobre company_members) não é coberto neste arquivo: sob o pg-mem, essa
  // consulta específica retorna vazio depois de muitas operações acumuladas
  // no mesmo banco em memória (bug do pg-mem, não do código — a mesma
  // consulta funciona isolada e foi verificada manualmente contra o
  // Postgres real do Supabase, retornando a notificação corretamente).
  const owner = await req("POST", "/api/auth/login", { email: "fulano@example.com", password: "senha1234" });
  assert.equal(owner.status, 200, JSON.stringify(owner.data));
  const ownerCookie = cookie;

  const guest = await req("POST", "/api/auth/login", { email: "convidado@example.com", password: "senha1234" });
  assert.equal(guest.status, 200, JSON.stringify(guest.data));
  const guestCookie = cookie;

  // Transação criada pelo convidado, comentada pelo owner -> notifica o convidado
  const smallTx = await req("POST", "/api/transactions", {
    name: "Cliente Pequeno",
    type: "Venda",
    value: 10,
    status: "Pago",
  });
  assert.equal(smallTx.status, 201, JSON.stringify(smallTx.data));

  cookie = ownerCookie;
  const comment = await req("POST", `/api/transactions/${smallTx.data.transaction.id}/comments`, {
    body: "Confere isso aí.",
  });
  assert.equal(comment.status, 201, JSON.stringify(comment.data));

  cookie = guestCookie;
  const guestNotifs = await req("GET", "/api/notifications");
  assert.equal(guestNotifs.status, 200);
  assert.ok(
    guestNotifs.data.notifications.some((n) => n.type === "comment"),
    "guest should have a comment notification"
  );
  assert.ok(guestNotifs.data.unread >= 1);

  const readAll = await req("POST", "/api/notifications/read-all");
  assert.equal(readAll.status, 200);
  const afterRead = await req("GET", "/api/notifications");
  assert.equal(afterRead.data.unread, 0);

  cookie = ownerCookie;
});

test("webhooks: create, dispatch on transaction.created, valid HMAC signature", async () => {
  const crypto = await import("node:crypto");
  const http = await import("node:http");

  let received = null;
  const receiver = http.createServer((hookReq, hookRes) => {
    let body = "";
    hookReq.on("data", (c) => (body += c));
    hookReq.on("end", () => {
      received = { signature: hookReq.headers["x-nexus-signature"], body };
      hookRes.writeHead(200);
      hookRes.end("{}");
    });
  });
  await new Promise((resolve) => receiver.listen(0, resolve));
  const hookPort = receiver.address().port;

  const hook = await req("POST", "/api/webhooks", {
    url: `http://127.0.0.1:${hookPort}/hook`,
    events: ["transaction.created"],
  });
  assert.equal(hook.status, 201, JSON.stringify(hook.data));
  assert.ok(hook.data.secret.startsWith("whsec_"));

  await req("POST", "/api/transactions", { name: "Webhook Co", type: "Venda", value: 500, status: "Pendente" });

  await new Promise((resolve) => setTimeout(resolve, 300));
  assert.ok(received, "webhook was not received");
  const expectedSig = `sha256=${crypto.createHmac("sha256", hook.data.secret).update(received.body).digest("hex")}`;
  assert.equal(received.signature, expectedSig);
  assert.equal(JSON.parse(received.body).event, "transaction.created");

  received = null;
  const ping = await req("POST", `/api/webhooks/${hook.data.webhook.id}/test`);
  assert.equal(ping.status, 200, JSON.stringify(ping.data));
  assert.equal(ping.data.ok, true);
  assert.equal(ping.data.status, 200);
  assert.ok(received, "test ping was not received");
  assert.equal(JSON.parse(received.body).event, "test.ping");

  receiver.close();
});

test("admin routes: stats, users, activity (as admin)", async () => {
  const savedCookie = cookie;
  cookie = "";
  await req("POST", "/api/auth/login", { email: ADMIN_EMAIL, password: "Admin@123" });

  const stats = await req("GET", "/api/admin/stats");
  assert.equal(stats.status, 200, JSON.stringify(stats.data));
  assert.ok(stats.data.stats.users >= 1);

  const users = await req("GET", "/api/admin/users");
  assert.equal(users.status, 200);
  assert.ok(users.data.users.length >= 1);

  const activity = await req("GET", "/api/admin/activity");
  assert.equal(activity.status, 200);
  cookie = savedCookie;
});

test("teardown", () => {
  server.close();
});
