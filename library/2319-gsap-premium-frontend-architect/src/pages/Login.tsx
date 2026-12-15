import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { gsap } from "../lib/gsap";
import { prefersReducedMotion } from "../lib/motion";
import { api, ApiError } from "../lib/api";
import { useAuth } from "../context/AuthContext";
import { AuthShell, Field } from "../components/auth/AuthShell";

export function Login() {
  const navigate = useNavigate();
  const { setUser } = useAuth();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [remember, setRemember] = useState(false);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [demoLoading, setDemoLoading] = useState(false);
  const [challenge, setChallenge] = useState<string | null>(null);
  const [code, setCode] = useState("");

  const shakeForm = () => {
    if (prefersReducedMotion()) return;
    gsap.to("[data-auth-form]", {
      keyframes: { x: [-6, 6, -4, 4, 0] },
      duration: 0.35,
      ease: "power2.out",
    });
  };

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    if (submitting) return;
    setError("");
    setSubmitting(true);

    try {
      const result = await api.login({ email, password, remember });
      if ("requires_2fa" in result) {
        setChallenge(result.challenge);
        return;
      }
      setUser(result.user);
      navigate("/dashboard");
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Não foi possível entrar agora."
      );
      shakeForm();
    } finally {
      setSubmitting(false);
    }
  };

  const submitCode = async (event: FormEvent) => {
    event.preventDefault();
    if (submitting || !challenge) return;
    setError("");
    setSubmitting(true);
    try {
      const { user } = await api.verify2fa({ challenge, code: code.trim() });
      setUser(user);
      navigate("/dashboard");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Código incorreto.");
      shakeForm();
    } finally {
      setSubmitting(false);
    }
  };

  if (challenge) {
    return (
      <AuthShell
        title="Verificação em duas etapas."
        subtitle="Digite o código de 6 dígitos do seu app autenticador."
        footer={
          <button
            type="button"
            onClick={() => {
              setChallenge(null);
              setCode("");
              setError("");
            }}
            className="text-muted underline decoration-line underline-offset-4 transition-colors hover:text-ink"
          >
            ← Voltar ao login
          </button>
        }
      >
        <form data-auth-form onSubmit={submitCode} noValidate className="space-y-5">
          <Field
            id="code"
            label="Código de verificação"
            value={code}
            onChange={setCode}
            placeholder="000000"
            autoComplete="one-time-code"
          />
          {error && (
            <p role="alert" className="rounded-[var(--radius-sm)] border border-red-400/30 bg-red-400/5 px-4 py-3 text-sm text-red-300">
              {error}
            </p>
          )}
          <button
            data-reveal
            type="submit"
            disabled={submitting || code.trim().length < 6}
            className="w-full rounded-full bg-accent px-5 py-3.5 text-sm font-semibold text-accent-ink transition-all duration-200 hover:bg-[#e6ff85] disabled:opacity-60"
          >
            {submitting ? "Verificando…" : "Confirmar"}
          </button>
        </form>
      </AuthShell>
    );
  }

  return (
    <AuthShell
      title="Bem-vindo de volta."
      subtitle="Entre para acompanhar sua operação em tempo real."
      footer={
        <>
          Ainda não tem conta?{" "}
          <Link
            to="/cadastro"
            className="font-medium text-ink underline decoration-accent/60 underline-offset-4 transition-colors hover:text-accent"
          >
            Criar conta gratuita
          </Link>
        </>
      }
    >
      <form data-auth-form onSubmit={submit} noValidate className="space-y-5">
        <Field
          id="email"
          label="E-mail"
          type="email"
          value={email}
          onChange={setEmail}
          placeholder="voce@empresa.com.br"
          autoComplete="email"
        />
        <Field
          id="password"
          label="Senha"
          type="password"
          value={password}
          onChange={setPassword}
          placeholder="••••••••"
          autoComplete="current-password"
        />

        <div data-reveal className="flex items-center justify-between text-sm">
          <label className="flex cursor-pointer items-center gap-2 text-muted">
            <input
              type="checkbox"
              checked={remember}
              onChange={(e) => setRemember(e.target.checked)}
              className="h-4 w-4 accent-[#d9ff57]"
            />
            Lembrar de mim (30 dias)
          </label>
          <Link
            to="/esqueci"
            className="text-muted underline decoration-line underline-offset-4 transition-colors hover:text-ink"
          >
            Esqueci a senha
          </Link>
        </div>

        {error && (
          <p role="alert" className="rounded-[var(--radius-sm)] border border-red-400/30 bg-red-400/5 px-4 py-3 text-sm text-red-300">
            {error}
          </p>
        )}

        <button
          data-reveal
          type="submit"
          disabled={submitting}
          className="w-full rounded-full bg-accent px-5 py-3.5 text-sm font-semibold text-accent-ink transition-all duration-200 hover:bg-[#e6ff85] disabled:opacity-60"
        >
          {submitting ? "Entrando…" : "Entrar"}
        </button>

        <button
          data-reveal
          type="button"
          disabled={demoLoading}
          onClick={async () => {
            setDemoLoading(true);
            try {
              const { user } = await api.demo();
              setUser(user);
              navigate("/dashboard");
            } catch {
              setError("Não foi possível criar a demonstração agora.");
            } finally {
              setDemoLoading(false);
            }
          }}
          className="w-full rounded-full border border-line px-5 py-3.5 text-sm font-medium transition-colors duration-200 hover:border-white/25 hover:bg-white/[0.04] disabled:opacity-60"
        >
          {demoLoading ? "Preparando demonstração…" : "✦ Explorar com dados de exemplo"}
        </button>
      </form>
    </AuthShell>
  );
}
