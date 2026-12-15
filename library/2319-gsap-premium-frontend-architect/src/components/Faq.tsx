import { useRef, useState } from "react";
import { gsap, useGSAP } from "../lib/gsap";
import { prefersReducedMotion } from "../lib/motion";
import { createSectionReveal } from "../lib/reveal";

const faqs = [
  {
    question: "Quanto tempo leva para implantar o Nexus?",
    answer:
      "A maioria das empresas está operando em até duas semanas. A importação de dados de planilhas e de outros sistemas é assistida pelo nosso time de onboarding, sem custo adicional.",
  },
  {
    question: "Meus dados ficam seguros?",
    answer:
      "Sim. Criptografia em trânsito e em repouso, backups diários, servidores no Brasil e conformidade total com a LGPD. Você também controla permissões por papel e por módulo.",
  },
  {
    question: "O Nexus se integra com meu sistema fiscal?",
    answer:
      "Integramos com os principais emissores de NF-e e NFS-e do mercado, além de e-commerces, meios de pagamento e bancos via Open Finance.",
  },
  {
    question: "Posso trocar de plano depois?",
    answer:
      "A qualquer momento. O upgrade é imediato e o downgrade vale a partir do ciclo seguinte — sem multa e sem fidelidade.",
  },
  {
    question: "Existe período de teste?",
    answer:
      "Sim, 14 dias grátis em qualquer plano, com todos os recursos liberados e sem pedir cartão de crédito.",
  },
];

function FaqItem({
  question,
  answer,
  index,
}: {
  question: string;
  answer: string;
  index: number;
}) {
  const [open, setOpen] = useState(false);
  const bodyRef = useRef<HTMLDivElement>(null);

  const toggle = () => {
    const body = bodyRef.current;
    const next = !open;
    setOpen(next);

    if (!body) return;
    if (prefersReducedMotion()) {
      gsap.set(body, { height: next ? "auto" : 0 });
      return;
    }

    if (next) {
      gsap.fromTo(
        body,
        { height: 0 },
        { height: "auto", duration: 0.45, ease: "power3.out" }
      );
      gsap.fromTo(
        body.firstElementChild,
        { y: 8, opacity: 0 },
        { y: 0, opacity: 1, duration: 0.4, delay: 0.08, ease: "power2.out" }
      );
    } else {
      gsap.to(body, { height: 0, duration: 0.35, ease: "power2.in" });
    }
  };

  return (
    <div data-reveal className="border-b border-line">
      <h3>
        <button
          type="button"
          onClick={toggle}
          aria-expanded={open}
          aria-controls={`faq-resposta-${index}`}
          className="group flex w-full items-center justify-between gap-6 py-6 text-left"
        >
          <span className="font-display flex items-baseline gap-4 text-lg font-medium transition-colors duration-200 group-hover:text-accent">
            <span className="tabular shrink-0 text-sm text-muted/60">
              0{index + 1}
            </span>
            {question}
          </span>
          <span
            aria-hidden="true"
            className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-full border border-line text-sm transition-transform duration-300 ${
              open ? "rotate-45 border-accent/50 text-accent" : ""
            }`}
          >
            +
          </span>
        </button>
      </h3>
      <div
        ref={bodyRef}
        id={`faq-resposta-${index}`}
        className="h-0 overflow-clip"
      >
        <p className="max-w-[42rem] pb-6 leading-relaxed text-muted">{answer}</p>
      </div>
    </div>
  );
}

export function Faq() {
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
          stagger: 0.06,
        });
      });
    },
    { scope: sectionRef }
  );

  return (
    <section
      id="faq"
      ref={sectionRef}
      aria-labelledby="faq-titulo"
      className="border-t border-line"
    >
      <div className="mx-auto grid max-w-[90rem] gap-12 px-[var(--gutter)] py-[var(--section-space)] lg:grid-cols-12">
        <div className="lg:col-span-4">
          <p data-reveal className="mb-4 text-sm font-medium tracking-widest text-accent uppercase">
            <span className="tabular">07</span> · Dúvidas
          </p>
          <h2
            id="faq-titulo"
            data-reveal
            className="font-display text-balance text-[length:var(--text-xl)] leading-[1.05] font-semibold tracking-[-0.02em]"
          >
            Perguntas frequentes.
          </h2>
          <p data-reveal className="mt-5 text-sm text-muted">
            Não encontrou a resposta?{" "}
            <a
              href="mailto:suporte@nexus.app"
              className="font-medium text-ink underline decoration-accent/60 underline-offset-4 transition-colors hover:text-accent"
            >
              Fale com o suporte
            </a>
            .
          </p>
        </div>

        <div className="lg:col-span-8">
          <div className="border-t border-line">
            {faqs.map((faq, index) => (
              <FaqItem
                key={faq.question}
                question={faq.question}
                answer={faq.answer}
                index={index}
              />
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}
