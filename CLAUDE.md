# Note per chi lavora su questa repo

Knowledge base offline: archivi ZIM letti da Kiwix e consultati da un modello locale (Ollama, Open WebUI, openzim-mcp). La guida è nel [README](README.md), i passi nella [scaletta](docs/scaletta.md), le idee rimandate in [da valutare](docs/da-valutare.md).

## Regole

- La repo è pubblica: niente nomi, email, percorsi personali, clienti o dettagli della macchina. `.env` e `prove/risultati/` restano fuori da git.
- Testi in italiano, frasi brevi, titoli con la sola iniziale maiuscola, niente trattini lunghi.
- Ogni modifica passa da un branch e una pull request. Dopo il merge, pull di `main` prima di ripartire.
- Una casella si spunta solo dopo aver provato il passo davvero.
- I servizi ascoltano solo su `127.0.0.1` e non partono al boot.
- Versioni di immagini e pacchetti sempre fissate.

## Come è fatto

- `argomenti.conf`: nome e porta di ogni argomento. Il nome è anche la sottocartella di `ZIM_DIR` e l'ID del collegamento in Open WebUI. Gli ZIM fuori da queste cartelle non vengono visti.
- `assistenti.json`: un assistente per argomento. Open WebUI ne tiene una copia: dopo ogni modifica va reimportato a mano.
- Un argomento nuovo tocca `argomenti.conf`, `assistenti.json` e le tabelle del README.

## Cose imparate

- Il ragionamento (`think`) resta spento: con `qwen3.5:9b` a volte rovina la chiamata allo strumento e la risposta esce vuota.
- Nella ricerca va solo il nome della cosa. Parole in più, come "sintomi" o "significato", fanno perdere l'articolo giusto.
- Con più archivi serve `synthesize=true`, altrimenti lo strumento chiede in quale file cercare.
- Gli archivi `zimgit-*`, `usda-2015` e `devdocs` non hanno indice di ricerca: openzim-mcp non ci trova nulla.
- openzim-mcp, quando viene fermato, esce con codice 143: per questo c'è `SuccessExitStatus`.
- Le domande colloquiali sono il punto debole. Un prompt nuovo va misurato su domande non usate per scriverlo.

## Controlli

```bash
python3 .github/controlla.py     # sintassi, domande, link
shellcheck scripts/*.sh
python3 prove/valuta.py          # qualità delle risposte, richiede GPU e archivi
```
