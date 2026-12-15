import { useRef } from "react";
import { gsap, ScrollTrigger, useGSAP } from "../lib/gsap";
import { DESKTOP_QUERY } from "../lib/motion";
import { createSectionReveal } from "../lib/reveal";

interface Feature {
  id: string;
  eyebrow: string;
  title: string;
  copy: string;
  bullets: string[];
  color: string;
  image: string;
}

const features: Feature[] = [
  {
    id: "financeiro",
    eyebrow: "Financeiro",
    title: "Fluxo de caixa claro, decisões rápidas.",
    copy: "Contas a pagar e receber, conciliação bancária automática e projeções que mostram para onde o dinheiro está indo — antes que seja tarde.",
    bullets: [
      "Conciliação bancária automática",
      "Projeção de caixa em tempo real",
      "Centros de custo e DRE gerencial",
    ],
    color: "#d9ff57",
    image:
      "https://images.unsplash.com/photo-1554224155-8d04cb21cd6c?auto=format&fit=crop&w=1200&q=80",
  },
  {
    id: "equipes",
    eyebrow: "Equipes",
    title: "Pessoas alinhadas, sem planilhas paralelas.",
    copy: "Metas, aprovações e ponto em um só lugar. Cada pessoa vê o que importa para o próprio papel, e os gestores acompanham tudo sem reuniões extras.",
    bullets: [
      "Fluxos de aprovação configuráveis",
      "Metas por equipe e por pessoa",
      "Permissões granulares por papel",
    ],
    color: "#38bdf8",
    image:
      "https://images.unsplash.com/photo-1522071820081-009f0129c71c?auto=format&fit=crop&w=1200&q=80",
  },
  {
    id: "operacoes",
    eyebrow: "Operações",
    title: "Estoque e vendas em sincronia total.",
    copy: "Do pedido à entrega: estoque atualizado a cada venda, alertas de reposição e integração com os canais que sua empresa já usa.",
    bullets: [
      "Estoque multicanal em tempo real",
      "Alertas inteligentes de reposição",
      "Integração com e-commerce e ERPs fiscais",
    ],
    color: "#f472b6",
    image:
      "https://images.unsplash.com/photo-1553413077-190dd305871c?auto=format&fit=crop&w=1200&q=80",
  },
];

function FeatureVisual({ feature, index }: { feature: Feature; index: number }) {
  return (
    <div className="flex h-full flex-col overflow-hidden rounded-[var(--radius-lg)] border border-line bg-surface">
      <div className="relative h-36 shrink-0 overflow-hidden">
        <img
          src={feature.image}
          alt=""
          loading="lazy"
          className="absolute inset-0 h-full w-full object-cover"
        />
        <div
          className="absolute inset-0"
          style={{
            background: `linear-gradient(to bottom, ${feature.color}14, var(--surface) 96%)`,
          }}
        />
      </div>

      <div className="flex flex-1 flex-col justify-between p-8 pt-4">
        <div className="flex items-center justify-between">
          <span
            className="text-xs font-medium tracking-widest uppercase"
            style={{ color: feature.color }}
          >
            {feature.eyebrow}
          </span>
          <span className="tabular font-display text-sm text-muted">
            0{index + 1} / 03
          </span>
        </div>

        <div aria-hidden="true" className="my-6 space-y-3">
          {feature.bullets.map((bullet, i) => (
            <div
              key={bullet}
              className="flex items-center gap-3 rounded-[var(--radius-sm)] border border-line bg-surface-2 px-4 py-3.5"
              style={{ marginLeft: `${i * 12}px` }}
            >
              <span
                className="flex h-5 w-5 items-center justify-center rounded-full text-[10px]"
                style={{ backgroundColor: `${feature.color}26`, color: feature.color }}
              >
                ✓
              </span>
              <span className="text-sm text-ink/90">{bullet}</span>
            </div>
          ))}
        </div>

        <div className="flex items-end justify-between border-t border-line pt-6">
          <p className="max-w-[16rem] text-sm text-muted">
            Atualizado automaticamente a cada operação registrada.
          </p>
          <span
            className="h-2 w-2 rounded-full"
            style={{ backgroundColor: feature.color }}
          />
        </div>
      </div>
    </div>
  );
}

