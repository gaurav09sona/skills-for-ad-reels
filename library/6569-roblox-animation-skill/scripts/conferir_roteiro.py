"""Harness do roteiro: dois juízes independentes de lógica + conferência mecânica.

O autor do roteiro não julga a própria história. Dois modelos em contexto limpo (Claude e Codex) leem só o roteiro e
a bíblia, com o prompt de `juiz_roteiro.md`, e devolvem um parecer em JSON. Este script confere o parecer
em código: citações que não existem no roteiro invalidam o juiz, tabelas vazias invalidam o juiz, e qualquer achado
vermelho reprova o roteiro.

Uso:
  python conferir_roteiro.py juizes  <roteiro> [--biblia B] [--saida PASTA] [--language LANGUAGE]
      roda os dois juízes e grava juiz-claude.json e juiz-codex.json na pasta de saída;
  python conferir_roteiro.py conferir <roteiro> [--saida PASTA]
      confere os pareceres e o conteúdo do roteiro; sai com código 1 se reprovar.
Padrão da pasta de saída: outputs/<nome do episódio>/.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

PASTA = Path(__file__).resolve().parent
PROMPT = PASTA / "juiz_roteiro.md"
ESQUEMA = PASTA / "juiz_roteiro.schema.json"
JUIZES = ("claude", "codex")
TIPOS = {"surpresa_sem_causa", "por_que_agora", "personagem_burro", "coincidencia", "regra_quebrada", "motivacao", "quem_faz", "outro"}


def normalizar(texto):
    """Compara citações sem depender de acento, caixa, asterisco de destaque, aspas ou espaço."""
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c)).lower()
    texto = re.sub(r"[*\"'“”‘’«»—–\-]", " ", texto)
    return re.sub(r"\s+", " ", texto).strip()


def pasta_padrao(roteiro):
    return Path.cwd() / "outputs" / roteiro.stem.removesuffix("-roteiro").removesuffix("-ritmo")


def pedido(roteiro, biblia, idioma=None):
    partes = [PROMPT.read_text(encoding="utf-8")]
    if idioma:
        partes.append(f"\n\nEscreva os campos de texto do parecer em {idioma}. "
                      "Considere a variante indicada ao avaliar falas escritas nesse idioma.")
    if biblia:
        partes.append(f"\n\n## BÍBLIA\n\n{Path(biblia).read_text(encoding='utf-8')}")
    partes.append(f"\n\n## ROTEIRO\n\n{roteiro.read_text(encoding='utf-8')}")
    return "".join(partes)


def extrair_json(texto):
    inicio, fim = texto.find("{"), texto.rfind("}")
    if inicio < 0 or fim < inicio:
        raise ValueError("resposta sem JSON")
    try:
        valor = json.loads(texto[inicio:fim + 1])
    except json.JSONDecodeError as erro:
        raise ValueError(f"JSON inválido: {erro}") from erro
    # `claude -p --output-format json` embrulha a resposta; com --json-schema ela vem em structured_output.
    if isinstance(valor, dict) and "veredito" not in valor:
        if isinstance(valor.get("structured_output"), dict):
            return valor["structured_output"]
        if isinstance(valor.get("result"), str):
            return extrair_json(valor["result"])
    return valor


def rodar_juizes(roteiro, biblia, saida, idioma=None):
    saida.mkdir(parents=True, exist_ok=True)
    texto = pedido(roteiro, biblia, idioma)
    comandos = {
        # Contexto limpo: sem sessão salva e sem ferramentas; só lê o que vai no pedido.
        # --json-schema força JSON válido (aspas soltas no texto quebravam o parecer).
        "claude": ["claude", "-p", "--model", os.environ.get("CLAUDE_JUIZ_MODELO", "claude-sonnet-5-5"), "--effort", "medium", "--no-session-persistence", "--tools", "", "--output-format", "json",
                   "--json-schema", ESQUEMA.read_text(encoding="utf-8")],
        "codex": ["codex", "exec", "-m", os.environ.get("CODEX_JUIZ_MODELO", "gpt-6.2-sol"), "-c", 'model_reasoning_effort="medium"', "-s", "read-only",
                  "--ephemeral", "--skip-git-repo-check", "-o", str(saida / "juiz-codex.txt"), "-"],
    }
    def iniciar(nome):
        if nome == "codex":
            (saida / "juiz-codex.txt").unlink(missing_ok=True)
        # Saídas vão para arquivo: pipe cheio de log do Codex travava o processo.
        log = (saida / f"juiz-{nome}.log").open("w", encoding="utf-8")
        proc = subprocess.Popen(comandos[nome], stdin=subprocess.PIPE, stdout=log, stderr=subprocess.STDOUT,
                                cwd=saida, text=True, encoding="utf-8", errors="replace")
        proc.stdin.write(texto)
        proc.stdin.close()
        return proc, log

    def resposta(nome):
        arquivo = saida / ("juiz-codex.txt" if nome == "codex" else "juiz-claude.log")
        return arquivo.read_text(encoding="utf-8", errors="replace") if arquivo.exists() else ""

    for nome in comandos:
        (saida / f"juiz-{nome}.json").unlink(missing_ok=True)
    processos = {nome: iniciar(nome) for nome in comandos}
    valido = True
    for nome in comandos:
        proc, log = processos[nome]
        proc.wait()
        log.close()
        destino = saida / f"juiz-{nome}.json"
        try:
            parecer = extrair_json(resposta(nome))
        except ValueError:
            print(f"JUIZ {nome}: JSON inválido, repetindo uma vez")
            proc, log = iniciar(nome)
            proc.wait()
            log.close()
            try:
                parecer = extrair_json(resposta(nome))
            except ValueError as erro:
                print(f"JUIZ {nome}: resposta inválida ({erro}); veja juiz-{nome}.log")
                valido = False
                continue
        destino.write_text(json.dumps(parecer, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        vermelhos = sum(a.get("gravidade") == "vermelho" for a in parecer.get("achados", []))
        print(f"JUIZ {nome}: {parecer.get('veredito')} · {vermelhos} vermelho(s) · {destino}")


    return valido


def conferir_parecer(nome, parecer, roteiro_norm, biblia_norm=""):
    """Devolve (erros que invalidam o juiz, achados vermelhos).
    O que um personagem sabe pode vir da bíblia; eventos e achados precisam citar o roteiro."""
    erros = []

    def citacao(trecho, onde, aceita_biblia=False):
        if not isinstance(trecho, str) or len(trecho.strip()) < 12:
            erros.append(f"{onde}: citação ausente ou curta demais")
        elif normalizar(trecho) not in roteiro_norm and not (aceita_biblia and normalizar(trecho) in biblia_norm):
            erros.append(f"{onde}: citação não existe no roteiro: \"{trecho[:70]}\"")

    if not parecer.get("fatos_visiveis"):
        erros.append("tabela fatos_visiveis vazia")
    conhecimento = parecer.get("conhecimento") or []
    if len(conhecimento) < 2:
        erros.append("tabela conhecimento com menos de 2 linhas")
    for i, linha in enumerate(conhecimento):
        citacao(linha.get("trecho"), f"conhecimento[{i}]", aceita_biblia=True)
    eventos = parecer.get("eventos") or []
    if not eventos:
        erros.append("tabela eventos vazia")
    for i, linha in enumerate(eventos):
        citacao(linha.get("trecho"), f"eventos[{i}]")
    vermelhos = []
    for i, achado in enumerate(parecer.get("achados") or []):
        citacao(achado.get("trecho"), f"achados[{i}]")
        if achado.get("gravidade") not in {"vermelho", "amarelo"} or achado.get("tipo") not in TIPOS:
            erros.append(f"achados[{i}]: gravidade ou tipo inválido")
        if achado.get("gravidade") == "vermelho":
            vermelhos.append(achado)
    esperado = "REPROVADO" if vermelhos else "APROVADO"
    if parecer.get("veredito") != esperado:
        erros.append(f"veredito {parecer.get('veredito')} não bate com os achados (esperado {esperado})")
    sem_porque = [e for e in eventos if e.get("ok") is False]
    if sem_porque and not vermelhos and not any(a.get("tipo") == "por_que_agora" for a in parecer.get("achados") or []):
        erros.append("evento marcado ok=false sem achado correspondente")
    return erros, vermelhos


def conferir(roteiro, saida, biblia=None):
    texto = roteiro.read_text(encoding="utf-8-sig")
    roteiro_norm = normalizar(texto)
    biblia_norm = normalizar(biblia.read_text(encoding="utf-8-sig")) if biblia else ""
    reprovado = not any(linha.strip() and not linha.lstrip().startswith("#") for linha in texto.splitlines())
    if reprovado:
        print("ROTEIRO SEM CONTEÚDO")
    for nome in JUIZES:
        arquivo = saida / f"juiz-{nome}.json"
        if not arquivo.exists():
            print(f"JUIZ {nome}: parecer ausente ({arquivo}). Rode o subcomando juizes.")
            reprovado = True
            continue
        erros, vermelhos = conferir_parecer(nome, json.loads(arquivo.read_text(encoding="utf-8")), roteiro_norm,
                                           biblia_norm)
        for erro in erros:
            print(f"JUIZ {nome}: INVÁLIDO · {erro}")
        for achado in vermelhos:
            print(f"JUIZ {nome}: 🔴 {achado['tipo']} · \"{achado['trecho'][:80]}\"\n           {achado['problema']}")
        reprovado |= bool(erros or vermelhos)
    print("ROTEIRO REPROVADO" if reprovado else "ROTEIRO APROVADO")
    return not reprovado


def _autoteste():
    texto = normalizar("Nessa cidade, a chuva *só* cai em quem deve.")
    assert normalizar("a chuva so cai em quem deve") in texto
    parecer = {"fatos_visiveis": [{"fato": "x"}],
               "conhecimento": [{"trecho": "a chuva só cai em quem deve"}, {"trecho": "inventado demais aqui"}],
               "eventos": [{"trecho": "a chuva só cai em quem deve", "ok": True}],
               "achados": [], "veredito": "APROVADO"}
    erros, _ = conferir_parecer("t", parecer, texto)
    assert len(erros) == 1 and "não existe" in erros[0], erros


if __name__ == "__main__":
    _autoteste()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("etapa", choices=("juizes", "conferir"))
    p.add_argument("roteiro", type=Path)
    p.add_argument("--biblia", type=Path)
    p.add_argument("--saida", type=Path)
    p.add_argument("--language", help="Language for the judges’ written comments. Defaults to the script language.")
    args = p.parse_args()
    roteiro = args.roteiro.resolve()
    saida = (args.saida or pasta_padrao(roteiro)).resolve()
    if args.etapa == "juizes":
        sys.exit(0 if rodar_juizes(roteiro, args.biblia, saida, args.language) else 1)
    else:
        sys.exit(0 if conferir(roteiro, saida, args.biblia) else 1)
