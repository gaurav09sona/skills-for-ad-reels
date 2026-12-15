import { useRef } from "react";
import { gsap, useGSAP } from "../lib/gsap";
import { createSectionReveal } from "../lib/reveal";

type Mark = "yes" | "no" | "partial";

interface Row {
  label: string;
  sheets: Mark;
  legacy: Mark;
  nexus: Mark;
}

const rows: Row[] = [
  { label: "Atualização em tempo real", sheets: "no", legacy: "partial", nexus: "yes" },
  { label: "Fluxo de aprovação por valor", sheets: "no", legacy: "partial", nexus: "yes" },
  { label: "Permissões por papel e módulo", sheets: "no", legacy: "yes", nexus: "yes" },
  { label: "Backup automático diário", sheets: "no", legacy: "partial", nexus: "yes" },
  { label: "Múltiplas empresas em uma conta", sheets: "partial", legacy: "no", nexus: "yes" },
  { label: "API e integrações externas", sheets: "no", legacy: "partial", nexus: "yes" },
  { label: "Auditoria completa de atividades", sheets: "no", legacy: "partial", nexus: "yes" },
  { label: "Autenticação em dois fatores", sheets: "no", legacy: "no", nexus: "yes" },
];

const badges = [
  { label: "LGPD" , detail: "Conformidade total" },
  { label: "AES-256", detail: "Criptografia em repouso" },
  { label: "Backups diários", detail: "Retenção de 30 dias" },
  { label: "99,9% uptime", detail: "SLA monitorado" },
  { label: "Servidores no Brasil", detail: "Dados nunca saem do país" },
];

function MarkIcon({ mark }: { mark: Mark }) {
  if (mark === "yes") {
    return (
      <span className="mx-auto flex h-6 w-6 items-center justify-center rounded-full bg-accent/15 text-xs text-accent">
        ✓
      </span>
    );
  }
  if (mark === "partial") {
    return (
      <span className="mx-auto flex h-6 w-6 items-center justify-center rounded-full bg-amber-400/10 text-xs text-amber-300">
        ~
      </span>
    );
  }
  return (
    <span className="mx-auto flex h-6 w-6 items-center justify-center rounded-full bg-white/5 text-xs text-muted/60">
      ✗
    </span>
  );
}

export function Comparison() {
  const sectionRef = useRef<HTMLElement>(null);

  useGSAP(
    () => {
      const section = sectionRef.current;
      if (!section) return;

      const mm = gsap.matchMedia();
      mm.add("(prefers-reduced-motion: no-preference)", () => {
        createSectionReveal({
          section,
          items: section.querySelectorAll("[data-reveal]"),
          stagger: 0.05,
        });
      });
    },
    { scope: sectionRef }
  );

  return (
    <section
      id="comparativo"
      ref={sectionRef}
      aria-labelledby="comparativo-titulo"
      className="border-t border-line"
    >
      <div className="mx-auto max-w-[90rem] px-[var(--gutter)] py-[var(--section-space)]">
        <div className="mx-auto max-w-[36rem] text-center">
          <p data-reveal className="mb-4 text-sm font-medium tracking-widest text-accent uppercase">
            <span className="tabular">06</span> · Comparativo
          </p>
          <h2
            id="comparativo-titulo"
            data-reveal
            className="font-display text-balance text-[length:var(--text-xl)] leading-[1.05] font-semibold tracking-[-0.02em]"
          >
            Menos planilha, menos sistema legado.
          </h2>
        </div>

        <div data-reveal className="mt-14 overflow-x-auto">
          <table className="w-full min-w-[36rem] border-separate border-spacing-0">
            <thead>
              <tr>
                <th scope="col" className="border-b border-line px-4 py-4 text-left text-sm font-medium text-muted">
                  Recurso
                </th>
                <th scope="col" className="border-b border-line px-4 py-4 text-center text-sm font-medium text-muted">
                  Planilhas
                </th>
                <th scope="col" className="border-b border-line px-4 py-4 text-center text-sm font-medium text-muted">
                  ERP tradicional
                </th>
                <th
                  scope="col"
                  className="rounded-t-[var(--radius-md)] border-b border-x border-accent/30 bg-accent/[0.06] px-4 py-4 text-center text-sm font-semibold text-accent"
                >
                  Nexus
                </th>
              </tr>
            </thead>
            <tbody>
              {rows.map((row, index) => (
                <tr key={row.label}>
                  <th
                    scope="row"
                    className={`px-4 py-4 text-left text-sm font-medium ${
                      index === rows.length - 1 ? "" : "border-b border-line"
                    }`}
                  >
                    {row.label}
                  </th>
                  <td className={`px-4 py-4 ${index === rows.length - 1 ? "" : "border-b border-line"}`}>
                    <MarkIcon mark={row.sheets} />
                  </td>
                  <td className={`px-4 py-4 ${index === rows.length - 1 ? "" : "border-b border-line"}`}>
                    <MarkIcon mark={row.legacy} />
                  </td>
                  <td
                    className={`border-x border-accent/30 bg-accent/[0.04] px-4 py-4 ${
                      index === rows.length - 1 ? "rounded-b-[var(--radius-md)] border-b" : ""
                    }`}
                  >
                    <MarkIcon mark={row.nexus} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <ul
          data-reveal
          className="mt-14 flex flex-wrap items-center justify-center gap-x-10 gap-y-6"
        >
          {badges.map((badge) => (
            <li key={badge.label} className="flex items-center gap-3">
              <span
                aria-hidden="true"
                className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full border border-line text-xs text-accent"
              >
                ✓
              </span>
              <span>
                <span className="block text-sm font-semibold">{badge.label}</span>
                <span className="block text-xs text-muted">{badge.detail}</span>
              </span>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
