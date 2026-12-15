/* Rate limiting em memória — janela fixa por IP + identificador.
   Simples e suficiente para uma única instância; se o deploy escalar para
   múltiplas instâncias, isso precisa virar um store compartilhado (Redis). */
export function rateLimit(max, windowMs) {
  const hits = new Map();
  return (req, res, next) => {
    const key = `${req.ip}:${(req.body?.email ?? "").toLowerCase()}`;
    const now = Date.now();
    const entry = hits.get(key);

    if (!entry || entry.resetAt < now) {
      hits.set(key, { count: 1, resetAt: now + windowMs });
      return next();
    }
    if (entry.count >= max) {
      const waitSec = Math.ceil((entry.resetAt - now) / 1000);
      return res
        .status(429)
        .json({ error: `Muitas tentativas. Tente novamente em ${waitSec}s.` });
    }
    entry.count += 1;
    next();
  };
}

/* Mesma ideia, mas chaveada por usuário autenticado (após requireAuth) */
export function rateLimitByUser(max, windowMs) {
  const hits = new Map();
  return (req, res, next) => {
    const key = String(req.userId);
    const now = Date.now();
    const entry = hits.get(key);

    if (!entry || entry.resetAt < now) {
      hits.set(key, { count: 1, resetAt: now + windowMs });
      return next();
    }
    if (entry.count >= max) {
      const waitSec = Math.ceil((entry.resetAt - now) / 1000);
      return res
        .status(429)
        .json({ error: `Muitas tentativas. Tente novamente em ${waitSec}s.` });
    }
    entry.count += 1;
    next();
  };
}
