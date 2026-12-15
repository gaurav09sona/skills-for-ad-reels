export type CompanyRole = "owner" | "admin" | "finance" | "sales" | "viewer";

export interface User {
  id: number;
  name: string;
  email: string;
  company: string;
  role: "user" | "admin";
  monthly_goal: number;
  is_demo: boolean;
  totp_enabled: boolean;
  email_digest: boolean;
  email_verified: boolean;
}

export interface Company {
  id: number;
  name: string;
  accent_color: string;
  logo_data: string;
  approval_threshold: number;
  created_at: string;
  role: CompanyRole;
}

export interface CompanySummary {
  id: number;
  name: string;
  revenue: number;
  expenses: number;
  clients: number;
}

export interface Member {
  id: number;
  role: CompanyRole;
  status: "active" | "pending";
  invited_email: string;
  created_at: string;
  user_id: number | null;
  user_name: string | null;
  user_email: string | null;
}

export interface ActivityEntry {
  id: number;
  action: string;
  detail: string;
  created_at: string;
  user_name?: string;
  user_email?: string;
}

export interface AppNotification {
  id: number;
  type: string;
  title: string;
  link: string | null;
  read_at: string | null;
  created_at: string;
}

export interface Product {
  id: number;
  name: string;
  sku: string;
  price: number;
  stock: number;
  min_stock: number;
  created_at: string;
}

export interface ProductPayload {
  name: string;
  sku: string;
  price: number;
  stock: number;
  min_stock: number;
}

export interface AdminStats {
  users: number;
  transactions: number;
  clients: number;
  products: number;
  revenue: number;
}

export interface AdminUser {
  id: number;
  name: string;
  email: string;
  company: string;
  role: "user" | "admin";
  is_demo: boolean;
  created_at: string;
  tx_count: number;
  client_count: number;
  revenue: number;
}

export type TransactionType = "Venda" | "Compra" | "Serviço";
export type TransactionStatus = "Pago" | "Agendado" | "Pendente";

export interface Transaction {
  id: number;
  name: string;
  type: TransactionType;
  value: number;
  status: TransactionStatus;
  category: string;
  due_date: string | null;
  needs_approval: boolean | number;
  approved_by: number | null;
  approved_at: string | null;
  attachment_path: string | null;
  attachment_name: string | null;
  recurring_id: number | null;
  created_by: number;
  created_at: string;
}

export interface Comment {
  id: number;
  body: string;
  created_at: string;
  user_name: string;
}

export interface RecurringTemplate {
  id: number;
  name: string;
  type: TransactionType;
  value: number;
  category: string;
  status: TransactionStatus;
  day_of_month: number;
  active: boolean | number;
  last_generated_at: string | null;
  created_at: string;
}

export interface Budget {
  id: number;
  category: string;
  monthly_limit: number;
  created_at: string;
}

export type ClientStatus = "Ativo" | "Inativo";

export interface Client {
  id: number;
  name: string;
  email: string;
  phone: string;
  segment: string;
  status: ClientStatus;
  created_at: string;
  revenue: number;
  share_token: string | null;
}

export interface PublicPortalData {
  client: { name: string };
  company: { name: string; logo_data: string; accent_color: string };
  transactions: { type: TransactionType; value: number; status: TransactionStatus; created_at: string }[];
  totalPaid: number;
}

export const DEAL_STAGES = ["Novo", "Contato", "Proposta", "Negociação", "Ganho", "Perdido"] as const;
export type DealStage = (typeof DEAL_STAGES)[number];

export interface Deal {
  id: number;
  title: string;
  client_name: string;
  value: number;
  stage: DealStage;
  notes: string;
  expected_close_date: string | null;
  won_transaction_id: number | null;
  created_by: number;
  created_at: string;
  updated_at: string;
}

export interface DealPayload {
  title: string;
  client_name: string;
  value: number;
  stage: DealStage;
  notes: string;
  expected_close_date: string | null;
}

export interface ClientNote {
  id: number;
  body: string;
  created_at: string;
  user_name: string;
}

export const WEBHOOK_EVENTS = [
  "transaction.created",
  "transaction.paid",
  "deal.won",
  "client.created",
] as const;
export type WebhookEvent = (typeof WEBHOOK_EVENTS)[number];

export interface Webhook {
  id: number;
  url: string;
  events: WebhookEvent[];
  last_triggered_at: string | null;
  last_status: string | null;
  created_at: string;
}

export interface ApiKey {
  id: number;
  name: string;
  key_prefix: string;
  last_used_at: string | null;
  created_at: string;
}

export interface ClientPayload {
  name: string;
  email: string;
  phone: string;
  segment: string;
  status: ClientStatus;
}

export class ApiError extends Error {
  status: number;
  errors: Record<string, string>;

