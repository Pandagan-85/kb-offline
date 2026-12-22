# Knowledge base offline

Wikipedia, manuali e un'AI locale che li consulta, senza Internet. Pensato per Fedora con Podman.

> **Stato: in prova.** I passi non sono ancora stati verificati su una macchina reale. Le caselle vengono spuntate man mano che funzionano.

## Cosa contiene

| Componente | A cosa serve | Indirizzo |
| --- | --- | --- |
| [Kiwix](https://kiwix.org) | Legge e cerca negli archivi ZIM | `localhost:8080` |
| [Ollama](https://ollama.com) | Esegue il modello AI | `localhost:11434` |
| [Open WebUI](https://docs.openwebui.com) | Interfaccia di chat | `localhost:3000` |
| [openzim-mcp](https://github.com/cameronrye/openzim-mcp) | Fa cercare il modello negli ZIM | `localhost:8000` |

Per la sola enciclopedia bastano i passi 1, 2 e 3. Tutti i servizi rispondono solo dal PC stesso.

**Da dove iniziare: la [scaletta](docs/scaletta.md).** Altre guide: [kit d'emergenza](docs/kit-emergenza.md), [telefono Android](docs/android.md), [SSD esterni ed e-ink](docs/ssd-eink.md).

## Avanzamento

- [ ] 1. Pacchetti e cartelle
- [ ] 2. Primo archivio ZIM
- [ ] 3. Kiwix e Open WebUI
- [ ] 4. Ollama e modello
- [ ] 5. Collegamento tra AI e archivi
- [ ] 6. Prova offline
- [ ] 7. Backup
- [ ] 8. Telefono
- [ ] 9. SSD esterni ed e-ink
- [ ] 10. Kit d'emergenza

## 1. Pacchetti e cartelle

```bash
sudo dnf install git podman podman-compose uv wget
git clone URL_DI_QUESTA_REPO ~/kb
cd ~/kb
cp .env.example .env
```

Aprire `.env` e impostare `ZIM_DIR` con il percorso assoluto della cartella degli archivi. Può stare su un secondo disco, purché usi ext4, btrfs o xfs e si monti all'avvio. Poi creare la cartella:

```bash
source .env && mkdir -p "$ZIM_DIR"
```

## 2. Primo archivio ZIM

Scegliere un file **piccolo** dal [catalogo Kiwix](https://library.kiwix.org), per provare la catena prima dei download grandi:

```bash
cd ~/kb && source .env
wget -c -P "$ZIM_DIR" "URL_DEL_FILE.zim"
```

Dopo la prova, in ordine di priorità:

1. Wikipedia in italiano, versione maxi
2. Selezione medica di Wikipedia
3. Wikizionario in italiano
4. iFixit
5. Wikipedia in inglese (circa 52 GB senza immagini, 121 GB con immagini)

## 3. Kiwix e Open WebUI

```bash
cd ~/kb
podman-compose up -d
systemctl --user enable podman-restart.service
sudo loginctl enable-linger "$USER"
```

**Funziona se** l'archivio si apre su <http://localhost:8080> e la chat su <http://localhost:3000>. Al primo accesso Open WebUI fa creare un account locale.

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
sudo systemctl restart ollama
ollama pull qwen3.5:4b
```

| Memoria GPU | Modello |
| --- | --- |
| 8 GB | `qwen3.5:4b` |
| 16 GB | `gemma4:12b` o `gpt-oss:20b` |
| 24 GB | `gemma4:26b` o `qwen3.8:27b` |

**Funziona se** il modello risponde in Open WebUI e `ollama ps` lo mostra sulla GPU. Se la memoria non basta, ridurre il contesto in `ollama/override.conf` e ricopiarlo.

## 5. Collegamento tra AI e archivi

```bash
cd ~/kb
uv tool install openzim-mcp
mkdir -p ~/.config/systemd/user
cp systemd/openzim-mcp.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now openzim-mcp
```

In Open WebUI:

1. Aprire gli strumenti esterni nelle impostazioni admin.
2. Aggiungere un server **MCP Streamable HTTP** con URL `http://127.0.0.1:8000/mcp`.
3. Attivarlo nella chat, con function calling "Native".
4. Impostare questo system prompt:

> Cerca sempre negli archivi prima di rispondere. Cita il titolo dell'articolo. Se non trovi nulla, dillo.

Il percorso `/mcp` è da confermare. Se non si collega, vedere la [documentazione di openzim-mcp](https://cameronrye.github.io/openzim-mcp/docs/).

**Funziona se** il modello cita un articolo presente negli archivi.

## 6. Prova offline

1. Usare tutto una volta online, così Open WebUI scarica i modelli ausiliari.
2. In `.env` impostare `OFFLINE_MODE=true`, poi eseguire `podman-compose up -d --force-recreate`.
3. Staccare la rete e riavviare il PC.
4. Eseguire `bash scripts/check.sh`.
5. Fare 10 domande di cui si conosce la risposta e confrontarle con gli articoli in Kiwix.

Evitare i modelli Ollama con `cloud` nel nome e lasciare disattivata la ricerca web in Open WebUI.

## 7. Backup

Copiare su un disco esterno (vedi [SSD esterni](docs/ssd-eink.md)):

- la cartella degli ZIM
- i modelli Ollama, di solito in `/usr/share/ollama/.ollama/models`
- le immagini dei container:

```bash
podman save -o kiwix.tar ghcr.io/kiwix/kiwix-serve
podman save -o open-webui.tar ghcr.io/open-webui/open-webui:main
```

## Limiti

- Gli archivi sono fermi alla data del file e si aggiornano riscaricandoli interi.
- Il modello può sbagliare anche con la fonte davanti. Per salute e sicurezza va letto l'articolo.
- In un blackout il telefono dura più di un PC con GPU: conviene tenere Kiwix anche lì.

## Alternativa tutto in uno

[Project NOMAD](https://github.com/Crosstalk-Solutions/project-nomad) riunisce componenti simili, più mappe e corsi. Supporta ufficialmente Ubuntu e Debian, non Fedora.
