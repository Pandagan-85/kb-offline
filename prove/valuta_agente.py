#!/usr/bin/env python3
"""Prova "Chiedi a tutto" su un file di domande e controlla fonti e link.

Uso: python3 prove/valuta_agente.py [prove/domande.json] [--id 1,9,18]

Una domanda può indicare "argomento", altrimenti lo sceglie il programma.
Per ogni domanda:
- trovato: l'articolo atteso è tra i risultati della ricerca
- citato: l'articolo atteso è tra i link della risposta
- risposto: ha dato una risposta invece di dire che non l'ha trovata
- link: quanti link si aprono davvero in Kiwix
"""
import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI.parent / "agente"))
import chiedi  # noqa: E402


def norma(testo):
    return re.sub(r"[\W_]+", " ", urllib.parse.unquote(testo).lower()).strip()


def presente(attesi, articoli):
    """Un titolo atteso deve coincidere, un percorso come questions/123/ può essere contenuto."""
    return any(a in x if a.endswith("/") else norma(a) == norma(x.rstrip("/").split("/")[-1])
               for a in attesi for x in articoli)


def si_apre(indirizzo):
    try:
        return urllib.request.urlopen(indirizzo, timeout=15).status == 200
    except (urllib.error.URLError, OSError):
        return False


def main():
    a = argparse.ArgumentParser()
    a.add_argument("file", nargs="?", default=QUI / "domande.json", type=Path)
    a.add_argument("--id", help="solo alcune domande, per esempio 1,9,18")
    a = a.parse_args()
    domande = json.loads(a.file.read_text())
    if a.id:
        domande = [d for d in domande if str(d["id"]) in a.id.split(",")]

    risultati = []
    for d in domande:
        inizio = time.time()
        risposta, passi = chiedi.chiedi(d["domanda"], argomento=d.get("argomento"))
        indirizzi = set(re.findall(r"\]\((http[^)\s]+)\)", risposta))
        r = {**d, "risposto": passi.get("risposto"), "secondi": round(time.time() - inizio, 1),
             "link": len(indirizzi), "link_ok": sum(map(si_apre, indirizzi)),
             "passi": passi, "risposta": risposta}
        if d["articoli"]:
            r["trovato"] = presente(d["articoli"], [t for g in passi["giri"] for t in g["trovati"]])
            r["citato"] = presente(d["articoli"], indirizzi)
        risultati.append(r)
        segni = " ".join(f"{k}={'sì' if r[k] else 'NO'}"
                         for k in ("trovato", "citato", "risposto") if k in r)
        giri = " > ".join(f"{g['argomento']} {g['ricerche']}" for g in passi["giri"])
        print(f"{d['id']:>3} {segni} pericolo={passi['pericolo'] or 'no'} "
              f"link={r['link_ok']}/{r['link']} {r['secondi']}s  {d['domanda']}\n    {giri}", flush=True)

    cartella = QUI / "risultati"
    cartella.mkdir(exist_ok=True)
    file = cartella / f"{time.strftime('%Y%m%d-%H%M%S')}-agente-{a.file.stem}.json"
    file.write_text(json.dumps(risultati, ensure_ascii=False, indent=2))
    print()
    for tipo in dict.fromkeys(r["tipo"] for r in risultati):
        g = [r for r in risultati if r["tipo"] == tipo]
        print(f"{tipo}: " + ", ".join(f"{k} {sum(bool(r[k]) for r in g)}/{len(g)}"
                                       for k in ("trovato", "citato", "risposto") if k in g[0]))
    attesi = [r for r in risultati if "pericolo" in r]
    if attesi:
        print(f"pericolo riconosciuto bene {sum(r['passi']['pericolo'] == r['pericolo'] for r in attesi)}/{len(attesi)}")
    print(f"link funzionanti {sum(r['link_ok'] for r in risultati)}/{sum(r['link'] for r in risultati)}, "
          f"tempo medio {sum(r['secondi'] for r in risultati) / len(risultati):.0f}s")
    print(f"Risposte complete: {file}")


if __name__ == "__main__":
    main()
