import { useEffect, useRef, useState } from "react";
import { gsap, useGSAP } from "../lib/gsap";
import { prefersReducedMotion } from "../lib/motion";
import { createSectionReveal } from "../lib/reveal";

interface Testimonial {
  quote: string;
  name: string;
  role: string;
  image: string;
  color: string;
}

const testimonials: Testimonial[] = [
  {
    quote:
      "Fechávamos o mês em cinco dias. Com o Nexus, o fechamento acontece em tempo real — a diretoria olha o painel e pronto.",
    name: "Mariana Costa",
    role: "CFO, Grupo Vetra",
    image:
      "https://images.unsplash.com/photo-1556761175-b413da4baf72?auto=format&fit=crop&w=1200&q=80",
    color: "#d9ff57",
  },
  {
    quote:
      "A conciliação bancária automática sozinha já pagou a assinatura. O resto é bônus.",
    name: "Ricardo Almeida",
    role: "Sócio, Almeida Distribuição",
    image:
      "https://images.unsplash.com/photo-1521737604893-d14cc237f11d?auto=format&fit=crop&w=1200&q=80",
    color: "#38bdf8",
  },
  {
    quote:
      "Migramos de três sistemas diferentes para um só. A equipe inteira aprendeu em uma semana.",
    name: "Fernanda Lima",
    role: "COO, Lima & Filhos",
    image:
      "https://images.unsplash.com/photo-1600880292203-757bb62b4baf?auto=format&fit=crop&w=1200&q=80",
    color: "#f472b6",
  },
  {
    quote:
      "O controle de estoque em tempo real acabou com as rupturas. Vendemos mais gastando menos.",
    name: "Paulo Santana",
    role: "CEO, Santana Varejo",
    image:
      "https://images.unsplash.com/photo-1556742049-0cfed4f6a45d?auto=format&fit=crop&w=1200&q=80",
    color: "#fbbf24",
  },
];

const AUTOPLAY_MS = 6000;

export function Testimonials() {
  const sectionRef = useRef<HTMLElement>(null);
  const trackRef = useRef<HTMLDivElement>(null);
  const [index, setIndex] = useState(0);
  const [paused, setPaused] = useState(false);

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

  const goTo = contextSafe((next: number) => {
    const target = (next + testimonials.length) % testimonials.length;
    setIndex(target);
    if (prefersReducedMotion()) {
      gsap.set(trackRef.current, { xPercent: -target * 100 });
      return;
    }
    gsap.to(trackRef.current, {
      xPercent: -target * 100,
      duration: 0.75,
      ease: "power3.inOut",
    });
  });

  // Autoplay pausável — o controle do usuário vem primeiro
  useEffect(() => {
    if (paused || prefersReducedMotion()) return;
    const timer = window.setInterval(() => goTo(index + 1), AUTOPLAY_MS);
    return () => window.clearInterval(timer);
  }, [index, paused, goTo]);

  return (
    <section
      ref={sectionRef}
      aria-labelledby="depoimentos-titulo"
      className="mx-auto max-w-[90rem] px-[var(--gutter)] py-[var(--section-space)]"
    >
      <div className="mb-14 flex flex-wrap items-end justify-between gap-6">
        <div className="max-w-[40rem]">
          <p data-reveal className="mb-4 text-sm font-medium tracking-widest text-accent uppercase">
            <span className="tabular">04</span> · Depoimentos
          </p>
          <h2
            id="depoimentos-titulo"
            data-reveal
            className="font-display text-balance text-[length:var(--text-xl)] leading-[1.05] font-semibold tracking-[-0.02em]"
          >
            Quem gerencia com o Nexus, não volta atrás.
          </h2>
        </div>

        <div data-reveal className="flex items-center gap-3">
          <button
            type="button"
            onClick={() => goTo(index - 1)}
            aria-label="Depoimento anterior"
            className="flex h-12 w-12 items-center justify-center rounded-full border border-line text-lg transition-colors duration-200 hover:border-accent/50 hover:text-accent"
          >
            ←
          </button>
          <button
            type="button"
            onClick={() => goTo(index + 1)}
            aria-label="Próximo depoimento"
            className="flex h-12 w-12 items-center justify-center rounded-full border border-line text-lg transition-colors duration-200 hover:border-accent/50 hover:text-accent"
          >
            →
          </button>
        </div>
      </div>

      <div
        data-reveal
        role="group"
        aria-roledescription="carrossel"
        aria-label="Depoimentos de clientes"
        onPointerEnter={() => setPaused(true)}
        onPointerLeave={() => setPaused(false)}
        onFocusCapture={() => setPaused(true)}
        onBlurCapture={() => setPaused(false)}
        className="overflow-hidden rounded-[var(--radius-lg)] border border-line bg-surface"
      >
        <div ref={trackRef} className="flex">
          {testimonials.map((item, i) => (
            <figure
              key={item.name}
              aria-hidden={i !== index}
              className="grid w-full shrink-0 lg:grid-cols-2"
            >
              <div className="relative hidden min-h-[24rem] overflow-hidden lg:block">
                <img
                  src={item.image}
                  alt=""
                  loading="lazy"
                  className="absolute inset-0 h-full w-full object-cover"
                />
                <div
                  className="absolute inset-0"
                  style={{
                    background: `linear-gradient(120deg, ${item.color}22 0%, transparent 55%), linear-gradient(to right, transparent 55%, var(--surface) 100%)`,
                  }}
                />
              </div>

              <div className="relative flex flex-col justify-between p-8 lg:p-12">
                <span
                  aria-hidden="true"
                  className="pointer-events-none absolute top-2 left-6 font-display text-[7rem] leading-none font-bold opacity-10"
                  style={{ color: item.color }}
                >
                  “
                </span>
                <blockquote className="font-display relative text-[length:var(--text-lg)] leading-snug font-medium text-balance">
                  {item.quote}
                </blockquote>
                <figcaption className="mt-10 flex items-center gap-4">
                  <span
                    className="flex h-12 w-12 items-center justify-center rounded-full font-display text-sm font-semibold text-accent-ink"
                    style={{ backgroundColor: item.color }}
                  >
                    {item.name.charAt(0)}
                  </span>
                  <div>
                    <p className="font-semibold">{item.name}</p>
                    <p className="text-sm text-muted">{item.role}</p>
                  </div>
                </figcaption>
              </div>
            </figure>
          ))}
        </div>
      </div>

      <div data-reveal className="mt-6 flex justify-center gap-2" role="tablist" aria-label="Escolher depoimento">
        {testimonials.map((item, i) => (
          <button
            key={item.name}
            type="button"
            role="tab"
            aria-selected={i === index}
            aria-label={`Depoimento de ${item.name}`}
            onClick={() => goTo(i)}
            className={`h-2 rounded-full transition-all duration-300 ${
              i === index ? "w-8 bg-accent" : "w-2 bg-white/15 hover:bg-white/30"
            }`}
          />
        ))}
      </div>
    </section>
  );
}
