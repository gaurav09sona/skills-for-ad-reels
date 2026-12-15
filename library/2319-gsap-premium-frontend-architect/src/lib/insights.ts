import type { Transaction } from "./api";

export interface SeriesPoint {
  label: string;
  value: number;
}

export interface Insights {
  monthRevenue: number;
  revenueDelta: number | null;
  monthExpenses: number;
  expensesDelta: number | null;
  balance: number;
  pendingCount: number;
  pendingTotal: number;
  monthlyRevenue: SeriesPoint[];
  monthlyExpenses: SeriesPoint[];
  monthlyRevenuePrev: SeriesPoint[];
  dailyRevenue: SeriesPoint[];
  dailyExpenses: SeriesPoint[];
  dailyRevenuePrev: SeriesPoint[];
  revenueSpark: number[];
  expensesSpark: number[];
  topClients: { name: string; total: number }[];
  statusBreakdown: { status: string; count: number; share: number }[];
  categoryBreakdown: { label: string; total: number }[];
  categoryThisMonth: Map<string, number>;
  upcoming: Transaction[];
  overdue: Transaction[];
  pendingApproval: Transaction[];
  projectedNextMonth: number | null;
}

/* Regressão linear simples (mínimos quadrados) sobre os últimos N meses */
function linearProjection(values: number[]): number | null {
  const recent = values.slice(-6).filter((_, i, arr) => i < arr.length);
  if (recent.length < 3 || recent.every((v) => v === 0)) return null;

  const n = recent.length;
  const xs = recent.map((_, i) => i);
  const sumX = xs.reduce((a, b) => a + b, 0);
  const sumY = recent.reduce((a, b) => a + b, 0);
  const sumXY = xs.reduce((sum, x, i) => sum + x * recent[i], 0);
  const sumXX = xs.reduce((sum, x) => sum + x * x, 0);

  const denom = n * sumXX - sumX * sumX;
  if (denom === 0) return null;

  const slope = (n * sumXY - sumX * sumY) / denom;
  const intercept = (sumY - slope * sumX) / n;
  const next = slope * n + intercept;
  return Math.max(0, Math.round(next));
}

const MONTH_LABELS = [
  "jan", "fev", "mar", "abr", "mai", "jun",
  "jul", "ago", "set", "out", "nov", "dez",
];

function isRevenue(tx: Transaction): boolean {
  return tx.type === "Venda" || tx.type === "Serviço";
}

function sameMonth(date: Date, ref: Date): boolean {
  return (
    date.getFullYear() === ref.getFullYear() &&
    date.getMonth() === ref.getMonth()
  );
}

function delta(current: number, previous: number): number | null {
  if (previous <= 0) return null;
  return ((current - previous) / previous) * 100;
}

