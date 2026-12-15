import { formatBRL, type Transaction, type User } from "./api";

/* Recibo imprimível — abre em nova janela com CSS próprio de impressão */
export function printReceipt(tx: Transaction, user: User): void {
  const win = window.open("", "_blank", "width=760,height=920");
  if (!win) return;

  const issuer = user.company || `${user.name} (Nexus)`;
  const issued = new Date(tx.created_at).toLocaleDateString("pt-BR", {
    day: "2-digit",
    month: "long",
    year: "numeric",
  });
  const due = tx.due_date
    ? new Date(`${tx.due_date}T00:00:00`).toLocaleDateString("pt-BR")
    : "—";
  const isRevenue = tx.type !== "Compra";

  win.document.write(`<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8" />
<title>Recibo NX-${String(tx.id).padStart(5, "0")}</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body {
    font-family: "Segoe UI", system-ui, sans-serif;
    color: #16181d;
    background: #fff;
    padding: 48px;
    max-width: 720px;
    margin: 0 auto;
  }
  .head { display: flex; justify-content: space-between; align-items: flex-start; padding-bottom: 24px; border-bottom: 2px solid #16181d; }
  .brand { font-size: 22px; font-weight: 800; letter-spacing: -0.5px; }
  .brand span { color: #8aa813; }
  .doc { text-align: right; }
  .doc h1 { font-size: 13px; text-transform: uppercase; letter-spacing: 2px; color: #666; }
  .doc p { font-size: 20px; font-weight: 700; font-variant-numeric: tabular-nums; }
  .meta { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin: 28px 0; }
  .meta div { border: 1px solid #ddd; border-radius: 10px; padding: 14px 16px; }
  .meta h2 { font-size: 10px; text-transform: uppercase; letter-spacing: 1.5px; color: #888; margin-bottom: 6px; }
  .meta p { font-size: 14px; font-weight: 600; }
  table { width: 100%; border-collapse: collapse; margin: 8px 0 24px; }
  th { text-align: left; font-size: 10px; text-transform: uppercase; letter-spacing: 1.5px; color: #888; padding: 10px 4px; border-bottom: 1px solid #ddd; }
  th:last-child, td:last-child { text-align: right; }
  td { padding: 14px 4px; font-size: 14px; border-bottom: 1px solid #eee; }
  .total { display: flex; justify-content: flex-end; gap: 40px; align-items: baseline; padding: 16px 4px; }
  .total span { font-size: 12px; text-transform: uppercase; letter-spacing: 1.5px; color: #888; }
  .total strong { font-size: 26px; font-variant-numeric: tabular-nums; }
  .status { display: inline-block; margin-top: 6px; padding: 4px 12px; border-radius: 99px; font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 1px; }
  .status.pago { background: #e8f5c8; color: #3d5202; }
  .status.outro { background: #fdf1cd; color: #7a5a00; }
  .foot { margin-top: 48px; padding-top: 16px; border-top: 1px solid #ddd; display: flex; justify-content: space-between; font-size: 11px; color: #888; }
  .assinatura { margin-top: 72px; text-align: center; }
  .assinatura .linha { border-top: 1px solid #16181d; width: 280px; margin: 0 auto 8px; }
  .assinatura p { font-size: 12px; color: #555; }
  @media print { body { padding: 24px; } }
</style>
</head>
<body>
  <div class="head">
    <div>
      <p class="brand">Nexus<span>.</span></p>
      <p style="font-size:13px;color:#666;margin-top:4px;">${issuer}</p>
    </div>
    <div class="doc">
      <h1>Recibo de ${isRevenue ? "venda" : "pagamento"}</h1>
      <p>NX-${String(tx.id).padStart(5, "0")}</p>
      <span class="status ${tx.status === "Pago" ? "pago" : "outro"}">${tx.status}</span>
    </div>
  </div>

  <div class="meta">
    <div>
      <h2>${isRevenue ? "Cliente" : "Fornecedor"}</h2>
      <p>${tx.name}</p>
    </div>
    <div>
      <h2>Emissão</h2>
      <p>${issued}</p>
    </div>
    <div>
      <h2>Categoria</h2>
      <p>${tx.category || "—"}</p>
    </div>
    <div>
      <h2>Vencimento</h2>
      <p>${due}</p>
    </div>
  </div>

  <table>
    <thead>
      <tr><th>Descrição</th><th>Tipo</th><th>Valor</th></tr>
    </thead>
    <tbody>
      <tr>
        <td>${tx.type} — ${tx.name}</td>
        <td>${tx.type}</td>
        <td style="font-variant-numeric:tabular-nums;">${formatBRL(tx.value)}</td>
      </tr>
    </tbody>
  </table>

  <div class="total">
    <span>Total</span>
    <strong>${formatBRL(tx.value)}</strong>
  </div>

  <div class="assinatura">
    <div class="linha"></div>
    <p>${user.name}</p>
  </div>

  <div class="foot">
    <span>Documento gerado pelo Nexus — Sistema de Gerenciamento Empresarial</span>
    <span>${new Date().toLocaleString("pt-BR")}</span>
  </div>
  <script>window.addEventListener("load", function(){ window.print(); });</script>
</body>
</html>`);
  win.document.close();
  win.focus();
}
