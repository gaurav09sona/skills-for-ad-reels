#!/bin/bash
# Prepara a skill produzir-criativo-higgsfield nesta máquina.
set -e
cd "$(dirname "$0")"

ok()   { printf '  \033[32m✓\033[0m %s\n' "$1"; }
warn() { printf '  \033[33m!\033[0m %s\n' "$1"; }
fail() { printf '  \033[31m✗\033[0m %s\n' "$1"; exit 1; }

echo "Verificando requisitos..."
command -v node >/dev/null || fail "Node.js não encontrado. Instale o Node 24 ou mais novo (https://nodejs.org ou: brew install node)."
major=$(node -p 'process.versions.node.split(".")[0]')
[ "$major" -ge 24 ] || fail "Node $major encontrado; precisa do 24 ou mais novo."
ok "Node $(node --version)"
command -v ffmpeg >/dev/null && ok "ffmpeg" || warn "ffmpeg não encontrado: precisa dele para emendar clipes e pôr legendas (brew install ffmpeg)."
command -v swift >/dev/null && ok "swift (gerador de legendas)" || warn "swift não encontrado: o gerador de legendas (scripts/legenda.swift) só roda no macOS com as ferramentas do Xcode."

expected="$HOME/.claude/skills/produzir-criativo-higgsfield"
if [ "$(cd "$expected" 2>/dev/null && pwd -P)" != "$(pwd -P)" ]; then
  warn "Esta pasta não está em $expected. O Claude Code só encontra a skill lá. Veja o README."
else
  ok "Skill instalada em $expected"
fi

echo
echo "Chave da API Higgsfield..."
if node scripts/higgsfield.mjs connection | grep -q '"configured": true'; then
  ok "Chave já configurada. Testando conexão (só consulta preço, não gera nada)..."
  node scripts/higgsfield.mjs test
else
  echo "  Crie uma chave em https://console.higgsfield.ai e cole abaixo (não aparece na tela)."
  node scripts/higgsfield.mjs setup
fi
echo
ok "Pronto. Abra o Claude Code e peça, por exemplo: \"cria um criativo de 10 segundos com a Higgsfield\"."
