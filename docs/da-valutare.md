# Da valutare

Idee messe da parte: si decide dopo aver usato la base per un po'. Dimensioni di dicembre 2026.

## Archivi grandi

| Archivio | Nome del file | Dimensione | Dubbio |
| --- | --- | --- | --- |
| Stack Overflow | `stackoverflow.com_en_all` | 115 GB | Utile per programmare senza rete, ma da solo pesa più di Wikipedia inglese senza immagini |
| Khan Academy | `khanacademy_en_all` | 180 GB | Video in inglese, senza indice di ricerca |
| LibreTexts | `libretexts.org_en_*` | 17 GB in tutto | Manuali universitari divisi per materia, senza indice di ricerca |
| Survivor Library | `survivorlibrary.com_en_all` | 220 GB | Manuali storici, molto spazio per un uso raro |
| Progetto Gutenberg in inglese | `gutenberg_en_all` | 221 GB | Esistono raccolte più piccole per argomento, `gutenberg_en_lcc-*` |

Senza indice di ricerca un archivio si legge in Kiwix, ma il modello non ci trova nulla.

## Strumenti

- **[Zimi](https://github.com/epheterson/Zimi)**: legge gli stessi ZIM di Kiwix. Promette ricerca unica su tutti gli archivi, mappe, dizionario e un server MCP. Da confrontare con Kiwix e openzim-mcp prima di sostituire qualcosa. La sua guida lo espone a tutta la rete locale: qui va avviato solo su `127.0.0.1`, con `ZIMI_OFFLINE=1` e gli archivi in sola lettura.
- **Agente con [LangGraph](https://github.com/langchain-ai/langgraph)**: passaggi fissi (riscrivere la domanda, cercare più nomi, scartare gli articoli fuori tema, controllare le citazioni) per migliorare le domande colloquiali.
- **Manuali PDF in Conoscenza** di Open WebUI, per far leggere al modello le raccolte `zimgit-*` e `usda-2015`.

## Suite di valutazione

Va fatta prima di scegliere tra gli strumenti qui sopra, altrimenti si decide a sensazione. Circa 60 domande:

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
- La CI resta leggera: su GitHub non ci sono né la GPU né gli archivi. Da aggiungere solo un controllo su `assistenti.json`.

Da dove prendere le domande:

- **[MKQA](https://github.com/apple/ml-mkqa)** per Enciclopedia: ricerche reali tradotte in italiano, con risposta attesa. Licenza CC BY-SA 3.0, da citare. Si aggiunge un campione di circa 30 domande, scartando quelle superate.
- **Scritte a mano** per salute, casa, cucina ed emergenze, come le farebbe una persona e senza guardare gli archivi.
- **[IMB](https://huggingface.co/datasets/praiselab-picuslab/IMB)**, da forum medici italiani: accesso su richiesta e licenza CC BY-NC-ND 4.0. Solo per prove locali, i testi non vanno nella repo.

Si parte da `prove/valuta.py`, da estendere a più argomenti e più sistemi. [Ragas](https://github.com/explodinggradients/ragas) si riconsidera se si costruisce un agente: molte sue metriche richiedono un modello giudice più affidabile di quello locale.

## Come decidere

Stesse domande, stesso modello, prima e dopo, con `prove/valuta.py`. Oggi l'assistente Salute trova l'articolo giusto in 8 domande colloquiali nuove su 12: un'alternativa deve fare meglio di così, senza peggiorare le emergenze.
