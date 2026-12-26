#!/bin/zsh
# Draws the 36 Devanagari masters again from the code in sources/devanagari/drawing. Only needed after changing that code.
# It OVERWRITES the UFO files, so changes made in them by hand in a font editor are lost.
#   ./draw-devanagari.sh         draws the upright and the italic masters, about five minutes in all
#   ./draw-devanagari.sh signs   after ./build.sh: measures the room between Hindi words and brackets, quotes and stops again. Then build once more
set -e
cd "$(dirname "$0")"
export PATH="${VENV:-$PWD/.venv}/bin:$PATH" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1
D=sources/devanagari
if [ "$1" = signs ]; then
  python $D/drawing/signs.py "fonts/variable/Vikarna[opsz,wght].ttf" $D/signs.fea
  python $D/drawing/signs.py "fonts/variable/Vikarna-Italic[opsz,wght].ttf" $D/signs-italic.fea
else
  python $D/drawing/draw.py
  ITAL=1 python $D/drawing/draw.py
fi
