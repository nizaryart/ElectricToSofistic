"""Writes the PLL loop (averaged model, real loop filter) for Qucs-S. 1 V stands for 1 MHz above 2.4 GHz. Usage: python3 make_qucs_pll.py OUTPUT.sch"""
import sys, os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../filter/make_qucs_vcf.py"); src = open(F).read()
exec(src.split("# --- ladder")[0]); comp.clear(); wires.clear(); text.clear()
def S(kind, n, x, y, v, t): comp.append(f'<{kind} {n} 1 {x} {y} {t[0]} {t[1]} 0 0 "{v}" 1 "0" 0>')
B(60, 60, "PLL: ADF4153 + LOOP FILTER + VCO.   1 V = 1 MHz above 2.4 GHz")
B(40, 180, "NOTE"); text.append((40, 205, 10, "A3 to A4: 0.901 to 1.802"))
comp.append('<S4Q_V Vnote 1 60 330 18 -6 0 1 "DC 0.9011 AC 1 PULSE(0.9011 1.8022 20u 0.1u 0.1u 1 2)" 0 "" 0 "" 0 "" 0 "" 0>'); G(60, 360); W((60, 300), (60, 270), (190, 270), (220, 270), label="fcmd", at=(80, 235))
B(260, 110, "DIVIDER /600 + PHASE DETECTOR"); text.append((260, 135, 10, "frequency error adds up into a phase error (V = turns)"))
S("VCCS", "Gerr", 250, 300, "1.6667 mS", (-30, 40)); W((180, 330), (220, 330), label="fout", at=(170, 335)); W((280, 270), (310, 270)); G(310, 270)
W((280, 330), (380, 330), (470, 330), label="perr", at=(400, 295)); C("Cint", 380, 360, "1 uF", 1); G(380, 390)
B(480, 200, "CHARGE PUMP, 0.625 mA"); S("VCCS", "Gcp", 500, 360, "0.625 mS", (-30, 40)); W((450, 390), (470, 390)); G(450, 390); W((530, 330), (560, 330)); G(560, 330)
W((530, 390), (620, 390), (730, 390), (790, 390), label="cp", at=(570, 355)); B(620, 280, "LOOP FILTER")
C("C1", 620, 420, "1.5 nF", 1); G(620, 450); R("R2", 730, 420, "1.2k", 1); W((730, 450), (730, 470)); C("C2", 730, 500, "22 nF", 1); G(730, 530); R("R3", 820, 390, "1.2k", 0, (-20, -56)); W((850, 390), (900, 390), (980, 390), label="vtune", at=(905, 355)); C("C3", 900, 420, "470 pF", 1); G(900, 450)
B(980, 280, "VCO, 102.6 MHz per volt"); S("VCVS", "Evco", 1010, 420, "102.6", (-30, 40)); W((960, 450), (980, 450)); G(960, 450); W((1040, 450), (1060, 450)); G(1060, 450); W((1040, 390), (1100, 390), (1140, 390), label="fout", at=(1110, 355)); R("Rl", 1100, 420, "1k", 1); G(1100, 450)
comp.append('<.AC AC1 1 60 620 0 43 0 0 "log" 1 "100 Hz" 1 "1 MHz" 1 "401" 1 "no" 0>')
comp.append('<.TR TR1 1 260 620 0 71 0 0 "lin" 1 "0" 1 "300 us" 1 "3001" 1 "Trapezoidal" 0 "2" 0 "1 ns" 0 "1e-16" 0 "150" 0 "0.001" 0 "1 pA" 0 "1 uV" 0 "26.85" 0 "1e-3" 0 "1e-6" 0 "1" 0 "CroutLU" 0 "no" 0 "yes" 0 "0" 0>')
comp.append('<NutmegEq NutmegEq1 1 60 820 -27 16 0 0 "ac" 1 "loop_dB=db(v(fout)/(v(fcmd)-v(fout)))" 1 "loop_phase=180/pi*cph(v(fout)/(v(fcmd)-v(fout)))" 1 "closed_dB=db(v(fout))" 1>')
nl = "\n"
def rect(x, y, w, h, tr, log, xs, ys, xl, yl): return f'  <Rect {x} {y} {w} {h} 3 #c0c0c0 1 {log} 0 {xs} 0 {ys} 1 -1 0.5 1 315 0 225 1 0 0 "{xl}" "{yl}" "">\n'+"".join(f'\t<"ngspice/{t}" {c} 0 3 0 0 0>\n' for t, c in tr)+"  </Rect>"
plots = [rect(560, 940, 460, 340, [("ac.loop_db", "#0000ff"), ("ac.closed_db", "#ff0000")], "10", "100 1 1e+06", "-80 20 80", "Frequency (Hz)", "Open loop, blue. Closed loop, red (dB)"),
         rect(1150, 940, 460, 340, [("tran.v(fout)", "#0000ff")], "00", "0 5e-05 0.0003", "0.8 0.2 2.2", "Time (s)", "Offset from 2.4 GHz (MHz)"), rect(1290, 460, 400, 300, [("ac.loop_phase", "#0000ff")], "10", "100 1 1e+06", "-270 30 -90", "Frequency (Hz)", "Loop phase (degrees)")]
exec("out = open(sys.argv[1], 'w', newline=chr(10))\nout.write(" + src.split("newline=\"\\n\").write(")[1].rstrip()[:-1].replace("diode_ladder", "pll").replace("2160,1200", "1760,1010") + ")\nout.close()")
