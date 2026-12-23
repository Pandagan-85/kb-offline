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
- **Mappa con ricerca per via**: la mappa di Kiwix trova solo le località. [StreetZim](https://streetzim.web.app) pubblica mappe ZIM con un indice che comprende vie e indirizzi, l'Italia pesa 5,6 GB (`streetzim-italy` su Internet Archive). L'alternativa è Organic Maps, che esiste anche per PC su Flathub. Entrambi da provare.
- **Agente con [LangGraph](https://github.com/langchain-ai/langgraph)**: passaggi fissi (riscrivere la domanda, cercare più nomi, scartare gli articoli fuori tema, controllare le citazioni) per migliorare le domande colloquiali.
- **Manuali PDF in Conoscenza** di Open WebUI, per far leggere al modello le raccolte `zimgit-*` e `usda-2015`.
- **[Project NOMAD](https://github.com/Crosstalk-Solutions/project-nomad)**: alternativa tutto in uno, riunisce componenti simili, più mappe e corsi. Supporta ufficialmente Ubuntu e Debian, non Fedora.

## Evoluzione: un assistente che sceglie l'argomento

> **Costruito**: vedi [personalizzare](personalizzare.md#cosa-fa-il-programma) e i [risultati](valutazione.md#chiedi-a-tutto). Qui resta il ragionamento da cui è partito. Non serve LangGraph: i passaggi sono pochi e in fila.

All'inizio l'argomento si sceglieva a mano dal menu. L'idea era aggiungere un assistente **Chiedi a tutto**, accanto a quelli per argomento, che decide da solo dove cercare:

```text
domanda
  └─ regola 112, sempre, prima di tutto il resto
       └─ scelta dell'argomento, più uno di riserva
            └─ ricerca
                 ├─ risultati pertinenti: risposta con le fonti
                 └─ fuori tema o vuoti: ricerca nell'argomento di riserva
```

**Come classifica.** Il modello riceve la domanda e l'elenco degli argomenti, ognuno con la descrizione di una riga presa da `assistenti.json`. Può rispondere solo con due nomi di quell'elenco.

Prima prova, dicembre 2026, `qwen3.5:9b`, 0,7 secondi a domanda:

| Domande | Prima scelta giusta | Giusta tra le due |
| --- | --- | --- |
| Informatica, estratte a caso | 12 su 12 | 12 su 12 |
| Salute | 19 su 20 | 19 su 20 |
| Esempi degli assistenti, tutti gli argomenti | 23 su 30 | 28 su 30 |

"Giusta" vuol dire uguale all'argomento assegnato a mano, che a volte è discutibile. "Quali sono i piatti tipici della Sicilia?" era assegnata a Viaggi e il modello ha scelto Cucina: provate entrambe, Cucina ha trovato la pasta alla Norma e Viaggi niente. Anche Enciclopedia al posto di Wikipedia inglese può andare bene.

Il voto migliore quindi non è "ha scelto l'argomento previsto", ma "nell'argomento scelto si trova la risposta". Gli argomenti diversi da Salute e Informatica hanno solo tre domande ciascuno.

**Da decidere prima di costruirlo:**

- Dove farlo girare: una funzione dentro Open WebUI, da verificare, oppure un programma a parte con LangGraph.
- Come capire che i risultati sono fuori tema, cioè quando passare alla riserva.
- Se unire Enciclopedia e Wikipedia inglese quando la domanda è generica.

Scegliere bene l'argomento non basta: in Informatica la scelta è sempre giusta, ma la ricerca trova l'articolo atteso solo 5 volte su 12, vedi [valutazione](valutazione.md#informatica). Vanno migliorate prima ricerca e citazioni.

## Come decidere

Stesse domande, stesso modello, prima e dopo. Un'alternativa deve trovare più spesso l'articolo giusto senza peggiorare le emergenze. Metodo, risultati e piano sono in [valutazione](valutazione.md).
