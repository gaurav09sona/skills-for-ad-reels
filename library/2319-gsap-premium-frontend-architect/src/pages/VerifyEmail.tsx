import { useEffect, useRef, useState, type ClipboardEvent, type KeyboardEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { gsap } from "../lib/gsap";
import { prefersReducedMotion } from "../lib/motion";
import { fireConfetti } from "../lib/confetti";
import { api, ApiError } from "../lib/api";
import { useAuth } from "../context/AuthContext";
import { AuthShell } from "../components/auth/AuthShell";

const CODE_LENGTH = 6;
const RESEND_COOLDOWN = 45;

export function VerifyEmail() {
  const navigate = useNavigate();
  const { user, setUser, logout } = useAuth();

  const [digits, setDigits] = useState<string[]>(Array(CODE_LENGTH).fill(""));
  const [error, setError] = useState("");
  const [verifying, setVerifying] = useState(false);
  const [resending, setResending] = useState(false);
  const [sent, setSent] = useState(false);
  const [cooldown, setCooldown] = useState(0);
  const inputRefs = useRef<Array<HTMLInputElement | null>>([]);
  const formRef = useRef<HTMLDivElement>(null);

  const code = digits.join("");

  useEffect(() => {
    if (user?.email_verified) {
      navigate("/dashboard", { replace: true });
    }
  }, [user, navigate]);

  useEffect(() => {
    inputRefs.current[0]?.focus();
  }, []);

  useEffect(() => {
    if (cooldown <= 0) return;
    const timer = window.setInterval(() => setCooldown((v) => Math.max(0, v - 1)), 1000);
    return () => window.clearInterval(timer);
  }, [cooldown]);

  const shake = () => {
    if (prefersReducedMotion() || !formRef.current) return;
    gsap.to(formRef.current, {
      keyframes: { x: [-8, 8, -5, 5, 0] },
      duration: 0.4,
      ease: "power2.out",
    });
  };

  const setDigit = (index: number, value: string) => {
    if (!/^\d*$/.test(value)) return;
    setDigits((prev) => {
      const next = [...prev];
      next[index] = value.slice(-1);
      return next;
    });
    if (value && index < CODE_LENGTH - 1) {
      inputRefs.current[index + 1]?.focus();
    }
  };

  const onKeyDown = (index: number, event: KeyboardEvent<HTMLInputElement>) => {
    if (event.key === "Backspace" && !digits[index] && index > 0) {
      inputRefs.current[index - 1]?.focus();
    }
  };

  const onPaste = (event: ClipboardEvent<HTMLInputElement>) => {
    const pasted = event.clipboardData.getData("text").replace(/\D/g, "").slice(0, CODE_LENGTH);
    if (!pasted) return;
    event.preventDefault();
    const next = Array(CODE_LENGTH).fill("");
    for (let i = 0; i < pasted.length; i++) next[i] = pasted[i];
    setDigits(next);
    inputRefs.current[Math.min(pasted.length, CODE_LENGTH - 1)]?.focus();
  };

  const submit = async () => {
    if (code.length < CODE_LENGTH || verifying) return;
    setError("");
    setVerifying(true);
    try {
      const { user: updated } = await api.confirmVerificationCode(code);
      setUser(updated);
      if (formRef.current) fireConfetti(formRef.current);
      window.setTimeout(() => navigate("/dashboard"), 700);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Não foi possível verificar agora.");
      setDigits(Array(CODE_LENGTH).fill(""));
      inputRefs.current[0]?.focus();
      shake();
    } finally {
      setVerifying(false);
    }
  };

  useEffect(() => {
    if (code.length === CODE_LENGTH) void submit();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [code]);

  const resend = async () => {
    if (resending || cooldown > 0) return;
    setResending(true);
    setError("");
    try {
      await api.sendVerificationCode();
      setSent(true);
      setCooldown(RESEND_COOLDOWN);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Não foi possível reenviar agora.");
    } finally {
      setResending(false);
    }
  };

  const signOut = async () => {
    await logout();
    navigate("/login");
  };

  return (
    <AuthShell
      title="Confirme seu e-mail."
      subtitle={`Enviamos um código de 6 dígitos para ${user?.email ?? "o seu e-mail"}. Digite abaixo para ativar sua conta e entrar no Nexus.`}
      footer={
        <>
          Digitou o e-mail errado?{" "}
          <Link
            to="/cadastro"
            onClick={() => void logout()}
            className="font-medium text-ink underline decoration-accent/60 underline-offset-4 transition-colors hover:text-accent"
          >
            Cadastrar novamente
          </Link>
        </>
      }
    >
      <div ref={formRef} data-reveal className="space-y-6">
        <div className="flex justify-between gap-2 sm:gap-3">
          {digits.map((digit, index) => (
            <input
              key={index}
              ref={(el) => {
                inputRefs.current[index] = el;
              }}
              type="text"
              inputMode="numeric"
              maxLength={1}
              value={digit}
              disabled={verifying}
              onChange={(e) => setDigit(index, e.target.value)}
              onKeyDown={(e) => onKeyDown(index, e)}
              onPaste={onPaste}
              aria-label={`Dígito ${index + 1} do código`}
              className="tabular h-14 w-full max-w-14 rounded-[var(--radius-sm)] border border-line bg-surface text-center font-display text-2xl font-bold outline-none transition-colors focus:border-accent/60 disabled:opacity-60"
            />
          ))}
        </div>

        {error && (
          <p role="alert" className="rounded-[var(--radius-sm)] border border-red-400/30 bg-red-400/5 px-4 py-3 text-sm text-red-300">
            {error}
          </p>
        )}

        {verifying && (
          <p className="text-center text-sm text-muted">Verificando…</p>
        )}

        <div className="flex items-center justify-between text-sm">
          <button
            type="button"
            onClick={() => void resend()}
            disabled={resending || cooldown > 0}
            className="font-medium text-muted underline decoration-line underline-offset-4 transition-colors hover:text-ink disabled:cursor-default disabled:opacity-60"
          >
            {cooldown > 0
              ? `Reenviar em ${cooldown}s`
              : resending
                ? "Enviando…"
                : sent
                  ? "Código reenviado — enviar de novo"
                  : "Reenviar código"}
          </button>
          <button
            type="button"
            onClick={() => void signOut()}
            className="text-muted underline decoration-line underline-offset-4 transition-colors hover:text-ink"
          >
            Sair
          </button>
        </div>

        <p className="text-center text-xs text-muted">
          O código expira em 15 minutos. Não recebeu? Confira o spam ou o console
          do servidor (ambiente de desenvolvimento).
        </p>
      </div>
    </AuthShell>
  );
}
