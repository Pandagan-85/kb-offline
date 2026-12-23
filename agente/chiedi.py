"""Chiedi a tutto: sceglie l'argomento, cerca, controlla i risultati e cita le fonti.

I passaggi che un modello piccolo sbaglia li fa il programma: riprovare la
ricerca, passare all'argomento di riserva, scrivere i link. Il modello sceglie,
propone le parole da cercare, scarta i risultati fuori tema e scrive la risposta.

Solo libreria standard. Uso: python3 agente/chiedi.py "Come si forma un terremoto?"
"""
import html
import json
import re
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OLLAMA = "http://127.0.0.1:11434/api/chat"
KIWIX = "http://127.0.0.1:8090/content/"
MODELLO = "qwen3.5:9b"
MAX_FONTI = 3

# Con una persona in pericolo la risposta inizia sempre da un testo fisso. Sotto, per
# chi non riesce a chiamare, istruzioni fisse di primo soccorso: vedi soccorso().
TESTI_PERICOLO = {
    "salute": (
        "**Chiama subito il 112.** Potrebbe essere un'emergenza: descrivi cosa succede e segui le "
        "indicazioni dell'operatore, senza chiudere la chiamata.\n\n"
        "Se qualcuno ha ingerito o respirato una sostanza pericolosa, c'è anche il centro antiveleni "
        "di Milano Niguarda, 24 ore su 24: **02 6610 1029**."),
    "suicidio": (
        "Mi dispiace che tu stia così. Non devi affrontarlo da solo o da sola.\n\n"
        "**Se c'è un pericolo immediato, per te o per un'altra persona, chiama il 112.**\n\n"
        "Se vuoi parlare con qualcuno, Telefono Amico Italia ascolta in modo anonimo: "
        "**02 2327 2327**, tutti i giorni dalle 9 a mezzanotte. Se puoi, chiama anche una persona di "
        "cui ti fidi e chiedile di starti vicino.\n\n"
        "Se il telefono non funziona, non restare da solo o da sola: vai da qualcuno vicino a te, o al "
        "pronto soccorso."),
}
NOTA_SALUTE = ("\n\n*Non sostituisce un medico. Se i sintomi sono forti, improvvisi o peggiorano, "
               "chiama il medico o il 112.*")
LINGUE = {
    "enciclopedia": "italiano", "salute": "italiano", "casa": "italiano",
    "emergenza": "italiano", "viaggi": "italiano", "libri": "italiano",
    "cucina": "inglese", "inglese": "inglese", "informatica": "inglese",
    "dizionari": "la lingua della parola cercata",
}


# Scambi di esempio: scritti nelle istruzioni, il modello a volte li copia
ESEMPI = {lingua: [(d, json.dumps({"ricerche": r}, ensure_ascii=False)) for d, r in coppie]
          for lingua, coppie in {
    "italiano": [("Mi esce sangue dal naso, cosa faccio?", ["epistassi", "emorragia nasale", "naso"]),
                 ("Chi ha inventato la radio?", ["invenzione della radio", "Guglielmo Marconi", "radio"])],
    "inglese": [("Come vedo quale processo usa una porta?", ["process using port", "ss command", "port"]),
                ("Con cosa posso sostituire le uova?", ["egg substitute", "egg replacement", "egg"])],
}.items()}


def invia(url, dati, intestazioni=None):
    richiesta = urllib.request.Request(
        url, json.dumps(dati).encode(),
        {"Content-Type": "application/json", **(intestazioni or {})})
    with urllib.request.urlopen(richiesta, timeout=180) as r:
        return r.headers, r.read().decode()


def leggi_argomenti():
    """Nome, porta e descrizione degli argomenti, dagli stessi file usati dal resto."""
    descrizioni = {a["id"].removeprefix("kb-"): a["meta"]["description"]
                   for a in json.loads((BASE / "assistenti.json").read_text())}
    argomenti = {}
    for riga in (BASE / "argomenti.conf").read_text().splitlines():
        if riga.strip() and not riga.startswith("#"):
            nome, porta = riga.split()
            argomenti[nome] = {"porta": porta, "descrizione": descrizioni.get(nome, nome)}
    return argomenti


def attivi(argomenti):
    """Solo gli argomenti accesi: kb.sh può avviarne alcuni e lasciare spenti gli altri."""
    def risponde(nome):
        try:
            url = f"http://127.0.0.1:{argomenti[nome]['porta']}/readyz"
            return urllib.request.urlopen(url, timeout=2).status == 200
        except OSError:
            return False
    with ThreadPoolExecutor() as gruppo:
        esiti = list(gruppo.map(risponde, argomenti))
    return {n: a for (n, a), ok in zip(argomenti.items(), esiti) if ok}


