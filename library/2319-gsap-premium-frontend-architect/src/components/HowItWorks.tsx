import { useRef } from "react";
import { gsap, useGSAP } from "../lib/gsap";
import { createSectionReveal } from "../lib/reveal";

const steps = [
  {
    number: "01",
    title: "Conecte seus dados",
    copy: "Importe planilhas, conecte bancos via Open Finance e traga clientes e estoque em minutos — com onboarding assistido.",
    color: "#d9ff57",
  },
  {
    number: "02",
    title: "Organize a operação",
    copy: "Financeiro, vendas, estoque e equipes passam a viver no mesmo lugar, com permissões por papel e automações.",
    color: "#38bdf8",
  },
  {
    number: "03",
    title: "Decida com clareza",
    copy: "Relatórios em tempo real, metas acompanhadas e alertas inteligentes. Menos reunião, mais decisão.",
    color: "#f472b6",
  },
];

export function HowItWorks() {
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
          stagger: 0.12,
        });
      });
    },
    { scope: sectionRef }
  );

  return (
    <section
      ref={sectionRef}
      aria-labelledby="como-funciona-titulo"
      className="mx-auto max-w-[90rem] px-[var(--gutter)] py-[var(--section-space)]"
    >
      <div className="mb-16 max-w-[40rem]">
        <p data-reveal className="mb-4 text-sm font-medium tracking-widest text-accent uppercase">
          <span className="tabular">01</span> · Como funciona
        </p>
        <h2
          id="como-funciona-titulo"
          data-reveal
          className="font-display text-balance text-[length:var(--text-xl)] leading-[1.05] font-semibold tracking-[-0.02em]"
        >
          Do caos das planilhas ao controle total, em três passos.
        </h2>
      </div>

      <ol className="grid gap-6 lg:grid-cols-3">
        {steps.map((step, index) => (
          <li
            key={step.number}
            data-reveal
            className={`group relative overflow-hidden rounded-[var(--radius-lg)] border border-line bg-surface p-8 transition-all duration-300 hover:-translate-y-1 hover:border-white/20 ${
              index === 1 ? "lg:mt-8" : index === 2 ? "lg:mt-16" : ""
            }`}
          >
            <span
              aria-hidden="true"
              className="pointer-events-none absolute -top-6 -right-2 font-display text-[7rem] leading-none font-bold opacity-[0.06] transition-opacity duration-300 group-hover:opacity-[0.12]"
              style={{ color: step.color }}
            >
              {step.number}
            </span>

            <span
              className="inline-flex h-10 w-10 items-center justify-center rounded-full font-display text-sm font-bold"
              style={{ backgroundColor: `${step.color}1f`, color: step.color }}
            >
              {step.number}
            </span>

            <h3 className="font-display mt-6 text-xl font-semibold">{step.title}</h3>
            <p className="mt-3 leading-relaxed text-muted">{step.copy}</p>

            <span
              aria-hidden="true"
              className="mt-6 block h-0.5 w-10 rounded-full transition-all duration-300 group-hover:w-16"
              style={{ backgroundColor: step.color }}
            />
          </li>
        ))}
      </ol>
    </section>
  );
}
