"""Writes the oscillator schematic for Qucs-S. Usage: python3 make_qucs_osc.py OUTPUT.sch"""
import sys
comp, wires = [], []; V = (17, -26)
def R(n, x, y, v, rot=0, t=(-26, 15)): comp.append(f'<R {n} 1 {x} {y} {t[0]} {t[1]} 0 {rot} "{v}" 1 "26.85" 0 "0.0" 0 "0.0" 0 "26.85" 0 "european" 0>')
def C(n, x, y, v, rot=0, t=(-26, 17)): comp.append(f'<C {n} 1 {x} {y} {t[0]} {t[1]} 0 {rot} "{v}" 1 "" 0 "neutral" 0>')
def L(n, x, y, v, rot=0, t=(-26, 10)): comp.append(f'<L {n} 1 {x} {y} {t[0]} {t[1]} 0 {rot} "{v}" 1 "" 0>')
def G(x, y): comp.append(f"<GND * 1 {x} {y} 0 0 0 0>")
def W(*p, label=""):
    for (a, b), (c, d) in zip(p, p[1:]):
        lab = f'"{label}" {a+10} {b-40} 10 ""' if label else '"" 0 0 0 ""'; label = ""
        if (c, d) < (a, b): a, b, c, d = c, d, a, b
        wires.append(f"<{a} {b} {c} {d} {lab}>")
comp.append('<Vdc Vtune 1 60 360 18 -26 0 1 "1.48 V" 1>'); G(60, 390)
W((60, 330), (60, 300), (90, 300)); R("Rt", 120, 300, "2.2k", 0, (-20, -56)); W((150, 300), (200, 300), (240, 300))
W((200, 300), (200, 330)); comp.append('<SpLib D1 1 200 360 30 -20 0 1 "smv1231.lib" 1 "SMV1231" 1 "auto" 0 "" 0>'); G(200, 390)
C("C1", 270, 300, "5.6 pF", 0, (-20, -60)); W((300, 300), (330, 300)); L("L1", 360, 300, "8.2 nH"); W((390, 300), (420, 300)); R("RL1", 450, 300, "3.09")
W((480, 300), (510, 300)); W((510, 300), (570, 300), label="base")
R("Rb1", 510, 210, "3.6k", 1, V); W((510, 240), (510, 300)); W((510, 60), (510, 180))
comp.append('<SpLib X1 1 600 330 20 20 0 0 "bfp420.lib" 1 "BFP420" 1 "auto" 0 "" 0>')
W((570, 360), (570, 420)); C("C2", 570, 450, "1 pF", 1, (-85, -26)); G(570, 480); W((570, 420), (660, 420)); R("Re", 660, 450, "47", 1, V); G(660, 480)
W((630, 300), (690, 300)); W((690, 270), (690, 300)); L("Lc1", 690, 240, "22 nH", 1, V); W((690, 60), (690, 210)); W((510, 60), (690, 60), (850, 60), (850, 90))
comp.append('<Vpulse Vcc 1 850 120 28 -39 0 1 "2.95 V" 1 "3 V" 1 "0.1 ns" 1 "1 ms" 1 "0.1 ns" 0 "0.1 ns" 0>'); G(850, 150)
W((690, 300), (780, 300)); C("C4", 810, 300, "10 pF"); W((840, 300), (930, 300), label="out"); W((930, 300), (930, 330)); R("RL", 930, 360, "50", 1, V); G(930, 390)
comp.append('<.TR TR1 1 60 540 0 71 0 0 "lin" 1 "0" 1 "20 ns" 1 "10001" 1 "Trapezoidal" 0 "2" 0 "1 ns" 0 "1e-16" 0 "150" 0 "0.001" 0 "1 pA" 0 "1 uV" 0 "26.85" 0 "1e-3" 0 "1e-6" 0 "1" 0 "CroutLU" 0 "no" 0 "yes" 0 "0" 0>')
comp.append('<.FFT FFT1 1 300 540 0 75 0 0 "100 GHz" 1 "5 MHz" 1 "hanning" 1 "2" 0>')
comp.append('<NutmegEq NutmegEq1 1 520 560 -27 16 0 0 "fft" 1 "spectrum_dBm=db(v(out))+10" 1>')
comp.append('<SpiceOptions SpiceOptions1 1 760 560 -32 15 0 0 "" 0 "reltol=1e-4" 1>')
N = "\n"
rect = lambda x, y, w, h, tr, xs, ys, xl, yl: f'  <Rect {x} {y} {w} {h} 3 #c0c0c0 1 00 0 {xs} 0 {ys} 1 -1 0.5 1 315 0 225 1 0 0 "{xl}" "{yl}" "">\n\t<"ngspice/{tr}" #0000ff 0 3 0 0 0>\n  </Rect>'
name = "oscillator"
open(sys.argv[1], "w", newline="\n").write(f"""<Qucs Schematic 24.1.0>
<Properties>
  <View=-20,-40,1240,1110,1,0,0>
  <Grid=10,10,1>
  <DataSet={name}.dat>
  <DataDisplay={name}.dpl>
  <OpenDisplay=0>
  <Script={name}.m>
  <RunScript=0>
  <showFrame=0>
  <FrameText0=Title>
  <FrameText1=Drawn By:>
  <FrameText2=Date:>
  <FrameText3=Revision:>
</Properties>
<Symbol>
</Symbol>
<Components>
{N.join("  " + c for c in comp)}
</Components>
<Wires>
{N.join("  " + w for w in wires)}
</Wires>
<Diagrams>
{rect(60, 1030, 460, 280, "tran.v(out)", "0 2e-09 2e-08", "-1.5 0.5 1.5", "Time (s)", "Output (V)")}
{rect(620, 1030, 460, 280, "ac.spectrum_dbm", "0 1e+09 8e+09", "-60 10 20", "Frequency (Hz)", "Output (dBm)")}
</Diagrams>
<Paintings>
  <Text 60 0 14 #000000 0 "2.4 GHz VCO, BFP420 and SMV1231">
</Paintings>
""")