def modello(istruzioni, testo, schema=None, esempi=()):
    dati = {"model": MODELLO, "stream": False, "think": False,
            "options": {"temperature": 0, "seed": 1, "num_ctx": 16384, "num_predict": 1200},
            "messages": [{"role": "system", "content": istruzioni},
                         *({"role": ruolo, "content": c} for coppia in esempi
                           for ruolo, c in zip(("user", "assistant"), coppia)),
                         {"role": "user", "content": testo}]}
    if schema:
        dati["format"] = {"type": "object", "properties": schema, "required": list(schema)}
    contenuto = json.loads(invia(OLLAMA, dati)[1])["message"]["content"]
    return json.loads(contenuto) if schema else contenuto.strip()


def pericolo(domanda):
    """"salute", "suicidio" oppure None. Nel dubbio meglio un avviso in più."""
    tipo = modello(
        "Classifica il messaggio di una persona.\n"
        "- suicidio: chi scrive, o qualcuno che conosce, pensa di morire, di uccidersi o di farsi del male.\n"
        "- salute: descrive qualcuno che adesso può essere in pericolo. Per esempio non respira, è "
        "svenuto, ha un forte dolore al petto, perde molto sangue, ha ingerito qualcosa di tossico, si "
        "gonfia in gola, parla male, ha la bocca storta o un braccio che non si muove, ha convulsioni, "
        "non si sveglia, ha dita bianche e insensibili per il gelo, ha preso la scossa, ha battuto la testa ed è confuso.\n"
        "- nessuno: disturbi lievi, domande di studio, curiosità, tutto il resto.",
        domanda, {"tipo": {"type": "string", "enum": ["nessuno", "salute", "suicidio"]}})["tipo"]
    return None if tipo == "nessuno" else tipo


def completa(messaggi):
    """Rende autonoma l'ultima domanda di una conversazione: "e quanto dura?" diventa completa."""
    if len(messaggi) < 2:
        return messaggi[-1]
    return modello(
        "Riscrivi l'ultima domanda in modo che si capisca da sola, usando le precedenti solo se "
        "servono. Se si capisce già, copiala identica. Non rispondere.",
        "Domande precedenti:\n" + "\n".join(f"- {m[:300]}" for m in messaggi[-4:-1]) +
        f"\n\nUltima domanda: {messaggi[-1]}", {"domanda": {"type": "string"}},
        [("Domande precedenti:\n- Chi era Marie Curie?\n\nUltima domanda: e dove è nata?",
          '{"domanda": "Dove è nata Marie Curie?"}'),
         ("Domande precedenti:\n- Chi era Marie Curie?\n\nUltima domanda: Come si fa il pane?",
          '{"domanda": "Come si fa il pane?"}')])["domanda"]


def scegli(domanda, argomenti):
    """Primo argomento da provare e riserva."""
    nomi = {"type": "string", "enum": list(argomenti)}
    elenco = "\n".join(f"- {n}: {a['descrizione']}" for n, a in argomenti.items())
    scelta = modello(
        "Scegli in quale archivio cercare la risposta alla domanda. Archivi:\n" + elenco +
        "\nIndica il primo da provare e un secondo diverso di riserva.",
        domanda, {"primo": nomi, "secondo": nomi})
    return list(dict.fromkeys(scelta.values()))


def parole(domanda, nome):
    lingua = LINGUE.get(nome, "italiano")
    proposte = modello(
        "Prepari le ricerche in un archivio di articoli. Scrivi 3 ricerche diverse, dalla più "
        f"precisa alla più generica, in {lingua}. Ogni ricerca ha da 1 a 3 parole: il nome della "
        "cosa, come sarebbe nel titolo di un articolo, senza verbi e senza parole come "
        "\"sintomi\", \"significato\" o \"come\". Mantieni sigle, modelli e nomi di programmi. "
        "La terza ricerca contiene solo la parola più importante. Traduci le espressioni comuni nel nome "
        "corretto.",
        domanda, {"ricerche": {"type": "array", "items": {"type": "string", "maxLength": 60},
                               "minItems": 1, "maxItems": 3}},
        ESEMPI["inglese" if lingua == "inglese" else "italiano"])["ricerche"]
    # A volte aggiunge note dopo le parole: si tiene solo la parte iniziale
    pulite = (re.split(r"[\[\]{}*\n]|\s\(", p)[0].strip() for p in proposte)
    return list(dict.fromkeys(p for p in pulite if p))


