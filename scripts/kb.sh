#!/usr/bin/env bash
# Avvia e ferma la knowledge base a richiesta.
#   kb.sh start                  tutti gli argomenti che hanno archivi
#   kb.sh start salute cucina    solo questi, gli altri si spengono
#   kb.sh stop | status
set -euo pipefail

cd "$(dirname "$(readlink -f "$0")")/.."

container_attivo() {
  [ "$(podman inspect --format '{{.State.Running}}' "$1" 2>/dev/null)" = "true" ]
}

# Righe "nome porta" di argomenti.conf, senza commenti
argomenti() {
  grep -vE '^[[:space:]]*(#|$)' argomenti.conf
}

ha_archivi() {
  [ -n "$(find "$ZIM_DIR/$1" -name '*.zim' -print -quit 2>/dev/null)" ]
}

# Si ferma se la porta è usata da un programma estraneo. Non chiude nulla.
controlla_porta() {
  local porta="$1" nome="$2"
  shift 2
  if "$@"; then
    return 0
  fi
  if [ -n "$(ss -ltnH "sport = :$porta")" ]; then
    echo "La porta $porta ($nome) è già usata da un altro programma." >&2
    echo "Per vedere quale: ss -ltnp 'sport = :$porta' e podman ps" >&2
    return 1
  fi
}

avvia() {
  controlla_porta 8090 "Kiwix" container_attivo kb-kiwix
  controlla_porta 3001 "Open WebUI" container_attivo kb-webui
  controlla_porta 11434 "Ollama" systemctl is-active --quiet ollama

  if [ -z "${ZIM_DIR:-}" ]; then
    # shellcheck disable=SC1091
    source .env
  fi

  local nome porta accesi=""
  for nome in "$@"; do
    if ! grep -q "^$nome " argomenti.conf; then
      echo "Argomento sconosciuto: $nome. Disponibili:" "$(argomenti | cut -d' ' -f1 | xargs)" >&2
      return 2
    fi
    if ! ha_archivi "$nome"; then
      echo "Nessun archivio in $ZIM_DIR/$nome" >&2
      return 1
    fi
  done
  while read -r nome porta; do
    if { [ "$#" -eq 0 ] && ha_archivi "$nome"; } || [[ " $* " == *" $nome "* ]]; then
      controlla_porta "$porta" "$nome" systemctl --user is-active --quiet "openzim-mcp@$nome"
      accesi="$accesi $nome"
    fi
  done < <(argomenti)

  systemctl is-active --quiet ollama || systemctl start ollama
  while read -r nome porta; do
    if [[ " $accesi " == *" $nome "* ]]; then
      systemctl --user start "openzim-mcp@$nome"
    else
      systemctl --user stop "openzim-mcp@$nome"
    fi
  done < <(argomenti)
  podman-compose up -d
  # Kiwix legge l'elenco degli archivi solo all'avvio
  podman restart kb-kiwix >/dev/null

  echo "Attendo i servizi, il primo avvio può richiedere qualche minuto..."
  for _ in $(seq 1 90); do
    if bash scripts/check.sh >/dev/null 2>&1; then
      break
    fi
    sleep 2
  done
  bash scripts/check.sh
}

ferma() {
  # Un errore non deve lasciare accesi gli altri servizi
  local errori=""
  podman-compose stop || errori="$errori container"
  systemctl --user stop 'openzim-mcp@*' || errori="$errori openzim-mcp"
  if systemctl is-active --quiet ollama; then
    systemctl stop ollama || errori="$errori ollama"
  fi
  if [ -n "$errori" ]; then
    echo "Non si sono fermati:$errori" >&2
    return 1
  fi
}

case "${1:-}" in
  start) shift; avvia "$@" ;;
  stop) ferma ;;
  status) bash scripts/check.sh ;;
  *)
    echo "Uso: $0 start [argomento...] | stop | status" >&2
    exit 2
    ;;
esac
