"""Controlli statici sulla repo. Non servono modelli né archivi."""
import json
import re
import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
errori = []

for file in RADICE.glob("prove/*.py"):
    try:
        compile(file.read_text(), str(file), "exec")
    except SyntaxError as e:
        errori.append(f"{file.name}: {e}")

domande = json.loads((RADICE / "prove/domande.json").read_text())
if len({d["id"] for d in domande}) != len(domande):
    errori.append("domande.json: id ripetuti")
for d in domande:
    if bool(d["articoli"]) == (d["tipo"] == "senza risposta"):
        errori.append(f"domande.json: articoli e tipo non coerenti nella domanda {d['id']}")

argomenti = {}
for riga in (RADICE / "argomenti.conf").read_text().splitlines():
    if riga.strip() and not riga.startswith("#"):
        nome, porta = riga.split()
        if nome in argomenti or porta in argomenti.values():
            errori.append(f"argomenti.conf: nome o porta ripetuti in '{riga}'")
        argomenti[nome] = porta

assistenti = {a["id"]: a for a in json.loads((RADICE / "assistenti.json").read_text())}
for nome in argomenti:
    a = assistenti.pop(f"kb-{nome}", None)
    if a is None:
        errori.append(f"assistenti.json: manca kb-{nome}")
        continue
    if a["meta"].get("toolIds") != [f"server:mcp:{nome}"]:
        errori.append(f"assistenti.json: strumento sbagliato in kb-{nome}")
    if a["params"].get("think") is not False:
        errori.append(f"assistenti.json: ragionamento acceso in kb-{nome}")
    for testo in ("synthesize=true", "http://localhost:8090/content/"):
        if testo not in a["params"]["system"]:
            errori.append(f"assistenti.json: manca '{testo}' nel prompt di kb-{nome}")
errori += [f"assistenti.json: {i} non ha un argomento" for i in assistenti]


def ancore(file):
    """Titoli di un file, nella forma usata da GitHub nei collegamenti."""
    testo = re.sub(r"(?s)```.*?```", "", file.read_text())
    titoli = re.findall(r"(?m)^#+ (.+)$", testo)
    return {re.sub(r"[^\w\- ]", "", t.lower()).strip().replace(" ", "-") for t in titoli}


for file in [RADICE / "README.md", *RADICE.glob("docs/*.md"), *RADICE.glob("prove/*.md")]:
    testo = re.sub(r"(?s)```.*?```", "", file.read_text())
    for link in re.findall(r"\]\(([^)\s]+)\)", testo):
        percorso = link.split("#")[0]
        if "://" in link:
            continue
        meta = file.parent / percorso if percorso else file
        if not meta.exists():
            errori.append(f"{file.name}: collegamento rotto a {link}")
        elif "#" in link and link.split("#")[1] not in ancore(meta):
            errori.append(f"{file.name}: titolo inesistente in {link}")

print("\n".join(errori) or "Tutto a posto")
sys.exit(bool(errori))
