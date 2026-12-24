#!/bin/bash
# Simulates a schematic of the Qucs-S project and renders it to a cropped PNG.
# Usage: tools/qucs_run.sh NAME [OUTPUT.png]     e.g. tools/qucs_run.sh diode_ladder figures/10_diode_ladder.png
O=${2:+$(realpath "$2")}; cd /mnt/c/Users/pc/QucsWorkspace/Synth_prj || exit 1; Q="/mnt/c/Program Files/Qucs-S/bin/qucs-s.exe"; W=$(mktemp -d)
"$Q" -n --ngspice --run -i "$1.sch" -o "$1.dat.ngspice" > "$W/log" 2>&1; ls -la "$1.dat.ngspice" || tail -8 "$W/log"
[ -n "$O" ] && { "$Q" -p -i "$1.sch" -o _p.svg >/dev/null 2>&1; mv _p.svg "$W/p.svg"; uv run --no-project --with cairosvg --with pillow python - "$W" "$O" <<'P'
import sys, cairosvg; from PIL import Image, ImageChops
w, o = sys.argv[1:]; cairosvg.svg2png(url=w+"/p.svg", write_to=w+"/p.png", output_width=3600, background_color="white")
a = Image.open(w+"/p.png").convert("RGB"); b = ImageChops.difference(a, Image.new("RGB", a.size, "white")).getbbox(); a.crop((max(b[0]-30, 0), max(b[1]-30, 0), b[2]+30, b[3]+30)).save(o)
P
}; rm -rf "$W"
