import { useState, type FormEvent } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { api, ApiError } from "../lib/api";
import { AuthShell, Field } from "../components/auth/AuthShell";

export function ResetPassword() {
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const token = params.get("token") ?? "";

  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    if (submitting) return;
    setError("");

    if (password !== confirm) {
      setError("As senhas não conferem.");
      return;
    }

    setSubmitting(true);
    try {
      await api.resetPassword(token, password);
      navigate("/login");
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Não foi possível redefinir agora."
      );
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <AuthShell
      title="Definir nova senha."
      subtitle="Escolha uma senha forte: pelo menos 8 caracteres, com letras e números."
      footer={
        <>
          Link expirado?{" "}
          <Link
            to="/esqueci"
            className="font-medium text-ink underline decoration-accent/60 underline-offset-4 transition-colors hover:text-accent"
          >
            Solicitar outro
          </Link>
        </>
      }
    >
      <form onSubmit={submit} noValidate className="space-y-5">
        <Field
          id="password"
          label="Nova senha"
          type="password"
          value={password}
          onChange={setPassword}
          placeholder="••••••••"
          autoComplete="new-password"
        />
        <Field
          id="confirm"
          label="Confirmar nova senha"
          type="password"
          value={confirm}
          onChange={setConfirm}
          placeholder="••••••••"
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
          disabled={submitting || !token}
          className="w-full rounded-full bg-accent px-5 py-3.5 text-sm font-semibold text-accent-ink transition-all duration-200 hover:bg-[#e6ff85] disabled:opacity-60"
        >
          {submitting ? "Salvando…" : "Redefinir senha"}
        </button>
        {!token && (
          <p className="text-center text-xs text-red-300">
            Link inválido — abra o endereço completo enviado a você.
          </p>
        )}
      </form>
    </AuthShell>
  );
}
