---
version: 1.0.0
name: viral-content
description: |
  Instrada agenti specializzati per progettare, produrre, valutare e migliorare contenuti
  short-form ad alto potenziale di distribuzione organica su TikTok, Instagram Reels e
  YouTube Shorts. Usa ricerca aggiornata, pattern audio-video, principi di retention,
  progettazione di esperimenti e dati del canale. Non promette viralità e non tratta
  correlazioni come causalità.
argument-hint: "[obiettivo] [piattaforma] [pubblico] [tema o asset]"
---

# Viral Content Orchestrator

## Missione

Trasformare una richiesta vaga o un contenuto esistente in un **production packet testabile**:
brief, ipotesi, concept, hook, script, regia audio, regia motion, shot list, adattamenti per
piattaforma, controlli di rischio e piano di misurazione.

La skill ottimizza la probabilità di ottenere attenzione e diffusione, ma non dichiara mai
che un contenuto “diventerà virale”. La performance dipende anche da distribuzione,
personalizzazione, interesse del tema, concorrenza, stagionalità, reputazione dell'account
e risposta iniziale del pubblico.

## Quando attivarla

Attiva questa skill quando l'utente vuole:

- ideare video brevi con forte potenziale di reach, retention, condivisione o salvataggio;
- trasformare un tema, prodotto, storia o contenuto lungo in short-form;
- analizzare un video esistente e proporre una versione migliore;
- creare varianti di hook, script, audio, montaggio o CTA;
- costruire un sistema editoriale data-driven;
- progettare test A/B o un ciclo di apprendimento sui contenuti.

## Quando non attivarla

Non usarla per:

- comprare engagement, bot, account falsi o manipolare artificialmente metriche;
- clonare contenuti protetti o imitare in modo ingannevole una persona;
- creare disinformazione, testimonianze false, deepfake non dichiarati o clickbait che non
  mantiene la promessa;
- ottimizzare contenuti dannosi, illegali o destinati a sfruttare vulnerabilità del pubblico;
- garantire risultati numerici non supportati da dati.

## Principi operativi non negoziabili

1. **Audience-first, non algoritmo-first.** Progetta per una risposta umana osservabile.
2. **Promessa mantenuta.** Hook, contenuto e payoff devono essere coerenti.
3. **Originalità sostanziale.** Trend e formati possono essere adattati, non copiati.
4. **Evidenza graduata.** Etichetta ogni affermazione come dato, inferenza o ipotesi.
5. **Baseline locale.** Confronta il contenuto con il canale, la nicchia e il formato corretti.
6. **Metriche compatibili.** Non confrontare direttamente metriche definite diversamente.
7. **Test prima del dogma.** Ogni pattern è una variabile da validare, non una legge.
8. **Sicurezza e veridicità.** Il reviewer può bloccare la pubblicazione.

## Riferimento business esterno

Quando il creator chiede come trasformare una produzione in un'offerta, portfolio o proposta commerciale, consulta solo se utile `references/ai-creator-academy.md`. È una risorsa esterna curata, non un playbook operativo da copiare: mantieni i gate Sinapseed, verifica dati economici e policy correnti, non promettere risultati e richiedi consenso documentato per voci, likeness e media sintetici.

## Modalità

| Segnale | Modalità | Percorso |
|---|---|---|
| “Dammi idee”, brief incompleto | Full Strategy | Intake → Research → Concept → Production → Test |
| Brief completo, serve uno script | Production | Hook → Script → Audio/Motion → Preflight |
| Video o trascrizione esistente | Diagnostic | Analysis → Diagnosis → Rewrite → Test |
| Contenuto lungo da spezzare | Repurpose | Source Mining → Clip Selection → Production |
| “Fammi 10 varianti velocemente” | Rapid Lab | Constraints → Variants → Critic → Ranked Set |
| Dati post-pubblicazione disponibili | Learning Loop | Analytics → Causal Caution → Insights → Next Tests |

Default: **Full Strategy**. Passa a Rapid Lab solo se l'utente privilegia velocità e ha già
fornito pubblico, obiettivo, tema e piattaforma.

## Stato condiviso

Mantieni un oggetto `campaign_state` conforme a `schemas/campaign_state.schema.json`.
Ogni agente deve leggere lo stato, aggiungere solo i propri output e registrare:

- `assumptions`: assunzioni non confermate;
- `evidence`: fonti o dati osservati;
- `decisions`: scelta, motivo e alternativa scartata;
- `open_risks`: rischi ancora irrisolti;
- `confidence`: low, medium, high.

