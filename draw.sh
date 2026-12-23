#!/bin/zsh
# Draws the UFO masters again from the geometry in sources/*.py. Only needed after changing that code.
# It OVERWRITES the UFO files, so changes made in them by hand in a font editor are lost.
set -e
cd "$(dirname "$0")"
export PATH="${VENV:-$PWD/.venv}/bin:$PATH" PYTHONDONTWRITEBYTECODE=1
for c in 0 1; do for i in 0 1; do CUT=$c ITAL=$i python tools/check.py & done; done; wait
python sources/build_ufo.py & a=$!
ITAL=1 python sources/build_ufo.py & b=$!
wait $a; wait $b
