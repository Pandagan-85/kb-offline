#!/usr/bin/env bash
# Avvia e ferma la knowledge base a richiesta: kb.sh start | stop | status
set -euo pipefail

cd "$(dirname "$(readlink -f "$0")")/.."

container_attivo() {
  [ "$(podman inspect --format '{{.State.Running}}' "$1" 2>/dev/null)" = "true" ]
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
  controlla_porta 8000 "openzim-mcp" systemctl --user is-active --quiet openzim-mcp

  systemctl is-active --quiet ollama || systemctl start ollama
  systemctl --user start openzim-mcp
  podman-compose up -d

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
  podman-compose stop
  systemctl --user stop openzim-mcp
  if systemctl is-active --quiet ollama; then
    systemctl stop ollama
  fi
}

case "${1:-}" in
  start) avvia ;;
  stop) ferma ;;
  status) bash scripts/check.sh ;;
  *)
    echo "Uso: $0 start | stop | status" >&2
    exit 2
    ;;
esac
