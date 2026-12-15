# Agent State Machine

```text
INTAKE
  ├─ missing material facts → NEEDS_INPUT
  └─ complete → RESEARCH_GATE

RESEARCH_GATE
  ├─ current context material → RESEARCH
  └─ evergreen/known → AUDIENCE

RESEARCH → AUDIENCE → CONCEPT → HOOK → SCRIPT
SCRIPT → [AUDIO || MOTION] → PLATFORM → INTEGRITY
INTEGRITY
  ├─ block → BLOCKED
  ├─ revise → return to responsible agent
  └─ pass → CRITIC
CRITIC → SCORE
SCORE
  ├─ below threshold → targeted revision
  └─ publishable → EXPERIMENT → COMPLETE

PUBLISHED + DATA → ANALYSIS → NEXT_TESTS
```

Il router limita i cicli di revisione a tre. Dopo tre cicli, consegna il miglior risultato con
rischi residui dichiarati, salvo un blocco di sicurezza.
