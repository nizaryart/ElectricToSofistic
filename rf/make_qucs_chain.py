"""Writes the full chain (oscillator + pad + amplifier) for Qucs-S. Usage: python3 make_qucs_chain.py OUTPUT.sch"""
import sys
comp, wires = [], []; V = (17, -26); UP = (-20, -60)
def R(n, x, y, v, rot=0, t=(-26, 15)): comp.append(f'<R {n} 1 {x} {y} {t[0]} {t[1]} 0 {rot} "{v}" 1 "26.85" 0 "0.0" 0 "0.0" 0 "26.85" 0 "european" 0>')
def C(n, x, y, v, rot=0, t=(-26, 17)): comp.append(f'<C {n} 1 {x} {y} {t[0]} {t[1]} 0 {rot} "{v}" 1 "" 0 "neutral" 0>')
def L(n, x, y, v, rot=0, t=(-26, 10)): comp.append(f'<L {n} 1 {x} {y} {t[0]} {t[1]} 0 {rot} "{v}" 1 "" 0>')
def G(x, y): comp.append(f"<GND * 1 {x} {y} 0 0 0 0>")
def W(*p, label=""):
    for (a, b), (c, d) in zip(p, p[1:]):
        lab = f'"{label}" {a+10} {b-40} 10 ""' if label else '"" 0 0 0 ""'; label = ""
        if (c, d) < (a, b): a, b, c, d = c, d, a, b
        wires.append(f"<{a} {b} {c} {d} {lab}>")
