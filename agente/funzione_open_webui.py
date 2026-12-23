"""
title: Chiedi a tutto
author: kb-offline
description: Sceglie da solo l'argomento, cerca negli archivi locali e cita le fonti.
version: 1
"""
# Collega Open WebUI ad agente/chiedi.py, montato in /kb da compose.yml.
# Qui non c'è logica: per cambiare il comportamento si modifica chiedi.py e si
# riavvia Open WebUI, senza importare di nuovo questa funzione.
import asyncio
import re
import sys

sys.path.insert(0, "/kb/agente")
import chiedi  # noqa: E402


def testo(messaggio):
    contenuto = messaggio.get("content") or ""
    if isinstance(contenuto, list):
        contenuto = " ".join(p.get("text", "") for p in contenuto if p.get("type") == "text")
    return contenuto.strip()


class Pipe:
    async def pipe(self, body, __event_emitter__=None, __task__=None):
        # Gli assistenti per argomento lo indicano nel prompt: "argomento: salute"
        istruzioni = " ".join(testo(m) for m in body["messages"] if m["role"] == "system")
        trovato = re.search(r"argomento: (\w+)", istruzioni)
        argomento = trovato[1] if trovato else None
        domande = [testo(m) for m in body["messages"] if m["role"] == "user"]
        if __task__:  # titolo della chat, etichette, domande suggerite
            return await asyncio.to_thread(chiedi.modello, "", domande[-1])

        ciclo = asyncio.get_running_loop()

        async def stato(descrizione, finito=False):
            if __event_emitter__:
                await __event_emitter__(
                    {"type": "status", "data": {"description": descrizione, "done": finito}})

        def avvisa(descrizione):
            asyncio.run_coroutine_threadsafe(stato(descrizione), ciclo)

        def lavora():
            if chiedi.pericolo(domande[-1]):
                return chiedi.chiedi(domande[-1], avvisa, argomento)[0]
            return chiedi.chiedi(chiedi.completa(domande), avvisa, argomento)[0]

        try:
            risposta = await asyncio.to_thread(lavora)
        except OSError as errore:
            risposta = f"Un servizio non risponde ({errore}). Controllare con `scripts/kb.sh status`."
        await stato("Fatto", True)
        return risposta
