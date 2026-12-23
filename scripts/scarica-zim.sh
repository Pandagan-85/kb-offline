#!/usr/bin/env bash
# Scarica uno ZIM, controlla lo spazio e verifica lo SHA-256.
# Se si interrompe, rilanciare lo stesso comando: riprende da dove era.
# Se è lento, si può scegliere un altro server ufficiale con MIRROR=https://...
# (elenco: aggiungere .mirrorlist al link). L'impronta arriva sempre da Kiwix.
set -euo pipefail

cd "$(dirname "$(readlink -f "$0")")/.."

url="${1:-}"
case "$url" in
  https://download.kiwix.org/zim/*.zim) ;;
  *)
    echo "Uso: $0 https://download.kiwix.org/zim/CARTELLA/FILE.zim" >&2
    exit 2
    ;;
esac

if [ -z "${ZIM_DIR:-}" ]; then
  # shellcheck disable=SC1091
  source .env
fi
# Secondo parametro facoltativo: la sottocartella dell'argomento
if [ -n "${2:-}" ]; then
  if ! grep -q "^$2 " "$(dirname "$(readlink -f "$0")")/../argomenti.conf"; then
    echo "Argomento sconosciuto: $2 (vedi argomenti.conf)" >&2
    exit 2
  fi
  ZIM_DIR="$ZIM_DIR/$2"
fi
mkdir -p "$ZIM_DIR"

file="$(basename "$url")"
origine="${MIRROR:-https://download.kiwix.org/zim}/${url#https://download.kiwix.org/zim/}"
finale="$ZIM_DIR/$file"
# Kiwix carica *.zim: il nome cambia solo a download verificato
parziale="$finale.part"

if [ -e "$finale" ]; then
  echo "Già presente: $finale"
  exit 0
fi

atteso="$(curl -fsSL --max-time 30 "$url.sha256" | cut -d' ' -f1)"
totale="$(curl -fsSLI --max-time 30 "$url" | tr -d '\r' | awk 'tolower($1)=="content-length:" {n=$2} END {print n+0}')"
scaricato=0
[ -e "$parziale" ] && scaricato="$(stat -c %s "$parziale")"
libero="$(df --output=avail -B1 "$ZIM_DIR" | tail -1)"

# Lascia almeno 5 GB liberi sul disco
if [ $((totale - scaricato + 5000000000)) -gt "$libero" ]; then
  echo "Spazio insufficiente in $ZIM_DIR per $file" >&2
  exit 1
fi

# Se il file è già completo passa subito alla verifica
if [ "$totale" -eq 0 ] || [ "$scaricato" -lt "$totale" ]; then
  # Se la connessione resta ferma per 30 secondi, riprende da dove era.
  # Si arrende solo dopo 20 tentativi di fila senza scaricare nulla.
  a_vuoto=0
  until curl -fL --connect-timeout 20 --speed-limit 1000 --speed-time 30 \
    -C - -o "$parziale" "$origine"; do
    prima="$scaricato"
    scaricato=0
    [ -e "$parziale" ] && scaricato="$(stat -c %s "$parziale")"
    if [ "$scaricato" -gt "$prima" ]; then
      a_vuoto=0
    else
      a_vuoto=$((a_vuoto + 1))
    fi
    if [ "$a_vuoto" -ge 20 ]; then
      echo "Download non riuscito. Rilanciare lo stesso comando per riprendere." >&2
      exit 1
    fi
    echo "Interrotto, riprendo..." >&2
    sleep "${ATTESA:-5}"
  done
fi

echo "Verifico lo SHA-256..."
if [ "$(sha256sum "$parziale" | cut -d' ' -f1)" != "$atteso" ]; then
  echo "SHA-256 diverso da quello atteso. File lasciato in $parziale" >&2
  exit 1
fi
mv -n "$parziale" "$finale"
echo "Pronto: $finale"
