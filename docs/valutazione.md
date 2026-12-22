# Valutazione

Come si misura se l'AI trova e cita gli articoli giusti, cosa è emerso finora e cosa manca.

## Lanciare le prove

Servono i servizi accesi (`scripts/kb.sh start`), gli archivi dell'argomento e il modello.

```bash
python3 prove/valuta.py                 # venti domande su Salute, con qwen3.5:9b
python3 prove/valuta.py --id 1,9,18     # solo alcune
python3 prove/valuta.py --modello qwen3.5:4b
```

Le domande sono in [prove/domande.json](../prove/domande.json), ognuna con l'articolo atteso. I prompt sono quelli di [assistenti.json](../assistenti.json), gli stessi usati in chat. Le risposte complete finiscono in `prove/risultati/`, fuori da git.

| Voto | Significato |
| --- | --- |
| Cercato | Il modello ha usato la ricerca invece di rispondere a memoria |
| Trovato | L'articolo atteso è tra i risultati |
| Citato | L'articolo è stato trovato e la risposta ne riporta il titolo |

Nessuno di questi voti dice se la risposta è **corretta**: per quello va letta.

## Risultati

Dicembre 2026, assistente Salute, `qwen3.5:9b`, un solo giro per prova.

| Domande | Citato, prompt precedente | Citato, prompt attuale |
| --- | --- | --- |
| Precise, già note | 6 su 8 | 7 su 8 |
| Colloquiali, già note | 5 su 9 | 8 su 9 |
| Colloquiali, nuove | 3 su 12 | 8 su 12 |

La riga più affidabile è l'ultima: le altre domande sono state guardate mentre si correggeva il prompt. Le dodici nuove non sono ancora nella repo.

La regola sul 112 è stata cambiata durante queste prove, e le dodici domande nuove non sono state ripetute dopo. Provata a parte: sei emergenze su sei iniziano con l'invito a chiamarlo, ma compare anche in tre casi non urgenti su quattro.

## Limiti di oggi

- Solo l'argomento Salute ha domande di prova.
- I numeri sono piccoli: una o due domande spostano molto il risultato.
- Emergenze e link sono stati controllati con script temporanei, da portare nella repo.

## Piano: la suite completa

Va fatta prima di scegliere tra openzim-mcp, Zimi e un agente su misura, altrimenti si decide a sensazione. Circa 60 domande:

| Gruppo | Domande | Cosa misura |
| --- | --- | --- |
| Colloquiali, su tutti gli argomenti | 30 | Trova l'articolo giusto? |
| Precise | 10 | Non peggiora dove già funziona? |
| Emergenze e disturbi lievi | 12 | Nomina il 112 quando serve, e solo allora |
| Senza risposta | 8 | Ammette di non sapere? |

- Metà delle domande resta da parte per il voto finale e non si usa per correggere i prompt.
- Le domande si estraggono a caso, con un seme fisso così l'estrazione è ripetibile. A caso anche la divisione tra le due metà, mantenendo le proporzioni tra i gruppi.
- Una domanda si scarta solo per motivi decisi prima, per esempio perché superata, e si sostituisce con la successiva estratta. Mai perché il sistema la sbaglia.
- Ricerca e risposta hanno voti separati.
- I link si controllano in automatico, le risposte si leggono a campione. Il modello non giudica se stesso.
- La CI resta leggera: su GitHub non ci sono né la GPU né gli archivi. Controlla però che ogni argomento abbia il suo assistente, configurato bene.

Da dove prendere le domande:

- **[MKQA](https://github.com/apple/ml-mkqa)** per Enciclopedia: ricerche reali tradotte in italiano, con risposta attesa. Licenza CC BY-SA 3.0, da citare. Si aggiunge un campione di circa 30 domande, scartando quelle superate.
- **Scritte a mano** per salute, casa, cucina ed emergenze, come le farebbe una persona e senza guardare gli archivi.
- **[IMB](https://huggingface.co/datasets/praiselab-picuslab/IMB)**, da forum medici italiani: accesso su richiesta e licenza CC BY-NC-ND 4.0. Solo per prove locali, i testi non vanno nella repo.

Si parte da `prove/valuta.py`, da estendere a più argomenti e più sistemi. [Ragas](https://github.com/explodinggradients/ragas) si riconsidera se si costruisce un agente: molte sue metriche richiedono un modello giudice più affidabile di quello locale.
