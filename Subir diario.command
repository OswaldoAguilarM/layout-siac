#!/bin/zsh
cd "$(dirname "$0")"
git pull --rebase -q 2>/dev/null
python3 subir_diario.py
echo
read "?Listo. Presiona Enter para cerrar."
