#!/usr/bin/env bash
# Controlla che i servizi locali rispondano. Non modifica nulla.
set -u

failed=0

check_http() {
  if curl -fsS -o /dev/null --max-time 10 "$2"; then
    echo "OK      $1"
  else
    echo "ERRORE  $1 ($2)"
    failed=1
  fi
}

check_http "Kiwix" "http://127.0.0.1:8090/"
check_http "Open WebUI" "http://127.0.0.1:3001/health"
check_http "Ollama" "http://127.0.0.1:11434/api/tags"
# readyz controlla anche che la cartella degli ZIM sia leggibile
check_http "openzim-mcp" "http://127.0.0.1:8000/readyz"

exit "$failed"
