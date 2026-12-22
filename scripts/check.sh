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

check_http "Kiwix" "http://127.0.0.1:8080/"
check_http "Open WebUI" "http://127.0.0.1:3000/"
check_http "Ollama" "http://127.0.0.1:11434/api/tags"

if systemctl --user is-active --quiet openzim-mcp; then
  echo "OK      openzim-mcp"
else
  echo "ERRORE  openzim-mcp (journalctl --user -u openzim-mcp)"
  failed=1
fi

exit "$failed"
