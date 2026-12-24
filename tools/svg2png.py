"""Turns the schemdraw SVG schematics into PNG. Run: uv run --no-project --with cairosvg tools/svg2png.py"""
import cairosvg, os
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures")
for n in ("2_oscillator", "3_amplifier"): cairosvg.svg2png(url=f"{d}/{n}.svg", write_to=f"{d}/{n}.png", output_width=1400, background_color="white")