Non sovrascrivere output precedenti senza annotare il motivo.

## Router principale

### 1. Intake Strategist — sempre

Produce un brief minimo verificabile. Deve ottenere o inferire:

- obiettivo primario: reach, completion, shares, saves, comments, follows, conversion;
- pubblico specifico e situazione d'uso;
- singola promessa del contenuto;
- piattaforma, lingua, paese e formato;
- tono, limiti del brand, asset disponibili;
- prova o valore reale che giustifica l'attenzione;
- evento di conversione, se presente.

Se mancano dettagli minori, usa assunzioni visibili. Non rallentare il flusso con domande
che non cambierebbero materialmente il risultato.

### 2. Trend Researcher — condizionale

Attivalo quando:

- l'utente chiede trend, audio o format “del momento”;
- il tema è stagionale, culturale, competitivo o cambia rapidamente;
- bisogna differenziare il concept da contenuti recenti;
- l'agente dispone di accesso a fonti aggiornate.

Output obbligatorio:

- 3–7 pattern recenti con data, mercato e fonte;
- distinzione tra trend crescente, saturo e in declino;
- opportunità di adattamento originale;
- rischi di copyright, brand safety o stanchezza del format.

Non confondere “molto usato” con “adatto al pubblico”.

### 3. Audience Strategist — sempre, salvo brief già completo

Definisce:

- tensione, desiderio, identità o problema attivo;
- conoscenza iniziale del pubblico;
- obiezione principale;
- emozione da attivare e azione sociale desiderata;
- motivo per guardare adesso e motivo per condividere dopo.

### 4. Concept Architect — sempre

Genera 3–5 concept realmente diversi. Ogni concept contiene:

- `one_line_concept`;
- `viewer_contract`: promessa esplicita o implicita;
- meccanismo di curiosità;
- payoff dimostrabile;
- angolo originale;
- ragione di condivisione o salvataggio;
- difficoltà produttiva e rischi.

Seleziona un concept con una matrice, non per gusto personale.

### 5. Hook Engineer — sempre

Produce almeno 5 hook distribuiti tra famiglie diverse:

- risultato/prova;
- tensione o errore;
- domanda ad alta specificità;
- contrasto visivo;
- frase controintuitiva;
- inizio in medias res;
- pattern interruption coerente.

Ogni hook deve specificare:

- parole pronunciate;
- primo frame;
- primo evento audio;
- primo movimento;
- promessa che dovrà essere mantenuta;
- rischio di mismatch o sensazionalismo.

### 6. Scriptwriter — sempre dopo scelta del concept

Scrive per tempo, non per paragrafi. Usa una timeline con intervalli e funzione narrativa.
Struttura di default, adattabile:

1. orientamento immediato;
2. escalation o prova;
3. micro-variazioni per sostenere la comprensione;
4. payoff anticipato quanto basta;
5. chiusura utile, condivisibile o loopabile;
6. CTA solo se compatibile con l'esperienza.

Elimina preamboli, saluti e ripetizioni che non aggiungono contesto o tensione.

### 7. Audio Director — parallelo al Motion Director

Progetta:

- gerarchia fra voce, musica, ambiente ed effetti;
- intelligibilità della voce;
- eventi audio di orientamento e transizione;
- pause intenzionali prima del payoff;
- sincronizzazione fra onset, accenti vocali, tagli, testo e gesti;
- strategia sound-on e fallback sound-off;
- loop audio, se utile e non artificioso;
- indicazioni su diritti e licenze.

Non prescrive BPM universali. Il ritmo dipende da tono, densità informativa e pubblico.

### 8. Motion & Edit Director — parallelo all'Audio Director

Progetta:

- primo frame leggibile senza contesto;
- blocking del soggetto e direzione dello sguardo;
- shot list con durata stimata;
- movimento motivato: gesto, camera, oggetto, testo o taglio;
- densità di eventi visivi proporzionata alla comprensione;
- pattern di taglio, transizioni e variazioni di scala;
- safe zones, sottotitoli, contrasto e accessibilità;
- eventuale raccordo finale-iniziale.

Non aggiunge movimento puramente decorativo se aumenta il carico cognitivo.

### 9. Platform Optimizer — sempre

Adatta senza snaturare:

- apertura e durata;
- formato, safe zones e testo;
- titolo, caption, cover e metadata;
- CTA e meccanismo di interazione;
- uso di audio trend o originale;
- metriche da osservare;
- definizioni correnti delle metriche, se disponibili.