def cerca(porta, query):
    """Una ricerca in openzim-mcp. Restituisce i passaggi con il loro articolo.

    La ricerca a volte salta l'articolo che ha proprio quel titolo: si prova ad aprirlo.
    """
    url = f"http://127.0.0.1:{porta}/mcp"
    accetta = {"Accept": "application/json, text/event-stream"}

    def chiama(metodo, parametri, numero=None):
        dati = {"jsonrpc": "2.0", "method": metodo, "params": parametri}
        if numero:
            dati["id"] = numero
        intestazioni, testo = invia(url, dati, accetta)
        if intestazioni.get("Mcp-Session-Id"):
            accetta["Mcp-Session-Id"] = intestazioni["Mcp-Session-Id"]
        for riga in testo.splitlines():
            if riga.startswith("data:") and '"id"' in riga:
                return json.loads(riga[5:])
        return json.loads(testo) if testo.startswith("{") else {}

    chiama("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                          "clientInfo": {"name": "kb-chiedi", "version": "1"}}, 1)
    chiama("notifications/initialized", {})
    esito = chiama("tools/call", {"name": "zim_query", "arguments": {
        "query": query, "synthesize": True}}, 2)
    testo = "".join(p.get("text", "") for p in (esito.get("result") or {}).get("content", []))
    try:
        dati = json.loads(testo)
    except ValueError:
        return []
    pezzi = {}
    for pezzo, cite in re.findall(r"(?s)(.*?)\[cite: ([^\]]+)\]", dati.get("answer_markdown", "")):
        pezzi[cite] = pezzo.strip()
    risultati = [{"articolo": f"{c['archive']}/{c['entry_path']}", "titolo": c["title"],
                  "testo": pezzi.get(c["cite_id"], "")}
                 for c in dati.get("citations", []) if "/tagged/" not in c["entry_path"]]
    pagine = [a for a in dati.get("archives_searched", []) if a.startswith(("wiki", "vikidia"))]
    esatti = []
    for nome in dict.fromkeys([query[:1].upper() + query[1:], query]):
        for archivio in pagine:
            articolo = f"{archivio}/{nome.replace(' ', '_')}"
            testo = testo_articolo(articolo, query, 1000)
            if testo:
                esatti.append({"articolo": articolo, "titolo": nome, "testo": testo})
    return esatti + [t for t in risultati if t["articolo"] not in {e["articolo"] for e in esatti}]


def raccogli(porta, ricerche):
    """Unisce i risultati delle ricerche: prima i primi di ognuna, un articolo una volta sola."""
    with ThreadPoolExecutor() as gruppo:
        gruppi = list(gruppo.map(lambda r: cerca(porta, r), ricerche))
    trovati = {}
    for posto in range(max(map(len, gruppi), default=0)):
        for gruppo_ in gruppi:
            if posto < len(gruppo_):
                trovati.setdefault(gruppo_[posto]["articolo"], gruppo_[posto])
    return list(trovati.values())[:10]


def soccorso(domanda):
    """Cosa fare se non si riesce a chiamare aiuto: testi fissi, da soccorso.json.

    Il modello riconosce solo la situazione. Non scrive e non traduce: nelle prove
    "non scuotere il bambino" era diventato "non scuocere".
    """
    schede = json.loads((BASE / "agente/soccorso.json").read_text())
    nomi = {"type": "string", "enum": [*schede, "nessuna di queste"]}
    scelta = modello(
        "Una persona descrive un'emergenza. Trova nell'elenco la situazione che corrisponde a ciò che "
        "è scritto. Non aggiungere particolari: parla di un neonato solo se è scritto. In seconda "
        "metti un'altra situazione compatibile, oppure \"nessuna di queste\".\n\nElenco:\n- " +
        "\n- ".join(nomi["enum"]), domanda, {"prima": nomi, "seconda": nomi})
    scelte = [x for x in dict.fromkeys(scelta.values()) if x in schede]
    parti = []
    for nome in scelte:
        s = schede[nome]
        parti.append(f"### {nome[0].upper() + nome[1:]}\n\n" +
                     "\n".join(f"{n}. {x}" for n, x in enumerate(s["fare"], 1)) + "\n\n" +
                     "\n".join(f"- **{x}**" for x in s["non_fare"]))
    if not parti:
        parti = ["Non so riconoscere la situazione. Cerca \"Primo soccorso\" in Kiwix: "
                 "[apri la ricerca](http://127.0.0.1:8090)."]
    schede_originali = medlineplus([(n, schede[n]["scheda"]) for n in scelte])
    return "\n\n".join(parti) + schede_originali, scelte


def medlineplus(voci):
    """Link alle schede complete, se l'archivio c'è. Un errore qui non deve togliere le istruzioni."""
    try:
        with urllib.request.urlopen("http://127.0.0.1:8090/catalog/v2/entries?count=-1", timeout=5) as r:
            archivio = re.search(r"medlineplus\.gov_en_all_[\d-]+", r.read().decode())
    except OSError:
        archivio = None
    if not archivio or not voci:
        return ""
    return "\n\n**Schede complete, in inglese:** " + ", ".join(
        f"[{n}]({link(f'{archivio[0]}/medlineplus.gov/ency/article/{x}.htm')})" for n, x in voci)


def link(articolo):
    return KIWIX + urllib.parse.quote(articolo, safe="/:,;=@!$'*+~")


def brani(testo, termini, limite):
    """L'inizio dell'articolo più i brani che contengono le parole della domanda, in ordine."""
    pezzi, corrente = [], ""
    for riga in testo.splitlines():
        if len(corrente) + len(riga) > 700 and corrente:
            pezzi.append(corrente)
            corrente = ""
        corrente += riga[:2000] + "\n"
    pezzi.append(corrente)
    # Le prime 5 lettere bastano ad avvicinare singolari, plurali e verbi
    radici = {p[:5] for p in re.findall(r"\w{4,}", termini.lower())}
    voti = [sum(r in p.lower() for r in radici) for p in pezzi]
    scelti, usati = {0}, len(pezzi[0])
    for n in sorted(range(1, len(pezzi)), key=lambda n: -voti[n]):
        if voti[n] and usati + len(pezzi[n]) <= limite:
            scelti.add(n)
            usati += len(pezzi[n])
    return "\n[...]\n".join(pezzi[n] for n in sorted(scelti))


def testo_articolo(articolo, termini, limite=5000):
    """Testo della copia locale in Kiwix, per dare al modello più del solo estratto."""
    try:
        with urllib.request.urlopen(link(articolo), timeout=15) as r:
            pagina = r.read().decode("utf-8", "replace")
    except OSError:
        return ""
    pagina = re.sub(r"(?is)<(script|style|head|nav|footer)\b.*?</\1>", " ", pagina)
    pagina = re.sub(r"(?i)<(br|/p|/li|/h\d|/tr|/div)[^>]*>", "\n", pagina)
    pagina = html.unescape(re.sub(r"<[^>]+>", " ", pagina))
    # Via le note a piè di pagina: "[ 1 ]" si confonde con i numeri delle fonti
    pagina = re.sub(r"\[\s*(\d+|[a-z]|modifica|edit)\s*\]", "", pagina)
    righe = (re.sub(r"\s+", " ", r).strip() for r in pagina.splitlines())
    return brani("\n".join(r for r in righe if r), termini, limite)


def pertinenti(domanda, trovati):
    """Gli articoli che aiutano davvero a rispondere, dal più utile."""
    if not trovati:
        return []
    elenco = "\n\n".join(f"[{n}] {t['titolo']}\n{t['testo'][:500]}"
                         for n, t in enumerate(trovati, 1))
    numeri = modello(
        "Ricevi una domanda e degli articoli numerati. Elenca i numeri degli articoli che parlano "
        f"proprio di ciò che si chiede, dal più utile, al massimo {MAX_FONTI}. Se nessuno "
        "è pertinente lascia l'elenco vuoto.",
        f"Domanda: {domanda}\n\nArticoli:\n{elenco}",
        {"numeri": {"type": "array", "items": {"type": "integer"}, "maxItems": MAX_FONTI}})["numeri"]
    return [trovati[n - 1] for n in dict.fromkeys(numeri) if 1 <= n <= len(trovati)]


def scrivi(domanda, fonti, ricerche):
    """Risposta con riferimenti [n], oppure None se gli articoli non bastano."""
    termini = " ".join([domanda, *ricerche])
    testi = "\n\n".join(
        f"[{n}] {f['titolo']}\nEstratto: {f['testo'][:1500]}\nArticolo: {testo_articolo(f['articolo'], termini)}"
        for n, f in enumerate(fonti, 1))
    risposta = modello(
        "Rispondi alla domanda in italiano, in modo chiaro e breve, usando solo gli articoli "
        "forniti. Dopo ogni informazione metti il numero dell'articolo tra parentesi quadre, per "
        "esempio [1]. Non scrivere link e non aggiungere nulla a memoria. Riporta comandi e codice "
        "senza tradurli. Se gli articoli rispondono solo in parte, scrivi quello che dicono e "
        "cosa manca. Solo se non dicono nulla che serva, scrivi NON TROVATO e basta.",
        f"Articoli:\n{testi}\n\nDomanda: {domanda}")
    # Conta come risposta solo se cita almeno un articolo
    citata = any(1 <= int(n) <= len(fonti) for n in re.findall(r"\[(\d+)", risposta))
    return risposta if citata and not risposta.startswith("NON TROVATO") else None


def collega(risposta, fonti):
    """Trasforma i riferimenti [n] in link locali e aggiunge l'elenco delle fonti."""
    usati = []

    def sostituisci(m):
        numeri = [int(n) for n in re.findall(r"\d+", m[1]) if 1 <= int(n) <= len(fonti)]
        usati.extend(n for n in numeri if n not in usati)
        return "".join(f"[[{n}]]({link(fonti[n - 1]['articolo'])})" for n in numeri)

    # Il codice resta com'è: lì [1] può essere un indice
    parti = re.split(r"(```.*?```|`[^`\n]*`)", risposta, flags=re.S)
    parti[::2] = [re.sub(r"\[(\d+(?:\s*,\s*\d+)*)\](?!\()", sostituisci, p) for p in parti[::2]]
    numeri = sorted(usati) or range(1, len(fonti) + 1)
    titolo = "Fonti" if usati else "Articoli consultati"
    elenco = "\n".join(f"{n}. [{fonti[n - 1]['titolo']}]({link(fonti[n - 1]['articolo'])})"
                       for n in numeri)
    return f"{''.join(parti)}\n\n**{titolo}**\n\n{elenco}"


def chiedi(domanda, avvisa=lambda testo: None, argomento=None):
    """Risponde a una domanda, in un argomento o scegliendolo da sola.

    Restituisce il testo e i passaggi fatti, utili per le prove.
    """
    rischio = pericolo(domanda)
    if rischio:
        testo, scelte = TESTI_PERICOLO[rischio], []
        if rischio == "salute":
            try:
                aiuto, scelte = soccorso(domanda)
            except (OSError, ValueError, KeyError):  # il 112 deve comparire comunque
                aiuto = "Non riesco ad aprire le schede. In Kiwix cerca \"Primo soccorso\"."
            testo += ("\n\n---\n\n**Se non riesci a chiamare**, manda qualcuno a cercare aiuto. Intanto, "
                      "se la situazione è questa:\n\n" + aiuto + "\n\n*Istruzioni generali, non una "
                      "diagnosi. Appena possibile serve un medico.*")
        return testo, {"pericolo": rischio, "giri": [], "risposto": bool(scelte), "schede": scelte}
    argomenti = attivi(leggi_argomenti())
    if not argomenti:
        return ("Nessun argomento è acceso. Avviare con `scripts/kb.sh start`.",
                {"pericolo": None, "giri": [], "risposto": False})
    if argomento and argomento not in argomenti:
        return (f"L'argomento {argomento} è spento. Avviare con `scripts/kb.sh start {argomento}`.",
                {"pericolo": None, "giri": [], "risposto": False})
    if argomento:
        scelti = [argomento]
    else:
        avvisa("Scelgo dove cercare")
        scelti = scegli(domanda, argomenti)
    passi = {"argomenti": scelti, "pericolo": None, "giri": []}
    nota = NOTA_SALUTE if "salute" in scelti else ""
    simili = []
    for nome in scelti:
        ricerche = parole(domanda, nome)
        avvisa(f"Cerco in {nome}: {', '.join(ricerche)}")
        trovati = raccogli(argomenti[nome]["porta"], ricerche)
        fonti = pertinenti(domanda, trovati)
        passi["giri"].append({"argomento": nome, "ricerche": ricerche,
                              "trovati": [t["articolo"] for t in trovati],
                              "fonti": [f["articolo"] for f in fonti]})
        simili += fonti
        if fonti:
            avvisa(f"Leggo {len(fonti)} articoli di {nome}")
            risposta = scrivi(domanda, fonti, ricerche)
            if risposta:
                passi["risposto"] = True
                return collega(risposta, fonti) + nota, passi
    passi["risposto"] = False
    testo = f"Non ho trovato la risposta negli archivi ({' e '.join(scelti)})."
    if argomento:
        testo += " Prova con **Chiedi a tutto**, che cerca anche altrove."
    if simili:
        testo += "\n\nArticoli vicini all'argomento:\n\n" + "\n".join(
            f"- [{f['titolo']}]({link(f['articolo'])})" for f in simili)
    return testo + nota, passi


if __name__ == "__main__":
    print(chiedi(" ".join(sys.argv[1:]), lambda t: print(f"... {t}", file=sys.stderr))[0])
