#!/bin/zsh
# Builds every font of both families from the editable sources in sources/ (UFO masters and designspaces).
# Run from anywhere: ./build.sh   It needs the tools in requirements.txt, in .venv or in the folder named by VENV.
set -e
cd "$(dirname "$0")"
export PATH="${VENV:-$PWD/.venv}/bin:$PATH" PYTHONDONTWRITEBYTECODE=1
export SOURCE_DATE_EPOCH=1797984000          # a fixed date inside the fonts, so two builds give the same bytes
rm -rf fonts
(cd sources && gftools builder config.yaml && rm -rf instance_ufos build.ninja .ninja_log)
DISPLAY_DIR=fonts/ttf python tools/display.py
python tools/devanagari/build.py          # Hindi for Vikarna Title and all fixed fonts, then the web fonts
