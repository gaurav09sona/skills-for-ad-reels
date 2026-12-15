import { useEffect, useRef, useState } from "react";
import { useParams } from "react-router-dom";
import { gsap, useGSAP } from "../lib/gsap";
import { prefersReducedMotion } from "../lib/motion";
import { api, ApiError, formatBRL, type PublicPortalData } from "../lib/api";

const statusStyles: Record<string, string> = {
  Pago: "bg-accent/10 text-accent",
  Agendado: "bg-sky-400/10 text-sky-300",
  Pendente: "bg-amber-400/10 text-amber-300",
};

export function PublicPortal() {
  const { token } = useParams<{ token: string }>();
  const [data, setData] = useState<PublicPortalData | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const rootRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!token) return;
    api
      .publicPortal(token)
      .then(setData)
      .catch((err) => setError(err instanceof ApiError ? err.message : "Não foi possível carregar."))
      .finally(() => setLoading(false));
  }, [token]);

  useGSAP(
    () => {
      if (!data || prefersReducedMotion()) return;
      gsap.fromTo(
        "[data-reveal]",
        { y: 20, opacity: 0 },
        { y: 0, opacity: 1, duration: 0.6, stagger: 0.08, ease: "power3.out" }
      );
    },
    { scope: rootRef, dependencies: [data] }
  );

  const accent = data?.company.accent_color || "#d9ff57";
  const style = { "--accent": accent } as React.CSSProperties;

  return (
    <div ref={rootRef} style={style} className="min-h-screen bg-bg px-[var(--gutter)] py-16">
      <div className="mx-auto max-w-2xl">
        {loading && <p className="text-center text-muted">Carregando…</p>}

        {!loading && error && (
          <div className="rounded-[var(--radius-lg)] border border-line bg-surface p-10 text-center">
            <p className="font-display text-lg font-semibold">Link indisponível</p>
            <p className="mt-2 text-sm text-muted">{error}</p>
          </div>
        )}

        {!loading && data && (
          <>
            <div data-reveal className="mb-10 flex items-center gap-3">
              {data.company.logo_data ? (
                <img
                  src={data.company.logo_data}
                  alt=""
                  className="h-10 w-10 rounded-full border border-line object-cover"
                />
              ) : (
                <span className="flex h-10 w-10 items-center justify-center rounded-full bg-accent/15 font-display text-sm font-semibold text-accent">
                  {data.company.name.charAt(0).toUpperCase()}
                </span>
              )}
              <div>
                <p className="font-display font-semibold">{data.company.name}</p>
                <p className="text-xs text-muted">Portal do cliente · somente leitura</p>
              </div>
            </div>

            <div
              data-reveal
              className="rounded-[var(--radius-lg)] border border-accent/25 bg-surface p-8"
            >
              <p className="text-sm text-muted">Olá, {data.client.name}</p>
              <p className="mt-1 text-sm text-muted">Total pago até o momento</p>
              <p className="tabular mt-2 font-display text-4xl font-bold tracking-tight text-accent">
                {formatBRL(data.totalPaid)}
              </p>
            </div>

            <section data-reveal className="mt-8 overflow-x-auto rounded-[var(--radius-lg)] border border-line bg-surface">
              <div className="border-b border-line px-6 py-5">
                <h2 className="font-display font-semibold">Histórico</h2>
              </div>
              <table className="w-full min-w-[28rem] text-left text-sm">
                <thead>
                  <tr className="border-b border-line text-xs text-muted">
                    <th scope="col" className="px-6 py-3 font-medium">Data</th>
                    <th scope="col" className="px-6 py-3 font-medium">Tipo</th>
                    <th scope="col" className="px-6 py-3 font-medium">Valor</th>
                    <th scope="col" className="px-6 py-3 font-medium">Status</th>
                  </tr>
                </thead>
                <tbody>
                  {data.transactions.length === 0 && (
                    <tr>
                      <td colSpan={4} className="px-6 py-10 text-center text-muted">
                        Nenhum registro ainda.
                      </td>
                    </tr>
                  )}
                  {data.transactions.map((tx, i) => (
                    <tr key={i} className="border-b border-line/60 last:border-b-0">
                      <td className="tabular px-6 py-3.5 text-muted">
                        {new Date(tx.created_at).toLocaleDateString("pt-BR")}
                      </td>
                      <td className="px-6 py-3.5">{tx.type}</td>
                      <td className="tabular px-6 py-3.5 font-medium">{formatBRL(tx.value)}</td>
                      <td className="px-6 py-3.5">
                        <span className={`rounded-full px-3 py-1 text-xs font-medium ${statusStyles[tx.status] ?? ""}`}>
                          {tx.status}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </section>

            <p data-reveal className="mt-8 text-center text-xs text-muted">
              Gerado por <span className="font-medium text-ink">Nexus</span> — sistema de
              gerenciamento empresarial.
            </p>
          </>
        )}
      </div>
    </div>
  );
}