  constructor(status: number, message: string, errors?: Record<string, string>) {
    super(message);
    this.status = status;
    this.errors = errors ?? {};
  }
}

// Vazio em dev (o proxy do Vite cuida de /api na mesma origem). Em produção,
// quando front-end e API estão em domínios separados (ex.: Vercel + Render),
// defina VITE_API_URL com a URL completa da API. Também usado para resolver
// links de arquivos servidos pela API (ex.: anexos em /uploads).
export const API_BASE = import.meta.env.VITE_API_URL ?? "";

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const isForm = options.body instanceof FormData;
  const response = await fetch(`${API_BASE}${path}`, {
    credentials: API_BASE ? "include" : "same-origin",
    headers:
      options.body && !isForm ? { "Content-Type": "application/json" } : undefined,
    ...options,
  });

  const data = (await response.json().catch(() => ({}))) as Record<string, unknown>;

  if (!response.ok) {
    throw new ApiError(
      response.status,
      typeof data.error === "string" ? data.error : "Algo deu errado. Tente novamente.",
      (data.errors as Record<string, string>) ?? undefined
    );
  }

  return data as T;
}

export const api = {
  register(payload: { name: string; email: string; password: string; company?: string }) {
    return request<{ user: User }>("/api/auth/register", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  login(payload: { email: string; password: string; remember?: boolean }) {
    return request<{ user: User } | { requires_2fa: true; challenge: string }>(
      "/api/auth/login",
      { method: "POST", body: JSON.stringify(payload) }
    );
  },

  verify2fa(payload: { challenge: string; code: string }) {
    return request<{ user: User }>("/api/auth/2fa/verify", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  setup2fa() {
    return request<{ secret: string; qr: string; otpauth_url: string }>(
      "/api/auth/2fa/setup",
      { method: "POST" }
    );
  },

  confirm2fa(code: string) {
    return request<{ ok: true }>("/api/auth/2fa/confirm", {
      method: "POST",
      body: JSON.stringify({ code }),
    });
  },

  disable2fa(code: string) {
    return request<{ ok: true }>("/api/auth/2fa/disable", {
      method: "POST",
      body: JSON.stringify({ code }),
    });
  },

  sendVerificationCode() {
    return request<{ ok: true; already_verified?: boolean }>(
      "/api/auth/verify-email/send",
      { method: "POST" }
    );
  },

  confirmVerificationCode(code: string) {
    return request<{ user: User }>("/api/auth/verify-email/confirm", {
      method: "POST",
      body: JSON.stringify({ code }),
    });
  },

  demo() {
    return request<{ user: User }>("/api/auth/demo", { method: "POST" });
  },

  forgotPassword(email: string) {
    return request<{ ok: true }>("/api/auth/forgot", {
      method: "POST",
      body: JSON.stringify({ email }),
    });
  },

  resetPassword(token: string, password: string) {
    return request<{ ok: true }>("/api/auth/reset", {
      method: "POST",
      body: JSON.stringify({ token, password }),
    });
  },

  logout() {
    return request<{ ok: true }>("/api/auth/logout", { method: "POST" });
  },

  me() {
    return request<{ user: User }>("/api/auth/me");
  },

  updateProfile(payload: {
    name: string;
    company: string;
    monthly_goal?: number;
    email_digest?: boolean;
  }) {
    return request<{ user: User }>("/api/auth/me", {
      method: "PATCH",
      body: JSON.stringify(payload),
    });
  },

  listTransactions() {
    return request<{ transactions: Transaction[] }>("/api/transactions");
  },

  listCompanies() {
    return request<{ companies: Company[]; active_company_id: number }>(
      "/api/companies"
    );
  },

  companiesSummary() {
    return request<{ summary: CompanySummary[] }>("/api/companies/summary");
  },

  createCompany(name: string) {
    return request<{ company: Company; active_company_id: number }>(
      "/api/companies",
      { method: "POST", body: JSON.stringify({ name }) }
    );
  },

  updateCompany(
    id: number,
    payload: { name: string; accent_color?: string; logo_data?: string; approval_threshold?: number }
  ) {
    return request<{ company: Company }>(`/api/companies/${id}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    });
  },

  activateCompany(id: number) {
    return request<{ active_company_id: number }>(`/api/companies/${id}/activate`, {
      method: "POST",
    });
  },

  exportBackup() {
    return request<{ exported_at: string; companies: unknown[] }>("/api/export");
  },

  listMembers(companyId: number) {
    return request<{ members: Member[] }>(`/api/companies/${companyId}/members`);
  },

  inviteMember(companyId: number, payload: { email: string; role: CompanyRole }) {
    return request<{ member: Member }>(`/api/companies/${companyId}/members`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  updateMemberRole(companyId: number, memberId: number, role: CompanyRole) {
    return request<{ ok: true }>(`/api/companies/${companyId}/members/${memberId}`, {
      method: "PATCH",
      body: JSON.stringify({ role }),
    });
  },

  removeMember(companyId: number, memberId: number) {
    return request<{ ok: true }>(`/api/companies/${companyId}/members/${memberId}`, {
      method: "DELETE",
    });
  },

  importTransactions(
    rows: Array<{
      name: string;
      type: string;
      value: number;
      status?: string;
      category?: string;
      due_date?: string | null;
      date?: string;
    }>
  ) {
    return request<{ imported: number; skipped: number }>(
      "/api/transactions/import",
      { method: "POST", body: JSON.stringify({ rows }) }
    );
  },

  importClients(
    rows: Array<{
      name: string;
      email?: string;
      phone?: string;
      segment?: string;
      status?: string;
    }>
  ) {
    return request<{ imported: number; skipped: number }>("/api/clients/import", {
      method: "POST",
      body: JSON.stringify({ rows }),
    });
  },

  listActivity() {
    return request<{ activity: ActivityEntry[] }>("/api/activity");
  },

  listNotifications() {
    return request<{ notifications: AppNotification[]; unread: number }>("/api/notifications");
  },

  markNotificationRead(id: number) {
    return request<{ ok: true }>(`/api/notifications/${id}/read`, { method: "POST" });
  },

  markAllNotificationsRead() {
    return request<{ ok: true }>("/api/notifications/read-all", { method: "POST" });
  },

  adminActivity() {
    return request<{ activity: ActivityEntry[] }>("/api/admin/activity");
  },

  adminSendDigests() {
    return request<{ sent: number }>("/api/admin/send-digests", { method: "POST" });
  },

  createTransaction(payload: {
    name: string;
    type: TransactionType;
    value: number;
    status?: TransactionStatus;
    category?: string;
    due_date?: string | null;
    product_id?: number;
    quantity?: number;
  }) {
    return request<{ transaction: Transaction; product?: Product | null }>(
      "/api/transactions",
      {
        method: "POST",
        body: JSON.stringify(payload),
      }
    );
  },

  updateTransactionStatus(id: number, status: TransactionStatus) {
    return request<{ transaction: Transaction }>(`/api/transactions/${id}`, {
      method: "PATCH",
      body: JSON.stringify({ status }),
    });
  },

  approveTransaction(id: number) {
    return request<{ transaction: Transaction }>(`/api/transactions/${id}/approve`, {
      method: "POST",
    });
  },

  sendPaymentReminder(id: number) {
    return request<{ ok: true }>(`/api/transactions/${id}/remind`, {
      method: "POST",
    });
  },

  bulkStatus(ids: number[], status: TransactionStatus) {
    return request<{ changed: number }>("/api/transactions/bulk-status", {
      method: "POST",
      body: JSON.stringify({ ids, status }),
    });
  },

  bulkDelete(ids: number[]) {
    return request<{ changed: number }>("/api/transactions/bulk-delete", {
      method: "POST",
      body: JSON.stringify({ ids }),
    });
  },

  deleteTransaction(id: number) {
    return request<{ ok: true }>(`/api/transactions/${id}`, {
      method: "DELETE",
    });
  },

  listComments(transactionId: number) {
    return request<{ comments: Comment[] }>(`/api/transactions/${transactionId}/comments`);
  },

  addComment(transactionId: number, body: string) {
    return request<{ comment: Comment }>(`/api/transactions/${transactionId}/comments`, {
      method: "POST",
      body: JSON.stringify({ body }),
    });
  },

  uploadAttachment(transactionId: number, file: File) {
    const form = new FormData();
    form.append("file", file);
    return request<{ transaction: Transaction }>(
      `/api/transactions/${transactionId}/attachment`,
      { method: "POST", body: form }
    );
  },

  listRecurring() {
    return request<{ recurring: RecurringTemplate[] }>("/api/recurring");
  },

  createRecurring(payload: {
    name: string;
    type: TransactionType;
    value: number;
    category: string;
    status: TransactionStatus;
    day_of_month: number;
  }) {
    return request<{ recurring: RecurringTemplate }>("/api/recurring", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  toggleRecurring(id: number, active: boolean) {
    return request<{ recurring: RecurringTemplate }>(`/api/recurring/${id}`, {
      method: "PATCH",
      body: JSON.stringify({ active }),
    });
  },

  deleteRecurring(id: number) {
    return request<{ ok: true }>(`/api/recurring/${id}`, { method: "DELETE" });
  },

  listBudgets() {
    return request<{ budgets: Budget[] }>("/api/budgets");
  },

  createBudget(category: string, monthlyLimit: number) {
    return request<{ budget: Budget }>("/api/budgets", {
      method: "POST",
      body: JSON.stringify({ category, monthly_limit: monthlyLimit }),
    });
  },

  updateBudget(id: number, monthlyLimit: number) {
    return request<{ budget: Budget }>(`/api/budgets/${id}`, {
      method: "PATCH",
      body: JSON.stringify({ monthly_limit: monthlyLimit }),
    });
  },

  deleteBudget(id: number) {
    return request<{ ok: true }>(`/api/budgets/${id}`, { method: "DELETE" });
  },

  listClients() {
    return request<{ clients: Client[] }>("/api/clients");
  },

  createClient(payload: ClientPayload) {
    return request<{ client: Client }>("/api/clients", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  updateClient(id: number, payload: ClientPayload) {
    return request<{ client: Client }>(`/api/clients/${id}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    });
  },

  deleteClient(id: number) {
    return request<{ ok: true }>(`/api/clients/${id}`, {
      method: "DELETE",
    });
  },

  shareClient(id: number) {
    return request<{ token: string }>(`/api/clients/${id}/share`, {
      method: "POST",
    });
  },

  revokeClientShare(id: number) {
    return request<{ ok: true }>(`/api/clients/${id}/share`, {
      method: "DELETE",
    });
  },

  listClientNotes(id: number) {
    return request<{ notes: ClientNote[] }>(`/api/clients/${id}/notes`);
  },

  addClientNote(id: number, body: string) {
    return request<{ note: ClientNote }>(`/api/clients/${id}/notes`, {
      method: "POST",
      body: JSON.stringify({ body }),
    });
  },

  listDeals() {
    return request<{ deals: Deal[] }>("/api/deals");
  },

  createDeal(payload: Partial<DealPayload> & { title: string }) {
    return request<{ deal: Deal }>("/api/deals", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  updateDeal(id: number, payload: Partial<DealPayload>) {
    return request<{ deal: Deal; transaction: Transaction | null }>(`/api/deals/${id}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    });
  },

  deleteDeal(id: number) {
    return request<{ ok: true }>(`/api/deals/${id}`, {
      method: "DELETE",
    });
  },

  publicPortal(token: string) {
    return request<PublicPortalData>(`/api/public/portal/${token}`);
  },

  listApiKeys() {
    return request<{ keys: ApiKey[] }>("/api/api-keys");
  },

  createApiKey(name: string) {
    return request<{ key: ApiKey; raw_key: string }>("/api/api-keys", {
      method: "POST",
      body: JSON.stringify({ name }),
    });
  },

  revokeApiKey(id: number) {
    return request<{ ok: true }>(`/api/api-keys/${id}`, { method: "DELETE" });
  },

  listWebhooks() {
    return request<{ webhooks: Webhook[] }>("/api/webhooks");
  },

  createWebhook(url: string, events: WebhookEvent[]) {
    return request<{ webhook: Webhook; secret: string }>("/api/webhooks", {
      method: "POST",
      body: JSON.stringify({ url, events }),
    });
  },

  deleteWebhook(id: number) {
    return request<{ ok: true }>(`/api/webhooks/${id}`, { method: "DELETE" });
  },

  testWebhook(id: number) {
    return request<{ ok: boolean; status: number | null; error?: string }>(`/api/webhooks/${id}/test`, {
      method: "POST",
    });
  },

  listProducts() {
    return request<{ products: Product[] }>("/api/products");
  },

  createProduct(payload: ProductPayload) {
    return request<{ product: Product }>("/api/products", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  updateProduct(id: number, payload: ProductPayload) {
    return request<{ product: Product }>(`/api/products/${id}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    });
  },

  deleteProduct(id: number) {
    return request<{ ok: true }>(`/api/products/${id}`, {
      method: "DELETE",
    });
  },

  adminStats() {
    return request<{ stats: AdminStats }>("/api/admin/stats");
  },

  adminUsers() {
    return request<{ users: AdminUser[] }>("/api/admin/users");
  },

  adminDeleteUser(id: number) {
    return request<{ ok: true }>(`/api/admin/users/${id}`, {
      method: "DELETE",
    });
  },
};

export function formatBRL(value: number): string {
  return value.toLocaleString("pt-BR", {
    style: "currency",
    currency: "BRL",
    maximumFractionDigits: 0,
  });
}

export const ROLE_LABELS: Record<CompanyRole, string> = {
  owner: "Proprietário",
  admin: "Administrador",
  finance: "Financeiro",
  sales: "Vendas",
  viewer: "Visualizador",
};

export const ROLE_RANK: Record<CompanyRole, number> = {
  viewer: 0,
  sales: 1,
  finance: 2,
  admin: 3,
  owner: 4,
};
