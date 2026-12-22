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
- **[Project NOMAD](https://github.com/Crosstalk-Solutions/project-nomad)**: alternativa tutto in uno, riunisce componenti simili, più mappe e corsi. Supporta ufficialmente Ubuntu e Debian, non Fedora.

## Come decidere

Stesse domande, stesso modello, prima e dopo. Un'alternativa deve trovare più spesso l'articolo giusto senza peggiorare le emergenze. Metodo, risultati e piano sono in [valutazione](valutazione.md).
