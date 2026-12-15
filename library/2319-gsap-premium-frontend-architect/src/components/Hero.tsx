import { useEffect, useRef, useState } from "react";
import { gsap, SplitText, useGSAP } from "../lib/gsap";
import {
  DESKTOP_QUERY,
  COARSE_POINTER_QUERY,
  prefersReducedMotion,
} from "../lib/motion";
import { MagneticButton } from "./MagneticButton";

interface HeroProps {
  ready: boolean;
}

const previewBars = [38, 52, 44, 61, 55, 72, 64, 84, 78, 92, 88, 100];

type PreviewTab = "receita" | "estoque" | "clientes";

const previewStock = [
  { name: "Notebook Pro 15\"", stock: 14, min: 5, pct: 78 },
  { name: "Mouse sem fio", stock: 4, min: 10, pct: 22 },
  { name: "Cabo HDMI 2m", stock: 2, min: 20, pct: 8 },
];

const previewClients = [
  { name: "Construtora Ramos", value: "R$ 214 mil", pct: 100 },
  { name: "Mercado Andrade", value: "R$ 167 mil", pct: 78 },
  { name: "Tech Supply Co.", value: "R$ 122 mil", pct: 57 },
];

export function Hero({ ready }: HeroProps) {
  const sectionRef = useRef<HTMLElement>(null);
  const [tab, setTab] = useState<PreviewTab>("receita");

  const { contextSafe } = useGSAP({ scope: sectionRef });

  // Demo interativa: troca de aba com fade + slide
  useGSAP(
    () => {
      if (prefersReducedMotion()) return;
      gsap.fromTo(
        "[data-tab-content]",
        { y: 12, opacity: 0 },
        { y: 0, opacity: 1, duration: 0.4, ease: "power3.out" }
      );
      gsap.fromTo(
        "[data-preview-bar]",
        { scaleY: 0, transformOrigin: "bottom" },
        { scaleY: 1, duration: 0.5, stagger: 0.03, ease: "power3.out" }
      );
      gsap.fromTo(
        "[data-preview-hbar]",
        { scaleX: 0, transformOrigin: "left center" },
        { scaleX: 1, duration: 0.55, stagger: 0.08, ease: "power3.out" }
      );
    },
    { scope: sectionRef, dependencies: [tab] }
  );

  useEffect(() => {
    if (!ready) return;

    if (prefersReducedMotion()) {
      gsap.set("[data-reveal]", { opacity: 1 });
      return;
    }

    let cancelled = false;

    const run = contextSafe(() => {
      if (cancelled || !sectionRef.current) return;

      const title = sectionRef.current.querySelector("[data-title]");
      if (!title) return;

      const split = SplitText.create(title, {
        type: "lines",
        mask: "lines",
        linesClass: "line",
      });

      const tl = gsap.timeline({ defaults: { ease: "power3.out" } });

      tl.addLabel("intro")
        .set("[data-title]", { opacity: 1 })
        .from(split.lines, {
          yPercent: 110,
          duration: 0.95,
          stagger: 0.1,
        })
        .fromTo(
          "[data-eyebrow]",
          { y: 16, opacity: 0 },
          { y: 0, opacity: 1, duration: 0.5 },
          "intro+=0.1"
        )
        .fromTo(
          "[data-copy]",
          { y: 24, opacity: 0 },
          { y: 0, opacity: 1, duration: 0.6 },
          "intro+=0.4"
        )
        .fromTo(
          "[data-actions]",
          { y: 16, opacity: 0 },
          { y: 0, opacity: 1, duration: 0.5 },
          "intro+=0.55"
        )
        .fromTo(
          "[data-proof]",
          { y: 12, opacity: 0 },
          { y: 0, opacity: 1, duration: 0.5 },
          "intro+=0.7"
        )
        .fromTo(
          "[data-visual]",
          { y: 60, opacity: 0, clipPath: "inset(12% 6% 12% 6% round 2rem)" },
          {
            y: 0,
            opacity: 1,
            clipPath: "inset(0% 0% 0% 0% round 2rem)",
            duration: 1.1,
            ease: "expo.out",
          },
          "intro+=0.55"
        )
        .from(
          "[data-preview-bar]",
          { scaleY: 0, transformOrigin: "bottom", duration: 0.6, stagger: 0.035 },
          "intro+=1"
        )
        .fromTo(
          "[data-float]",
          { y: 24, opacity: 0 },
          { y: 0, opacity: 1, duration: 0.7 },
          "intro+=1.25"
        );
    });

    void document.fonts.ready.then(run);

    return () => {
      cancelled = true;
    };
  }, [ready, contextSafe]);

  useGSAP(
    () => {
      const mm = gsap.matchMedia();

      mm.add(
        `${DESKTOP_QUERY} and (prefers-reduced-motion: no-preference)`,
        () => {
          gsap.to("[data-glow]", {
            yPercent: 18,
            ease: "none",
            scrollTrigger: {
              trigger: sectionRef.current,
              start: "top top",
              end: "bottom top",
              scrub: 0.8,
            },
          });
          // O painel sobe levemente mais devagar que o scroll — profundidade
          gsap.to("[data-visual]", {
            yPercent: -6,
            ease: "none",
            scrollTrigger: {
              trigger: sectionRef.current,
              start: "top top",
              end: "bottom top",
              scrub: 0.8,
            },
          });
        }
      );

      if (
        !prefersReducedMotion() &&
        !window.matchMedia(COARSE_POINTER_QUERY).matches
      ) {
        const visual = sectionRef.current?.querySelector("[data-visual]");
        if (!visual) return;

        const xTo = gsap.quickTo(visual, "rotationY", {
          duration: 0.8,
          ease: "power3.out",
        });
        const yTo = gsap.quickTo(visual, "rotationX", {
          duration: 0.8,
          ease: "power3.out",
        });

        const onMove = (event: PointerEvent) => {
          const { innerWidth, innerHeight } = window;
          xTo(((event.clientX / innerWidth) * 2 - 1) * 1.6);
          yTo(((event.clientY / innerHeight) * 2 - 1) * -1.6);
        };

        window.addEventListener("pointermove", onMove);
        return () => window.removeEventListener("pointermove", onMove);
      }
    },
    { scope: sectionRef }
  );

  return (
    <section ref={sectionRef} className="noise relative overflow-hidden">
      {/* Fundo: foto + colunas editoriais + brilhos */}
      <div aria-hidden="true" className="absolute inset-0">
        <img
          src="https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?auto=format&fit=crop&w=2000&q=80"
          alt=""
          className="h-full w-full object-cover opacity-[0.12]"
          loading="eager"
        />
        <div className="absolute inset-0 bg-gradient-to-b from-bg/70 via-bg/88 to-bg" />
        <div
          className="absolute inset-0 hidden lg:block"
          style={{
            backgroundImage:
              "linear-gradient(to right, rgba(255,255,255,0.035) 1px, transparent 1px)",
            backgroundSize: "calc(100% / 6) 100%",
          }}
        />
      </div>

      <div
        data-glow
        aria-hidden="true"
        className="pointer-events-none absolute -top-1/4 right-[-20%] h-[70vmax] w-[70vmax] rounded-full opacity-25"
        style={{
          background:
            "radial-gradient(circle at center, rgba(217,255,87,0.22) 0%, rgba(217,255,87,0.05) 35%, transparent 65%)",
        }}
      />
      <div
        data-glow
        aria-hidden="true"
        className="pointer-events-none absolute bottom-[-30%] left-[-15%] h-[55vmax] w-[55vmax] rounded-full opacity-20"
        style={{
          background:
            "radial-gradient(circle at center, rgba(56,189,248,0.20) 0%, rgba(56,189,248,0.04) 40%, transparent 65%)",
        }}
      />

      <div className="relative mx-auto max-w-[90rem] px-[var(--gutter)] pt-36 pb-24 lg:pt-44">
        <p
          data-eyebrow
          data-reveal
          className="mb-8 inline-flex items-center gap-2 rounded-full border border-line px-4 py-1.5 text-[13px] font-medium tracking-wide text-muted"
        >
          <span className="h-1.5 w-1.5 rounded-full bg-accent" />
          Sistema de gerenciamento empresarial
        </p>

        <h1
          data-title
          data-reveal
          className="font-display max-w-[62rem] text-balance text-[length:var(--text-hero)] leading-[1.02] font-bold tracking-[-0.02em]"
        >
          Sua empresa inteira, em{" "}
          <em className="bg-gradient-to-r from-accent via-[#a8f0a2] to-sky-300 bg-clip-text text-transparent not-italic">
            um único sistema
          </em>
          .
        </h1>

        <div className="mt-12 grid gap-10 lg:grid-cols-12 lg:items-end">
          <p
            data-copy
            data-reveal
            className="max-w-[32rem] text-[length:var(--text-base)] leading-relaxed text-muted lg:col-span-5"
          >
            Finanças, vendas, estoque e equipes em uma plataforma pensada para
            decisões rápidas — com relatórios em tempo real e automações que
            eliminam trabalho manual.
          </p>

          <div className="lg:col-span-7 lg:justify-self-end lg:text-right">
            <div data-actions data-reveal className="flex flex-wrap items-center gap-4 lg:justify-end">
              <MagneticButton to="/cadastro" withArrow>
                Criar conta gratuita
              </MagneticButton>
              <MagneticButton href="#recursos" variant="ghost">
                Conhecer recursos
              </MagneticButton>
            </div>

            <div
              data-proof
              data-reveal
              className="mt-6 flex flex-wrap items-center gap-x-6 gap-y-2 text-sm text-muted lg:justify-end"
            >
              <span className="flex items-center gap-1.5">
                <span aria-hidden="true" className="text-accent">★★★★★</span>
                <span className="tabular font-medium text-ink">4,9</span> de satisfação
              </span>
              <span aria-hidden="true" className="hidden h-3 w-px bg-line sm:block" />
              <span>
                <span className="tabular font-medium text-ink">3.200+</span> empresas
              </span>
              <span aria-hidden="true" className="hidden h-3 w-px bg-line sm:block" />
              <span>Conforme <span className="font-medium text-ink">LGPD</span></span>
            </div>
          </div>
        </div>

        {/* Painel de preview — largura total, profundidade e overlap */}
        <div className="mt-20" style={{ perspective: "1400px" }}>
          <div
            data-visual
            data-reveal
            className="relative rounded-[var(--radius-lg)] border border-line bg-surface/90 p-6 shadow-[0_60px_120px_-50px_rgba(0,0,0,0.8)] backdrop-blur-sm sm:p-8"
          >
            <div className="grid gap-8 lg:grid-cols-12">
              <div className="lg:col-span-8">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div role="group" aria-label="Explorar o painel" className="flex rounded-full border border-line p-1">
                    {(
                      [
                        { key: "receita", label: "Receita" },
                        { key: "estoque", label: "Estoque" },
                        { key: "clientes", label: "Clientes" },
                      ] as const
                    ).map((option) => (
                      <button
                        key={option.key}
                        type="button"
                        aria-pressed={tab === option.key}
                        onClick={() => setTab(option.key)}
                        className={`rounded-full px-4 py-1.5 text-xs font-medium transition-colors duration-200 ${
                          tab === option.key
                            ? "bg-accent text-accent-ink"
                            : "text-muted hover:text-ink"
                        }`}
                      >
                        {option.label}
                      </button>
                    ))}
                  </div>
                  <span className="rounded-full bg-accent/10 px-3 py-1.5 text-xs font-semibold text-accent">
                    demo interativa — clique nas abas
                  </span>
                </div>

                <div data-tab-content key={tab} className="mt-6">
                  {tab === "receita" && (
                    <>
                      <p className="text-sm text-muted">Receita mensal</p>
                      <p className="tabular mt-1 font-display text-[clamp(1.8rem,3vw,2.6rem)] leading-none font-bold tracking-tight">
                        R$ 842.590
                        <span className="ml-3 align-middle text-sm font-semibold text-accent">↑ 18,4%</span>
                      </p>
                      <div className="mt-6 flex h-32 items-end gap-2" aria-hidden="true">
                        {previewBars.map((h, i) => (
                          <div
                            key={i}
                            data-preview-bar
                            className={`flex-1 rounded-t-sm transition-colors duration-200 hover:bg-accent ${
                              i >= 9 ? "bg-accent" : "bg-white/8"
                            }`}
                            style={{ height: `${h}%` }}
                            title={`R$ ${(420 + h * 4).toLocaleString("pt-BR")} mil`}
                          />
                        ))}
                      </div>
                    </>
                  )}

                  {tab === "estoque" && (
                    <ul className="space-y-4">
                      {previewStock.map((item) => (
                        <li key={item.name}>
                          <div className="flex items-center justify-between text-sm">
                            <span className="font-medium">{item.name}</span>
                            <span
                              className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${
                                item.stock <= item.min
                                  ? "bg-amber-400/10 text-amber-300"
                                  : "bg-accent/10 text-accent"
                              }`}
                            >
                              {item.stock <= item.min ? "Repor" : "Em dia"} · {item.stock} un.
                            </span>
                          </div>
                          <div className="mt-2 h-1.5 overflow-clip rounded-full bg-white/5">
                            <div
                              data-preview-hbar
                              className={`h-full rounded-full ${
                                item.stock <= item.min ? "bg-amber-400/80" : "bg-accent/80"
                              }`}
                              style={{ width: `${item.pct}%` }}
                            />
                          </div>
                        </li>
                      ))}
                      <li className="pt-1 text-xs text-muted">
                        Vendas vinculadas dão baixa automática no estoque.
                      </li>
                    </ul>
                  )}

                  {tab === "clientes" && (
                    <ol className="space-y-4">
                      {previewClients.map((client, index) => (
                        <li key={client.name}>
                          <div className="flex items-center justify-between text-sm">
                            <span className="flex items-center gap-2.5">
                              <span className="tabular text-xs text-muted">0{index + 1}</span>
                              <span className="font-medium">{client.name}</span>
                            </span>
                            <span className="tabular text-muted">{client.value}</span>
                          </div>
                          <div className="mt-2 h-1.5 overflow-clip rounded-full bg-white/5">
                            <div
                              data-preview-hbar
                              className="h-full rounded-full bg-sky-400/70"
                              style={{ width: `${client.pct}%` }}
                            />
                          </div>
                        </li>
                      ))}
                      <li className="pt-1 text-xs text-muted">
                        Receita somada automaticamente por cliente.
                      </li>
                    </ol>
                  )}
                </div>
              </div>

              <div className="flex flex-col justify-between gap-6 border-line lg:col-span-4 lg:border-l lg:pl-8">
                {[
                  { label: "Pedidos hoje", value: "1.284", delta: "+9,7%" },
                  { label: "Ticket médio", value: "R$ 656", delta: "+2,1%" },
                  { label: "Caixa projetado", value: "R$ 2,4M", delta: "90 dias" },
                ].map((item) => (
                  <div key={item.label} className="flex items-end justify-between gap-3 border-b border-line pb-4 last:border-b-0 last:pb-0">
                    <div>
                      <p className="text-xs text-muted">{item.label}</p>
                      <p className="tabular mt-1 font-display text-2xl font-bold tracking-tight">
                        {item.value}
                      </p>
                    </div>
                    <span className="tabular text-xs font-medium text-accent">{item.delta}</span>
                  </div>
                ))}
              </div>
            </div>

            <div
              data-float
              data-reveal
              className="absolute -top-7 right-8 hidden items-center gap-3 rounded-full border border-line bg-surface-2 py-2.5 pr-5 pl-3 shadow-[0_24px_48px_-24px_rgba(0,0,0,0.9)] md:flex"
            >
              <span className="flex h-8 w-8 items-center justify-center rounded-full bg-accent/15 text-sm text-accent">✓</span>
              <div>
                <p className="text-xs font-semibold">Meta do mês batida</p>
                <p className="text-[11px] text-muted">há 2 minutos</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
