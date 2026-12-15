import { useRef, useState } from "react";
import { gsap, useGSAP } from "../lib/gsap";
import { prefersReducedMotion } from "../lib/motion";
import { createSectionReveal } from "../lib/reveal";
import { MagneticButton } from "./MagneticButton";

type Billing = "mensal" | "anual";

interface Plan {
  name: string;
  description: string;
  monthly: number;
  featured?: boolean;
  features: string[];
}

const plans: Plan[] = [
  {
    name: "Essencial",
    description: "Para pequenas equipes organizando a operação.",
    monthly: 149,
    features: [
      "Até 5 usuários",
      "Financeiro e estoque",
      "Relatórios mensais",
      "Suporte por e-mail",
    ],
  },
  {
    name: "Crescimento",
    description: "Para empresas que precisam de visão em tempo real.",
    monthly: 349,
    featured: true,
    features: [
      "Até 25 usuários",
      "Tudo do Essencial",
      "Automações e aprovações",
      "Relatórios em tempo real",
      "Suporte prioritário",
    ],
  },
  {
    name: "Escala",
    description: "Para operações complexas e multiunidade.",
    monthly: 749,
    features: [
      "Usuários ilimitados",
      "Tudo do Crescimento",
      "Multiempresa e multiunidade",
      "API e integrações dedicadas",
      "Gerente de conta",
    ],
  },
];

function price(plan: Plan, billing: Billing): string {
  const value = billing === "anual" ? plan.monthly * 0.8 : plan.monthly;
  return value.toLocaleString("pt-BR", { maximumFractionDigits: 0 });
}

export function Pricing() {
  const sectionRef = useRef<HTMLElement>(null);
  const [billing, setBilling] = useState<Billing>("anual");

  const { contextSafe } = useGSAP({ scope: sectionRef });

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
      });
    },
    { scope: sectionRef }
  );

  const changeBilling = contextSafe((next: Billing) => {
    if (next === billing) return;
    setBilling(next);
    if (prefersReducedMotion()) return;
    gsap.fromTo(
      "[data-price]",
      { y: 10, opacity: 0 },
      { y: 0, opacity: 1, duration: 0.35, ease: "power3.out", stagger: 0.05 }
    );
  });

  return (
    <section
      id="planos"
      ref={sectionRef}
      aria-labelledby="planos-titulo"
      className="mx-auto max-w-[90rem] px-[var(--gutter)] py-[var(--section-space)]"
    >
      <div className="mb-14 flex flex-col items-start justify-between gap-8 lg:flex-row lg:items-end">
        <div className="max-w-[36rem]">
          <p data-reveal className="mb-4 text-sm font-medium tracking-widest text-accent uppercase">
            <span className="tabular">05</span> · Planos
          </p>
          <h2
            id="planos-titulo"
            data-reveal
            className="font-display text-balance text-[length:var(--text-xl)] leading-[1.05] font-semibold tracking-[-0.02em]"
          >
            Um plano para cada fase da sua empresa.
          </h2>
        </div>

        <div
          data-reveal
          role="group"
          aria-label="Frequência de cobrança"
          className="flex rounded-full border border-line p-1"
        >
          {(["mensal", "anual"] as const).map((option) => (
            <button
              key={option}
              type="button"
              aria-pressed={billing === option}
              onClick={() => changeBilling(option)}
              className={`rounded-full px-5 py-2 text-sm font-medium capitalize transition-colors duration-200 ${
                billing === option
                  ? "bg-accent text-accent-ink"
                  : "text-muted hover:text-ink"
              }`}
            >
              {option}
              {option === "anual" && (
                <span className="ml-1.5 text-xs opacity-70">−20%</span>
              )}
            </button>
          ))}
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        {plans.map((plan) => (
          <article
            key={plan.name}
            data-reveal
            className={`group relative flex flex-col rounded-[var(--radius-lg)] border p-8 transition-colors duration-300 ${
              plan.featured
                ? "border-accent/40 bg-surface shadow-[0_0_90px_-25px_rgba(217,255,87,0.35)] lg:-translate-y-3"
                : "border-line bg-surface/50 hover:border-white/20"
            }`}
          >
            {plan.featured && (
              <span className="absolute -top-3 left-8 rounded-full bg-accent px-3 py-1 text-xs font-semibold text-accent-ink">
                Recomendado
              </span>
            )}

            <h3 className="font-display text-2xl font-bold tracking-tight">{plan.name}</h3>
            <p className="mt-2 min-h-10 text-sm text-muted">{plan.description}</p>

            <p className="mt-6 flex items-baseline gap-1.5">
              <span className="text-sm text-muted">R$</span>
              <span
                data-price
                className="tabular font-display text-5xl font-semibold tracking-tight"
              >
                {price(plan, billing)}
              </span>
              <span className="text-sm text-muted">/mês</span>
            </p>

            <ul className="mt-8 flex-1 space-y-3 border-t border-line pt-8">
              {plan.features.map((feature) => (
                <li key={feature} className="flex items-center gap-3 text-sm">
                  <span className="flex h-4.5 w-4.5 items-center justify-center rounded-full bg-accent/15 text-[9px] text-accent">
                    ✓
                  </span>
                  {feature}
                </li>
              ))}
            </ul>

            <div className="mt-9">
              <MagneticButton
                to="/cadastro"
                variant={plan.featured ? "solid" : "ghost"}
                className="w-full justify-center"
              >
                Começar com {plan.name}
              </MagneticButton>
            </div>
          </article>
        ))}
      </div>

      <p data-reveal className="mt-10 text-sm text-muted">
        Operação com mais de 200 pessoas?{" "}
        <a
          href="mailto:vendas@nexus.app"
          className="font-medium text-ink underline decoration-accent/60 underline-offset-4 transition-colors hover:text-accent"
        >
          Fale com nosso time enterprise
        </a>
        .
      </p>
    </section>
  );
}
