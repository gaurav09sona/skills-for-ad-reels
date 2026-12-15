import { useRef } from "react";
import { Link } from "react-router-dom";
import { gsap, useGSAP } from "../lib/gsap";
import { createSectionReveal } from "../lib/reveal";
import { MagneticButton } from "./MagneticButton";

const columns = [
  {
    title: "Produto",
    links: [
      { label: "Recursos", to: "/#recursos" },
      { label: "Planos", to: "/#planos" },
      { label: "Novidades", to: "/novidades" },
      { label: "Entrar", to: "/login" },
    ],
  },
  {
    title: "Empresa",
    links: [
      { label: "Sobre", to: "#" },
      { label: "Carreiras", to: "#" },
      { label: "Contato", to: "#" },
      { label: "Imprensa", to: "#" },
    ],
  },
  {
    title: "Suporte",
    links: [
      { label: "Central de ajuda", to: "#" },
      { label: "Documentação", to: "#" },
      { label: "Status", to: "#" },
      { label: "Comunidade", to: "#" },
    ],
  },
];

const socials = [
  {
    label: "X (Twitter)",
    href: "#",
    icon: (
      <svg viewBox="0 0 24 24" className="h-4 w-4" fill="currentColor">
        <path d="M18.9 2H22l-7.6 8.7L23.3 22H16.9l-5-6.6-5.7 6.6H2.9l8.1-9.3L2 2h6.6l4.5 6.1L18.9 2Zm-1.1 18h1.7L7.3 3.9H5.5L17.8 20Z" />
      </svg>
    ),
  },
  {
    label: "LinkedIn",
    href: "#",
    icon: (
      <svg viewBox="0 0 24 24" className="h-4 w-4" fill="currentColor">
        <path d="M6.9 8.6H3.3V21H6.9V8.6ZM5.1 3a2.1 2.1 0 1 0 0 4.2 2.1 2.1 0 0 0 0-4.2ZM21 21v-6.9c0-3.7-2-5.4-4.6-5.4a4 4 0 0 0-3.6 2h-.1V8.6H9.3V21h3.6v-6.4c0-1.7 1-2.6 2.3-2.6 1.3 0 2.2.9 2.2 2.6V21H21Z" />
      </svg>
    ),
  },
  {
    label: "GitHub",
    href: "#",
    icon: (
      <svg viewBox="0 0 24 24" className="h-4 w-4" fill="currentColor">
        <path d="M12 2a10 10 0 0 0-3.16 19.49c.5.09.68-.22.68-.48v-1.7c-2.78.6-3.37-1.34-3.37-1.34-.46-1.15-1.11-1.46-1.11-1.46-.9-.62.07-.6.07-.6 1 .07 1.53 1.03 1.53 1.03.9 1.53 2.34 1.09 2.91.83.09-.65.35-1.09.64-1.34-2.22-.25-4.56-1.11-4.56-4.95 0-1.09.39-1.98 1.03-2.68-.1-.25-.45-1.27.1-2.65 0 0 .84-.27 2.75 1.02a9.53 9.53 0 0 1 5 0c1.91-1.3 2.75-1.02 2.75-1.02.55 1.38.2 2.4.1 2.65.64.7 1.03 1.59 1.03 2.68 0 3.85-2.34 4.7-4.57 4.94.36.31.68.92.68 1.85V21c0 .27.18.58.69.48A10 10 0 0 0 12 2Z" />
      </svg>
    ),
  },
];

