import { useRef, type ReactNode } from "react";
import { Link } from "react-router-dom";
import { useGSAP } from "../lib/gsap";
import { createMagneticEffect } from "../lib/magnetic";

type Variant = "solid" | "ghost";

interface MagneticButtonProps {
  to?: string;
  href?: string;
  onClick?: () => void;
  variant?: Variant;
  children: ReactNode;
  withArrow?: boolean;
  className?: string;
}

const base =
  "group relative inline-flex items-center gap-2 rounded-full px-7 py-3.5 text-[15px] font-semibold transition-colors duration-200 focus-visible:outline-2";

const variants: Record<Variant, string> = {
  solid: "bg-accent text-accent-ink hover:bg-[#e6ff85]",
  ghost:
    "border border-line text-ink hover:border-white/25 hover:bg-white/[0.04]",
};

export function MagneticButton({
  to,
  href,
  onClick,
  variant = "solid",
  children,
  withArrow = false,
  className = "",
}: MagneticButtonProps) {
  const ref = useRef<HTMLSpanElement>(null);

  useGSAP(() => {
    if (!ref.current) return;
    return createMagneticEffect(ref.current, 0.18);
  });

  const classes = `${base} ${variants[variant]} ${className}`;

  const content = (
    <>
      <span>{children}</span>
      {withArrow && (
        <span
          aria-hidden="true"
          className="inline-block transition-transform duration-200 ease-out group-hover:translate-x-1"
        >
          →
        </span>
      )}
    </>
  );

  return (
    <span ref={ref} className="inline-block will-change-transform">
      {to ? (
        <Link to={to} className={classes}>
          {content}
        </Link>
      ) : href ? (
        <a href={href} className={classes}>
          {content}
        </a>
      ) : (
        <button type="button" onClick={onClick} className={classes}>
          {content}
        </button>
      )}
    </span>
  );
}
