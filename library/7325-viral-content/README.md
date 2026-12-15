# Viral Content Agent Skill

Pacchetto completo per orchestrare agenti che progettano short-form video ad alto potenziale
su TikTok, Instagram Reels e YouTube Shorts.

## Cosa contiene

- router e protocollo completo in `SKILL.md`;
- 12 prompt specialistici;
- schemi JSON per brief, blueprint, produzione, esperimenti e report;
- libreria di pattern audio-video e criteri di valutazione;
- workflow per ideazione, analisi, repurpose e learning loop;
- template pronti all'uso;
- esempi compilati;
- script Python senza dipendenze esterne per validare e valutare i blueprint;
- test automatici.

## Installazione generica

1. Decomprimi la cartella nel repository o nella directory delle skill del tuo agente.
2. Carica `SKILL.md` come istruzione principale.
3. Consenti al router di leggere i file in `prompts/`, `references/` e `schemas/`.
4. Collega, se disponibili, strumenti di ricerca trend, analisi video/audio e analytics.
5. Esegui la validazione:

```bash
python scripts/validate_package.py
python -m unittest discover -s tests -v
```

## Avvio rapido

Prompt di esempio:

> Crea un Reel di 25 secondi per consulenti B2B che non riescono a ottenere risposte ai
> messaggi commerciali. Obiettivo: salvataggi. Tono: diretto, credibile, niente hype.

Il router produrrà un production packet e un piano di test. Per una prova completa, usa
`examples/example_brief.json` e `examples/example_agent_run.md`.

## Nota metodologica

Il pacchetto non contiene una formula universale della viralità. Usa pattern come ipotesi,
li collega a metriche osservabili e richiede un confronto con baseline omogenee.