export function Footer() {
  const footerRef = useRef<HTMLElement>(null);

  useGSAP(
    () => {
      const footer = footerRef.current;
      if (!footer) return;

      const mm = gsap.matchMedia();
      mm.add("(prefers-reduced-motion: no-preference)", () => {
        createSectionReveal({
          section: footer,
          items: footer.querySelectorAll("[data-reveal]"),
          start: "top 80%",
          stagger: 0.06,
        });
      });

      mm.add("(prefers-reduced-motion: no-preference)", () => {
        gsap.to("[data-wordmark]", {
          yPercent: -8,
          ease: "none",
          scrollTrigger: {
            trigger: footer,
            start: "top bottom",
            end: "bottom bottom",
            scrub: 0.6,
          },
        });
      });
    },
    { scope: footerRef }
  );

  return (
    <footer ref={footerRef} className="border-t border-line">
      <div className="mx-auto max-w-[90rem] px-[var(--gutter)]">
        <div data-reveal className="py-[var(--section-space)]">
          <div className="noise relative overflow-hidden rounded-[var(--radius-lg)] border border-accent/20 bg-surface px-8 py-14 text-center sm:px-16">
            <div
              aria-hidden="true"
              className="pointer-events-none absolute -top-1/2 left-1/2 h-[32rem] w-[32rem] -translate-x-1/2 rounded-full opacity-20"
              style={{
                background:
                  "radial-gradient(circle, rgba(217,255,87,0.4) 0%, transparent 65%)",
              }}
            />
            <p className="relative text-sm font-medium tracking-widest text-accent uppercase">
              Comece hoje
            </p>
            <h2 className="font-display relative mx-auto mt-4 max-w-[36rem] text-balance text-[length:var(--text-xl)] leading-[1.05] font-bold tracking-[-0.02em]">
              Pronto para colocar sua empresa em ordem?
            </h2>
            <p className="relative mx-auto mt-4 max-w-[26rem] text-sm text-muted">
              14 dias grátis, sem cartão de crédito. Sua conta começa zerada
              e pronta para os seus dados.
            </p>
            <div className="relative mt-8 flex justify-center">
              <MagneticButton to="/cadastro" withArrow>
                Criar conta gratuita
              </MagneticButton>
            </div>
          </div>
        </div>

        <div className="grid gap-12 border-t border-line py-16 lg:grid-cols-12">
          <div data-reveal className="lg:col-span-5">
            <Link to="/" className="font-display text-lg font-semibold tracking-tight">
              Nexus<span className="text-accent">.</span>
            </Link>
            <p className="mt-4 max-w-[20rem] text-sm leading-relaxed text-muted">
              Sistema de gerenciamento empresarial para equipes que preferem
              agir a esperar relatórios.
            </p>
            <div className="mt-6 flex gap-2">
              {socials.map((social) => (
                <a
                  key={social.label}
                  href={social.href}
                  aria-label={social.label}
                  className="flex h-9 w-9 items-center justify-center rounded-full border border-line text-muted transition-colors duration-200 hover:border-accent/40 hover:text-accent"
                >
                  {social.icon}
                </a>
              ))}
            </div>
          </div>

          {columns.map((column) => (
            <nav
              key={column.title}
              data-reveal
              aria-label={column.title}
              className="lg:col-span-2"
            >
              <h3 className="text-sm font-semibold">{column.title}</h3>
              <ul className="mt-4 space-y-2.5">
                {column.links.map((link) => (
                  <li key={link.label}>
                    {link.to.startsWith("/") ? (
                      <Link
                        to={link.to}
                        className="group inline-flex items-center text-sm text-muted transition-colors duration-200 hover:text-ink"
                      >
                        <span className="max-w-0 overflow-hidden text-accent transition-all duration-200 group-hover:mr-1.5 group-hover:max-w-[0.6rem]">
                          →
                        </span>
                        {link.label}
                      </Link>
                    ) : (
                      <a
                        href={link.to}
                        className="group inline-flex items-center text-sm text-muted transition-colors duration-200 hover:text-ink"
                      >
                        <span className="max-w-0 overflow-hidden text-accent transition-all duration-200 group-hover:mr-1.5 group-hover:max-w-[0.6rem]">
                          →
                        </span>
                        {link.label}
                      </a>
                    )}
                  </li>
                ))}
              </ul>
            </nav>
          ))}
        </div>

        <div
          data-reveal
          className="flex flex-col items-start justify-between gap-4 border-t border-line py-8 text-xs text-muted sm:flex-row sm:items-center"
        >
          <div className="flex flex-wrap items-center gap-4">
            <p>© {new Date().getFullYear()} Nexus Sistemas Ltda. Todos os direitos reservados.</p>
            <a
              href="#"
              className="flex items-center gap-1.5 rounded-full border border-line px-2.5 py-1 transition-colors hover:border-accent/40 hover:text-ink"
            >
              <span className="h-1.5 w-1.5 rounded-full bg-accent" aria-hidden="true" />
              Todos os sistemas operacionais
            </a>
          </div>
          <div className="flex gap-6">
            <a href="#" className="transition-colors hover:text-ink">Privacidade</a>
            <a href="#" className="transition-colors hover:text-ink">Termos</a>
            <a href="#" className="transition-colors hover:text-ink">LGPD</a>
          </div>
        </div>
      </div>

      {/* Assinatura tipográfica gigante — desliza sutilmente com o scroll */}
      <div
        aria-hidden="true"
        className="pointer-events-none overflow-hidden select-none"
      >
        <p
          data-reveal
          data-wordmark
          className="font-display -mb-[0.23em] text-center text-[clamp(6rem,20vw,22rem)] leading-none font-bold tracking-tight text-white/[0.045]"
        >
          Nexus<span className="text-accent/20">.</span>
        </p>
      </div>
    </footer>
  );
}
