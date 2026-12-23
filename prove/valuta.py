#!/usr/bin/env python3
"""Fa le domande di prova al modello, che cerca negli archivi, e misura l'esito.

Uso: python3 prove/valuta.py [--modello qwen3.5:9b] [--id 1,9,18] [--argomento salute]

Il controllo automatico guarda solo le fonti:
- cercato: il modello ha usato lo strumento
- trovato: l'articolo atteso compare nei risultati della ricerca
- citato: l'articolo è stato trovato e il suo titolo compare in un link o in una riga
  dedicata alle fonti, non solo nel testo
Se la risposta è giusta va letto a mano nel file dei risultati.
"""
import argparse
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

QUI = Path(__file__).resolve().parent
OLLAMA = "http://127.0.0.1:11434/api/chat"
MAX_GIRI = 6


def invia(url, dati, intestazioni=None):
    richiesta = urllib.request.Request(
        url, json.dumps(dati).encode(),
        {"Content-Type": "application/json", **(intestazioni or {})})
    with urllib.request.urlopen(richiesta, timeout=180) as r:
        return r.headers, r.read().decode()


def porta(argomento):
    for riga in (QUI.parent / "argomenti.conf").read_text().splitlines():
        if riga.split()[:1] == [argomento]:
            return riga.split()[1]
    raise SystemExit(f"Argomento sconosciuto: {argomento}")


class Archivi:
    def __init__(self, argomento):
        self.url = f"http://127.0.0.1:{porta(argomento)}/mcp"
        assistenti = json.loads((QUI.parent / "assistenti.json").read_text())
        self.prompt = next(x["params"]["system"] for x in assistenti
                           if x["id"] == f"kb-{argomento}")
        self.prefisso = f"{argomento}_"  # come fa Open WebUI
        self.sessione = None
        self.chiama("initialize", {
            "protocolVersion": "2025-06-18", "capabilities": {},
            "clientInfo": {"name": "kb-prove", "version": "1"}})
        self.chiama("notifications/initialized", {}, risposta=False)
        elenco = self.chiama("tools/list", {})["result"]["tools"]
        self.strumenti = [{"type": "function", "function": {
            "name": f"{argomento}_{t['name']}", "description": t.get("description", ""),
            "parameters": t["inputSchema"]}} for t in elenco]

    def chiama(self, metodo, parametri, risposta=True):
        dati = {"jsonrpc": "2.0", "method": metodo, "params": parametri}
        if risposta:
            dati["id"] = 1
        extra = {"Accept": "application/json, text/event-stream"}
        if self.sessione:
            extra["Mcp-Session-Id"] = self.sessione
        intestazioni, testo = invia(self.url, dati, extra)
        self.sessione = intestazioni.get("Mcp-Session-Id") or self.sessione
        for riga in testo.splitlines():
            if riga.startswith("data:") and '"id"' in riga:
                return json.loads(riga[5:])
        return json.loads(testo) if testo.startswith("{") else None

    def cerca(self, nome, argomenti):
        r = self.chiama("tools/call", {
            "name": nome.removeprefix(self.prefisso), "arguments": argomenti})
        pezzi = (r.get("result") or {}).get("content", [])
        return "".join(p.get("text", "") for p in pezzi) or json.dumps(r)


def norma(testo):
    return re.sub(r"[\W_]+", " ", testo.lower()).strip()


def contiene(testo, titoli):
    return any(norma(t) in norma(testo) for t in titoli)


def fonti(risposta):
    """Testo e indirizzo dei link, più le righe che iniziano con "Fonte", "Fonti" o "Articolo"."""
    link = re.findall(r"\[([^\]]+)\]\(([^)\s]+)", risposta)
    righe = re.findall(r"(?mi)^\W*(?:font[ei]|articol[oi])\b.*(?:\n\s*(?:[-*]|\d+\.).*)*", risposta)
    return "\n".join([f"{t} {urllib.parse.unquote(u)}" for t, u in link] + righe)


def titoli_trovati(testo):
    """Titoli degli articoli nei risultati, nei vari formati di openzim-mcp."""
    titoli = re.findall(r"\[cite: [^/\]]+/([^#\]]+)", testo)
    titoli += re.findall(r"(?m)^- \*\*.*?\*\* — `([^`]+)`", testo)
    titoli += re.findall(r"(?m)^\W*Path\W+(.+)$", testo)
    titoli += re.findall(r"(?m)^# (.+)$", testo)
    return {norma(t) for t in titoli}


def rispondi(modello, archivi, domanda):
    messaggi = [{"role": "system", "content": archivi.prompt},
                {"role": "user", "content": domanda}]
    ricerche = []
    for _ in range(MAX_GIRI):
        _, testo = invia(OLLAMA, {
            "model": modello, "messages": messaggi, "tools": archivi.strumenti,
            "stream": False, "think": False, "options": {"temperature": 0, "seed": 1}})
        messaggio = json.loads(testo)["message"]
        messaggi.append(messaggio)
        if not messaggio.get("tool_calls"):
            return messaggio["content"], ricerche
        for c in messaggio["tool_calls"]:
            f = c["function"]
            esito = archivi.cerca(f["name"], f["arguments"])
            ricerche.append({"argomenti": f["arguments"], "esito": esito})
            messaggi.append({"role": "tool", "tool_name": f["name"], "content": esito})
    return "(nessuna risposta entro il numero massimo di ricerche)", ricerche


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--modello", default="qwen3.5:9b")
    a.add_argument("--id", help="solo alcune domande, per esempio 1,9,18")
    a.add_argument("--argomento", default="salute", help="nome in argomenti.conf")
    a = a.parse_args()
    domande = json.loads((QUI / "domande.json").read_text())
    if a.id:
        scelte = {int(x) for x in a.id.split(",")}
        domande = [d for d in domande if d["id"] in scelte]

    archivi, risultati = Archivi(a.argomento), []
    for d in domande:
        inizio = time.time()
        risposta, ricerche = rispondi(a.modello, archivi, d["domanda"])
        r = {**d, "cercato": bool(ricerche), "secondi": round(time.time() - inizio, 1),
             "risposta": risposta, "ricerche": ricerche}
        if d["articoli"]:
            titoli = titoli_trovati("\n".join(x["esito"] for x in ricerche))
            r["trovato"] = any(norma(t) in titoli for t in d["articoli"])
            r["citato"] = r["trovato"] and contiene(fonti(risposta), d["articoli"])
        risultati.append(r)
        segni = " ".join(f"{k}={'sì' if r[k] else 'NO'}" for k in ("cercato", "trovato", "citato") if k in r)
        print(f"{d['id']:>2} {d['tipo']:<14} {segni} {r['secondi']}s  {d['domanda']}", flush=True)

    cartella = QUI / "risultati"
    cartella.mkdir(exist_ok=True)
    file = cartella / f"{time.strftime('%Y%m%d-%H%M%S')}-{a.modello.replace(':', '-')}.json"
    file.write_text(json.dumps(risultati, ensure_ascii=False, indent=2))
    print()
    for tipo in dict.fromkeys(r["tipo"] for r in risultati):
        g = [r for r in risultati if r["tipo"] == tipo]
        voci = [k for k in ("cercato", "trovato", "citato") if k in g[0]]
        print(f"{tipo}: " + ", ".join(f"{k} {sum(r[k] for r in g)}/{len(g)}" for k in voci))
    print(f"Risposte complete: {file}")


if __name__ == "__main__":
    main()
