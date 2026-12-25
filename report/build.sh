#!/bin/bash
# Builds the PDF report. "bash report/build.sh figures" exports the Qucs-S schematics and redraws the figures first.
cd "$(dirname "$0")" || exit 1; R=$PWD
if [ "$1" = figures ]; then
  mkdir -p svg; cd /mnt/c/Users/pc/QucsWorkspace/Synth_prj || exit 1
  for n in full_chain amplifier_lignes diode_ladder envelope pll vca; do "/mnt/c/Program Files/Qucs-S/bin/qucs-s.exe" -p -i $n.sch -o _p.svg >/dev/null 2>&1; mv _p.svg "$R/svg/$n.raw.svg"; done; cd "$R"
  uv run --no-project --with numpy --with scipy --with matplotlib --with scikit-rf --with schemdraw python figures.py || exit 1; uv run --no-project --with numpy --with matplotlib --with scikit-rf python figures_parcours.py || exit 1; uv run --no-project --with matplotlib --with pillow python figure_vue.py || exit 1; uv run --no-project --with matplotlib python ../pad/draw_arch.py fr; uv run --no-project --with numpy --with shapely python couverture.py || exit 1; rm -f svg/*.raw.svg
fi
uv run --no-project --with typst python -c "
import typst; typst.compile('rapport.typ', output='Rapport_Synthetiseur_2.4GHz.pdf', font_paths=['fonts'])" && ls -la Rapport_Synthetiseur_2.4GHz.pdf
