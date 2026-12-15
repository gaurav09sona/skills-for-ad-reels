import { useCallback, useEffect, useMemo, useRef, useState, type CSSProperties } from "react";
import { useNavigate } from "react-router-dom";
import { gsap, useGSAP } from "../lib/gsap";
import { prefersReducedMotion } from "../lib/motion";
import {
  api,
  ApiError,
  formatBRL,
  ROLE_RANK,
  type ActivityEntry,
  type AppNotification,
  type Client,
  type Deal,
  type ClientPayload,
  type Company,
  type CompanySummary,
  type Product,
  type ProductPayload,
  type Transaction,
  type TransactionStatus,
} from "../lib/api";
import { computeInsights } from "../lib/insights";
import { printReceipt } from "../lib/receipt";
import { useAuth } from "../context/AuthContext";
import { Dock, allDockItems, type DashboardView } from "../components/dashboard/Dock";
import { ToastHost, type ToastData } from "../components/dashboard/ToastHost";
import {
  NewTransactionModal,
  type NewTransaction,
} from "../components/dashboard/NewTransactionModal";
import { ClientModal } from "../components/dashboard/ClientModal";
import { ProductModal } from "../components/dashboard/ProductModal";
import { CommandPalette, type Command } from "../components/dashboard/CommandPalette";
import {
  NotificationsPopover,
  type AlertItem,
} from "../components/dashboard/NotificationsPopover";
import { TransactionDrawer } from "../components/dashboard/TransactionDrawer";
import { ClientDrawer } from "../components/dashboard/ClientDrawer";
import { OverviewView } from "../components/dashboard/views/OverviewView";
import {
  TransactionsView,
  type CsvRow,
} from "../components/dashboard/views/TransactionsView";
import { ClientsView, type ClientCsvRow } from "../components/dashboard/views/ClientsView";
import { DealsView } from "../components/dashboard/views/DealsView";
import { ProductsView } from "../components/dashboard/views/ProductsView";
import { ReportsView } from "../components/dashboard/views/ReportsView";
import { SettingsView } from "../components/dashboard/views/SettingsView";
import { AdminView } from "../components/dashboard/views/AdminView";
import { TeamView } from "../components/dashboard/views/TeamView";
import { FinanceOpsView } from "../components/dashboard/views/FinanceOpsView";

const viewTitles: Record<DashboardView, string> = {
  overview: "Visão geral",
  transactions: "Transações",
  clients: "Clientes",
  deals: "Negociações",
  team: "Equipe",
  products: "Estoque",
  finance: "Financeiro",
  reports: "Relatórios",
  settings: "Configurações",
  admin: "Administração",
};

// Atalho "G depois X" — estilo Linear
const gotoKeys: Record<string, DashboardView> = {
  v: "overview",
  t: "transactions",
  c: "clients",
  n: "deals",
  e: "products",
  f: "finance",
  r: "reports",
};

const UNDO_WINDOW_MS = 5000;

function greeting(): string {
  const hour = new Date().getHours();
  if (hour < 12) return "Bom dia";
  if (hour < 18) return "Boa tarde";
  return "Boa noite";
}

function isTypingTarget(target: EventTarget | null): boolean {
  return (
    target instanceof HTMLElement &&
    (target.tagName === "INPUT" ||
      target.tagName === "TEXTAREA" ||
      target.tagName === "SELECT" ||
      target.isContentEditable)
  );
}

