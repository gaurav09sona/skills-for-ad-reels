import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { gsap, useGSAP } from "../lib/gsap";
import { prefersReducedMotion } from "../lib/motion";

const links = [
  { href: "#recursos", label: "Recursos" },
  { href: "#metricas", label: "Resultados" },
  { href: "#planos", label: "Planos" },
];

export function Navbar() {
  const headerRef = useRef<HTMLElement>(null);
  const panelRef = useRef<HTMLDivElement>(null);
  const toggleRef = useRef<HTMLButtonElement>(null);
  const [scrolled, setScrolled] = useState(false);
  const [open, setOpen] = useState(false);
  const [activeSection, setActiveSection] = useState("");

  useEffect(() => {
    // Scrollspy: destaca o link da seção visível
    const onScroll = () => {
      setScrolled(window.scrollY > 24);

      let current = "";
      for (const link of links) {
        const section = document.querySelector(link.href);
        if (!section) continue;
        if (section.getBoundingClientRect().top <= 160) current = link.href;
      }
      setActiveSection(current);
    };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  useEffect(() => {
    document.body.style.overflow = open ? "hidden" : "";
    if (!open) toggleRef.current?.focus();
    return () => {
      document.body.style.overflow = "";
    };
  }, [open]);

  useGSAP(
    () => {
      if (prefersReducedMotion()) return;
      gsap.fromTo(
        headerRef.current,
        { y: -16, opacity: 0 },
        { y: 0, opacity: 1, duration: 0.6, ease: "power3.out", delay: 0.15 }
      );
    },
    { scope: headerRef }
  );

  useGSAP(
    () => {
      if (!panelRef.current) return;
      if (open) {
        const tl = gsap.timeline({ defaults: { ease: "power3.out" } });
        tl.fromTo(
          panelRef.current,
          { yPercent: -8, opacity: 0 },
          { yPercent: 0, opacity: 1, duration: 0.35 }
        ).fromTo(
          "[data-menu-link]",
          { y: 20, opacity: 0 },
          { y: 0, opacity: 1, duration: 0.4, stagger: 0.06 },
          "-=0.15"
        );
      }
    },
    { dependencies: [open] }
  );

  return (
    <header
      ref={headerRef}
      className={`fixed inset-x-0 top-0 z-50 transition-colors duration-300 ${
        scrolled || open
          ? "border-b border-line bg-bg/85 backdrop-blur-md"
          : "border-b border-transparent"
      }`}
    >
      <nav
        aria-label="Principal"
        className="mx-auto flex h-16 max-w-[90rem] items-center justify-between px-[var(--gutter)]"
      >
        <Link
          to="/"
          className="font-display text-lg font-semibold tracking-tight"
        >
          Nexus<span className="text-accent">.</span>
        </Link>

        <ul className="hidden items-center gap-8 lg:flex">
          {links.map((link) => {
            const isActive = activeSection === link.href;
            return (
              <li key={link.href}>
                <a
                  href={link.href}
                  aria-current={isActive ? "true" : undefined}
                  className={`relative text-sm transition-colors duration-200 ${
                    isActive ? "text-ink" : "text-muted hover:text-ink"
                  }`}
                >
                  {link.label}
                  <span
                    aria-hidden="true"
                    className={`absolute -bottom-1.5 left-0 h-px bg-accent transition-all duration-300 ${
                      isActive ? "w-full" : "w-0"
                    }`}
                  />
                </a>
              </li>
            );
          })}
        </ul>

        <div className="hidden items-center gap-3 lg:flex">
          <Link
            to="/login"
            className="rounded-full border border-line px-5 py-2 text-sm font-medium transition-colors duration-200 hover:border-white/25 hover:bg-white/[0.04]"
          >
            Entrar
          </Link>
          <Link
            to="/cadastro"
            className="rounded-full bg-accent px-5 py-2 text-sm font-semibold text-accent-ink transition-colors duration-200 hover:bg-[#e6ff85]"
          >
            Começar agora
          </Link>
        </div>

        <button
          ref={toggleRef}
          type="button"
          className="flex h-10 w-10 flex-col items-center justify-center gap-1.5 lg:hidden"
          aria-expanded={open}
          aria-controls="menu-mobile"
          aria-label={open ? "Fechar menu" : "Abrir menu"}
          onClick={() => setOpen((v) => !v)}
        >
          <span
            className={`h-px w-5 bg-ink transition-transform duration-300 ${open ? "translate-y-[3.5px] rotate-45" : ""}`}
          />
          <span
            className={`h-px w-5 bg-ink transition-transform duration-300 ${open ? "-translate-y-[3.5px] -rotate-45" : ""}`}
          />
        </button>
      </nav>

      {open && (
        <div
          ref={panelRef}
          id="menu-mobile"
          className="border-t border-line bg-bg px-[var(--gutter)] py-8 lg:hidden"
        >
          <ul className="flex flex-col gap-5">
            {links.map((link) => (
              <li key={link.href}>
                <a
                  data-menu-link
                  href={link.href}
                  onClick={() => setOpen(false)}
                  className="font-display text-2xl font-medium"
                >
                  {link.label}
                </a>
              </li>
            ))}
            <li className="flex gap-3">
              <Link
                data-menu-link
                to="/login"
                className="mt-2 inline-flex rounded-full border border-line px-6 py-3 font-medium"
              >
                Entrar
              </Link>
              <Link
                data-menu-link
                to="/cadastro"
                className="mt-2 inline-flex rounded-full bg-accent px-6 py-3 font-semibold text-accent-ink"
              >
                Começar agora
              </Link>
            </li>
          </ul>
        </div>
      )}
    </header>
  );
}
