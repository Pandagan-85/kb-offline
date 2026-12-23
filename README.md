# Knowledge base offline

Wikipedia, manuali e un'AI locale che li consulta, senza Internet. Pensato per Fedora con Podman.

> **Stato: in prova.** I passi con la casella spuntata sono stati verificati su Fedora con una GPU NVIDIA da 8 GB. Gli altri sono ancora da provare.

## Cosa si può fare

- **Leggere** enciclopedia, guide, ricette, libri e mappe dal browser, senza rete.
- **Chiedere** a un'AI che gira sul PC: cerca negli archivi, risponde in italiano e cita gli articoli.
- **Chiedere a tutto**: l'assistente sceglie da solo dove cercare. Oppure se ne usa uno per tema, già pronto da importare.
- **Accendere solo ciò che serve**, con un comando, e spegnere tutto quando si è finito.
- **Sapere cosa fare in emergenza** anche se il telefono non funziona: sotto l'invito a chiamare il 112 c'è una scheda di primo soccorso.
- **Misurare la qualità** delle risposte con domande di prova.

![Chat in Open WebUI: il modello cerca negli archivi e cita l'articolo](docs/img/chat-archivi-offline.png)

## Argomenti

| Argomento | Archivi | Per esempio |
| --- | --- | --- |
| Enciclopedia | Wikipedia e Vikidia in italiano | Come si forma un terremoto? |
| Wikipedia inglese | Wikipedia in inglese, si può chiedere in italiano | Come funziona un reattore nucleare? |
| Salute | Wikipedia medicina, farmaci | Mi esce sangue dal naso, cosa faccio? |
| Casa e riparazioni | iFixit, Low-tech Magazine | Come si sostituisce la batteria di un telefono? |
| Cucina | Ricette e domande di cucina, in inglese | Hai una ricetta con le lenticchie? |
| Emergenza | ScoutWiki, più manuali PDF da leggere in Kiwix | Come si accende un fuoco da campo? |
| Viaggi | Wikivoyage, mappa OpenStreetMap d'Europa | Cosa vedere a Cagliari? |
| Libri | Progetto Gutenberg, Wikibooks | Chi ha scritto Le avventure di Pinocchio? |
| Informatica | Linux, web, sicurezza, Arduino, Raspberry Pi, in inglese | Come vedo quale processo usa una porta? |
| Dizionari | Wikizionario italiano e inglese | Che cosa vuol dire "bread"? |

Gli archivi si scaricano a parte, solo quelli che interessano: l'elenco con le dimensioni è nell'[installazione](docs/installazione.md#2-primo-archivio-zim).

> **Attenzione:** il modello può sbagliare, anche sulla salute. Serve a trovare l'articolo giusto, non sostituisce un medico. In emergenza chiamare il 112. Le schede di primo soccorso non sono state controllate da un medico.

## Uso quotidiano

Dopo l'[installazione](docs/installazione.md):

```bash
~/kb/scripts/kb.sh start                 # avvia tutto e controlla
~/kb/scripts/kb.sh start salute cucina   # solo questi argomenti, gli altri si spengono
~/kb/scripts/kb.sh status                # controlla soltanto
~/kb/scripts/kb.sh stop                  # ferma tutto
```

Nella chat basta scegliere dal menu dei modelli **Chiedi a tutto**, oppure un argomento: Salute, Cucina, Casa e così via. Ognuno cita gli articoli con un link alla copia locale in Kiwix. Kiwix mostra sempre tutti gli archivi.

Per consultare enciclopedia, dizionari, libri e mappe **senza AI** basta aprire Kiwix su <http://localhost:8090>: non servono né il modello né la GPU.

Può essere chiesta la password, perché Ollama è un servizio di sistema. Se una porta è già occupata, `start` si ferma e lo dice, senza chiudere nulla. Prima di avviare un altro progetto che usa Ollama sulla porta 11434, eseguire `stop`.

## Come è fatto

| Componente | A cosa serve | Indirizzo |
| --- | --- | --- |
| [Kiwix](https://kiwix.org) | Legge e cerca negli archivi ZIM | `localhost:8090` |
| [Ollama](https://ollama.com) | Esegue il modello AI | `localhost:11434` |
| [Open WebUI](https://docs.openwebui.com) | Interfaccia di chat | `localhost:3001` |
| [openzim-mcp](https://github.com/cameronrye/openzim-mcp) | Fa cercare il modello negli ZIM, un servizio per argomento | `localhost:8001`-`8010` |

Tutti i servizi rispondono solo dal PC stesso e si avviano a richiesta, non al boot. Come si parlano i pezzi: [personalizzare](docs/personalizzare.md#come-si-parlano-i-pezzi).

## Documentazione

| Documento | Contenuto |
| --- | --- |
| [Installazione](docs/installazione.md) | I sette passi, dai pacchetti al backup |
| [Scaletta](docs/scaletta.md) | Tutto il progetto, un blocco alla volta. **Da dove iniziare** |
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

Prossimi passi, in ordine:

- [x] Archivi divisi per argomento, con un assistente ciascuno
- [x] Prime venti domande di prova, su Salute
- [x] "Chiedi a tutto", che sceglie da solo l'argomento
- [x] Download completi: Wikipedia in italiano e in inglese, Wikizionario inglese, mappa d'Europa
- [x] Schede di primo soccorso sotto il 112
- [ ] **Si riparte da qui:** ricerca migliore in "Chiedi a tutto", che oggi cita l'articolo atteso in [12 domande casuali su 24](docs/valutazione.md#chiedi-a-tutto)
- [ ] Schede di primo soccorso lette da un medico o da un soccorritore
- [x] Mappe provate senza rete
- [ ] [Valutazione](docs/valutazione.md) su tutti gli argomenti, con domande estratte a caso
- [ ] Confronto tra openzim-mcp e [Zimi](docs/da-valutare.md#strumenti)
- [ ] Manuali PDF consultabili dall'AI

## Limiti

- Gli archivi sono fermi alla data del file e si aggiornano riscaricandoli interi.
- Il modello può sbagliare anche con la fonte davanti. Per salute e sicurezza va letto l'articolo.
- In un blackout il telefono dura più di un PC con GPU: conviene tenere Kiwix anche lì.
