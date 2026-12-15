# Audio–Video Pattern Library

Questa libreria descrive pattern osservabili e producibili. Ogni pattern deve essere scelto
per funzione, non per decorazione.

## 1. Unità di analisi

Analizza il video su una timeline comune. Per ogni intervallo registra:

- parlato e intensità semantica;
- musica, beat, onset e transizioni;
- effetti sonori;
- shot e variazioni di scala;
- movimento del soggetto, camera e oggetti;
- apparizione e rimozione del testo;
- funzione narrativa;
- metrica temporale disponibile, per esempio retention.

## 2. Feature audio

### Voce

- tempo percepito e variazione;
- durata delle pause;
- parole accentate;
- intelligibilità;
- rapporto voce/musica;
- dinamica e prosodia;
- presenza di filler o preamboli;
- cambi di speaker.

### Musica

- tempo e stabilità ritmica;
- densità di onset;
- sezioni e transizioni;
- tensione/risoluzione;
- riconoscibilità culturale;
- compatibilità emotiva;
- rischio di licenza e riutilizzo multipiattaforma.

### Effetti

- cue di orientamento;
- marcatori di transizione;
- enfasi del payoff;
- feedback sonoro su testo, gesture o oggetti;
- rischio di sovraccarico.

## 3. Feature motion e montaggio

- shot change rate;
- durata media e varianza degli shot;
- optical flow o intensità di movimento;
- movimento di volto, mani e oggetti;
- cambi di scala e crop;
- camera shake o movimento intenzionale;
- entrate/uscite del testo;
- densità di eventi visivi;
- continuità spaziale;
- simmetria o raccordo fra fine e inizio.

## 4. Pattern fondamentali

### A. Cold Open Demonstration

**Funzione:** mostra il risultato prima della spiegazione.

- Visuale: risultato, trasformazione o momento più leggibile.
- Audio: effetto o frase che identifica la conseguenza.
- Motion: azione già in corso.
- Rischio: il risultato non deve eliminare ogni ragione di continuare.

### B. Spoken Accent Sync

**Funzione:** rafforzare comprensione e memoria.

- Taglio, testo o gesto coincidono con la parola semanticamente più importante.
- Usare con moderazione; se ogni parola ha un effetto, nessuna è importante.

### C. Beat-to-Edit Sync

**Funzione:** creare coerenza ritmica e anticipazione.

- Tagli o cambi di stato allineati a beat o onset selezionati.
- Inserire deviazioni intenzionali prima del payoff per evitare meccanicità.
- Non sacrificare intelligibilità o continuità.

### D. Pause Before Proof

**Funzione:** aumentare il peso del payoff.

- Riduzione momentanea di voce o musica.
- Visuale più stabile.
- Seguita da prova concreta, non da un'altra promessa.

### E. Escalating Event Density

**Funzione:** sostenere una progressione.

- Numero o intensità degli eventi cresce verso il payoff.
- Evitare crescita continua senza respiro; usare plateau brevi.

### F. Pattern Interrupt with Relevance

**Funzione:** recuperare attenzione.

- Cambio di scala, ambiente, speaker, oggetto o sound state.
- Deve coincidere con un cambio narrativo.
- Un'interruzione casuale può aumentare lo swipe.

### G. Visual Question / Verbal Answer

**Funzione:** creare curiosità comprensibile.

- L'immagine solleva una domanda concreta.
- La voce orienta senza risolverla subito.
- Il payoff risponde visivamente.

### H. Verbal Claim / Visual Evidence

**Funzione:** aumentare credibilità.

- La frase afferma un punto.
- Il video mostra dati, procedura, confronto o risultato.
- Preferire evidenza nativa alla piattaforma rispetto a stock generico.

### I. Micro-Payoff Ladder

**Funzione:** evitare che tutto il valore sia rimandato alla fine.

- Piccole risposte o sorprese distribuite.
- Ogni micro-payoff apre il passo successivo.

### J. Seamless Loop

**Funzione:** rendere naturale il replay.

- Audio finale completa o anticipa la frase iniziale.
- Posizione, movimento o composizione tornano al primo frame.
- Non nascondere artificialmente una conclusione necessaria.

### K. Silence Contrast

**Funzione:** differenziare un momento chiave in feed rumorosi.

- Silenzio o quasi-silenzio iniziale con visuale fortemente leggibile.
- Oppure silenzio subito prima del payoff.
- Deve essere una scelta intenzionale, non audio mancante.

### L. Caption-as-Motion

**Funzione:** guidare lo sguardo e rendere sound-off il contenuto.

- Testo segmentato per unità semantiche.
- Posizione stabile salvo cambi motivati.
- Enfasi su poche parole, non karaoke permanente.

### M. Object-led Transition

**Funzione:** dare continuità a cambi di scena.

- Oggetto, mano o movimento attraversa il frame e maschera il taglio.
- Utile in trasformazioni, tutorial e before/after.

### N. Social Cue Ending

**Funzione:** facilitare trasmissione o partecipazione.

- Conclusione che identifica chi dovrebbe ricevere il contenuto.
- Esempio strutturale: “Questo è utile a chi sta facendo X”.
- Non usare richieste generiche di condivisione senza valore.

## 5. Diagnosi da curve temporali

Quando esiste una curva di retention o watch ratio:

- **crollo immediato:** primo frame, promessa o targeting incoerenti;
- **discesa dopo orientamento:** contenuto prevedibile o troppo lento;
- **dip in una spiegazione:** carico cognitivo, prova debole o montaggio confuso;
- **spike:** rewatch per valore, sorpresa o mancata chiarezza; verificare il contesto;
- **buona completion ma pochi share/save:** payoff consumabile ma non trasmissibile;
- **buon watch time ma bassa conversione:** CTA, offerta o fiducia non allineate.

Non assumere che uno spike sia sempre positivo: può indicare confusione.

## 6. Audio map template

| Tempo | Voce | Musica | SFX | Evento visivo | Funzione |
|---|---|---|---|---|---|
| 0.0–1.0 | claim specifico | stinger o silenzio | cue | risultato | selezione |
| 1.0–4.0 | orientamento | bed basso | — | prova iniziale | comprensione |
| 4.0–10.0 | escalation | crescita | transizioni selettive | step | continuation |
| 10.0–15.0 | pausa + payoff | drop/resolve | payoff cue | prova | ricompensa |
| finale | chiusura | raccordo | — | loop/CTA | trasmissione |

Il template è illustrativo: adattare a durata e genere.
