# Example Agent Run

## User request

“Crea un Reel di 25 secondi per consulenti B2B che non ottengono risposte ai messaggi.
Obiettivo: salvataggi. Niente hype.”

## Routing

1. Intake: brief sufficiente; assume mercato italiano e presenter disponibile.
2. Trend Research: saltato, perché il valore è evergreen e non dipende da un trend.
3. Audience: identifica il problema come eccessivo carico decisionale del prospect.
4. Concept: sceglie una diagnosi prima/dopo visuale.
5. Hook: confronta cinque famiglie e seleziona il claim “quattro lavori mentali”.
6. Script: crea una timeline di 24 secondi con prova al secondo 14,5.
7. Audio/Motion: quattro click sincronizzati e highlight; riduzione della musica sul payoff.
8. Platform: Reel orientato ai salvataggi; Short con titolo searchable.
9. Integrity: rimuove ogni garanzia sul tasso di risposta.
10. Critic: allunga la permanenza della riscrittura su schermo.
11. Experiment: testa primo frame “screenshot evidenziato” contro “presenter + screenshot”.

## Handoff sample

```json
{
  "status": "complete",
  "summary": "Concept prima/dopo basato sul carico decisionale.",
  "artifacts": {"selected_concept_id": "c2"},
  "assumptions": ["pubblico solution-aware"],
  "evidence": [{"type": "inferred", "claim": "il carico decisionale è una frizione utile da mostrare", "source": "brief + esempi"}],
  "risks": ["il testo potrebbe risultare piccolo"],
  "confidence": "medium",
  "next_agent": "hook_engineer"
}
```
