# Installazione

Sette passi, da fare in ordine. Per la sola enciclopedia bastano i primi tre. Provati su Fedora con una GPU NVIDIA da 8 GB, con le eccezioni elencate in fondo, in [cosa non è ancora provato](#cosa-non-è-ancora-provato).

## 1. Pacchetti e cartelle

```bash
sudo dnf install git podman podman-compose uv curl
git clone https://github.com/Pandagan-85/kb-offline.git ~/kb
cd ~/kb
cp .env.example .env
```

La guida e il servizio systemd usano il percorso `~/kb`. Se la repo sta altrove, basta un link: `ln -s /PERCORSO/kb-offline ~/kb`.

Aprire `.env` e impostare `ZIM_DIR` con il percorso assoluto della cartella degli archivi. Può stare su un secondo disco, purché usi ext4, btrfs o xfs e si monti all'avvio. Poi creare la cartella:

```bash
source .env && mkdir -p "$ZIM_DIR"
```

## 2. Primo archivio ZIM

Partire da un file **piccolo**, per provare la catena prima dei download grandi. La selezione medica in italiano pesa circa 260 MB:

```bash
cd ~/kb
scripts/scarica-zim.sh https://download.kiwix.org/zim/wikipedia/wikipedia_it_medicine_maxi_2026-10.zim salute
```

L'ultima parola è l'argomento, cioè la sottocartella di `ZIM_DIR` in cui va il file. Gli argomenti sono elencati in [argomenti.conf](../argomenti.conf). Un file fuori da queste cartelle non viene visto.

Se il download è lento, aggiungere `.mirrorlist` al link per vedere gli altri server ufficiali e sceglierne uno: `MIRROR=https://mirrors.dotsrc.org/kiwix/zim scripts/scarica-zim.sh ...`. L'impronta SHA-256 si controlla sempre con quella pubblicata da Kiwix.

Lo script controlla lo spazio, riprende i download interrotti e verifica lo SHA-256. I nomi dei file cambiano a ogni aggiornamento: se il link non esiste più, cercare quello nuovo su [download.kiwix.org](https://download.kiwix.org/zim/) o nel [catalogo](https://library.kiwix.org).

Dopo la prova, in ordine di priorità (dimensioni di dicembre 2026):

| Argomento | Archivio | Nome del file | Dimensione |
| --- | --- | --- | --- |
| `enciclopedia` | Wikipedia in italiano | `wikipedia_it_all_maxi` | 25 GB |
| `dizionari` | Wikizionario inglese | `wiktionary_en_all_nopic` | 14 GB |
| `dizionari` | Wikizionario in italiano | `wiktionary_it_all_nopic` | 480 MB |
| `salute` | Farmaci, in inglese | `nhs.uk_en_medicines` | 20 MB |
| `casa` | iFixit in italiano | `ifixit_it_all` | 3,4 GB |
| `cucina` | Domande e risposte, in inglese | `cooking.stackexchange.com_en_all` | 240 MB |
| `cucina` | Ricette, in inglese | `based.cooking_en_all`, `foss.cooking_en_all`, `publicdomainrecipes.com_en_all` | 70 MB |
| `emergenza` | ScoutWiki in italiano | `scoutwiki.org_it_all_maxi` | 20 MB |
| `viaggi` | Wikivoyage in italiano | `wikivoyage_it_all_maxi` | 0,6 GB |
| `viaggi` | Mappa OpenStreetMap d'Europa, solo in Kiwix. La ricerca trova le località, non le vie | `maps_en_europe` | 25 GB |
| `viaggi` | In alternativa, solo l'Italia | `maps_en_italy` | 2,5 GB |
| `libri` | Progetto Gutenberg in italiano | `gutenberg_it_all` | 0,9 GB |
| `libri` | Wikibooks in italiano | `wikibooks_it_all_maxi` | 2 GB |
| `enciclopedia` | Vikidia, per ragazzi | `vikidia_it_all_maxi` | 0,1 GB |
| `libri` | Wikisource e Wikiquote in italiano | `wikisource_it_all_maxi`, `wikiquote_it_all_maxi` | 1,9 GB |
| `enciclopedia` | Wikiversità e simulazioni PhET in italiano | `wikiversity_it_all_maxi`, `phet_it_all` | 0,4 GB |
| `salute` | MedlinePlus e MDWiki, in inglese | `medlineplus.gov_en_all`, `mdwiki_en_all_maxi` | 4,2 GB |
| `casa` | Fai da te, giardino, auto, in inglese | `diy`, `gardening` e `mechanics.stackexchange.com_en_all`, `appropedia_en_all_maxi` | 3,9 GB |
| `informatica` | Linux, web, sicurezza, elettronica, AI | `archlinux_en_all_maxi`, `developer.mozilla.org_en_all`, `unix`, `security`, `arduino`, `raspberrypi`, `ai` e `datascience.stackexchange.com_en_all` | 3,3 GB |
| `inglese` | CIA World Factbook, enciclopedia di filosofia | `theworldfactbook_en_all`, `internet-encyclopedia-philosophy_en_all` | 0,5 GB |
| `inglese` | Wikipedia in inglese, con immagini | `wikipedia_en_all_maxi` | 127 GB |
| `inglese` | In alternativa, senza immagini | `wikipedia_en_all_nopic` | 53 GB |

Tutti insieme sono circa 220 GB: conviene lasciarli scaricare di notte, con la sospensione del PC disattivata.

Gli archivi `zimgit-*` e `usda-2015` (acqua, nodi, medicina da campo, conserve) sono raccolte di PDF senza indice di ricerca: si leggono in Kiwix, ma il modello non li trova.

## 3. Kiwix e Open WebUI

```bash
cd ~/kb
podman-compose up -d
```

Non serve abilitare `podman-restart.service`: al boot farebbe ripartire anche i container di altri progetti. Quando tutti i passi sono completi si usa `scripts/kb.sh`, vedi [uso quotidiano](../README.md#uso-quotidiano).

**Funziona se** l'archivio si apre su <http://localhost:8090> e la chat su <http://localhost:3001>. Al primo accesso Open WebUI fa creare un account amministratore, che resta solo sul PC: salvare la password dove si legge anche senza rete.

Dopo aver aggiunto nuovi ZIM, riavviare con `podman-compose restart kiwix`.

## 4. Ollama e modello

Con GPU NVIDIA, controllare prima che `nvidia-smi` risponda.

```bash
curl -fsSL https://ollama.com/install.sh -o /tmp/ollama-install.sh
less /tmp/ollama-install.sh
sh /tmp/ollama-install.sh

sudo mkdir -p /etc/systemd/system/ollama.service.d
sudo cp ollama/override.conf /etc/systemd/system/ollama.service.d/override.conf
sudo systemctl daemon-reload
sudo systemctl disable ollama   # l'installer lo abilita al boot
sudo systemctl restart ollama
ollama pull qwen3.5:9b   # quello usato dagli assistenti
```

| Memoria GPU | Modello |
| --- | --- |
| 8 GB | `qwen3.5:9b`, oppure `qwen3.5:4b` per consumare meno, cambiandolo anche come spiegato al passo 5 |
| 16 GB | `gemma4:12b` o `gpt-oss:20b` |
| 24 GB | `gemma4:26b` o `qwen3.8:27b` |

**Funziona se** il modello risponde in Open WebUI e `ollama ps` lo mostra sulla GPU. Con 8 GB e 16.384 token di contesto `qwen3.5:9b` occupa circa 7 GB: se altri programmi usano la GPU, meglio `qwen3.5:4b`. `qwen3:8b` nelle prove rispondeva a memoria, senza consultare gli archivi.

Se l'installazione o un download si blocca, interrompere con Ctrl+C e rilanciare lo stesso comando. Se la memoria non basta, ridurre il contesto in `ollama/override.conf` e ricopiarlo.

## 5. Collegamento tra AI e archivi

```bash
cd ~/kb
uv tool install openzim-mcp==3.5.2
mkdir -p ~/.config/systemd/user
cp systemd/openzim-mcp@.service ~/.config/systemd/user/
systemctl --user daemon-reload
scripts/kb.sh start
```

Parte un servizio per ogni argomento che ha almeno un archivio. Poi, in Open WebUI:

1. Aprire le impostazioni admin, sezione **Functions**, e creare una nuova funzione.
2. Incollare tutto il contenuto di [funzione_open_webui.py](../agente/funzione_open_webui.py). Nome **Chiedi a tutto**, ID `chiedi_a_tutto`: l'ID deve essere proprio questo. Salvare e accendere l'interruttore.
3. In **Workspace > Models**, aprire il menu accanto a **+**, scegliere l'importazione e caricare [agente/assistenti.json](../agente/assistenti.json).

Nel menu dei modelli compaiono **Chiedi a tutto**, che sceglie da solo dove cercare, e un assistente per argomento. Usano `qwen3.5:9b`: per cambiarlo, modificare `MODELLO` in [chiedi.py](../agente/chiedi.py) e riavviare Open WebUI.

**Funziona se** la risposta finisce con un elenco di fonti e i link si aprono in Kiwix. La prima può richiedere più di un minuto, perché il modello si deve caricare.

> Se una persona può essere in pericolo, non risponde il modello: compare il 112 e, per quando il telefono non funziona, una scheda fissa di primo soccorso. È una protezione in più, non una garanzia: la situazione può essere riconosciuta male. Le schede non sono state controllate da un medico, conviene leggerle prima di averne bisogno.

Se qualcosa non risponde, controllare `scripts/kb.sh status`.

### Alternativa: il modello usa gli strumenti da solo

È la versione precedente. Cita meno fonti, a volte inventa i link e **non ha la protezione** qui sopra. Serve per confronto, o per collegare gli archivi ad altri assistenti.

1. Aprire le impostazioni admin, sezione **Integrations**.
2. In **Tools**, accanto a **Connectors**, premere **+** e scegliere **MCP**, autenticazione **None**. Aggiungere un collegamento per argomento:

| Nome | ID connessione | URL |
| --- | --- | --- |
| Enciclopedia | `enciclopedia` | `http://127.0.0.1:8001/mcp` |
| Salute | `salute` | `http://127.0.0.1:8002/mcp` |
| Casa | `casa` | `http://127.0.0.1:8003/mcp` |
| Cucina | `cucina` | `http://127.0.0.1:8004/mcp` |
| Emergenza | `emergenza` | `http://127.0.0.1:8005/mcp` |
| Viaggi | `viaggi` | `http://127.0.0.1:8006/mcp` |
| Libri | `libri` | `http://127.0.0.1:8007/mcp` |
| Dizionari | `dizionari` | `http://127.0.0.1:8008/mcp` |
| Wikipedia inglese | `inglese` | `http://127.0.0.1:8009/mcp` |
| Informatica | `informatica` | `http://127.0.0.1:8010/mcp` |

3. In **Workspace > Models** importare [assistenti.json](../assistenti.json). Ha gli stessi ID di `agente/assistenti.json`: vale l'ultimo importato.

L'ID deve essere quello della tabella, perché gli assistenti lo usano per trovare il proprio strumento. Ogni assistente ha già il prompt, lo strumento acceso, una descrizione e alcune domande di esempio. Il ragionamento (`think`) è spento, perché con Ollama 0.40.25 a volte rovina la chiamata allo strumento e la risposta resta vuota. Usano `qwen3.5:9b`: con un altro modello, cambiare `base_model_id` nel file prima di importarlo.

Per usare un argomento senza assistente, nella chat premere **+** a sinistra del campo di testo e accenderlo in **Strumenti**.

Se un argomento non si collega, vedere la [documentazione di openzim-mcp](https://cameronrye.github.io/openzim-mcp/docs/).

![Chat in Open WebUI: il modello usa zim_query e cita l'articolo Ipertensione arteriosa](img/chat-archivi-offline.png)

La riga "Utilizzato ..._zim_query" conferma che la ricerca è avvenuta. Se manca, il modello sta rispondendo a memoria.

Per misurare la qualità delle risposte: [valutazione](valutazione.md).

## 6. Prova offline

1. Usare tutto una volta online, così Open WebUI scarica i modelli ausiliari.
2. In `.env` impostare `OFFLINE_MODE=true`, poi eseguire `podman-compose up -d --force-recreate`.
3. Staccare la rete e riavviare il PC.
4. Eseguire `scripts/kb.sh start`.
5. Fare 10 domande di cui si conosce la risposta e confrontarle con gli articoli in Kiwix.

Evitare i modelli Ollama con `cloud` nel nome e lasciare disattivata la ricerca web in Open WebUI.

## 7. Backup

Copiare su un disco esterno (vedi [SSD esterni](ssd-eink.md)):

- la cartella degli ZIM
- i modelli Ollama, di solito in `/usr/share/ollama/.ollama/models` (serve `sudo`)
- Ollama stesso: `/usr/local/bin/ollama` e `/usr/local/lib/ollama`
- le immagini dei container, le chat e gli account di Open WebUI, i pacchetti di openzim-mcp

```bash
cd /PERCORSO/backup
podman save -o kiwix.tar ghcr.io/kiwix/kiwix-serve:4.0.0
podman save -o open-webui.tar ghcr.io/open-webui/open-webui:v0.14.3

# Chat e account: prima fermare tutto con scripts/kb.sh stop,
# altrimenti le ultime modifiche possono mancare dalla copia
podman volume export kb-webui -o webui-dati.tar

# Pacchetti Python, per reinstallare openzim-mcp senza rete
uv run --no-project --python 3.12 --with pip python -m pip download openzim-mcp==3.5.2 -d openzim-mcp
```

Per reinstallare openzim-mcp senza rete:

```bash
uv tool install --offline --no-index --find-links openzim-mcp --python 3.12 openzim-mcp==3.5.2
```

`webui-dati.tar` contiene conversazioni e account: va tenuto su un disco cifrato.

## Cosa non è ancora provato

- L'avvio dopo un riavvio del PC. Provati invece spegnimento e riaccensione completi con `kb.sh`, senza effetti sugli altri container.
- Il ripristino completo su un altro computer. Provati invece: salvataggio dell'immagine di Kiwix, esportazione e reimportazione dei dati di Open WebUI a servizi fermi, download dei pacchetti di openzim-mcp e loro reinstallazione senza rete.
- Il salvataggio dell'immagine di Open WebUI e la copia di Ollama e dei modelli.
- I modelli consigliati per GPU da 16 e 24 GB.
- L'installazione da zero, dall'inizio alla fine, su un sistema pulito.
