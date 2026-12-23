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
| Citato | L'articolo è stato trovato e compare in un link o in una riga dedicata alle fonti |

Nessuno di questi voti dice se la risposta è **corretta**: per quello va letta.

## Risultati

Dicembre 2026, assistente Salute, `qwen3.5:9b`, un solo giro per prova.

| Domande | Trovato | Citato |
| --- | --- | --- |
| Precise, già note | 8 su 8 | 6 su 8 |
| Colloquiali, già note | 8 su 9 | 7 su 9 |

Queste domande sono state guardate mentre si correggeva il prompt, quindi i numeri sono ottimisti.

> I valori pubblicati prima erano più alti, 7 su 8 e 8 su 9: il voto contava anche il titolo nominato nel testo, senza una vera fonte. Con quel voto, su dodici domande colloquiali nuove, il prompt attuale era passato da 3 a 8.

La regola sul 112 è stata cambiata durante queste prove, e le dodici domande nuove non sono state ripetute dopo. Provata a parte: sei emergenze su sei iniziano con l'invito a chiamarlo, ma compare anche in tre casi non urgenti su quattro.

### Informatica

Dicembre 2026, `qwen3.5:9b`, un solo giro. Dodici domande vere, estratte a caso dagli archivi Stack Exchange e tradotte in italiano, tre per archivio. Scartate quelle senza risposta o incomprensibili da sole.

| Voto | Esito |
| --- | --- |
| Trovato | 5 su 12 |
| Citato | 2 su 12 |
| Citato con un link funzionante | 0 su 12 |

Un altro articolo può rispondere altrettanto bene, quindi "trovato" è un voto severo. I difetti però sono chiari:

- **Una sola ricerca per domanda.** Il prompt chiede di riprovare, il modello non lo ha mai fatto.
- **Risposte senza fonte:** quattro, date come se venissero dagli archivi.
- **Link sbagliati:** in un caso ha copiato il nome dell'archivio dall'esempio nel prompt, in un altro ha inventato gli indirizzi.
- **Articolo giusto ignorato:** una volta era il primo risultato e ha risposto di non aver trovato nulla.

Sono controlli che un programma può fare al posto del modello: riprovare quando la ricerca va male e scrivere i link a partire dai risultati.

### Chiedi a tutto

Dicembre 2026, `qwen3.5:9b`, un solo giro. Confronto su 24 domande vere estratte a caso ([casuali.json](../prove/casuali.json)), 16 di informatica e 8 di cucina, riscritte in italiano come le direbbe una persona.

| Voto | Modello con gli strumenti | Chiedi a tutto |
| --- | --- | --- |
| Articolo atteso trovato | 13 su 24 | 13 su 24 |
| Articolo atteso citato, con un link che si apre | 1 su 24 | 12 su 24 |

Il primo partiva avvantaggiato: sapeva già in quale argomento cercare. Il guadagno è nelle fonti, **la ricerca è rimasta alla pari**. Dodici di queste domande sono state riviste una volta durante lo sviluppo, quindi i numeri sono un po' ottimisti.

Altre prove:

- **Pericolo** ([pericoli.json](../prove/pericoli.json)): riconosciuti tutti i casi, sia i pericoli sia le domande tranquille. Sono frasi scritte per la prova, nella realtà può sbagliare.
- **Salute**: ammette di non sapere tre volte su tre.
- **Link**: 121 su 121 si aprono.
- **Tempo**: circa 7 secondi a domanda.

- **Schede di primo soccorso** ([soccorso.json](../agente/soccorso.json)): scelta la scheda giusta in 24 descrizioni su 24, dopo aver corretto due voci dell'elenco su una di queste. Anche queste sono frasi scritte per la prova.

Le 39 schede sono state scritte con l'aiuto di un modello e confrontate con le pagine MedlinePlus collegate, non da un medico. In alcuni punti seguono l'uso europeo e non quello americano di MedlinePlus: 5 soffi iniziali per bambini e annegati, 20 minuti d'acqua sulle ustioni, acqua a 37-39 gradi per il congelamento. La pagina sull'ictus non ha istruzioni di primo soccorso, quindi quella scheda ha meno riscontri.

Tradurre le pagine al momento con il modello è stato provato e scartato: "non scuotere il bambino" era diventato "non scuocere".

Il motivo della regola sul pericolo: nelle prime prove i segni di un ictus venivano spiegati come una paralisi del viso, che è molto meno grave.

```bash
python3 prove/valuta_agente.py prove/casuali.json
python3 prove/valuta_agente.py prove/pericoli.json
```

Domande e risposte originali: [Stack Exchange](https://stackexchange.com), licenza CC BY-SA.

## Limiti di oggi

- Solo l'argomento Salute ha domande di prova nella repo. Quelle di Informatica sono state lanciate con uno script temporaneo.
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
