# Personalizzare

Come aggiungere archivi, argomenti e assistenti, e cosa cambia tra Kiwix e Zimi.

## Come si parlano i pezzi

```text
Open WebUI (chat)
  └─ assistente      prompt + modello + uno strumento       assistenti.json
       └─ strumento  un servizio openzim-mcp, una porta     argomenti.conf
            └─ cartella dell'argomento, con i suoi ZIM      ZIM_DIR/nome

Kiwix legge le stesse cartelle e apre gli articoli citati nelle risposte.
```

Un solo nome tiene insieme tutto. Per l'argomento `salute`: la cartella è `ZIM_DIR/salute`, il servizio `openzim-mcp@salute`, l'ID del collegamento in Open WebUI `salute`, l'assistente `kb-salute`.

## Aggiungere un archivio a un argomento

1. Cercarlo nel [catalogo di Kiwix](https://library.kiwix.org) e copiare il link da [download.kiwix.org](https://download.kiwix.org/zim/).
2. Scaricarlo indicando l'argomento:

   ```bash
   scripts/scarica-zim.sh https://download.kiwix.org/zim/CARTELLA/FILE.zim salute
   ```

3. Rilanciare `scripts/kb.sh start`, che riavvia anche Kiwix.

Da controllare prima:

- **Indice di ricerca.** Senza, il modello non trova nulla e l'archivio si può solo leggere. Per saperlo a download finito, cercare una parola in quell'archivio dentro Kiwix.
- **Lingua.** Il prompt dice al modello in che lingua cercare. Un archivio inglese in un argomento italiano viene trovato poco.

## Aggiungere un argomento

L'esempio crea `giardino`.

1. Aggiungere una riga ad `argomenti.conf`, con un nome minuscolo senza spazi e una porta libera:

   ```text
   giardino 8011
   ```

2. Scaricare almeno un archivio con `giardino` come ultima parola.
3. Avviare con `scripts/kb.sh start` e controllare che compaia `OK Argomento giardino`. Il servizio non va creato a mano: `openzim-mcp@.service` vale per tutti.
4. In Open WebUI, impostazioni admin, **Integrations**, aggiungere un collegamento MCP: ID `giardino`, URL `http://127.0.0.1:8011/mcp`, autenticazione **None**.
5. Creare l'assistente, come sotto.

## Creare un assistente

Copiare in `assistenti.json` un assistente simile e cambiare questi campi:

| Campo | Cosa scrivere |
| --- | --- |
| `id` | `kb-` seguito dal nome dell'argomento |
| `name` | Il nome che si legge nel menu |
| `base_model_id` | Il modello Ollama, per esempio `qwen3.5:9b` |
| `params.system` | Il prompt |
| `params.think` | `false`: con il ragionamento acceso alcune risposte restano vuote |
| `meta.description` | Una riga su cosa sa fare |
| `meta.toolIds` | `server:mcp:` seguito dall'ID del collegamento |
| `meta.suggestion_prompts` | Tre domande di esempio |

Poi, in Open WebUI, **Workspace > Models**, importare di nuovo il file. Aggiorna gli assistenti esistenti senza creare doppioni. Va rifatto dopo **ogni** modifica, perché Open WebUI tiene una copia propria. Le modifiche fatte nell'interfaccia vanno perse alla successiva importazione: conviene partire sempre dal file.

### Cosa mettere nel prompt

Regole nate da prove andate male:

1. **Cercare sempre**, con `synthesize=true`. Senza, con più archivi lo strumento chiede in quale file cercare.
2. **Cercare solo il nome della cosa**, con due o tre esempi. "Come si cura l'emicrania?" diventa `emicrania`: parole in più portano fuori strada.
3. **Dire la lingua** in cui cercare e quella in cui rispondere.
4. **Riprovare** con un altro nome, al massimo 3 volte.
5. **Rispondere solo con gli articoli trovati**, citarli con il link locale e ammettere quando non c'è nulla.

Un prompt corto funziona meglio con i modelli piccoli. Dopo una modifica, misurare: vedi [valutazione](valutazione.md).

## Cambiare modello

Scaricarlo con `ollama pull`, sostituire `base_model_id` in tutti gli assistenti e importare di nuovo il file. Il modello deve saper usare gli strumenti. Prima di tenerlo, confrontarlo con `python3 prove/valuta.py --modello NOME`.

## Aggiungere altri strumenti

Open WebUI può usare qualsiasi server MCP, non solo gli archivi: si aggiunge in **Integrations** e si collega a un assistente con `meta.toolIds`. Farlo ascoltare solo su `127.0.0.1`. Un modello piccolo sceglie male tra tanti strumenti: meglio pochi per assistente.

## Cosa è stato provato

Provati: aggiunta di un argomento da terminale, download indicando l'argomento, importazione degli assistenti. Non ancora provati: altri server MCP e l'uso quotidiano di Zimi con il modello.

## Kiwix o Zimi

Oggi si usa Kiwix. [Zimi](https://github.com/epheterson/Zimi) è in prova e legge le stesse cartelle, quindi archivi e argomenti non vanno duplicati. Se un giorno lo sostituisse, cambierebbero solo questi punti:

| Cosa | Con Kiwix | Con Zimi |
| --- | --- | --- |
| Pagina per leggere e cercare | `localhost:8090`, un archivio alla volta | `localhost:8899`, tutti insieme |
| Link nelle risposte | `http://localhost:8090/content/...`, scritti nei prompt | Da riscrivere nei prompt |
| Strumento per il modello | openzim-mcp, un servizio per argomento | Da provare: ha un proprio server MCP |
| Avvio | `compose.yml` e `scripts/kb.sh` | Da aggiungere |

Fino alla scelta esiste una sola versione di guida e assistenti, quella per Kiwix.
