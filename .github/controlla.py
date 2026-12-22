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

for file in [RADICE / "README.md", *RADICE.glob("docs/*.md"), *RADICE.glob("prove/*.md")]:
    testo = re.sub(r"(?s)```.*?```", "", file.read_text())
    for link in re.findall(r"\]\(([^)\s]+)\)", testo):
        percorso = link.split("#")[0]
        if percorso and "://" not in link and not (file.parent / percorso).exists():
            errori.append(f"{file.name}: collegamento rotto a {link}")

print("\n".join(errori) or "Tutto a posto")
sys.exit(bool(errori))
