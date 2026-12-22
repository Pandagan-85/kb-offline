# Knowledge base offline

Wikipedia, manuali e un'AI locale che li consulta, senza Internet. Pensato per Fedora con Podman.

> **Stato: in prova.** I passi con la casella spuntata sono stati verificati su Fedora con una GPU NVIDIA da 8 GB. Gli altri sono ancora da provare.

## Cosa contiene

| Componente | A cosa serve | Indirizzo |
| --- | --- | --- |
| [Kiwix](https://kiwix.org) | Legge e cerca negli archivi ZIM | `localhost:8090` |
| [Ollama](https://ollama.com) | Esegue il modello AI | `localhost:11434` |
| [Open WebUI](https://docs.openwebui.com) | Interfaccia di chat | `localhost:3001` |
| [openzim-mcp](https://github.com/cameronrye/openzim-mcp) | Fa cercare il modello negli ZIM | `localhost:8000` |

Per la sola enciclopedia bastano i passi 1, 2 e 3. Tutti i servizi rispondono solo dal PC stesso e si avviano a richiesta, non al boot.

**Da dove iniziare: la [scaletta](docs/scaletta.md).** Altre guide: [kit d'emergenza](docs/kit-emergenza.md), [telefono Android](docs/android.md), [SSD esterni ed e-ink](docs/ssd-eink.md).

## Avanzamento

- [x] 1. Pacchetti e cartelle
- [x] 2. Primo archivio ZIM
- [x] 3. Kiwix e Open WebUI
- [x] 4. Ollama e modello
- [x] 5. Collegamento tra AI e archivi
- [ ] 6. Prova offline
- [ ] 7. Backup
- [ ] 8. Telefono
- [ ] 9. SSD esterni ed e-ink
- [ ] 10. Kit d'emergenza

## Uso quotidiano

Dopo aver completato i passi 1-5:

```bash
~/kb/scripts/kb.sh start    # avvia tutto e controlla
~/kb/scripts/kb.sh status   # controlla soltanto
~/kb/scripts/kb.sh stop     # ferma tutto
```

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
scripts/scarica-zim.sh https://download.kiwix.org/zim/wikipedia/wikipedia_it_medicine_maxi_2026-10.zim
```

Lo script controlla lo spazio, riprende i download interrotti e verifica lo SHA-256. I nomi dei file cambiano a ogni aggiornamento: se il link non esiste più, cercare quello nuovo su [download.kiwix.org](https://download.kiwix.org/zim/) o nel [catalogo](https://library.kiwix.org).

Dopo la prova, in ordine di priorità (dimensioni di dicembre 2026):

| Archivio | Nome del file | Dimensione |
| --- | --- | --- |
| Wikipedia in italiano | `wikipedia_it_all_maxi` | 25 GB |
| Wikizionario in italiano | `wiktionary_it_all_nopic` | 480 MB |
| iFixit in italiano | `ifixit_it_all` | 3,4 GB |
| Progetto Gutenberg, libri in italiano | `gutenberg_it_all` | 0,9 GB |
| Wikipedia in inglese, senza immagini | `wikipedia_en_all_nopic` | 53 GB |
| Wikipedia in inglese, con immagini | `wikipedia_en_all_maxi` | 127 GB |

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
cp systemd/openzim-mcp.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user start openzim-mcp
```

In Open WebUI:

1. Aprire le impostazioni admin, sezione **Integrations**.
2. In **Tools**, accanto a **Connectors**, premere **+** e scegliere **MCP**. URL `http://127.0.0.1:8000/mcp`, autenticazione **None**.
3. Dare un nome al collegamento, per esempio `Archivi offline`, e salvare una sola volta.
4. Nella chat premere **+** a sinistra del campo di testo, aprire **Strumenti** e accenderlo. Il menu "Abilitazioni" nei controlli a destra è un'altra cosa e resta vuoto.
5. Nei controlli a destra, incollare come prompt di sistema il testo di [prompt-sistema.txt](prompt-sistema.txt).

Il prompt è importante. Senza, il modello tende a cercare in inglese, e con più di un archivio la ricerca chiede in quale file cercare e non trova nulla.

Se non si collega, controllare `curl http://127.0.0.1:8000/readyz` e vedere la [documentazione di openzim-mcp](https://cameronrye.github.io/openzim-mcp/docs/).

Per averlo sempre attivo: **Workspace > Models**, modificare il modello, selezionare il collegamento nella riga **Tools** e incollare lì il prompt di sistema.

**Funziona se** il modello cita un articolo presente negli archivi. La prima risposta può richiedere più di un minuto, perché il modello si deve caricare.

![Chat in Open WebUI: il modello usa zim_query e cita l'articolo Ipertensione arteriosa](docs/img/chat-archivi-offline.png)

La riga "Utilizzato archivi-offline_zim_query" conferma che la ricerca è avvenuta. Se manca, il modello sta rispondendo a memoria.

### Misurare la qualità

Venti domande di prova, con l'articolo atteso per ciascuna, in [prove/domande.json](prove/domande.json):

```bash
python3 prove/valuta.py                 # tutte, con qwen3.5:9b
python3 prove/valuta.py --id 1,9,18     # solo alcune
python3 prove/valuta.py --modello qwen3.5:4b
```

Conviene rilanciarle dopo aver cambiato modello, prompt o archivi. Il controllo automatico guarda solo se la fonte giusta è stata trovata e citata: le risposte vanno lette a mano in `prove/risultati/`.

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
