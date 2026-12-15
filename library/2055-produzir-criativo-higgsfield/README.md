# boson-studio

Skill do Claude Code (`produzir-criativo-higgsfield`) para criar criativos em vídeo (e imagens de referência) com a API da [Higgsfield](https://higgsfield.ai): roteiro, prompt, cotação do custo, envio só com teto aprovado, acompanhamento e download do MP4.

## Instalar

Requisitos: [Claude Code](https://claude.com/claude-code), Node.js 24 ou mais novo, `git`. Opcional: `ffmpeg` (emendar clipes, pôr legendas) e macOS com as ferramentas do Xcode (gerador de legendas).

```bash
git clone https://github.com/BernardoKrause/boson-studio.git ~/.claude/skills/produzir-criativo-higgsfield
```

```bash
~/.claude/skills/produzir-criativo-higgsfield/setup.sh
```

O `setup.sh` confere os requisitos e pede a sua chave da API (crie em [console.higgsfield.ai](https://console.higgsfield.ai)). A chave fica só no seu computador, em `~/.corte-lab/higgsfield/api.key`, com acesso só do seu usuário. Cada pessoa usa a própria chave, e o gasto cai na conta dessa pessoa. Nunca coloque a chave neste repositório nem cole numa conversa.

Para atualizar:

```bash
git -C ~/.claude/skills/produzir-criativo-higgsfield pull
```

## Usar

Abra o Claude Code em qualquer pasta e peça em linguagem normal, por exemplo:

- "cria um criativo de 15 segundos para o meu curso, vertical, com uma professora falando"
- "quanto custa gerar 3 versões do gancho?"
- "gera a cena 2 do roteiro que está em roteiro.md"

O Claude monta o prompt, revisa, mostra a cotação e **só envia depois que você aprova o valor**. Os vídeos são baixados na pasta em que você estiver trabalhando.

## Regras que a skill segue

- **Sempre com áudio.** O script recusa vídeo sem som, a não ser que o pedido traga o motivo (`"_sem_audio": "..."`, por exemplo, demonstração de exercício).
- **Vozes por personagem.** A Higgsfield não tem campo para escolher voz: o modelo escolhe pela descrição do prompt e pela imagem. A skill cria uma ficha de voz fixa por personagem (gênero, idade, timbre, ritmo, sotaque, português do Brasil) e repete igual em todo prompt em que ele fala. Ajuda, mas não garante a mesma voz entre clipes: confira ouvindo.
- **Teto de gasto.** Toda geração passa por uma cotação; o envio é barrado se o preço subir acima do aprovado. A cotação vale 30 minutos.
- **Texto na tela.** A IA embaralha letras; legendas, preços e números entram por cima na edição (`scripts/legenda.swift`).

## Comandos do script

O Claude roda isso por você, mas dá para usar direto:

```bash
node scripts/higgsfield.mjs models            # modelos, durações e resoluções aceitas
node scripts/higgsfield.mjs estimate cena.json # cotação (não gera nada)
node scripts/higgsfield.mjs submit ID 0.50     # envia com teto de US$ 0,50
node scripts/higgsfield.mjs status ID
node scripts/higgsfield.mjs download ID saida.mp4
```

Preço de referência (Wan 3.0, 480p): cerca de US$ 0,0375 por segundo de vídeo. Confira sempre o valor real no console da Higgsfield.
