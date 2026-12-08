#!/usr/bin/env bash
# Gør  phonedeck  til en kommando, der virker fra alle mapper (et link i ~/.local/bin).
#   ./scripts/install-command.sh            installér
#   ./scripts/install-command.sh --remove   fjern igen
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)/phonedeck"
DEST="$HOME/.local/bin/phonedeck"

if [ "${1:-}" = "--remove" ]; then
  rm -f "$DEST" && echo "Fjernet $DEST"
  exit 0
fi

mkdir -p "$HOME/.local/bin"
chmod +x "$SRC"
ln -sf "$SRC" "$DEST"
echo "Installeret: $DEST -> $SRC"
case ":$PATH:" in
  *":$HOME/.local/bin:"*) echo "Skriv nu bare:  phonedeck" ;;
  *) echo "Bemærk: ~/.local/bin er ikke i din PATH – log ud og ind, eller tilføj den i ~/.profile." ;;
esac
