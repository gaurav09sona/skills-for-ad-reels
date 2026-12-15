# Integration Guide

## A. Single-agent integration

Carica `SKILL.md` come istruzione di sistema e consenti la lettura selettiva dei riferimenti.
L'agente interpreta internamente i ruoli e produce gli handoff nello stato condiviso.

Prompt di bootstrap:

```text
Segui SKILL.md. Crea o aggiorna campaign_state. Carica solo i riferimenti necessari.
Prima della consegna esegui Integrity Reviewer, Adversarial Critic e scoring.
```

## B. Multi-agent integration

1. Crea un coordinator con `prompts/router.md`.
2. Registra gli agenti usando `config/agent_registry.json`.
3. Usa `campaign_state.schema.json` come memoria condivisa.
4. Valida gli output di ogni agente prima dell'handoff.
5. Esegui `audio_director` e `motion_director` in parallelo.
6. Concedi a `integrity_reviewer` il diritto di blocco.
7. Fai assemblare il risultato finale solo al coordinator.

## C. Pseudocodice

```python
state = intake(user_request)
if state.recency_material:
    state = trend_researcher(state)
state = audience_strategist(state)
state = concept_architect(state)
state = hook_engineer(state)
state = scriptwriter(state)
audio, motion = parallel(audio_director(state), motion_director(state))
state = merge(state, audio, motion)
state = platform_optimizer(state)
review = integrity_reviewer(state)
if review.verdict == "block":
    return safe_block_response(review)
if review.verdict == "revise":
    state = targeted_revision(state, review)
state = adversarial_critic(state)
state = score(state)
state = experiment_designer(state)
return assemble_production_packet(state)
```

## D. Tool mapping

Collega strumenti reali ai contratti in `references/tools_contract.md`. Il router deve sapere
se ogni tool è `available`, `unavailable` o `stale`. In assenza di tool, deve usare fallback e
abbassare la confidenza, non inventare dati.

## E. Persistenza dell'apprendimento

Salva solo insight aggregati, con contesto e data di scadenza. Non trasformare una singola
performance in regola globale. Usa il record in `workflows/learning_loop.md`.
