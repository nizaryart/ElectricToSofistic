"""Writes the amplifier matched with line sections for Qucs-S (rf/ligne.py). Usage: python3 make_qucs_lignes.py OUTPUT.sch"""
import sys
comp, wires = [], []
def R(n, x, y, v, rot=0, t=(-26, 15)): comp.append(f'<R {n} 1 {x} {y} {t[0]} {t[1]} 0 {rot} "{v}" 1 "26.85" 0 "0.0" 0 "0.0" 0 "26.85" 0 "european" 0>')
def C(n, x, y, v, rot=0, t=(-26, 17)): comp.append(f'<C {n} 1 {x} {y} {t[0]} {t[1]} 0 {rot} "{v}" 1 "" 0 "neutral" 0>')
def L(n, x, y, v, rot=0, t=(-26, 10)): comp.append(f'<L {n} 1 {x} {y} {t[0]} {t[1]} 0 {rot} "{v}" 1 "" 0>')
def G(x, y): comp.append(f"<GND * 1 {x} {y} 0 0 0 0>")
def W(*p, label=""):
    for (a, b), (c, d) in zip(p, p[1:]):
        lab = f'"{label}" {a+10} {b-40} 10 ""' if label else '"" 0 0 0 ""'; label = ""
        if (c, d) < (a, b): a, b, c, d = c, d, a, b
        wires.append(f"<{a} {b} {c} {d} {lab}>")
V = (17, -26)
TL = lambda n, x, y, deg: comp.append(f'<TLIN {n} 1 {x} {y} -26 20 0 0 "50 Ohm" 1 "{deg/360*299.792458/2.4:.3f} mm" 1 "0 dB" 0 "26.85" 0>')     # length in air: 24.1 and 22.3 degrees at 2.4 GHz
comp.append('<Pac P1 1 60 360 18 -26 0 1 "1" 1 "50 Ohm" 1 "0 dBm" 0 "1 GHz" 0 "26.85" 0>'); G(60, 390)
W((60, 330), (60, 300), (90, 300)); C("C5", 120, 300, "10 pF", 0, (-26, -62)); W((150, 300), (180, 300), (210, 300)); W((180, 300), (180, 330))
C("C6", 180, 360, "0.9 pF", 1, V); G(180, 390)
TL("Line1", 300, 300, 24.1); W((210, 300), (270, 300))
W((330, 300), (390, 300)); R("Rstab", 420, 300, "10"); W((450, 300), (480, 300)); W((480, 300), (540, 300), label="base")
R("Rb2", 480, 210, "6.8k", 1, V); W((480, 240), (480, 300)); W((480, 60), (480, 180))
comp.append('<SpLib X1 1 570 330 20 20 0 0 "bfp420.lib" 1 "BFP420" 1 "auto" 0 "" 0>'); G(540, 360)
W((600, 300), (660, 300), label="collector"); W((660, 270), (660, 300)); L("Lc2", 660, 240, "22 nH", 1, V)
W((660, 180), (660, 210)); R("Rc", 660, 150, "47", 1, V); W((660, 60), (660, 120)); W((480, 60), (660, 60), (820, 60), (820, 90))
comp.append('<Vdc V1 1 820 120 18 -26 0 1 "3 V" 1>'); G(820, 150)
W((660, 300), (760, 300)); TL("Line2", 790, 300, 22.3); W((820, 300), (870, 300)); C("C8", 900, 300, "10 pF")
W((930, 300), (980, 300), (1080, 300), (1080, 330)); W((980, 300), (980, 330)); L("L5", 980, 360, "8.2 nH", 1, V); W((980, 390), (980, 410)); R("RL5", 980, 440, "3.09", 1, V); G(980, 470); comp.append('<Pac P2 1 1080 360 18 -26 0 1 "2" 1 "50 Ohm" 1 "0 dBm" 0 "1 GHz" 0 "26.85" 0>'); G(1080, 390)
comp.append('<.SP SP1 1 60 560 0 77 0 0 "lin" 1 "0.1 GHz" 1 "6 GHz" 1 "119" 1 "no" 0 "1" 0 "2" 0 "no" 0 "no" 0>')
comp.append('<.DC DC1 1 300 560 0 40 0 0 "26.85" 0 "0.001" 0 "1 pA" 0 "1 uV" 0 "no" 0 "150" 0 "no" 0 "none" 0 "CroutLU" 0>')
comp.append('<NutmegEq NutmegEq1 1 480 570 -27 16 0 0 "sp" 1 "gain_dB=dB(s_2_1)" 1 "S11_dB=dB(s_1_1)" 1 "S22_dB=dB(s_2_2)" 1 '
            '"delta=s_1_1*s_2_2-s_1_2*s_2_1" 1 "K=(1-mag(s_1_1)^2-mag(s_2_2)^2+mag(delta)^2)/(2*mag(s_1_2*s_2_1))" 1>')
def rect(x, y, w, h, traces, label, ylo, step, yhi):
    c = "\n".join(f'\t<"ngspice/{n}" {col} 0 3 0 0 0>' for n, col in traces)
    return (f'  <Rect {x} {y} {w} {h} 3 #c0c0c0 1 00 0 0 1e+09 6e+09 0 {ylo} {step} {yhi} 1 -1 0.5 1 315 0 225 1 0 0 "Frequency (Hz)" "{label}" "">\n{c}\n  </Rect>')
D = [rect(60, 1080, 460, 280, [("ac.gain_db", "#0000ff"), ("ac.s11_db", "#ff0000"), ("ac.s22_db", "#009900")], "dB", -40, 10, 30),
     rect(620, 1080, 460, 280, [("ac.k", "#0000ff")], "K (stable above 1)", 0, 0.5, 4)]
nl = "\n"
open(sys.argv[1], "w", newline="\n").write(f"""<Qucs Schematic 24.1.0>
<Properties>
  <View=-20,-40,1240,1010,1,0,0>
  <Grid=10,10,1>
  <DataSet=amplifier_lignes.dat>
  <DataDisplay=amplifier_lignes.dpl>
  <OpenDisplay=0>
  <Script=amplifier_lignes.m>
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
{nl.join("  " + c for c in comp)}
</Components>
<Wires>
{nl.join("  " + w for w in wires)}
</Wires>
<Diagrams>
{nl.join(D)}
</Diagrams>
<Paintings>
  <Text 60 0 14 #000000 0 "2.4 GHz amplifier matched with 50 ohm line sections">
</Paintings>
""")
