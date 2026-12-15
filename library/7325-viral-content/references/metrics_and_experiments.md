# Metrics and Experiments

## 1. Gerarchia delle metriche

Scegli una metrica primaria collegata all'obiettivo, poi guardrail che impediscano
ottimizzazioni distorte.

| Obiettivo | Metrica primaria possibile | Guardrail |
|---|---|---|
| Selection | chose-to-view / hold iniziale | targeting, sentiment negativo |
| Retention | avg % viewed / completion | comprensione, durata |
| Rewatch | replays / watch ratio > 1 in segmenti | confusione |
| Transmission | share rate / save rate / remix | sentiment, qualità commenti |
| Relationship | follow or return rate | unfollow, mismatch del canale |
| Conversion | qualified action rate | retention, fiducia, refund/complaint |

Le denominazioni e disponibilità cambiano per piattaforma. Memorizza la definizione e la data.

## 2. Normalizzazione

Quando possibile, usa:

- confronto con mediane del canale per stesso formato e durata;
- percentile nella nicchia o serie;
- tasso per impression/exposure o engaged view coerente;
- segmentazione per fonte, paese, pubblico nuovo/di ritorno;
- finestre temporali uguali.

Non confrontare views assolute di account con dimensioni diverse come prova di qualità.

## 3. Diagnosi minima

### Selection problem

Segnali:

- basso chose-to-view o swipe rapido;
- retention relativamente buona fra chi resta.

Test:

- primo frame;
- specificità dell'hook;
- promessa visiva;
- targeting/tema;
- cover o titolo quando rilevante.

### Continuation problem

Segnali:

- selezione discreta, crollo nei primi passaggi;
- dead air o spiegazione prima della prova.

Test:

- anticipare prova;
- ridurre setup;
- inserire micro-payoff;
- cambiare ordine, non solo velocità.

### Payoff problem

Segnali:

- buona retention fino alla fine, ma bassi share/save o commenti delusi;
- promessa percepita come più grande del risultato.

Test:

- rafforzare prova;
- ridurre promessa;
- rendere applicabile il risultato;
- chiudere con conseguenza concreta.

### Transmission problem

Segnali:

- buon watch time, interazioni passive;
- commenti positivi ma poche condivisioni.

Test:

- rendere il destinatario sociale più evidente;
- aumentare utilità trasferibile;
- creare una frase o struttura citabile;
- progettare remix o risposta.

## 4. Test design

### Regola principale

Cambia una variabile dominante per volta:

- hook verbale;
- primo frame;
- ordine della prova;
- durata;
- audio state;
- CTA;
- angolo del concept.

Le modifiche di montaggio interne possono essere raggruppate se rappresentano una sola ipotesi,
per esempio “più prova nei primi 3 secondi”.

### Scheda esperimento

- Ipotesi: perché dovrebbe cambiare un comportamento?
- Variabile: cosa cambia esattamente?
- Invarianti: cosa resta uguale?
- Metrica primaria.
- Guardrail.
- Baseline.
- Pubblico e finestra.
- Soglia decisionale.
- Confondenti previsti.
- Prossima azione per win, neutral e loss.

## 5. Causalità

Una correlazione temporale non prova causalità. Possibili confondenti:

- variazione del pubblico iniziale;
- tema o notizia del giorno;
- concorrenza nel feed;
- account momentum;
- ora e paese;
- variazione di caption, cover, musica o distribuzione;
- paid support;
- cambi della piattaforma.

Usa linguaggio calibrato:

- forte: “la variante ha superato la baseline in un test comparabile”;
- medio: “i dati sono coerenti con l'ipotesi”;
- debole: “il risultato suggerisce, ma non isola, un effetto”.

## 6. Postmortem

Non limitarti al contenuto migliore. Analizza almeno:

- top performer;
- median performer;
- underperformer;
- stesso format con tema diverso;
- stesso tema con hook diverso.

Estrarre una regola solo dopo ripetizioni coerenti.
