# Platform Profiles

Le piattaforme cambiano continuamente. Prima di applicare regole operative, verifica le fonti
ufficiali e la data dell'ultima revisione. Usa questi profili come differenze di progettazione,
non come garanzia di ranking.

## TikTok

### Mentalità di fruizione

- discovery ad alta velocità;
- forte ruolo di suono, format e linguaggio nativo;
- commenti, stitch, duet e replica possono diventare parte del contenuto;
- trend e saturazione cambiano rapidamente.

### Progettazione

- orientamento immediato e tono nativo;
- dimostrazione o storia più importante della finitura pubblicitaria;
- testo leggibile e soggetto lontano dalle aree UI;
- audio trend solo quando aggiunge contesto, riconoscibilità o partecipazione;
- progettare una possibile risposta, remix o seguito.

### Ricerca

Usare TikTok Creative Center, Top Ads, trend, keyword e pattern recenti quando disponibili.
Separare insight pubblicitari da performance organica: possono essere utili, ma non identici.

## Instagram Reels

### Mentalità di fruizione

- discovery e relazione con il network convivono;
- condivisioni private, repost, salvataggi e identità estetica possono essere centrali;
- il contenuto può continuare in Stories, DM, carousel o profilo.

### Progettazione

- forte coerenza fra promessa, cover e primo frame;
- rendere il video “mandabile” a una persona specifica;
- usare caption e grafica coerenti con il brand senza sembrare un annuncio generico;
- valutare una versione trial o un test con non-follower quando la funzione è disponibile;
- osservare retention, replays e interazioni relazionali.

## YouTube Shorts

### Mentalità di fruizione

- personalizzazione basata su interesse e performance;
- forte connessione con ricerca, canale e contenuti lunghi;
- il sistema valuta segnali come scelta di guardare, durata media, percentuale vista e
  soddisfazione, secondo la documentazione ufficiale.

### Progettazione

- chiarire rapidamente tema e valore;
- considerare titoli e metadata quando il contenuto ha intento di ricerca;
- progettare serie e continuità con il canale;
- distinguere views da engaged views nelle analisi correnti;
- confrontare Shorts con Shorts simili per durata e pubblico.

### Nota metriche

Dal 31 marzo 2025, YouTube conta una view di Shorts quando il contenuto inizia o ricomincia a
riprodursi, senza una soglia minima di watch time. La precedente logica è rappresentata da
“Engaged views”. Per decisioni creative, preferire engaged views, chose-to-view, durata media,
percentuale media vista e retention, non views isolate.

## Cross-platform

Non pubblicare lo stesso file senza revisione. Per ogni piattaforma controlla:

- primo frame e aree UI;
- durata e ritmo;
- audio disponibile/licenziato;
- caption, cover e metadata;
- CTA e percorso successivo;
- definizione delle metriche;
- ruolo del contenuto nel profilo o nel canale.

## Platform profile schema

Ogni adattamento deve contenere:

```json
{
  "platform": "tiktok|instagram_reels|youtube_shorts",
  "viewer_context": "...",
  "opening_adjustment": "...",
  "duration_seconds": 0,
  "audio_strategy": "...",
  "text_safe_zones": "...",
  "metadata": {},
  "primary_metric": "...",
  "guardrail_metrics": [],
  "known_metric_definition_date": "YYYY-MM-DD",
  "assumptions": []
}
```
