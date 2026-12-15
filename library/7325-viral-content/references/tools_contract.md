# Optional Tools Contract

La skill funziona anche senza tool, ma migliora quando può leggere fonti e dati reali.

## 1. Trend search

Interfaccia attesa:

```json
{
  "query": "tema o format",
  "platform": "tiktok|instagram_reels|youtube_shorts",
  "market": "IT",
  "language": "it",
  "timeframe_days": 30
}
```

Output minimo:

- titolo/descrizione;
- data osservata;
- fonte;
- segnali di crescita o saturazione;
- esempi rappresentativi;
- limitazioni del dato.

Fallback: dichiarare che la ricerca trend non è aggiornata e lavorare su pattern evergreen.

## 2. Video analyzer

Input: file o URL autorizzato.

Output desiderato:

- durata, aspect ratio e frame rate;
- shot boundaries;
- trascrizione temporizzata;
- testo on-screen;
- speaker e volto, se consentito;
- motion intensity;
- eventi audio;
- caption e metadata disponibili.

Fallback: usare trascrizione, storyboard o descrizione fornita dall'utente.

## 3. Audio analyzer

Output desiderato:

- loudness indicativa;
- voice/music segmentation;
- beat e onset;
- pause;
- speech rate;
- clipping o problemi di intelligibilità.

Non diagnosticare qualità clinica della voce o identità personale.

## 4. Analytics connector

Output desiderato:

- definizione delle metriche e data;
- exposure/impressions o shown-in-feed;
- views/engaged views;
- chose-to-view o equivalenti;
- watch time, avg duration, avg percentage viewed;
- retention temporale;
- shares, saves, comments, follows, conversion;
- segmenti e finestra temporale.

Fallback: fornire un template di raccolta dati.

## 5. Copyright/rights checker

Controlla:

- origine e licenza di musica, clip, immagini, font e testimonianze;
- restrizioni multipiattaforma;
- Content ID o limitazioni di durata quando note;
- autorizzazioni e liberatorie.

Fallback: richiedere asset originali o librerie autorizzate.

## 6. Tool discipline

- Non inventare risultati di un tool non disponibile.
- Registrare data e fonte.
- Non usare dati personali oltre lo scopo richiesto.
- Non scaricare o riutilizzare contenuti senza diritto.
- Non confondere benchmark pubblici con performance dell'account.
