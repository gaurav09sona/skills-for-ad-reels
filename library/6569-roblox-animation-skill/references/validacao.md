# Validar o roteiro

O verificador acompanha a skill em `scripts/`, com o [prompt](../scripts/juiz_roteiro.md) e o [schema](../scripts/juiz_roteiro.schema.json). Ele roda dois juízes em contexto limpo e confere se os pareceres citam a história e se algum achado vermelho ficou aberto.

1. Para a crítica editorial inicial, use [Crítica de roteiro](critica-de-roteiro.md) e registre as correções.
2. Rode os comandos da raiz do projeto. Troque o prefixo se a skill estiver em `.claude/skills`. Passe o idioma de entrega com `--language`, incluindo a variante quando houver. Sem a opção, os juízes usam o idioma principal do roteiro.
3. Corrija a causa dos achados vermelhos e repita a validação. Informe os problemas que seguirem em aberto ou a indisponibilidade dos CLIs.

```sh
python .agents/skills/roblox-animation-skill/scripts/conferir_roteiro.py juizes roteiros/NN-nome-roteiro.md --biblia roteiros/NN-nome-biblia.md --language "<idioma da entrega>"
python .agents/skills/roblox-animation-skill/scripts/conferir_roteiro.py conferir roteiros/NN-nome-roteiro.md --biblia roteiros/NN-nome-biblia.md
```

Os pareceres ficam em `outputs/NN-nome/`. Para escolher modelos disponíveis na sua conta, configure `CLAUDE_JUIZ_MODELO` e `CODEX_JUIZ_MODELO`. O comando `juizes` envia bíblia e roteiro aos CLIs configurados. `conferir` analisa localmente os pareceres gravados.
