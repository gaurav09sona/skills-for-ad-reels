import type { Client, Transaction } from "./api";
import type { Insights } from "./insights";
import { formatBRL } from "./api";

export type InsightTone = "positive" | "warning" | "neutral";

export interface SmartInsight {
  id: string;
  tone: InsightTone;
  title: string;
  description: string;
}

function isRevenue(tx: Transaction): boolean {
  return tx.type === "Venda" || tx.type === "Serviço";
}

function sameMonth(date: Date, ref: Date): boolean {
  return date.getFullYear() === ref.getFullYear() && date.getMonth() === ref.getMonth();
}

/* Motor de regras sobre os dados já carregados — sem chamadas externas.
   Cada regra só entra na lista se ultrapassar um limiar mínimo de relevância,
   para não virar ruído. Ordenado por tom (alerta primeiro). */
export function computeSmartInsights(
  transactions: Transaction[],
  clients: Client[],
  insights: Insights
): SmartInsight[] {
  const list: SmartInsight[] = [];
  const now = new Date();
  const prevMonth = new Date(now.getFullYear(), now.getMonth() - 1, 1);

  if (insights.revenueDelta !== null && insights.revenueDelta >= 15) {
    list.push({
      id: "receita-alta",
      tone: "positive",
      title: "Receita em alta",
      description: `Cresceu ${insights.revenueDelta.toFixed(0)}% em relação ao mês passado — ritmo bem acima do normal.`,
    });
  } else if (insights.revenueDelta !== null && insights.revenueDelta <= -15) {
    list.push({
      id: "receita-baixa",
      tone: "warning",
      title: "Receita em queda",
      description: `Caiu ${Math.abs(insights.revenueDelta).toFixed(0)}% em relação ao mês passado. Vale investigar o motivo.`,
    });
  }

  if (insights.expensesDelta !== null && insights.expensesDelta >= 20) {
    list.push({
      id: "despesa-alta",
      tone: "warning",
      title: "Despesas cresceram rápido",
      description: `${insights.expensesDelta.toFixed(0)}% a mais que o mês passado. Confira se há gastos fora do padrão.`,
    });
  }

  // Categoria com maior alta este mês vs. mês anterior (só despesas, com piso de relevância)
  const catThisMonth = new Map<string, number>();
  const catPrevMonth = new Map<string, number>();
  for (const tx of transactions) {
    if (isRevenue(tx)) continue;
    const date = new Date(tx.created_at);
    const label = tx.category || "Sem categoria";
    if (sameMonth(date, now)) catThisMonth.set(label, (catThisMonth.get(label) ?? 0) + tx.value);
    else if (sameMonth(date, prevMonth)) catPrevMonth.set(label, (catPrevMonth.get(label) ?? 0) + tx.value);
  }
  let worstCategory: { label: string; pct: number; value: number } | null = null;
  for (const [label, value] of catThisMonth) {
    const prev = catPrevMonth.get(label) ?? 0;
    if (value < 500 || prev <= 0) continue;
    const pct = ((value - prev) / prev) * 100;
    if (pct >= 30 && (!worstCategory || pct > worstCategory.pct)) {
      worstCategory = { label, pct, value };
    }
  }
  if (worstCategory) {
    list.push({
      id: "categoria-alta",
      tone: "warning",
      title: `Alta em "${worstCategory.label}"`,
      description: `${formatBRL(worstCategory.value)} este mês, ${worstCategory.pct.toFixed(0)}% a mais que o mês passado.`,
    });
  }

  // Concentração de receita em um único cliente
  const topClient = insights.topClients[0];
  const totalClientRevenue = insights.topClients.reduce((sum, c) => sum + c.total, 0);
  if (topClient && totalClientRevenue > 0) {
    const share = (topClient.total / totalClientRevenue) * 100;
    if (share >= 40) {
      list.push({
        id: "concentracao-cliente",
        tone: "warning",
        title: "Receita concentrada",
        description: `"${topClient.name}" responde por ${share.toFixed(0)}% da receita dos seus principais clientes — vale diversificar a carteira.`,
      });
    }
  }

  if (insights.overdue.length > 0) {
    const total = insights.overdue.reduce((sum, tx) => sum + tx.value, 0);
    list.push({
      id: "atrasos",
      tone: "warning",
      title: "Cobranças em atraso",
      description: `${insights.overdue.length} transaç${insights.overdue.length > 1 ? "ões somam" : "ão soma"} ${formatBRL(total)} vencidas. Considere enviar um lembrete.`,
    });
  }

  // Clientes ativos sem nenhuma compra nos últimos 60 dias
  const lastPurchase = new Map<string, number>();
  for (const tx of transactions) {
    if (!isRevenue(tx)) continue;
    const time = new Date(tx.created_at).getTime();
    if (!lastPurchase.has(tx.name) || time > lastPurchase.get(tx.name)!) {
      lastPurchase.set(tx.name, time);
    }
  }
  const sixtyDaysAgo = Date.now() - 60 * 86400000;
  const inactive = clients.filter(
    (c) => c.status === "Ativo" && (lastPurchase.get(c.name) ?? 0) < sixtyDaysAgo && lastPurchase.has(c.name)
  );
  if (inactive.length >= 2) {
    list.push({
      id: "clientes-inativos",
      tone: "neutral",
      title: "Clientes sem comprar há um tempo",
      description: `${inactive.length} clientes ativos não compram há mais de 60 dias. Um contato pode reengajá-los.`,
    });
  }

  // Margem do mês
  if (insights.monthRevenue > 0) {
    const margin = ((insights.monthRevenue - insights.monthExpenses) / insights.monthRevenue) * 100;
    if (margin < 10) {
      list.push({
        id: "margem-baixa",
        tone: "warning",
        title: "Margem apertada este mês",
        description: `Margem de ${margin.toFixed(0)}% — despesas estão consumindo quase toda a receita do mês.`,
      });
    }
  }

  // Projeção de crescimento
  if (insights.projectedNextMonth !== null && insights.monthRevenue > 0) {
    const growth = ((insights.projectedNextMonth - insights.monthRevenue) / insights.monthRevenue) * 100;
    if (growth >= 10) {
      list.push({
        id: "projecao-alta",
        tone: "positive",
        title: "Projeção positiva",
        description: `Mantendo o ritmo, a receita do próximo mês deve chegar a ${formatBRL(insights.projectedNextMonth)}.`,
      });
    }
  }

  const order: Record<InsightTone, number> = { warning: 0, neutral: 1, positive: 2 };
  return list.sort((a, b) => order[a.tone] - order[b.tone]).slice(0, 6);
}
