import { useRef } from "react";
import { Link } from "react-router-dom";
import { gsap, useGSAP } from "../lib/gsap";
import { prefersReducedMotion } from "../lib/motion";
import { Navbar } from "../components/Navbar";
import { Footer } from "../components/Footer";

interface Release {
  version: string;
  date: string;
  title: string;
  tag: string;
  color: string;
  items: string[];
}

const releases: Release[] = [
  {
    version: "2.4",
    date: "Julho de 2026",
    title: "Gestão total",
    tag: "Novo",
    color: "#d9ff57",
    items: [
      "Multi-empresa: crie e alterne entre empresas sem sair do painel",
      "Contas a pagar/receber com data de vencimento e alertas de atraso",
      "Categorias personalizadas com relatório de movimentação",
      "Importação de transações via CSV e recibos em PDF",
      "Tema claro, atalhos de teclado (N, G+…) e log de auditoria",
    ],
  },
  {
    version: "2.3",
    date: "Junho de 2026",
    title: "Metas e comparativos",
    tag: "Melhoria",
    color: "#38bdf8",
    items: [
      "Meta de receita mensal com anel de progresso animado",
      "Comparativo de períodos no gráfico de receita",
      "Busca global no Ctrl+K encontra clientes, produtos e transações",
      "Notificações geradas dos seus dados (estoque, pendências, metas)",
    ],
  },
  {
    version: "2.2",
    date: "Maio de 2026",
    title: "Estoque integrado",
    tag: "Novo",
    color: "#f472b6",
    items: [
      "Módulo de estoque com alerta de reposição",
      "Vendas vinculadas a produtos com baixa automática",
      "Exportação das transações em CSV",
      "Painel administrativo com gestão de usuários",
    ],
  },
  {
    version: "2.0",
    date: "Abril de 2026",
    title: "Nova base",
    tag: "Marco",
    color: "#fbbf24",
    items: [
      "Autenticação com JWT e banco SQL",
      "Dashboard com dock de navegação e paleta de comandos",
      "Transações, clientes e relatórios em tempo real",
    ],
  },
];

export function Changelog() {
  const rootRef = useRef<HTMLDivElement>(null);

  useGSAP(
    () => {
      if (prefersReducedMotion()) {
        gsap.set("[data-reveal]", { opacity: 1 });
        return;
      }
      gsap.fromTo(
        "[data-head] [data-reveal]",
        { y: 24, opacity: 0 },
        { y: 0, opacity: 1, duration: 0.7, stagger: 0.08, ease: "power3.out", delay: 0.2 }
      );
      gsap.utils.toArray<HTMLElement>("[data-release]").forEach((release) => {
        gsap.fromTo(
          release.querySelectorAll("[data-reveal]"),
          { y: 30, opacity: 0 },
          {
            y: 0,
            opacity: 1,
            duration: 0.65,
            stagger: 0.06,
            ease: "power3.out",
            scrollTrigger: { trigger: release, start: "top 80%", once: true },
          }
        );
      });
    },
    { scope: rootRef }
  );

  return (
    <div ref={rootRef}>
      <Navbar />
      <main className="mx-auto max-w-4xl px-[var(--gutter)] pt-36 pb-[var(--section-space)]">
        <div data-head className="mb-20">
          <p data-reveal className="mb-4 text-sm font-medium tracking-widest text-accent uppercase">
            Novidades
          </p>
          <h1
            data-reveal
            className="font-display text-balance text-[length:var(--text-xl)] leading-[1.05] font-bold tracking-[-0.02em]"
          >
            O Nexus evolui toda semana.
          </h1>
          <p data-reveal className="mt-5 max-w-[34rem] leading-relaxed text-muted">
            Cada versão nasce do feedback de quem usa o sistema todos os dias.
            Confira o que mudou.
          </p>
        </div>

        <ol className="relative space-y-16 border-l border-line pl-8 sm:pl-12">
          {releases.map((release) => (
            <li key={release.version} data-release className="relative">
              <span
                aria-hidden="true"
                className="absolute top-1 -left-[2.57rem] flex h-4 w-4 items-center justify-center rounded-full border-2 border-bg sm:-left-[3.57rem]"
                style={{ backgroundColor: release.color }}
              />

              <div data-reveal className="flex flex-wrap items-center gap-3">
                <span className="tabular font-display text-2xl font-bold">
                  v{release.version}
                </span>
                <span
                  className="rounded-full px-2.5 py-1 text-[11px] font-bold uppercase"
                  style={{ backgroundColor: `${release.color}1f`, color: release.color }}
                >
                  {release.tag}
                </span>
                <span className="text-sm text-muted">{release.date}</span>
              </div>

              <h2 data-reveal className="font-display mt-3 text-xl font-semibold">
                {release.title}
              </h2>

              <ul className="mt-4 space-y-2.5">
                {release.items.map((item) => (
                  <li key={item} data-reveal className="flex items-start gap-3 text-sm leading-relaxed text-muted">
                    <span
                      aria-hidden="true"
                      className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full"
                      style={{ backgroundColor: release.color }}
                    />
                    {item}
                  </li>
                ))}
              </ul>
            </li>
          ))}
        </ol>

        <div className="mt-20 rounded-[var(--radius-lg)] border border-line bg-surface p-8 text-center">
          <p className="font-display text-lg font-semibold">
            Quer experimentar as novidades?
          </p>
          <Link
            to="/cadastro"
            className="mt-4 inline-flex rounded-full bg-accent px-7 py-3 text-sm font-semibold text-accent-ink transition-colors hover:bg-[#e6ff85]"
          >
            Criar conta gratuita →
          </Link>
        </div>
      </main>
      <Footer />
    </div>
  );
}
