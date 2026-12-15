import { lazy, Suspense, useEffect, useRef, type ReactNode } from "react";
import { Routes, Route, useLocation, Navigate } from "react-router-dom";
import { AuthProvider, useAuth } from "./context/AuthContext";
import { gsap, useGSAP } from "./lib/gsap";
import { prefersReducedMotion } from "./lib/motion";

// Code-splitting: landing e dashboard carregam separadamente
const Landing = lazy(() =>
  import("./pages/Landing").then((m) => ({ default: m.Landing }))
);
const Login = lazy(() =>
  import("./pages/Login").then((m) => ({ default: m.Login }))
);
const Register = lazy(() =>
  import("./pages/Register").then((m) => ({ default: m.Register }))
);
const ForgotPassword = lazy(() =>
  import("./pages/ForgotPassword").then((m) => ({ default: m.ForgotPassword }))
);
const ResetPassword = lazy(() =>
  import("./pages/ResetPassword").then((m) => ({ default: m.ResetPassword }))
);
const Changelog = lazy(() =>
  import("./pages/Changelog").then((m) => ({ default: m.Changelog }))
);
const VerifyEmail = lazy(() =>
  import("./pages/VerifyEmail").then((m) => ({ default: m.VerifyEmail }))
);
const PublicPortal = lazy(() =>
  import("./pages/PublicPortal").then((m) => ({ default: m.PublicPortal }))
);
const Dashboard = lazy(() =>
  import("./pages/Dashboard").then((m) => ({ default: m.Dashboard }))
);

function BrandLoader() {
  return (
    <div className="flex min-h-screen items-center justify-center bg-bg">
      <p className="font-display text-lg font-semibold tracking-tight">
        Nexus<span className="animate-pulse text-accent">.</span>
      </p>
    </div>
  );
}

function ScrollToTop() {
  const { pathname, hash } = useLocation();

  useEffect(() => {
    if (hash) {
      document.querySelector(hash)?.scrollIntoView();
      return;
    }
    window.scrollTo(0, 0);
  }, [pathname, hash]);

  return null;
}

/* Transição sutil de fade+subida a cada troca de rota — o painel
   (/dashboard) já tem sua própria animação interna de troca de view, então
   fica de fora para não duplicar o efeito. */
function PageTransition({ children }: { children: ReactNode }) {
  const { pathname } = useLocation();
  const rootRef = useRef<HTMLDivElement>(null);

  useGSAP(
    () => {
      if (pathname.startsWith("/dashboard") || prefersReducedMotion()) return;
      gsap.fromTo(
        rootRef.current,
        { opacity: 0, y: 10 },
        { opacity: 1, y: 0, duration: 0.45, ease: "power2.out" }
      );
    },
    { scope: rootRef, dependencies: [pathname] }
  );

  return <div ref={rootRef}>{children}</div>;
}

function RequireAuth({ children }: { children: ReactNode }) {
  const { user, loading } = useAuth();

  if (loading) return <BrandLoader />;
  if (!user) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

/* Igual a RequireAuth, mas também exige e-mail verificado — usado nas
   páginas internas do painel. A verificação é obrigatória: sem ela, todo
   mundo cai em /validation antes de conseguir entrar. */
function RequireVerifiedAuth({ children }: { children: ReactNode }) {
  const { user, loading } = useAuth();

  if (loading) return <BrandLoader />;
  if (!user) return <Navigate to="/login" replace />;
  if (!user.email_verified) return <Navigate to="/validation" replace />;
  return <>{children}</>;
}

function RedirectIfAuthed({ children }: { children: ReactNode }) {
  const { user, loading } = useAuth();
  if (!loading && user) {
    return <Navigate to={user.email_verified ? "/dashboard" : "/validation"} replace />;
  }
  return <>{children}</>;
}

export default function App() {
  return (
    <AuthProvider>
      <ScrollToTop />
      <Suspense fallback={<BrandLoader />}>
        <PageTransition>
          <Routes>
            <Route path="/" element={<Landing />} />
            <Route path="/novidades" element={<Changelog />} />
            <Route
              path="/login"
              element={
                <RedirectIfAuthed>
                  <Login />
                </RedirectIfAuthed>
              }
            />
            <Route
              path="/cadastro"
              element={
                <RedirectIfAuthed>
                  <Register />
                </RedirectIfAuthed>
              }
            />
            <Route path="/esqueci" element={<ForgotPassword />} />
            <Route path="/redefinir" element={<ResetPassword />} />
            <Route path="/portal/:token" element={<PublicPortal />} />
            <Route
              path="/validation"
              element={
                <RequireAuth>
                  <VerifyEmail />
                </RequireAuth>
              }
            />
            <Route
              path="/dashboard"
              element={
                <RequireVerifiedAuth>
                  <Dashboard />
                </RequireVerifiedAuth>
              }
            />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </PageTransition>
      </Suspense>
    </AuthProvider>
  );
}
