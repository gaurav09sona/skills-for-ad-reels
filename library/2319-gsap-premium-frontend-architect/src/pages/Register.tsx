import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { gsap } from "../lib/gsap";
import { prefersReducedMotion } from "../lib/motion";
import { api, ApiError } from "../lib/api";
import { useAuth } from "../context/AuthContext";
import { AuthShell, Field } from "../components/auth/AuthShell";

export function Register() {
  const navigate = useNavigate();
  const { setUser } = useAuth();

  const [name, setName] = useState("");
  const [company, setCompany] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const shakeInvalid = (fields: string[]) => {
    if (prefersReducedMotion()) return;
    fields.forEach((field) => {
      gsap.to(`[data-field="${field}"]`, {
        keyframes: { x: [-6, 6, -4, 4, 0] },
        duration: 0.35,
        ease: "power2.out",
      });
    });
  };

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    if (submitting) return;
    setErrors({});
    setError("");
    setSubmitting(true);

    try {
      const { user } = await api.register({ name, email, password, company });
      setUser(user);
      navigate(user.email_verified ? "/dashboard" : "/validation");
    } catch (err) {
      if (err instanceof ApiError && Object.keys(err.errors).length > 0) {
        setErrors(err.errors);
        shakeInvalid(Object.keys(err.errors));
      } else {
        setError(
          err instanceof ApiError
            ? err.message
            : "Não foi possível criar a conta agora."
        );
      }
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <AuthShell
      title="Crie sua conta em minutos."
      subtitle="14 dias grátis, todos os recursos liberados, sem cartão de crédito. Sua conta começa do zero — pronta para os seus dados."
      footer={
        <>
          Já tem conta?{" "}
          <Link
            to="/login"
            className="font-medium text-ink underline decoration-accent/60 underline-offset-4 transition-colors hover:text-accent"
          >
            Entrar
          </Link>
        </>
      }
    >
      <form data-auth-form onSubmit={submit} noValidate className="space-y-5">
        <Field
          id="name"
          label="Nome completo"
          value={name}
          onChange={setName}
          error={errors.name}
          placeholder="Ex.: Caio Oliveira"
          autoComplete="name"
        />
        <Field
          id="company"
          label="Empresa (opcional)"
          value={company}
          onChange={setCompany}
          placeholder="Ex.: Oliveira Comércio Ltda"
          autoComplete="organization"
        />
        <Field
          id="email"
          label="E-mail"
          type="email"
          value={email}
          onChange={setEmail}
          error={errors.email}
          placeholder="voce@empresa.com.br"
          autoComplete="email"
        />
        <Field
          id="password"
          label="Senha"
          type="password"
          value={password}
          onChange={setPassword}
          error={errors.password}
          placeholder="Mínimo 8 caracteres, letras e números"
          autoComplete="new-password"
        />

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
          {submitting ? "Criando conta…" : "Criar conta gratuita"}
        </button>
      </form>
    </AuthShell>
  );
}
