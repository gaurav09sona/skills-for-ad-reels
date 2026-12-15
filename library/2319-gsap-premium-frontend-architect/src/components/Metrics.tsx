import { useRef } from "react";
import { gsap, useGSAP } from "../lib/gsap";
import { createSectionReveal } from "../lib/reveal";

interface Metric {
  value: number;
  prefix?: string;
  suffix?: string;
  decimals?: number;
  label: string;
}

const metrics: Metric[] = [
  { value: 3200, suffix: "+", label: "empresas ativas na plataforma" },
  { value: 4.9, decimals: 1, label: "nota média de satisfação" },
  { value: 32, suffix: "%", label: "redução média de custos operacionais" },
  { value: 12, suffix: "h", label: "economizadas por semana, por gestor" },
];

function format(value: number, decimals = 0): string {
  return value.toLocaleString("pt-BR", {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  });
}

export function Metrics() {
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
          stagger: 0.1,
        });

        // Contagem com continuidade — dispara uma vez ao entrar
        section.querySelectorAll<HTMLElement>("[data-count]").forEach((el) => {
          const target = Number(el.dataset.count);
          const decimals = Number(el.dataset.decimals ?? 0);
          const counter = { value: 0 };

          gsap.to(counter, {
            value: target,
            duration: 1.4,
            ease: "power2.out",
            scrollTrigger: { trigger: el, start: "top 82%", once: true },
            onUpdate: () => {
              el.textContent = format(counter.value, decimals);
            },
          });
        });
      });
    },
    { scope: sectionRef }
  );

  return (
    <section
      id="metricas"
      ref={sectionRef}
      aria-labelledby="metricas-titulo"
      className="border-b border-line bg-surface/40"
    >
      <div className="mx-auto max-w-[90rem] px-[var(--gutter)] py-[var(--section-space)]">
        <div className="grid gap-16 lg:grid-cols-12">
          <div className="lg:col-span-4">
            <p data-reveal className="mb-4 text-sm font-medium tracking-widest text-accent uppercase">
              <span className="tabular">03</span> · Resultados
            </p>
            <h2
              id="metricas-titulo"
              data-reveal
              className="font-display text-balance text-[length:var(--text-xl)] leading-[1.05] font-semibold tracking-[-0.02em]"
            >
              Números que sustentam a confiança.
            </h2>
          </div>

          <dl className="grid gap-x-12 gap-y-0 sm:grid-cols-2 lg:col-span-8">
            {metrics.map((metric, index) => (
              <div
                key={metric.label}
                data-reveal
                className="group border-t border-line py-8 transition-colors duration-300 hover:border-accent/40"
              >
                <div className="flex items-baseline justify-between gap-4">
                  <dd className="tabular font-display text-[clamp(2.8rem,4.5vw,4.5rem)] leading-none font-bold tracking-tight">
                    {metric.prefix}
                    <span
                      data-count={metric.value}
                      data-decimals={metric.decimals ?? 0}
                    >
                      {format(metric.value, metric.decimals)}
                    </span>
                    {metric.suffix && (
                      <span className="text-accent">{metric.suffix}</span>
                    )}
                  </dd>
                  <span className="tabular text-xs text-muted/60">
                    0{index + 1}
                  </span>
                </div>
                <dt className="mt-3 flex max-w-[18rem] items-center gap-2.5 text-sm text-muted">
                  <span className="h-1.5 w-1.5 shrink-0 rounded-full bg-accent transition-transform duration-300 group-hover:scale-150" />
                  {metric.label}
                </dt>
              </div>
            ))}
          </dl>
        </div>
      </div>
    </section>
  );
}