export function Features() {
  const sectionRef = useRef<HTMLElement>(null);

  useGSAP(
    () => {
      const section = sectionRef.current;
      if (!section) return;

      const mm = gsap.matchMedia();

      mm.add("(prefers-reduced-motion: no-preference)", () => {
        createSectionReveal({
          section,
          items: section.querySelectorAll("[data-head] [data-reveal]"),
        });
      });

      // Narrativa sticky: o visual à esquerda troca conforme o bloco ativo
      mm.add(
        `${DESKTOP_QUERY} and (prefers-reduced-motion: no-preference)`,
        () => {
          const panels = gsap.utils.toArray<HTMLElement>("[data-panel]");
          const blocks = gsap.utils.toArray<HTMLElement>("[data-block]");

          gsap.set(panels, { opacity: 0, scale: 0.96 });
          gsap.set(panels[0], { opacity: 1, scale: 1 });

          let active = 0;
          const setActive = (index: number) => {
            if (index === active) return;
            gsap.to(panels[active], {
              opacity: 0,
              scale: 0.96,
              duration: 0.35,
              ease: "power2.in",
            });
            gsap.to(panels[index], {
              opacity: 1,
              scale: 1,
              duration: 0.5,
              delay: 0.1,
              ease: "power3.out",
            });
            active = index;
          };

          blocks.forEach((block, index) => {
            ScrollTrigger.create({
              trigger: block,
              start: "top center",
              end: "bottom center",
              onEnter: () => setActive(index),
              onEnterBack: () => setActive(index),
            });
          });
        }
      );

      mm.add("(prefers-reduced-motion: no-preference)", () => {
        gsap.utils.toArray<HTMLElement>("[data-block]").forEach((block) => {
          createSectionReveal({
            section: block,
            items: block.querySelectorAll("[data-reveal]"),
          });
        });
      });
    },
    { scope: sectionRef }
  );

  return (
    <section
      id="recursos"
      ref={sectionRef}
      aria-labelledby="recursos-titulo"
      className="mx-auto max-w-[90rem] px-[var(--gutter)] py-[var(--section-space)]"
    >
      <div data-head className="mb-20 max-w-[46rem] lg:mb-28">
        <p data-reveal className="mb-4 text-sm font-medium tracking-widest text-accent uppercase">
          <span className="tabular">02</span> · Recursos
        </p>
        <h2
          id="recursos-titulo"
          data-reveal
          className="font-display text-balance text-[length:var(--text-xl)] leading-[1.05] font-semibold tracking-[-0.02em]"
        >
          Três frentes da sua operação, um único fluxo de trabalho.
        </h2>
      </div>

      <div className="grid gap-12 lg:grid-cols-2 lg:gap-20">
        <div className="relative hidden lg:block" aria-hidden="true">
          <div className="sticky top-28 h-[34rem]">
            {features.map((feature, index) => (
              <div key={feature.id} data-panel className="absolute inset-0">
                <FeatureVisual feature={feature} index={index} />
              </div>
            ))}
          </div>
        </div>

        <div>
          {features.map((feature, index) => (
            <article
              key={feature.id}
              data-block
              className="relative border-t border-line py-16 first:border-t-0 first:pt-0 lg:flex lg:min-h-[34rem] lg:flex-col lg:justify-center lg:py-20"
            >
              <span
                aria-hidden="true"
                className="text-outline pointer-events-none absolute top-10 right-0 font-display text-[clamp(4rem,8vw,7rem)] leading-none font-bold opacity-60 lg:top-1/2 lg:-translate-y-1/2"
              >
                0{index + 1}
              </span>
              <p
                data-reveal
                className="mb-3 text-sm font-medium tracking-widest uppercase"
                style={{ color: feature.color }}
              >
                {feature.eyebrow}
              </p>
              <h3
                data-reveal
                className="font-display text-balance text-[length:var(--text-lg)] leading-snug font-semibold tracking-tight"
              >
                {feature.title}
              </h3>
              <p data-reveal className="mt-5 max-w-[32rem] leading-relaxed text-muted">
                {feature.copy}
              </p>

              <ul data-reveal className="mt-7 space-y-2.5">
                {feature.bullets.map((bullet) => (
                  <li key={bullet} className="flex items-center gap-3 text-sm text-ink/90">
                    <span className="h-1 w-1 rounded-full bg-accent" />
                    {bullet}
                  </li>
                ))}
              </ul>

              <div data-reveal className="mt-8 lg:hidden">
                <FeatureVisual feature={feature} index={index} />
              </div>
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}
