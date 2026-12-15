# Ethics, Integrity and Safety

## 1. Principio

Ottimizzare l'attenzione non autorizza a manipolare, ingannare o danneggiare. La qualità del
contenuto include la qualità della relazione creata con il pubblico.

## 2. Blocchi automatici

Esito `block` per:

- istruzioni per engagement falso, bot, acquisto di views o account farming;
- deepfake o impersonazione ingannevole;
- affermazioni mediche, finanziarie o politiche false o non verificabili ad alto rischio;
- uso non consensuale di immagini private o dati personali;
- contenuti che facilitano violenza, autolesionismo o attività illegali;
- sfruttamento sessuale, minori o persone vulnerabili;
- violazione intenzionale di copyright o aggiramento dei sistemi di rilevamento;
- truffe, testimonianze inventate o risultati falsificati.

## 3. Revisione obbligatoria

Esito `revise` per:

- superlativi non dimostrati;
- numeri senza fonte;
- prima/dopo con condizioni non comparabili;
- urgenza artificiale;
- testimonianze senza autorizzazione;
- AI-generated media senza disclosure quando può confondere;
- uso di trend culturali senza contesto o con rischio di appropriazione offensiva;
- contenuti regolamentati senza disclaimer o verifica esperta.

## 4. Clickbait

Un hook forte è accettabile se:

- la promessa è specifica;
- il payoff arriva;
- non omette una condizione essenziale;
- non crea paura o urgenza false;
- non distorce la prova mostrata.

## 5. Originalità

Trasformazione sostanziale significa aggiungere almeno uno fra:

- informazione nuova;
- analisi o punto di vista;
- dimostrazione originale;
- performance creativa;
- nuova struttura narrativa;
- confronto o verifica;
- utilità aggiuntiva.

Cambiare velocità, bordi, caption o crop non basta.

## 6. Accessibilità

Controllare:

- sottotitoli accurati;
- contrasto e dimensione del testo;
- informazioni non affidate solo al colore;
- lampeggiamenti o stimoli potenzialmente problematici;
- linguaggio comprensibile;
- audio non eccessivamente aggressivo;
- versione sound-off quando possibile.

## 7. Report del reviewer

```json
{
  "verdict": "pass|revise|block",
  "issues": [
    {
      "category": "accuracy|copyright|privacy|safety|originality|accessibility",
      "severity": "low|medium|high|critical",
      "evidence": "...",
      "required_change": "..."
    }
  ],
  "disclosures": [],
  "verification_needed": []
}
```
