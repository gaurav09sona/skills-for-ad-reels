import { useState, type FormEvent } from "react";
import { Link } from "react-router-dom";
import { api } from "../lib/api";
import { AuthShell, Field } from "../components/auth/AuthShell";

export function ForgotPassword() {
  const [email, setEmail] = useState("");
  const [sent, setSent] = useState(false);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    if (submitting) return;
    setError("");
    setSubmitting(true);
    try {
      await api.forgotPassword(email);
      setSent(true);
    } catch {
      setError("Informe um e-mail válido.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <AuthShell
      title="Recuperar acesso."
      subtitle="Informe seu e-mail e enviaremos um link para redefinir a senha."
      footer={
        <>
          Lembrou a senha?{" "}
          <Link
            to="/login"
            className="font-medium text-ink underline decoration-accent/60 underline-offset-4 transition-colors hover:text-accent"
          >
            Voltar ao login
          </Link>
        </>
      }
    >
      {sent ? (
        <div data-reveal className="rounded-[var(--radius-md)] border border-accent/30 bg-accent/5 p-6">
          <p className="font-display font-semibold text-accent">Link enviado ✓</p>
          <p className="mt-2 text-sm leading-relaxed text-muted">
            Se existir uma conta com <strong className="text-ink">{email}</strong>,
            o link de redefinição chega em instantes (neste ambiente de
            desenvolvimento, ele aparece no terminal do servidor). O link vale
            por 1 hora.
          </p>
        </div>
      ) : (
        <form onSubmit={submit} noValidate className="space-y-5">
          <Field
            id="email"
            label="E-mail cadastrado"
            type="email"
            value={email}
            onChange={setEmail}
            placeholder="voce@empresa.com.br"
            autoComplete="email"
          />

          {error && (
            <p role="alert" className="text-sm text-red-300">
              {error}
            </p>
          )}

          <button
            data-reveal
            type="submit"
            disabled={submitting}
            className="w-full rounded-full bg-accent px-5 py-3.5 text-sm font-semibold text-accent-ink transition-all duration-200 hover:bg-[#e6ff85] disabled:opacity-60"
          >
            {submitting ? "Enviando…" : "Enviar link de recuperação"}
          </button>
        </form>
      )}
    </AuthShell>
  );
}