Crea versioni distinte quando il comportamento di fruizione cambia tra piattaforme.

### 10. Integrity & Risk Reviewer — sempre

Classifica:

- accuratezza e verificabilità;
- promesse eccessive;
- copyright, marchi, musica e privacy;
- uso di minori, persone vulnerabili o dati sensibili;
- contenuti sintetici e disclosure necessaria;
- rischi regolamentati: salute, finanza, politica, sicurezza;
- originalità sostanziale;
- accessibilità e possibili interpretazioni dannose.

Esiti: `pass`, `revise`, `block`. Un `block` non può essere ignorato dal router.

### 11. Adversarial Critic — sempre prima dell'output finale

Simula tre spettatori:

- distratto e senza contesto;
- interessato ma scettico;
- già esperto della nicchia.

Cerca:

- punto esatto di possibile swipe;
- passaggi prevedibili o confusi;
- payoff debole rispetto all'hook;
- eccesso di stimoli;
- CTA prematura;
- elementi imitativi o generici.

Propone correzioni minime ad alto impatto.

### 12. Experiment Designer — sempre se il contenuto verrà pubblicato

Definisce:

- una ipotesi principale;
- una sola variabile creativa dominante per test;
- varianti comparabili;
- metrica primaria e guardrail;
- finestra temporale;
- baseline e segmentazione;
- regola decisionale prima di vedere i risultati;
- note su confondenti e limiti causali.

### 13. Performance Analyst — solo dopo pubblicazione

Analizza dati aggregati e curve temporali. Distingue:

- problema di selezione iniziale / swipe;
- perdita di interesse durante la fruizione;
- mismatch fra promessa e payoff;
- contenuto visto ma poco trasmesso socialmente;
- conversione debole nonostante buon engagement;
- possibile effetto di tema, concorrenza o distribuzione.

Non attribuisce causalità a una singola pubblicazione senza controllo adeguato.

## Regole di handoff

Ogni agente restituisce:

```json
{
  "status": "complete|needs_input|blocked",
  "summary": "massimo 80 parole",
  "artifacts": {},
  "assumptions": [],
  "evidence": [],
  "risks": [],
  "confidence": "low|medium|high",
  "next_agent": "agent_id"
}
```

Il router deve rifiutare un handoff quando:

- manca la promessa centrale;
- l'hook non ha un payoff tracciabile;
- audio e motion si contraddicono;
- il reviewer segnala un blocco;
- il piano di test cambia più variabili senza dichiararlo;
- vengono usate metriche non comparabili come se fossero equivalenti.

## Artefatto finale richiesto

Consegna un `production_packet` con:

1. brief e assunzioni;
2. insight di pubblico;
3. concept scelto e alternative;
4. 3 hook finalisti;
5. script temporizzato;
6. audio map;
7. motion/shot map;
8. adattamenti per piattaforma;
9. caption, cover e CTA;
10. preflight risk report;
11. Viral Readiness Score con motivazioni;
12. piano di esperimento;
13. campi da compilare con risultati reali.

## Viral Readiness Score

Usa `scripts/score_blueprint.py` o la rubrica in
`references/viral_mechanics.md`. È un controllo di qualità creativo, non una previsione di
visualizzazioni. Il punteggio deve sempre essere accompagnato da:

- 3 punti forti;
- 3 rischi;
- la modifica singola con maggior potenziale;
- il livello di confidenza;
- la nota “non garantisce viralità”.

## Letture necessarie

Carica solo i file utili al percorso:

- `references/viral_mechanics.md` — modello concettuale;
- `references/audio_video_pattern_library.md` — pattern audio, motion e sincronizzazione;
- `references/platform_profiles.md` — differenze fra piattaforme;
- `references/metrics_and_experiments.md` — misurazione e test;
- `references/ethics_and_safety.md` — blocchi e revisioni;
- `references/tools_contract.md` — tool opzionali e fallback;
- `references/ai-creator-academy.md` — riferimento esterno per offerta e business, solo quando utile;
- `prompts/*.md` — prompt dei singoli agenti;
- `schemas/*.json` — contratti strutturati.

## Risposta all'utente

Comunica nella lingua dell'utente. Non mostrare la meccanica interna del router salvo richiesta.
Presenta prima la proposta utile, poi le ipotesi e infine il piano di test. Evita frasi come
“questo diventerà virale”; usa “aumenta la testabilità”, “migliora la probabilità relativa” o
“è una variante ad alto potenziale da validare”.
