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

# Un servizio per argomento. readyz controlla anche che la cartella sia leggibile
while read -r nome porta; do
  case "$nome" in ""|"#"*) continue ;; esac
  if systemctl --user is-active --quiet "openzim-mcp@$nome"; then
    check_http "Argomento $nome" "http://127.0.0.1:$porta/readyz"
  elif systemctl --user is-failed --quiet "openzim-mcp@$nome"; then
    echo "ERRORE  Argomento $nome (journalctl --user -u openzim-mcp@$nome)"
    failed=1
  else
    echo "spento  Argomento $nome"
  fi
done < "$(dirname "$(readlink -f "$0")")/../argomenti.conf"

exit "$failed"