export function computeInsights(transactions: Transaction[]): Insights {
  const now = new Date();
  const prevMonth = new Date(now.getFullYear(), now.getMonth() - 1, 1);

  let monthRevenue = 0;
  let prevRevenue = 0;
  let monthExpenses = 0;
  let prevExpenses = 0;
  let balance = 0;
  let pendingCount = 0;
  let pendingTotal = 0;

  const monthlyRevenue: SeriesPoint[] = [];
  const monthlyExpenses: SeriesPoint[] = [];
  const monthlyRevenuePrev: SeriesPoint[] = [];
  const monthKeys: string[] = [];
  const prevMonthKeys: string[] = [];
  for (let i = 11; i >= 0; i--) {
    const d = new Date(now.getFullYear(), now.getMonth() - i, 1);
    monthKeys.push(`${d.getFullYear()}-${d.getMonth()}`);
    monthlyRevenue.push({ label: MONTH_LABELS[d.getMonth()], value: 0 });
    monthlyExpenses.push({ label: MONTH_LABELS[d.getMonth()], value: 0 });

    const p = new Date(now.getFullYear(), now.getMonth() - i - 12, 1);
    prevMonthKeys.push(`${p.getFullYear()}-${p.getMonth()}`);
    monthlyRevenuePrev.push({
      label: `${MONTH_LABELS[p.getMonth()]} (ano anterior)`,
      value: 0,
    });
  }

  const dailyRevenue: SeriesPoint[] = [];
  const dailyExpenses: SeriesPoint[] = [];
  const dailyRevenuePrev: SeriesPoint[] = [];
  const dayKeys: string[] = [];
  const prevDayKeys: string[] = [];
  for (let i = 29; i >= 0; i--) {
    const d = new Date(now.getFullYear(), now.getMonth(), now.getDate() - i);
    dayKeys.push(d.toDateString());
    dailyRevenue.push({
      label: `${String(d.getDate()).padStart(2, "0")}/${String(d.getMonth() + 1).padStart(2, "0")}`,
      value: 0,
    });
    dailyExpenses.push({
      label: `${String(d.getDate()).padStart(2, "0")}/${String(d.getMonth() + 1).padStart(2, "0")}`,
      value: 0,
    });

    const p = new Date(now.getFullYear(), now.getMonth(), now.getDate() - i - 30);
    prevDayKeys.push(p.toDateString());
    dailyRevenuePrev.push({
      label: `${String(p.getDate()).padStart(2, "0")}/${String(p.getMonth() + 1).padStart(2, "0")} (período anterior)`,
      value: 0,
    });
  }

  const clientTotals = new Map<string, number>();
  const statusCounts = new Map<string, number>();
  const categoryTotals = new Map<string, number>();
  const categoryThisMonth = new Map<string, number>();
  const upcoming: Transaction[] = [];
  const overdue: Transaction[] = [];
  const pendingApproval: Transaction[] = [];
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  const weekAhead = new Date(today.getTime() + 7 * 86400000);

  for (const tx of transactions) {
    const date = new Date(tx.created_at);
    const revenue = isRevenue(tx);

    const categoryLabel = tx.category || "Sem categoria";
    categoryTotals.set(
      categoryLabel,
      (categoryTotals.get(categoryLabel) ?? 0) + tx.value
    );
    if (sameMonth(date, now)) {
      categoryThisMonth.set(
        categoryLabel,
        (categoryThisMonth.get(categoryLabel) ?? 0) + tx.value
      );
    }

    if (tx.needs_approval) pendingApproval.push(tx);

    if (tx.due_date && tx.status !== "Pago") {
      const due = new Date(`${tx.due_date}T00:00:00`);
      if (due < today) overdue.push(tx);
      else if (due <= weekAhead) upcoming.push(tx);
    }

    if (sameMonth(date, now)) {
      if (revenue) monthRevenue += tx.value;
      else monthExpenses += tx.value;
    }
    if (sameMonth(date, prevMonth)) {
      if (revenue) prevRevenue += tx.value;
      else prevExpenses += tx.value;
    }

    if (tx.status === "Pago") {
      balance += revenue ? tx.value : -tx.value;
    }
    if (tx.status === "Pendente") {
      pendingCount += 1;
      pendingTotal += tx.value;
    }

    const monthKey = `${date.getFullYear()}-${date.getMonth()}`;
    const monthIndex = monthKeys.indexOf(monthKey);
    if (monthIndex >= 0) {
      if (revenue) monthlyRevenue[monthIndex].value += tx.value;
      else monthlyExpenses[monthIndex].value += tx.value;
    }

    const dayIndex = dayKeys.indexOf(date.toDateString());
    if (revenue) {
      const prevMonthIndex = prevMonthKeys.indexOf(monthKey);
      if (prevMonthIndex >= 0) monthlyRevenuePrev[prevMonthIndex].value += tx.value;

      if (dayIndex >= 0) dailyRevenue[dayIndex].value += tx.value;

      const prevDayIndex = prevDayKeys.indexOf(date.toDateString());
      if (prevDayIndex >= 0) dailyRevenuePrev[prevDayIndex].value += tx.value;

      clientTotals.set(tx.name, (clientTotals.get(tx.name) ?? 0) + tx.value);
    } else if (dayIndex >= 0) {
      dailyExpenses[dayIndex].value += tx.value;
    }

    statusCounts.set(tx.status, (statusCounts.get(tx.status) ?? 0) + 1);
  }

  upcoming.sort((a, b) => (a.due_date ?? "").localeCompare(b.due_date ?? ""));
  overdue.sort((a, b) => (a.due_date ?? "").localeCompare(b.due_date ?? ""));

  const categoryBreakdown = [...categoryTotals.entries()]
    .map(([label, total]) => ({ label, total }))
    .sort((a, b) => b.total - a.total)
    .slice(0, 6);

  const topClients = [...clientTotals.entries()]
    .map(([name, total]) => ({ name, total }))
    .sort((a, b) => b.total - a.total)
    .slice(0, 5);

  const total = transactions.length || 1;
  const statusBreakdown = ["Pago", "Agendado", "Pendente"].map((status) => {
    const count = statusCounts.get(status) ?? 0;
    return { status, count, share: (count / total) * 100 };
  });

  return {
    monthRevenue,
    revenueDelta: delta(monthRevenue, prevRevenue),
    monthExpenses,
    expensesDelta: delta(monthExpenses, prevExpenses),
    balance,
    pendingCount,
    pendingTotal,
    monthlyRevenue,
    monthlyExpenses,
    monthlyRevenuePrev,
    dailyRevenue,
    dailyExpenses,
    dailyRevenuePrev,
    revenueSpark: monthlyRevenue.slice(-8).map((p) => p.value),
    expensesSpark: monthlyExpenses.slice(-8).map((p) => p.value),
    topClients,
    statusBreakdown,
    categoryBreakdown,
    categoryThisMonth,
    upcoming: upcoming.slice(0, 5),
    overdue: overdue.slice(0, 5),
    pendingApproval,
    projectedNextMonth: linearProjection(monthlyRevenue.map((p) => p.value)),
  };
}