export function Dashboard() {
  const rootRef = useRef<HTMLDivElement>(null);
  const menuRef = useRef<HTMLDivElement>(null);
  const quickAddRef = useRef<HTMLDivElement>(null);
  const companyRef = useRef<HTMLDivElement>(null);
  const navigate = useNavigate();
  const { user, setUser, logout } = useAuth();

  const [view, setView] = useState<DashboardView>("overview");
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [clients, setClients] = useState<Client[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [companies, setCompanies] = useState<Company[]>([]);
  const [companiesSummary, setCompaniesSummary] = useState<CompanySummary[]>([]);
  const [activeCompanyId, setActiveCompanyId] = useState<number | null>(null);
  const [activity, setActivity] = useState<ActivityEntry[]>([]);
  const [notifications, setNotifications] = useState<AppNotification[]>([]);
  const [deals, setDeals] = useState<Deal[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState(false);

  const [toasts, setToasts] = useState<ToastData[]>([]);
  const [txModalOpen, setTxModalOpen] = useState(false);
  const [clientModal, setClientModal] = useState<{ open: boolean; editing: Client | null }>({
    open: false,
    editing: null,
  });
  const [productModal, setProductModal] = useState<{ open: boolean; editing: Product | null }>({
    open: false,
    editing: null,
  });
  const [drawerTx, setDrawerTx] = useState<Transaction | null>(null);
  const [drawerClient, setDrawerClient] = useState<Client | null>(null);
  const [paletteOpen, setPaletteOpen] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);
  const [quickAddOpen, setQuickAddOpen] = useState(false);
  const [companyOpen, setCompanyOpen] = useState(false);
  const [newCompanyName, setNewCompanyName] = useState("");
  const [theme, setTheme] = useState<"dark" | "light">(
    () => (localStorage.getItem("nexus-theme") as "dark" | "light") ?? "dark"
  );

  const toastId = useRef(0);
  const addToast = useCallback(
    (
      title: string,
      description?: string,
      options?: Partial<Pick<ToastData, "actionLabel" | "onAction" | "durationMs">>
    ) => {
      toastId.current += 1;
      setToasts((list) => [...list, { id: toastId.current, title, description, ...options }]);
    },
    []
  );
  const dismissToast = useCallback((id: number) => {
    setToasts((list) => list.filter((t) => t.id !== id));
  }, []);

  const insights = useMemo(() => computeInsights(transactions), [transactions]);

  const categories = useMemo(
    () =>
      [...new Set(transactions.map((tx) => tx.category).filter(Boolean))].sort(),
    [transactions]
  );

  const activeCompany = companies.find((c) => c.id === activeCompanyId);
  const companyRole = activeCompany?.role ?? "owner";
  const canManageTx = ROLE_RANK[companyRole] >= ROLE_RANK.sales;
  const canManageStock = ROLE_RANK[companyRole] >= ROLE_RANK.finance;
  const canManageCompany = ROLE_RANK[companyRole] >= ROLE_RANK.admin;

  /* Tema claro/escuro persistido */
  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    localStorage.setItem("nexus-theme", theme);
    return () => {
      delete document.documentElement.dataset.theme;
    };
  }, [theme]);

  const refreshActivity = useCallback(() => {
    api
      .listActivity()
      .then(({ activity }) => setActivity(activity))
      .catch(() => undefined);
  }, []);

  const refreshNotifications = useCallback(() => {
    api
      .listNotifications()
      .then(({ notifications }) => setNotifications(notifications))
      .catch(() => undefined);
  }, []);

  // Notificações persistidas (aprovação pendente, comentários, negociações
  // ganhas) — carrega ao abrir o painel e revalida a cada minuto.
  useEffect(() => {
    refreshNotifications();
    const interval = window.setInterval(refreshNotifications, 60_000);
    return () => window.clearInterval(interval);
  }, [refreshNotifications]);

  const loadData = useCallback(async () => {
    setLoading(true);
    setLoadError(false);
    try {
      const [txRes, clientRes, productRes, companyRes, activityRes, summaryRes, dealsRes] =
        await Promise.all([
          api.listTransactions(),
          api.listClients(),
          api.listProducts(),
          api.listCompanies(),
          api.listActivity(),
          api.companiesSummary(),
          api.listDeals(),
        ]);
      setTransactions(txRes.transactions);
      setClients(clientRes.clients);
      setProducts(productRes.products);
      setCompanies(companyRes.companies);
      setActiveCompanyId(companyRes.active_company_id);
      setActivity(activityRes.activity);
      setCompaniesSummary(summaryRes.summary);
      setDeals(dealsRes.deals);
    } catch {
      setLoadError(true);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  /* Notificações geradas dos dados reais */
  const alerts = useMemo<AlertItem[]>(() => {
    const list: AlertItem[] = [];
    for (const tx of insights.overdue) {
      list.push({
        id: `atraso-${tx.id}`,
        title: `Em atraso: ${tx.name} (${formatBRL(tx.value)}) venceu ${new Date(`${tx.due_date}T00:00:00`).toLocaleDateString("pt-BR")}`,
        time: "vencido",
      });
    }
    if (insights.pendingApproval.length > 0) {
      list.push({
        id: `aprovacao-${insights.pendingApproval.length}`,
        title: `${insights.pendingApproval.length} transaç${insights.pendingApproval.length > 1 ? "ões aguardando" : "ão aguardando"} aprovação`,
        time: "agora",
      });
    }
    for (const product of products) {
      if (product.stock === 0) {
        list.push({
          id: `esgotado-${product.id}`,
          title: `“${product.name}” está esgotado no estoque`,
          time: "agora",
        });
      } else if (product.stock <= product.min_stock) {
        list.push({
          id: `baixo-${product.id}-${product.stock}`,
          title: `Estoque baixo: ${product.name} (${product.stock} un., mínimo ${product.min_stock})`,
          time: "agora",
        });
      }
    }
    if (insights.pendingCount > 0) {
      list.push({
        id: `pendentes-${insights.pendingCount}`,
        title: `${insights.pendingCount} transaç${insights.pendingCount > 1 ? "ões" : "ão"} pendente${insights.pendingCount > 1 ? "s" : ""} somando ${formatBRL(insights.pendingTotal)}`,
        time: "hoje",
      });
    }
    if (user && user.monthly_goal > 0) {
      const achieved = insights.monthRevenue >= user.monthly_goal;
      if (achieved) {
        list.push({
          id: "meta-batida",
          title: "Meta de receita do mês batida! 🎉",
          time: "este mês",
        });
      } else {
        // Ritmo abaixo do esperado para o dia do mês — só avisa depois do dia 5
        // para não gerar alarme falso no início do mês
        const now = new Date();
        const daysInMonth = new Date(now.getFullYear(), now.getMonth() + 1, 0).getDate();
        const dayOfMonth = now.getDate();
        const expectedPct = dayOfMonth / daysInMonth;
        const actualPct = insights.monthRevenue / user.monthly_goal;
        if (dayOfMonth >= 5 && actualPct < expectedPct - 0.05) {
          const daysRemaining = daysInMonth - dayOfMonth;
          const remaining = user.monthly_goal - insights.monthRevenue;
          const dailyTarget = daysRemaining > 0 ? remaining / daysRemaining : remaining;
          list.push({
            id: `meta-risco-${dayOfMonth}`,
            title: `Meta em risco: no ritmo necessário de ${formatBRL(dailyTarget)}/dia para bater a meta`,
            time: "hoje",
          });
        }
      }
    }
    for (const n of notifications) {
      if (n.read_at) continue;
      const hours = Math.round((Date.now() - new Date(n.created_at).getTime()) / 3_600_000);
      const time = hours < 1 ? "agora" : hours < 24 ? `${hours}h atrás` : new Date(n.created_at).toLocaleDateString("pt-BR");
      list.push({ id: `db-${n.id}`, title: n.title, time });
    }
    return list;
  }, [products, insights, user, notifications]);

  /* Atalhos de teclado: Ctrl+K, N, G→X */
  const gotoArmed = useRef(false);
  useEffect(() => {
    let gotoTimer = 0;
    const onKey = (event: KeyboardEvent) => {
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        setPaletteOpen((v) => !v);
        return;
      }
      if (event.ctrlKey || event.metaKey || event.altKey) return;
      if (isTypingTarget(event.target)) return;

      const key = event.key.toLowerCase();

      if (gotoArmed.current && gotoKeys[key]) {
        event.preventDefault();
        setView(gotoKeys[key]);
        gotoArmed.current = false;
        return;
      }
      gotoArmed.current = false;

      if (key === "n") {
        event.preventDefault();
        setTxModalOpen(true);
      } else if (key === "g") {
        gotoArmed.current = true;
        window.clearTimeout(gotoTimer);
        gotoTimer = window.setTimeout(() => {
          gotoArmed.current = false;
        }, 1200);
      }
    };
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("keydown", onKey);
      window.clearTimeout(gotoTimer);
    };
  }, []);

  /* Fecha menus flutuantes ao clicar fora */
  useEffect(() => {
    if (!menuOpen && !quickAddOpen && !companyOpen) return;
    const onPointerDown = (event: PointerEvent) => {
      if (menuOpen && !menuRef.current?.contains(event.target as Node)) {
        setMenuOpen(false);
      }
      if (quickAddOpen && !quickAddRef.current?.contains(event.target as Node)) {
        setQuickAddOpen(false);
      }
      if (companyOpen && !companyRef.current?.contains(event.target as Node)) {
        setCompanyOpen(false);
      }
    };
    document.addEventListener("pointerdown", onPointerDown);
    return () => document.removeEventListener("pointerdown", onPointerDown);
  }, [menuOpen, quickAddOpen, companyOpen]);

  /* Menus flutuantes com entrada animada */
  useGSAP(
    () => {
      if (prefersReducedMotion()) return;
      const panel = document.querySelector("[data-pop-panel]");
      if (!panel) return;
      gsap.fromTo(
        panel,
        { y: 8, opacity: 0, scale: 0.97 },
        { y: 0, opacity: 1, scale: 1, duration: 0.28, ease: "power3.out" }
      );
    },
    { dependencies: [quickAddOpen, companyOpen, menuOpen] }
  );

  /* Transição entre views */
  useGSAP(
    () => {
      if (loading) return;
      if (prefersReducedMotion()) {
        gsap.set("[data-reveal]", { opacity: 1 });
        return;
      }
      gsap.fromTo(
        "[data-reveal]",
        { y: 18, opacity: 0 },
        { y: 0, opacity: 1, duration: 0.5, stagger: 0.05, ease: "power3.out" }
      );
      gsap.fromTo(
        "[data-bar]",
        { scaleX: 0 },
        {
          scaleX: 1,
          duration: 0.8,
          stagger: 0.06,
          delay: 0.35,
          ease: "power3.out",
          transformOrigin: "left center",
        }
      );
    },
    { scope: rootRef, dependencies: [view, loading] }
  );

  /* ------------------------------ Transações ------------------------------ */

  const createTransaction = async (tx: NewTransaction) => {
    try {
      const { transaction, product } = await api.createTransaction(tx);
      setTransactions((list) => [transaction, ...list]);
      if (product) {
        setProducts((list) => list.map((p) => (p.id === product.id ? product : p)));
      }
      addToast(
        Boolean(transaction.needs_approval) ? "Enviada para aprovação" : "Transação registrada",
        `${tx.type} de ${formatBRL(transaction.value)} — ${tx.name}${
          product ? ` · estoque de ${product.name}: ${product.stock}` : ""
        }`
      );
      refreshActivity();
    } catch (err) {
      addToast(
        "Erro ao registrar",
        err instanceof ApiError
          ? Object.values(err.errors)[0] ?? err.message
          : "Tente novamente."
      );
    }
  };

  const changeTransactionStatus = async (id: number, status: TransactionStatus) => {
    const previous = transactions;
    setTransactions((list) =>
      list.map((tx) => (tx.id === id ? { ...tx, status } : tx))
    );
    setDrawerTx((tx) => (tx && tx.id === id ? { ...tx, status } : tx));
    try {
      await api.updateTransactionStatus(id, status);
      addToast("Status atualizado", `Transação marcada como ${status.toLowerCase()}.`);
      refreshActivity();
    } catch {
      setTransactions(previous);
      addToast("Erro ao atualizar", "A alteração foi desfeita.");
    }
  };

  const approveTransaction = (updated: Transaction) => {
    setTransactions((list) => list.map((tx) => (tx.id === updated.id ? updated : tx)));
    setDrawerTx((tx) => (tx && tx.id === updated.id ? updated : tx));
    addToast("Transação aprovada", updated.name);
    refreshActivity();
  };

  const attachTransaction = (updated: Transaction) => {
    setTransactions((list) => list.map((tx) => (tx.id === updated.id ? updated : tx)));
    setDrawerTx((tx) => (tx && tx.id === updated.id ? updated : tx));
    addToast("Comprovante anexado", updated.attachment_name ?? undefined);
  };

  const pendingTxDeletes = useRef(new Map<number, { timer: number; item: Transaction }>());

  const deleteTransaction = (id: number) => {
    const item = transactions.find((tx) => tx.id === id);
    if (!item) return;
    setTransactions((list) => list.filter((tx) => tx.id !== id));
    setDrawerTx((tx) => (tx && tx.id === id ? null : tx));

    const timer = window.setTimeout(() => {
      pendingTxDeletes.current.delete(id);
      api
        .deleteTransaction(id)
        .then(() => refreshActivity())
        .catch(() => {
          setTransactions((list) => [item, ...list]);
          addToast("Erro ao excluir", "A transação foi restaurada.");
        });
    }, UNDO_WINDOW_MS);
    pendingTxDeletes.current.set(id, { timer, item });

    addToast("Transação excluída", item.name, {
      actionLabel: "Desfazer",
      durationMs: UNDO_WINDOW_MS,
      onAction: () => {
        const pending = pendingTxDeletes.current.get(id);
        if (!pending) return;
        window.clearTimeout(pending.timer);
        pendingTxDeletes.current.delete(id);
        setTransactions((list) => [pending.item, ...list]);
      },
    });
  };

  const bulkChangeStatus = async (ids: number[], status: TransactionStatus) => {
    if (ids.length === 0) return;
    const previous = transactions;
    setTransactions((list) => list.map((tx) => (ids.includes(tx.id) ? { ...tx, status } : tx)));
    try {
      await api.bulkStatus(ids, status);
      addToast("Status atualizado em massa", `${ids.length} transação(ões) → ${status}`);
      refreshActivity();
    } catch {
      setTransactions(previous);
      addToast("Erro ao atualizar em massa", "As alterações foram desfeitas.");
    }
  };

  const pendingBulkDelete = useRef<{ timer: number; items: Transaction[] } | null>(null);

  const bulkDeleteTransactions = (ids: number[]) => {
    if (ids.length === 0) return;
    const items = transactions.filter((tx) => ids.includes(tx.id));
    setTransactions((list) => list.filter((tx) => !ids.includes(tx.id)));
    setDrawerTx((tx) => (tx && ids.includes(tx.id) ? null : tx));

    const timer = window.setTimeout(() => {
      pendingBulkDelete.current = null;
      api
        .bulkDelete(ids)
        .then(() => refreshActivity())
        .catch(() => {
          setTransactions((list) => [...items, ...list]);
          addToast("Erro ao excluir em massa", "As transações foram restauradas.");
        });
    }, UNDO_WINDOW_MS);
    pendingBulkDelete.current = { timer, items };

    addToast(`${items.length} transações excluídas`, undefined, {
      actionLabel: "Desfazer",
      durationMs: UNDO_WINDOW_MS,
      onAction: () => {
        if (!pendingBulkDelete.current) return;
        window.clearTimeout(pendingBulkDelete.current.timer);
        setTransactions((list) => [...pendingBulkDelete.current!.items, ...list]);
        pendingBulkDelete.current = null;
      },
    });
  };

  const bulkRemindTransactions = async (ids: number[]) => {
    const targets = transactions.filter(
      (tx) => ids.includes(tx.id) && tx.status !== "Pago" && tx.type !== "Compra"
    );
    if (targets.length === 0) return;

    const results = await Promise.allSettled(
      targets.map((tx) => api.sendPaymentReminder(tx.id))
    );
    const sent = results.filter((r) => r.status === "fulfilled").length;
    const failed = results.length - sent;

    if (sent > 0) {
      addToast(
        `${sent} lembrete${sent > 1 ? "s" : ""} enviado${sent > 1 ? "s" : ""}`,
        failed > 0 ? `${failed} não puderam ser enviados (sem e-mail cadastrado).` : undefined
      );
      refreshActivity();
    } else {
      addToast("Nenhum lembrete enviado", "Os clientes selecionados não têm e-mail cadastrado.");
    }
  };

  const importCsv = async (rows: CsvRow[]) => {
    if (rows.length === 0) {
      addToast("Importação", "Não encontrei linhas válidas no arquivo. Confira o cabeçalho.");
      return;
    }
    try {
      const { imported, skipped } = await api.importTransactions(rows);
      addToast(
        "Importação concluída",
        `${imported} transaç${imported === 1 ? "ão" : "ões"} importada${imported === 1 ? "" : "s"}${skipped > 0 ? `, ${skipped} ignorada${skipped === 1 ? "" : "s"}` : ""}.`
      );
      await loadData();
    } catch (err) {
      addToast(
        "Erro na importação",
        err instanceof ApiError ? err.message : "Tente novamente."
      );
    }
  };

  /* -------------------------------- Clientes ------------------------------- */

  const submitClient = async (
    payload: ClientPayload
  ): Promise<Record<string, string> | null> => {
    try {
      if (clientModal.editing) {
        const { client } = await api.updateClient(clientModal.editing.id, payload);
        setClients((list) => list.map((c) => (c.id === client.id ? client : c)));
        addToast("Cliente atualizado", client.name);
      } else {
        const { client } = await api.createClient(payload);
        setClients((list) => [client, ...list]);
        addToast("Cliente cadastrado", client.name);
      }
      refreshActivity();
      return null;
    } catch (err) {
      if (err instanceof ApiError && Object.keys(err.errors).length > 0) {
        return err.errors;
      }
      addToast("Erro ao salvar cliente", "Tente novamente.");
      return { name: "Não foi possível salvar agora." };
    }
  };

  const deleteClient = async (id: number) => {
    const previous = clients;
    setClients((list) => list.filter((c) => c.id !== id));
    setDrawerClient((c) => (c && c.id === id ? null : c));
    try {
      await api.deleteClient(id);
      addToast("Cliente excluído");
      refreshActivity();
    } catch {
      setClients(previous);
      addToast("Erro ao excluir", "O cliente foi restaurado.");
    }
  };

  const setClientShareToken = (clientId: number, token: string | null) => {
    setClients((list) =>
      list.map((c) => (c.id === clientId ? { ...c, share_token: token } : c))
    );
    setDrawerClient((c) => (c && c.id === clientId ? { ...c, share_token: token } : c));
    addToast(token ? "Link do portal gerado" : "Link do portal revogado");
  };

  const importClientsCsv = async (rows: ClientCsvRow[]) => {
    if (rows.length === 0) {
      addToast("Importação", "Não encontrei linhas válidas. Confira o cabeçalho (nome, e-mail…).");
      return;
    }
    try {
      const { imported, skipped } = await api.importClients(rows);
      addToast(
        "Importação concluída",
        `${imported} cliente(s) importado(s)${skipped > 0 ? `, ${skipped} ignorado(s)` : ""}.`
      );
      await loadData();
    } catch (err) {
      addToast("Erro na importação", err instanceof ApiError ? err.message : "Tente novamente.");
    }
  };

  /* -------------------------------- Produtos ------------------------------- */

  const submitProduct = async (
    payload: ProductPayload
  ): Promise<Record<string, string> | null> => {
    try {
      if (productModal.editing) {
        const { product } = await api.updateProduct(productModal.editing.id, payload);
        setProducts((list) => list.map((p) => (p.id === product.id ? product : p)));
        addToast("Produto atualizado", product.name);
      } else {
        const { product } = await api.createProduct(payload);
        setProducts((list) => [product, ...list]);
        addToast("Produto cadastrado", product.name);
      }
      refreshActivity();
      return null;
    } catch (err) {
      if (err instanceof ApiError && Object.keys(err.errors).length > 0) {
        return err.errors;
      }
      addToast("Erro ao salvar produto", "Tente novamente.");
      return { name: "Não foi possível salvar agora." };
    }
  };

  const deleteProduct = async (id: number) => {
    const previous = products;
    setProducts((list) => list.filter((p) => p.id !== id));
    try {
      await api.deleteProduct(id);
      addToast("Produto excluído");
      refreshActivity();
    } catch {
      setProducts(previous);
      addToast("Erro ao excluir", "O produto foi restaurado.");
    }
  };

  const adjustStock = async (product: Product, delta: number) => {
    const nextStock = Math.max(0, product.stock + delta);
    if (nextStock === product.stock) return;
    const previous = products;
    setProducts((list) =>
      list.map((p) => (p.id === product.id ? { ...p, stock: nextStock } : p))
    );
    try {
      const { product: updated } = await api.updateProduct(product.id, {
        name: product.name,
        sku: product.sku,
        price: product.price,
        stock: nextStock,
        min_stock: product.min_stock,
      });
      setProducts((list) => list.map((p) => (p.id === updated.id ? updated : p)));
    } catch {
      setProducts(previous);
      addToast("Erro ao ajustar estoque", "A alteração foi desfeita.");
    }
  };

  /* -------------------------------- Empresas ------------------------------- */

  const switchCompany = async (id: number) => {
    if (id === activeCompanyId) {
      setCompanyOpen(false);
      return;
    }
    try {
      await api.activateCompany(id);
      setCompanyOpen(false);
      addToast("Empresa alterada", companies.find((c) => c.id === id)?.name);
      await loadData();
    } catch {
      addToast("Erro ao trocar de empresa", "Tente novamente.");
    }
  };

  const createCompany = async () => {
    const name = newCompanyName.trim();
    if (name.length < 2) return;
    try {
      const { company } = await api.createCompany(name);
      setNewCompanyName("");
      setCompanyOpen(false);
      addToast("Empresa criada", `${company.name} agora é a empresa ativa.`);
      await loadData();
    } catch (err) {
      addToast(
        "Erro ao criar empresa",
        err instanceof ApiError
          ? Object.values(err.errors)[0] ?? err.message
          : "Tente novamente."
      );
    }
  };

  const saveCompany = (updated: Company) => {
    setCompanies((list) => list.map((c) => (c.id === updated.id ? updated : c)));
  };

  const updateGoal = async (goal: number) => {
    if (!user) return;
    try {
      const { user: updated } = await api.updateProfile({
        name: user.name,
        company: user.company,
        monthly_goal: goal,
        email_digest: user.email_digest,
      });
      setUser(updated);
      addToast(
        goal > 0 ? "Meta atualizada" : "Meta removida",
        goal > 0 ? formatBRL(goal) + " por mês" : undefined
      );
    } catch (err) {
      addToast(
        "Erro ao salvar meta",
        err instanceof ApiError
          ? Object.values(err.errors)[0] ?? err.message
          : "Tente novamente."
      );
    }
  };

  /* --------------------------------- Sessão -------------------------------- */

  const handleLogout = async () => {
    await logout();
    navigate("/login");
  };

  const isAdmin = user?.role === "admin";

  const commands: Command[] = [
    { id: "nova-transacao", label: "Nova transação", hint: "Ação · N", run: () => setTxModalOpen(true) },
    {
      id: "novo-cliente",
      label: "Novo cliente",
      hint: "Ação",
      run: () => setClientModal({ open: true, editing: null }),
    },
    {
      id: "novo-produto",
      label: "Novo produto",
      hint: "Ação",
      run: () => setProductModal({ open: true, editing: null }),
    },
    {
      id: "tema",
      label: theme === "dark" ? "Ativar tema claro" : "Ativar tema escuro",
      hint: "Aparência",
      run: () => setTheme((t) => (t === "dark" ? "light" : "dark")),
    },
    ...allDockItems(isAdmin).map((item) => ({
      id: item.view,
      label: `Ir para ${item.label}`,
      hint: "Navegação · G",
      run: () => setView(item.view),
    })),
    { id: "sair", label: "Sair da conta", hint: "Sessão", run: () => void handleLogout() },
  ];

  const searchItems: Command[] = [
    ...clients.map((client) => ({
      id: `cliente-${client.id}`,
      label: client.name,
      hint: "Cliente",
      run: () => {
        setView("clients");
        setDrawerClient(client);
      },
    })),
    ...products.map((product) => ({
      id: `produto-${product.id}`,
      label: `${product.name}${product.sku ? ` (${product.sku})` : ""}`,
      hint: "Estoque",
      run: () => setView("products"),
    })),
    ...transactions.slice(0, 40).map((tx) => ({
      id: `tx-${tx.id}`,
      label: `${tx.name} · ${formatBRL(tx.value)}`,
      hint: `Transação · ${tx.status}`,
      run: () => {
        setView("transactions");
        setDrawerTx(tx);
      },
    })),
    ...deals.map((deal) => ({
      id: `deal-${deal.id}`,
      label: `${deal.title}${deal.client_name ? ` · ${deal.client_name}` : ""}`,
      hint: `Negociação · ${deal.stage}`,
      run: () => setView("deals"),
    })),
  ];

  const firstName = user?.name.split(" ")[0] ?? "";
  const today = new Date().toLocaleDateString("pt-BR", {
    weekday: "long",
    day: "numeric",
    month: "long",
  });

  const brandStyle = activeCompany?.accent_color
    ? ({ "--accent": activeCompany.accent_color } as CSSProperties)
    : undefined;

  return (
    <div
      ref={rootRef}
      style={brandStyle}
      className="min-h-screen bg-bg pb-24 lg:pb-8 lg:pl-24"
    >
      <a href="#painel" className="skip-link">
        Pular para o painel
      </a>

      <Dock active={view} onChange={setView} isAdmin={isAdmin} />

      <header className="sticky top-0 z-30 border-b border-line bg-bg/85 backdrop-blur-md">
        <div className="flex h-16 items-center justify-between gap-3 px-4 sm:px-6">
          <div className="flex min-w-0 items-center gap-3">
            {activeCompany?.logo_data && (
              <img
                src={activeCompany.logo_data}
                alt=""
                className="h-8 w-8 shrink-0 rounded-full border border-line object-cover"
              />
            )}
            <div className="min-w-0">
              <h1 className="truncate font-display text-lg font-semibold">
                {view === "overview" ? `${greeting()}, ${firstName}` : viewTitles[view]}
              </h1>
              <p className="hidden text-xs text-muted capitalize sm:block">{today}</p>
            </div>

            {/* Troca de empresa */}
            <div ref={companyRef} className="relative">
              <button
                type="button"
                onClick={() => setCompanyOpen((v) => !v)}
                aria-expanded={companyOpen}
                aria-haspopup="true"
                className="flex items-center gap-1.5 rounded-full border border-line px-3 py-1.5 text-xs font-medium text-muted transition-colors hover:text-ink"
              >
                <span className="h-1.5 w-1.5 rounded-full bg-accent" />
                <span className="max-w-28 truncate">{activeCompany?.name ?? "Empresa"}</span>
                <span aria-hidden="true" className="text-[9px]">▾</span>
              </button>
              {companyOpen && (
                <div
                  data-pop-panel
                  className="absolute left-0 top-10 z-40 w-64 overflow-clip rounded-[var(--radius-md)] border border-line bg-surface-2 py-2 shadow-[0_32px_64px_-32px_rgba(0,0,0,0.9)]"
                >
                  <p className="px-4 pb-2 pt-1 text-xs text-muted">Suas empresas</p>
                  {companies.map((company) => (
                    <button
                      key={company.id}
                      type="button"
                      onClick={() => void switchCompany(company.id)}
                      className={`flex w-full items-center justify-between px-4 py-2.5 text-left text-sm transition-colors hover:bg-white/[0.04] ${
                        company.id === activeCompanyId ? "font-semibold text-accent" : ""
                      }`}
                    >
                      {company.name}
                      {company.id === activeCompanyId && <span>✓</span>}
                    </button>
                  ))}
                  <form
                    onSubmit={(e) => {
                      e.preventDefault();
                      void createCompany();
                    }}
                    className="mt-1 flex gap-2 border-t border-line px-3 pt-3 pb-1"
                  >
                    <input
                      type="text"
                      value={newCompanyName}
                      onChange={(e) => setNewCompanyName(e.target.value)}
                      placeholder="Nova empresa…"
                      aria-label="Nome da nova empresa"
                      className="w-full rounded-full border border-line bg-surface px-3 py-1.5 text-xs outline-none focus:border-accent/60"
                    />
                    <button
                      type="submit"
                      className="shrink-0 rounded-full bg-accent px-3 py-1.5 text-xs font-semibold text-accent-ink"
                    >
                      Criar
                    </button>
                  </form>
                </div>
              )}
            </div>
          </div>

          <div className="flex items-center gap-2.5 sm:gap-3">
            <button
              type="button"
              onClick={() => setPaletteOpen(true)}
              className="hidden items-center gap-2 rounded-full border border-line px-4 py-2 text-sm text-muted transition-colors hover:text-ink md:flex"
            >
              <span aria-hidden="true">⌕</span>
              Buscar…
              <kbd className="rounded border border-line px-1.5 py-0.5 text-[10px]">Ctrl K</kbd>
            </button>

            {canManageTx && (
              <div ref={quickAddRef} className="relative">
                <button
                  type="button"
                  onClick={() => setQuickAddOpen((v) => !v)}
                  aria-expanded={quickAddOpen}
                  aria-haspopup="true"
                  className="rounded-full bg-accent px-4 py-2 text-sm font-semibold text-accent-ink transition-colors hover:bg-[#e6ff85]"
                >
                  <span className="sm:hidden">+</span>
                  <span className="hidden sm:inline">+ Novo</span>
                </button>
                {quickAddOpen && (
                  <div
                    data-pop-panel
                    className="absolute right-0 top-12 z-40 w-56 overflow-clip rounded-[var(--radius-md)] border border-line bg-surface-2 py-2 shadow-[0_32px_64px_-32px_rgba(0,0,0,0.9)]"
                  >
                    {[
                      {
                        label: "Nova transação",
                        hint: "Atalho: N",
                        action: () => setTxModalOpen(true),
                      },
                      {
                        label: "Novo cliente",
                        hint: "Cadastro completo",
                        action: () => setClientModal({ open: true, editing: null }),
                      },
                      ...(canManageStock
                        ? [
                            {
                              label: "Novo produto",
                              hint: "Item de estoque",
                              action: () => setProductModal({ open: true, editing: null }),
                            },
                          ]
                        : []),
                    ].map((item) => (
                      <button
                        key={item.label}
                        type="button"
                        onClick={() => {
                          setQuickAddOpen(false);
                          item.action();
                        }}
                        className="block w-full px-4 py-2.5 text-left transition-colors hover:bg-white/[0.04]"
                      >
                        <span className="block text-sm font-medium">{item.label}</span>
                        <span className="block text-xs text-muted">{item.hint}</span>
                      </button>
                    ))}
                  </div>
                )}
              </div>
            )}

            <NotificationsPopover
              alerts={alerts}
              onAllRead={() => {
                if (notifications.some((n) => !n.read_at)) {
                  void api.markAllNotificationsRead().then(refreshNotifications);
                }
                addToast("Notificações", "Todas marcadas como lidas.");
              }}
            />

            <div ref={menuRef} className="relative">
              <button
                type="button"
                onClick={() => setMenuOpen((v) => !v)}
                aria-expanded={menuOpen}
                aria-haspopup="true"
                aria-label="Menu da conta"
                className="flex h-9 w-9 items-center justify-center rounded-full bg-accent font-display text-sm font-semibold text-accent-ink"
              >
                {firstName.charAt(0).toUpperCase() || "N"}
              </button>
              {menuOpen && (
                <div
                  data-pop-panel
                  className="absolute right-0 top-12 z-40 w-52 overflow-clip rounded-[var(--radius-md)] border border-line bg-surface-2 py-2 shadow-[0_32px_64px_-32px_rgba(0,0,0,0.9)]"
                >
                  <p className="truncate border-b border-line px-4 pb-2 pt-1 text-xs text-muted">
                    {user?.email}
                    {user?.is_demo && (
                      <span className="ml-1.5 rounded-full bg-sky-400/15 px-1.5 py-0.5 text-[9px] font-bold text-sky-300">
                        DEMO
                      </span>
                    )}
                  </p>
                  <button
                    type="button"
                    onClick={() => {
                      setView("settings");
                      setMenuOpen(false);
                    }}
                    className="block w-full px-4 py-2.5 text-left text-sm transition-colors hover:bg-white/[0.04]"
                  >
                    Configurações
                  </button>
                  <button
                    type="button"
                    onClick={() => setTheme((t) => (t === "dark" ? "light" : "dark"))}
                    className="flex w-full items-center justify-between px-4 py-2.5 text-left text-sm transition-colors hover:bg-white/[0.04]"
                  >
                    <span>Tema {theme === "dark" ? "escuro" : "claro"}</span>
                    <span aria-hidden="true" className="text-muted">
                      {theme === "dark" ? "☾ → ☀" : "☀ → ☾"}
                    </span>
                  </button>
                  <button
                    type="button"
                    onClick={() => void handleLogout()}
                    className="block w-full border-t border-line px-4 py-2.5 text-left text-sm text-red-300 transition-colors hover:bg-white/[0.04]"
                  >
                    Sair
                  </button>
                </div>
              )}
            </div>
          </div>
        </div>
      </header>

      <main id="painel" className="p-4 sm:p-6">
        {loading && (
          <div className="space-y-6" aria-label="Carregando dados">
            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
              {Array.from({ length: 4 }).map((_, i) => (
                <div key={i} className="h-28 animate-pulse rounded-[var(--radius-md)] border border-line bg-surface" />
              ))}
            </div>
            <div className="h-80 animate-pulse rounded-[var(--radius-md)] border border-line bg-surface" />
          </div>
        )}

        {!loading && loadError && (
          <div className="flex flex-col items-center gap-4 rounded-[var(--radius-md)] border border-line bg-surface px-6 py-16 text-center">
            <p className="text-muted">Não foi possível carregar seus dados.</p>
            <button
              type="button"
              onClick={() => void loadData()}
              className="rounded-full bg-accent px-6 py-2.5 text-sm font-semibold text-accent-ink"
            >
              Tentar novamente
            </button>
          </div>
        )}

        {!loading && !loadError && (
          <div key={`${view}-${activeCompanyId}`}>
            {view === "overview" && user && (
              <OverviewView
                insights={insights}
                transactions={transactions}
                clients={clients}
                products={products}
                user={user}
                onNewTransaction={() => setTxModalOpen(true)}
                onNavigate={setView}
                onUpdateGoal={updateGoal}
              />
            )}
            {view === "transactions" && (
              <TransactionsView
                transactions={transactions}
                canManage={canManageTx}
                onNew={() => setTxModalOpen(true)}
                onOpen={setDrawerTx}
                onStatusChange={(id, status) => void changeTransactionStatus(id, status)}
                onDelete={(id) => deleteTransaction(id)}
                onImport={(rows) => void importCsv(rows)}
                onBulkStatus={(ids, status) => void bulkChangeStatus(ids, status)}
                onBulkDelete={(ids) => bulkDeleteTransactions(ids)}
                onBulkRemind={(ids) => void bulkRemindTransactions(ids)}
              />
            )}
            {view === "clients" && (
              <ClientsView
                clients={clients}
                canManage={canManageTx}
                onNew={() => setClientModal({ open: true, editing: null })}
                onOpen={setDrawerClient}
                onEdit={(client) => setClientModal({ open: true, editing: client })}
                onDelete={(id) => void deleteClient(id)}
                onImport={(rows) => void importClientsCsv(rows)}
              />
            )}
            {view === "deals" && (
              <DealsView canManage={canManageTx} addToast={addToast} onWon={() => void loadData()} />
            )}
            {view === "team" && user && activeCompanyId && (
              <TeamView
                companyId={activeCompanyId}
                currentUserId={user.id}
                companyRole={companyRole}
                addToast={addToast}
              />
            )}
            {view === "products" && (
              <ProductsView
                products={products}
                onNew={() => setProductModal({ open: true, editing: null })}
                onEdit={(product) => setProductModal({ open: true, editing: product })}
                onDelete={(id) => void deleteProduct(id)}
                onAdjustStock={(product, delta) => void adjustStock(product, delta)}
              />
            )}
            {view === "finance" && (
              <FinanceOpsView
                canManage={canManageStock}
                categoryThisMonth={insights.categoryThisMonth}
                addToast={addToast}
              />
            )}
            {view === "reports" && <ReportsView insights={insights} />}
            {view === "admin" && isAdmin && user && (
              <AdminView currentUserId={user.id} addToast={addToast} />
            )}
            {view === "settings" && user && (
              <SettingsView
                user={user}
                activity={activity}
                company={activeCompany}
                canManageCompany={canManageCompany}
                companiesSummary={companiesSummary}
                onSaved={setUser}
                onCompanySaved={saveCompany}
                onLogout={() => void handleLogout()}
                addToast={addToast}
              />
            )}
          </div>
        )}
      </main>

      <NewTransactionModal
        open={txModalOpen}
        clientNames={clients.map((c) => c.name)}
        products={products}
        categories={categories}
        onClose={() => setTxModalOpen(false)}
        onCreate={(tx) => void createTransaction(tx)}
      />
      <ClientModal
        open={clientModal.open}
        editing={clientModal.editing}
        onClose={() => setClientModal({ open: false, editing: null })}
        onSubmit={submitClient}
      />
      <ProductModal
        open={productModal.open}
        editing={productModal.editing}
        onClose={() => setProductModal({ open: false, editing: null })}
        onSubmit={submitProduct}
      />
      <TransactionDrawer
        transaction={drawerTx}
        activity={activity}
        companyRole={companyRole}
        onClose={() => setDrawerTx(null)}
        onStatusChange={(id, status) => void changeTransactionStatus(id, status)}
        onDelete={(id) => deleteTransaction(id)}
        onReceipt={(tx) => user && printReceipt(tx, user)}
        onApproved={approveTransaction}
        onAttached={attachTransaction}
        addToast={addToast}
      />
      <ClientDrawer
        client={drawerClient}
        transactions={transactions}
        onClose={() => setDrawerClient(null)}
        onEdit={(client) => setClientModal({ open: true, editing: client })}
        onShareChange={setClientShareToken}
      />
      <CommandPalette
        open={paletteOpen}
        commands={commands}
        searchItems={searchItems}
        onClose={() => setPaletteOpen(false)}
      />
      <ToastHost toasts={toasts} onDismiss={dismissToast} />
    </div>
  );
}
