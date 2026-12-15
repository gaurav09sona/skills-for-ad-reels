# Nexus — Sistema de Gerenciamento Empresarial

Nexus é um ERP + CRM completo: financeiro, estoque, clientes, equipe, funil de vendas
e integrações, tudo em um só painel. Front-end em React com animações GSAP e back-end
em Express com SQLite nativo do Node — sem serviços externos obrigatórios para rodar
localmente.

## Stack

- **Front-end**: React 19 + TypeScript, Vite 6, Tailwind CSS v4, React Router v7, GSAP 3
- **Back-end**: Express 5, `node:sqlite` (SQLite nativo do Node, sem driver externo)
- **Autenticação**: cookies httpOnly com JWT, bcrypt, 2FA via TOTP (`otpauth` + `qrcode`)
- **E-mail transacional**: [Resend](https://resend.com) — opcional; sem chave configurada, os e-mails são impressos no console do servidor

## Funcionalidades

**Financeiro**
- Transações (vendas, compras, serviços) com categorias, vencimento, anexos e comentários
- Fluxo de aprovação por valor mínimo configurável
- Transações recorrentes e orçamentos por categoria
- Ações em massa com desfazer (status, exclusão, cobrança por e-mail)
- Lembretes de cobrança por e-mail (individual ou em massa) para clientes com pagamento pendente
- Recibo em PDF/impressão por transação
- Importação e exportação de CSV, backup completo em JSON

**Clientes e vendas**
- Cadastro de clientes com histórico de receita e notas internas da equipe
- Portal público (somente leitura) por link exclusivo para cada cliente acompanhar pagamentos
- Funil de negociações (CRM) em Kanban com arrastar-e-soltar — ganhar uma negociação gera a transação automaticamente

**Estoque**
- Produtos com controle de estoque mínimo e baixa automática em vendas

**Equipe e empresas**
- Múltiplas empresas por usuário (visão consolidada / holding)
- Convites de equipe com papéis (owner, admin, finance, sales, viewer) e permissões por ação
- Log de atividade por empresa

**Relatórios e insights**
- Gráficos de receita × despesas, projeção linear, comparação com ano anterior
- Gráfico de rosca por categoria, top clientes, situação das transações
- **Nexus Insights**: leituras automáticas geradas por regras sobre os dados (tendências, concentração de receita, clientes inativos, margem, atrasos) — sem IA externa

**Plataforma / integrações**
- Chaves de API e endpoints públicos somente leitura (`/api/v1/*`) para integrações externas
- Webhooks assinados (HMAC SHA-256) disparados em eventos como transação paga, negociação ganha ou cliente cadastrado

**Conta e segurança**
- Cadastro com verificação de e-mail obrigatória (código enviado por e-mail)
- Autenticação em dois fatores (TOTP)
- Recuperação de senha por e-mail
- Rate limiting em login, cadastro e recuperação de senha
- Painel de administração (métricas da plataforma, usuários, atividade)

## Rodando localmente

O back-end usa Postgres — não há mais fallback em arquivo local, então é
preciso um `DATABASE_URL` mesmo em desenvolvimento (pode ser o mesmo projeto
Supabase da produção, ou um Postgres local/Docker).

```bash
npm install
cp server/.env.example server/.env   # preencha DATABASE_URL (e o resto, se quiser)
npm run dev
```

Isso sobe o front-end (Vite, porta `5173`) e a API (Express, porta `3001`)
juntos. Na primeira execução, as tabelas são criadas automaticamente e uma
conta de administrador é semeada (`cvdinizramos@gmail.com` / `Admin@123`) com
dados de exemplo.

Scripts individuais:

```bash
npm run dev:web    # só o front-end
npm run dev:api    # só a API
npm run build       # build de produção (type-check + Vite build)
npm run preview     # preview do build de produção
```

## Deploy: Vercel + Render + Supabase

A stack de produção pensada aqui é: **front-end na Vercel**, **API no
Render**, **banco no Supabase** (Postgres gerenciado). Como front-end e API
ficam em domínios diferentes, o cliente precisa saber a URL da API
(`VITE_API_URL`) e a API precisa liberar CORS + cookies cross-site
(`CORS_ORIGIN`) — ambos já implementados em `src/lib/api.ts` e
`server/env.js` / `server/index.js`.

### 1. Supabase — só o banco

1. Crie um projeto em [supabase.com](https://supabase.com).
2. Em **Project Settings → Database → Connect**, copie a URI da aba
   **"Transaction pooler"** — **não** a de "Direct connection". O host direto
   (`db.xxxx.supabase.co`) só resolve em IPv6, e boa parte das redes/hosts
   (inclusive alguns provedores de deploy) não roteiam IPv6, o que trava a
   conexão com `ENOTFOUND` sem erro nenhum de credencial. O pooler usa
   `aws-0-<região>.pooler.supabase.com:6543` e usuário
   `postgres.<ref-do-projeto>` — funciona em qualquer rede.
3. Essa URI é o `DATABASE_URL` do passo seguinte. As tabelas são criadas
   sozinhas no primeiro start da API (`server/db/migrate.js`) — não precisa
   rodar nada manualmente no Supabase.

### 2. Render — API (Web Service)

- **Root Directory**: raiz do repositório · **Start Command**: `node server/index.js`
- **Build Command**: `npm install`

| Variável | Valor |
|---|---|
| `DATABASE_URL` | Connection string do Supabase (passo 1) |
| `APP_URL` | URL do front-end na Vercel, ex. `https://seu-app.vercel.app` |
| `CORS_ORIGIN` | Mesma URL da Vercel (pode ser uma lista separada por vírgula) |
| `JWT_SECRET` | Um valor aleatório longo (`openssl rand -hex 32`) |
| `RESEND_API_KEY` | Opcional — sem ela, e-mails só aparecem no log do Render |
| `RESEND_FROM` | Opcional, ex. `Nexus <onboarding@resend.dev>` |
| `PORT` | O Render define sozinho — normalmente não precisa mexer |

> Anexos de transação ficam em `server/uploads/`, em disco local do Render —
> em deploys/reinícios esse disco é apagado (grátis) ou exige um "Persistent
> Disk" (pago) para persistir. Para produção séria, o ideal é trocar por um
> bucket (Supabase Storage, S3 etc.) — não implementado ainda.

### 3. Vercel — front-end

| Variável | Valor |
|---|---|
| `VITE_API_URL` | URL pública da API no Render, ex. `https://sua-api.onrender.com` |

Build padrão do Vite (`npm run build`, saída em `dist/`) — a Vercel detecta
sozinha.

## Estrutura do projeto

```
src/
  pages/            Landing, autenticação, portal público, painel (Dashboard)
  components/
    dashboard/
      views/         Visão geral, transações, clientes, negociações, estoque,
                      financeiro, relatórios, configurações, equipe, admin
  lib/               Cliente de API, cálculo de insights, GSAP, recibo, etc.
  context/           Contexto de autenticação
server/
  index.js           App Express — monta rotas, CORS, migrações, start
  env.js             Config/variáveis de ambiente
  db/
    pool.js           Pool do Postgres + helpers (get/all/run/insert)
    migrate.js         Schema (CREATE TABLE ... IF NOT EXISTS)
    seed.js             Dados de exemplo
  lib/               email, activity log, webhooks, empresas, bootstrap do admin
  middleware/        auth (JWT/sessão/papéis), rate limit, upload (multer)
  routes/            Um arquivo por domínio (auth, companies, transactions,
                      clients, deals, products, recurring, budgets, activity,
                      admin, public/v1)
```
