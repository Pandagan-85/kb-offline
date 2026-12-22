# SSD esterni ed e-ink

> Guida non ancora provata: i passi vengono dalla documentazione dei singoli strumenti.

Gli SSD esterni conservano film, libri e la copia di riserva degli archivi. L'e-ink serve a leggere consumando poco. Nessuno dei due ha bisogno del PC acceso.

## Quale dispositivo per cosa

| Attività | Dispositivo |
| --- | --- |
| Leggere libri, PDF e articoli | E-ink |
| Film, mappe, ricerche veloci | Telefono |
| AI e gestione degli archivi | PC, quando c'è corrente |

## 1. Preparare gli SSD

Servono due copie: un SSD di uso quotidiano e uno di riserva, tenuto in un altro posto.

- **exFAT** se il disco deve aprirsi anche su telefono ed e-ink. Accetta file oltre i 4 GB, a differenza di FAT32.
- **ext4 con cifratura LUKS** per un disco usato solo con Linux e con documenti privati.

Formattare cancella tutto il contenuto: prima controllare di avere un'altra copia.

Struttura consigliata:

```text
archivio/
  zim/          Wikipedia e altri archivi
  libri/        EPUB e PDF
  film/
  documenti/    solo cifrati
  installatori/ APK, immagini dei container
```

- [ ] Scegliere i due dischi e il formato
- [ ] Creare le cartelle
- [ ] Copiare film e libri che si possiedono già
- [ ] Copiare gli ZIM e gli installatori

## 2. Copiare e verificare

Sostituire i percorsi con quelli reali. Il comando non cancella nulla nella destinazione:

```bash
rsync -rtvh --modify-window=1 --progress /PERCORSO/archivio/ /run/media/$USER/SSD_A/archivio/
```

Per verificare la copia confrontando i contenuti, senza modificare nulla:

```bash
rsync -rcnv /PERCORSO/archivio/ /run/media/$USER/SSD_A/archivio/
```

Se non elenca file, le copie coincidono. Con molti film richiede tempo.

- [ ] Verificare la prima copia
- [ ] Fare la seconda copia
- [ ] Ricontrollare i dischi ogni sei mesi: un SSD lasciato a lungo senza corrente può perdere dati

## 3. Film

La via più semplice è collegare l'SSD al telefono via USB-C e usare [VLC](https://www.videolan.org). Non serve un server.

- [ ] Provare un film dall'SSD con il telefono in modalità aereo
- [ ] Controllare che il telefono riesca ad alimentare il disco

Se più persone devono guardare dalla rete di casa, [Jellyfin](https://jellyfin.org) è un'aggiunta possibile, ma richiede il PC acceso.

## 4. E-ink

Riferimento: Boox Note Air3 C, con Android 12, 4 GB di RAM, 64 GB interni e slot microSD.

L'archivio completo resta sull'SSD. Sull'e-ink si copia solo ciò che serve in quel momento, quindi i 64 GB interni bastano e la microSD è facoltativa.

**Sempre presenti:**

- [ ] PDF indispensabili: pronto soccorso, contatti, istruzioni di casa
- [ ] Kiwix con uno ZIM piccolo, per esempio la selezione medica

**A rotazione, dall'SSD:**

- [ ] I libri che si stanno leggendo
- [ ] I manuali o documenti del momento

Per copiare, collegare l'SSD all'e-ink via USB-C e usare il gestore file. Se il disco non viene alimentato o riconosciuto, passare dal telefono o dal PC. Finito di leggere, si cancella la copia sull'e-ink: l'originale resta sull'SSD.

- [ ] Provare la copia diretta da SSD a e-ink, senza PC
- [ ] Provare la lettura in modalità aereo

Per gestire i libri dal PC c'è [Calibre](https://calibre-ebook.com). Per leggere, l'app integrata o [KOReader](https://koreader.rocks). I libri con DRM vanno aperti con l'app autorizzata: provarli offline prima di averne bisogno.

### Autonomia

Non dare per scontate le settimane. Le misure cambiano molto con l'uso:

- circa 11 ore di lettura continua secondo [Trusted Reviews](https://www.trustedreviews.com/reviews/onyx-boox-air-3-c)
- 2 o 3 giorni di uso costante secondo [Yanko Design](https://www.yankodesign.com/2023/11/10/onyx-boox-note-air3-c-e-reader-review-solid-basics/)

Per durare di più: Wi-Fi e Bluetooth spenti, luce frontale al minimo, app in background chiuse. Un e-reader più semplice, senza Android, di solito dura più a lungo ma non apre gli ZIM con Kiwix.

## 5. Energia

- [ ] Power bank carico, con cavi USB-C adatti a telefono, e-ink e SSD
- [ ] Facoltativo: piccolo pannello solare USB
