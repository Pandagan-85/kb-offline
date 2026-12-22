#!/usr/bin/env bash
# Avvia openzim-mcp per un solo argomento. Lo usa openzim-mcp@.service.
set -euo pipefail

nome="${1:?Uso: argomento.sh NOME}"
conf="$(dirname "$(readlink -f "$0")")/../argomenti.conf"
porta="$(awk -v n="$nome" '$1 == n {print $2}' "$conf")"

if [ -z "$porta" ]; then
  echo "Argomento sconosciuto: $nome (vedi argomenti.conf)" >&2
  exit 2
fi

exec "$HOME/.local/bin/openzim-mcp" --transport http --host 127.0.0.1 \
  --port "$porta" --mode simple "${ZIM_DIR:?}/$nome"