lib = lambda n, x, y, f, m, rot, t: comp.append(f'<SpLib {n} 1 {x} {y} {t[0]} {t[1]} 0 {rot} "{f}" 1 "{m}" 1 "auto" 0 "" 0>')
H = 300
# oscillator
comp.append('<Vdc Vtune 1 60 360 18 -26 0 1 "1.51 V" 1>'); G(60, 390)
W((60, 330), (60, H), (90, H)); R("Rt", 120, H, "2.2k", 0, (-20, -56)); W((150, H), (200, H), (240, H))
W((200, H), (200, 330)); lib("D1", 200, 360, "smv1231.lib", "SMV1231", 1, (30, -20)); G(200, 390)
C("C1", 270, H, "5.6 pF", 0, UP); W((300, H), (330, H)); L("L1", 360, H, "8.2 nH"); W((390, H), (420, H)); R("RL1", 450, H, "3.09")
W((480, H), (510, H), (570, H)); R("Rb1", 510, 210, "3.6k", 1, V); W((510, 240), (510, H)); W((510, 60), (510, 180))
lib("X1", 600, 330, "bfp420.lib", "BFP420", 0, (20, 20))
W((570, 360), (570, 420)); C("C2", 570, 450, "1 pF", 1, (-85, -26)); G(570, 480); W((570, 420), (660, 420)); R("Re", 660, 450, "47", 1, V); G(660, 480)
W((630, H), (690, H)); W((690, 270), (690, H)); L("Lc1", 690, 240, "22 nH", 1, V); W((690, 60), (690, 210))
W((690, H), (780, H)); C("C4", 810, H, "10 pF")
# pad
W((840, H), (900, H), label="osc"); W((900, H), (930, H)); W((900, H), (900, 330)); R("Rp1", 900, 360, "75", 1, V); G(900, 390)
R("Rp2", 960, H, "130", 0, (-20, -56)); W((990, H), (1020, H), (1050, H)); W((1020, H), (1020, 330)); R("Rp3", 1020, 360, "75", 1, V); G(1020, 390)
# amplifier
C("C5", 1080, H, "10 pF", 0, UP); W((1110, H), (1140, H), (1170, H)); W((1140, H), (1140, 330)); C("C6", 1140, 360, "1.3 pF", 1, V); G(1140, 390)
L("L4", 1200, H, "1.2 nH", 0, (-26, -52)); W((1230, H), (1260, H)); R("RL4", 1290, H, "0.45"); W((1320, H), (1350, H)); R("Rstab", 1380, H, "10")
W((1410, H), (1440, H), (1500, H)); R("Rb2", 1440, 210, "6.8k", 1, V); W((1440, 240), (1440, H)); W((1440, 60), (1440, 180))
lib("X2", 1530, 330, "bfp420.lib", "BFP420", 0, (20, 20)); G(1500, 360)
W((1560, H), (1620, H)); W((1620, 270), (1620, H)); L("Lc2", 1620, 240, "22 nH", 1, V); W((1620, 180), (1620, 210)); R("Rc", 1620, 150, "47", 1, V); W((1620, 60), (1620, 120))
W((1620, H), (1720, H), (1760, H)); W((1720, H), (1720, 330)); C("C7", 1720, 360, "0.2 pF", 1, V); G(1720, 390)
L("L5", 1790, H, "1.8 nH", 0, (-26, -52)); W((1820, H), (1850, H)); R("RL5", 1880, H, "0.68"); W((1910, H), (1940, H)); C("C8", 1970, H, "10 pF")
W((2000, H), (2080, H), label="out"); W((2080, H), (2080, 330)); R("RL", 2080, 360, "50", 1, V); G(2080, 390)
# supply (the 50 mV step starts the oscillation)
W((510, 60), (690, 60), (900, 60), (1440, 60), (1620, 60)); W((900, 60), (900, 90))
comp.append('<Vpulse Vcc 1 900 120 28 -39 0 1 "2.95 V" 1 "3 V" 1 "0.1 ns" 1 "1 ms" 1 "0.1 ns" 0 "0.1 ns" 0>'); G(900, 150)
comp.append('<.TR TR1 1 60 560 0 71 0 0 "lin" 1 "0" 1 "20 ns" 1 "10001" 1 "Trapezoidal" 0 "2" 0 "1 ns" 0 "1e-16" 0 "150" 0 "0.001" 0 "1 pA" 0 "1 uV" 0 "26.85" 0 "1e-3" 0 "1e-6" 0 "1" 0 "CroutLU" 0 "no" 0 "yes" 0 "0" 0>')
comp.append('<.FFT FFT1 1 300 560 0 75 0 0 "100 GHz" 1 "5 MHz" 1 "hanning" 1 "2" 0>')
comp.append('<NutmegEq NutmegEq1 1 60 780 -27 16 0 0 "fft" 1 "osc_dBm=db(v(osc))+10" 1 "out_dBm=db(v(out))+10" 1>')
comp.append('<SpiceOptions SpiceOptions1 1 330 780 -32 15 0 0 "" 0 "reltol=1e-4" 1>')
N = "\n"
def rect(x, y, w, h, trs, xs, ys, xl, yl):
    c = N.join(f'\t<"ngspice/{t}" {col} 0 3 0 0 0>' for t, col in trs)
    return f'  <Rect {x} {y} {w} {h} 3 #c0c0c0 1 00 0 {xs} 0 {ys} 1 -1 0.5 1 315 0 225 1 0 0 "{xl}" "{yl}" "">\n{c}\n  </Rect>'
name = "full_chain"
open(sys.argv[1], "w", newline="\n").write(f"""<Qucs Schematic 24.1.0>
<Properties>
  <View=-20,-40,2220,980,1,0,0>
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
{rect(640, 900, 640, 330, [("tran.v(osc)", "#ff0000"), ("tran.v(out)", "#0000ff")], "0 2e-09 2e-08", "-1.5 0.5 1.5", "Time (s)", "Oscillator (red), output (blue), V")}
{rect(1420, 900, 640, 330, [("ac.out_dbm", "#0000ff")], "0 1e+09 8e+09", "-60 10 20", "Frequency (Hz)", "Output (dBm)")}
</Diagrams>
<Paintings>
  <Text 60 0 14 #000000 0 "OSCILLATOR (2.4 GHz VCO)">
  <Text 860 440 14 #000000 0 "ATTENUATOR, 14.5 dB">
  <Text 1320 0 14 #000000 0 "BUFFER AMPLIFIER">
</Paintings>
""")
