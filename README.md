# Knowledge base offline

Wikipedia, manuali e un'AI locale che li consulta, senza Internet. Pensato per Fedora con Podman.

> **Stato: in prova.** I passi con la casella spuntata sono stati verificati su Fedora con una GPU NVIDIA da 8 GB. Gli altri sono ancora da provare.

## Cosa si può fare

- **Leggere** enciclopedia, guide, ricette, libri e mappe dal browser, senza rete.
- **Chiedere** a un'AI che gira sul PC: cerca negli archivi, risponde in italiano e cita gli articoli.
- **Scegliere l'argomento**: un assistente per tema, già pronto da importare, che cerca solo nei propri archivi.
- **Accendere solo ciò che serve**, con un comando, e spegnere tutto quando si è finito.
- **Misurare la qualità** delle risposte con venti domande di prova.

## Argomenti

| Argomento | Archivi | Per esempio |
| --- | --- | --- |
| Enciclopedia | Wikipedia e Vikidia in italiano | Come si forma un terremoto? |
| Wikipedia inglese | Wikipedia in inglese, si può chiedere in italiano | Come funziona un reattore nucleare? |
| Salute | Wikipedia medicina, farmaci | Mi esce sangue dal naso, cosa faccio? |
| Casa e riparazioni | iFixit, Low-tech Magazine | Come si sostituisce la batteria di un telefono? |
| Cucina | Ricette e domande di cucina, in inglese | Hai una ricetta con le lenticchie? |
| Emergenza | ScoutWiki, manuali su acqua e nodi | Come si accende un fuoco da campo? |
| Viaggi | Wikivoyage, mappa OpenStreetMap d'Europa | Cosa vedere a Cagliari? |
| Libri | Progetto Gutenberg, Wikibooks | Chi ha scritto Le avventure di Pinocchio? |
| Informatica | Linux, web, sicurezza, Arduino, Raspberry Pi, in inglese | Come vedo quale processo usa una porta? |
| Dizionari | Wikizionario italiano e inglese | Che cosa vuol dire "bread"? |

Gli archivi si scaricano a parte, solo quelli che interessano: vedi il [passo 2](#2-primo-archivio-zim).

> **Attenzione:** il modello può sbagliare, anche sulla salute. Serve a trovare l'articolo giusto, non sostituisce un medico. In emergenza chiamare il 112.

## Come è fatto

| Componente | A cosa serve | Indirizzo |
| --- | --- | --- |
| [Kiwix](https://kiwix.org) | Legge e cerca negli archivi ZIM | `localhost:8090` |
| [Ollama](https://ollama.com) | Esegue il modello AI | `localhost:11434` |
| [Open WebUI](https://docs.openwebui.com) | Interfaccia di chat | `localhost:3001` |
| [openzim-mcp](https://github.com/cameronrye/openzim-mcp) | Fa cercare il modello negli ZIM, un servizio per argomento | `localhost:8001`-`8010` |

Per la sola enciclopedia bastano i passi 1, 2 e 3. Tutti i servizi rispondono solo dal PC stesso e si avviano a richiesta, non al boot.

**Da dove iniziare: la [scaletta](docs/scaletta.md).**

| Documento | Contenuto |
| --- | --- |
| [Scaletta](docs/scaletta.md) | Tutti i passi, un blocco alla volta |
| [Personalizzare](docs/personalizzare.md) | Aggiungere archivi, argomenti, assistenti e strumenti |
| [Valutazione](docs/valutazione.md) | Quanto sono affidabili le risposte e come si misura |
| [Da valutare](docs/da-valutare.md) | Archivi e strumenti rimandati |
| [Telefono Android](docs/android.md) | Archivi e mappe sul telefono |
| [SSD ed e-ink](docs/ssd-eink.md) | Copie su disco e lettura su e-ink |

## Avanzamento

- [x] 1. Pacchetti e cartelle
- [x] 2. Primo archivio ZIM
- [x] 3. Kiwix e Open WebUI
- [x] 4. Ollama e modello
- [x] 5. Collegamento tra AI e archivi
- [x] 6. Prova offline
- [ ] 7. Backup
- [ ] 8. Telefono
- [ ] 9. SSD esterni ed e-ink

Prossimi passi:

- [x] Archivi divisi per argomento, con un assistente ciascuno
- [x] Prime venti domande di prova, su Salute
- [ ] Download completi: Wikipedia in italiano e in inglese, Wikizionario inglese, mappa d'Europa
- [ ] Mappe provate senza rete
- [ ] [Valutazione](docs/valutazione.md) su tutti gli argomenti, con domande estratte a caso
- [ ] Confronto tra openzim-mcp e Zimi, poi scelta se costruire un [agente](docs/da-valutare.md#strumenti)
- [ ] Manuali PDF consultabili dall'AI

## Uso quotidiano

Dopo aver completato i passi 1-5:

```bash
~/kb/scripts/kb.sh start                 # avvia tutto e controlla
~/kb/scripts/kb.sh start salute cucina   # solo questi argomenti, gli altri si spengono
~/kb/scripts/kb.sh status                # controlla soltanto
~/kb/scripts/kb.sh stop                  # ferma tutto
```

Nella chat basta scegliere l'assistente dal menu dei modelli: Salute, Cucina, Casa e così via. Ognuno cerca solo nei propri archivi e cita gli articoli con un link alla copia locale in Kiwix. Kiwix mostra sempre tutti gli archivi.

Per consultare enciclopedia, dizionari, libri e mappe **senza AI** basta aprire Kiwix su <http://localhost:8090>: non servono né il modello né la GPU.

Per consultare enciclopedia, dizionari, libri e mappe **senza AI** basta aprire Kiwix su <http://localhost:8090>: non servono né il modello né la GPU.

Può essere chiesta la password, perché Ollama è un servizio di sistema. Se una porta è già occupata, `start` si ferma e lo dice, senza chiudere nulla. Prima di avviare un altro progetto che usa Ollama sulla porta 11434, eseguire `stop`.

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

L'ultima parola è l'argomento, cioè la sottocartella di `ZIM_DIR` in cui va il file. Gli argomenti sono elencati in [argomenti.conf](argomenti.conf). Un file fuori da queste cartelle non viene visto.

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
| `viaggi` | Mappa OpenStreetMap d'Europa, solo in Kiwix | `maps_en_europe` | 25 GB |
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

Non serve abilitare `podman-restart.service`: al boot farebbe ripartire anche i container di altri progetti. Quando tutti i passi sono completi si usa `scripts/kb.sh`, vedi [uso quotidiano](#uso-quotidiano).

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
ollama pull qwen3.5:4b
```

| Memoria GPU | Modello |
| --- | --- |
| 8 GB | `qwen3.5:9b`, oppure `qwen3.5:4b` per consumare meno |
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

Parte un servizio per ogni argomento che ha almeno un archivio. In Open WebUI:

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

3. In **Workspace > Models**, aprire il menu accanto a **+**, scegliere l'importazione e caricare [assistenti.json](assistenti.json).

L'ID deve essere quello della tabella, perché gli assistenti lo usano per trovare il proprio strumento. Ogni assistente ha già il prompt, lo strumento acceso, una descrizione e alcune domande di esempio. Il ragionamento (`think`) è spento, perché con Ollama 0.40.25 a volte rovina la chiamata allo strumento e la risposta resta vuota. Usano `qwen3.5:9b`: con un altro modello, cambiare `base_model_id` nel file prima di importarlo.

Per usare un argomento senza assistente, nella chat premere **+** a sinistra del campo di testo e accenderlo in **Strumenti**.

Se un argomento non si collega, controllare `scripts/kb.sh status` e vedere la [documentazione di openzim-mcp](https://cameronrye.github.io/openzim-mcp/docs/).

**Funziona se** il modello cita un articolo presente negli archivi. La prima risposta può richiedere più di un minuto, perché il modello si deve caricare.

![Chat in Open WebUI: il modello usa zim_query e cita l'articolo Ipertensione arteriosa](docs/img/chat-archivi-offline.png)

La riga "Utilizzato ..._zim_query" conferma che la ricerca è avvenuta. Se manca, il modello sta rispondendo a memoria.

### Misurare la qualità

```bash
python3 prove/valuta.py
```

Venti domande di prova sull'argomento Salute, da rilanciare dopo aver cambiato modello, prompt o archivi. Metodo, risultati e piano per gli altri argomenti: [valutazione](docs/valutazione.md).

## 6. Prova offline

1. Usare tutto una volta online, così Open WebUI scarica i modelli ausiliari.
2. In `.env` impostare `OFFLINE_MODE=true`, poi eseguire `podman-compose up -d --force-recreate`.
3. Staccare la rete e riavviare il PC.
4. Eseguire `scripts/kb.sh start`.
5. Fare 10 domande di cui si conosce la risposta e confrontarle con gli articoli in Kiwix.

Evitare i modelli Ollama con `cloud` nel nome e lasciare disattivata la ricerca web in Open WebUI.

## 7. Backup

Copiare su un disco esterno (vedi [SSD esterni](docs/ssd-eink.md)):

- la cartella degli ZIM
- i modelli Ollama, di solito in `/usr/share/ollama/.ollama/models`
- Ollama stesso: `/usr/local/bin/ollama` e `/usr/local/lib/ollama`
- le immagini dei container, le chat e gli account di Open WebUI, i pacchetti di openzim-mcp

```bash
cd /PERCORSO/backup
podman save -o kiwix.tar ghcr.io/kiwix/kiwix-serve:4.0.0
podman save -o open-webui.tar ghcr.io/open-webui/open-webui:v0.14.3

# Chat e account: prima fermare tutto con scripts/kb.sh stop
podman volume export kb-webui -o webui-dati.tar

# Pacchetti Python, per reinstallare openzim-mcp senza rete
uv run --no-project --python 3.12 --with pip python -m pip download openzim-mcp==3.5.2 -d openzim-mcp
```

Per reinstallare openzim-mcp senza rete:

```bash
uv tool install --offline --no-index --find-links openzim-mcp --python 3.12 openzim-mcp==3.5.2
```

`webui-dati.tar` contiene conversazioni e account: va tenuto su un disco cifrato.

## Limiti

- Gli archivi sono fermi alla data del file e si aggiornano riscaricandoli interi.
- Il modello può sbagliare anche con la fonte davanti. Per salute e sicurezza va letto l'articolo.
- In un blackout il telefono dura più di un PC con GPU: conviene tenere Kiwix anche lì.

## Alternativa tutto in uno

[Project NOMAD](https://github.com/Crosstalk-Solutions/project-nomad) riunisce componenti simili, più mappe e corsi. Supporta ufficialmente Ubuntu e Debian, non Fedora.
