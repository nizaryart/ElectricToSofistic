<Qucs Schematic 24.1.0>
<Properties>
  <View=-20,-40,1240,1110,1,0,0>
  <Grid=10,10,1>
  <DataSet=oscillator.dat>
  <DataDisplay=oscillator.dpl>
  <OpenDisplay=0>
  <Script=oscillator.m>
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
  <Vdc Vtune 1 60 360 18 -26 0 1 "1.48 V" 1>
  <GND * 1 60 390 0 0 0 0>
  <R Rt 1 120 300 -20 -56 0 0 "2.2k" 1 "26.85" 0 "0.0" 0 "0.0" 0 "26.85" 0 "european" 0>
  <SpLib D1 1 200 360 30 -20 0 1 "smv1231.lib" 1 "SMV1231" 1 "auto" 0 "" 0>
  <GND * 1 200 390 0 0 0 0>
  <C C1 1 270 300 -20 -60 0 0 "5.6 pF" 1 "" 0 "neutral" 0>
  <L L1 1 360 300 -26 10 0 0 "8.2 nH" 1 "" 0>
  <R RL1 1 450 300 -26 15 0 0 "3.09" 1 "26.85" 0 "0.0" 0 "0.0" 0 "26.85" 0 "european" 0>
  <R Rb1 1 510 210 17 -26 0 1 "3.6k" 1 "26.85" 0 "0.0" 0 "0.0" 0 "26.85" 0 "european" 0>
  <SpLib X1 1 600 330 20 20 0 0 "bfp420.lib" 1 "BFP420" 1 "auto" 0 "" 0>
  <C C2 1 570 450 -85 -26 0 1 "1 pF" 1 "" 0 "neutral" 0>
  <GND * 1 570 480 0 0 0 0>
  <R Re 1 660 450 17 -26 0 1 "47" 1 "26.85" 0 "0.0" 0 "0.0" 0 "26.85" 0 "european" 0>
  <GND * 1 660 480 0 0 0 0>
  <L Lc1 1 690 240 17 -26 0 1 "22 nH" 1 "" 0>
  <Vpulse Vcc 1 850 120 28 -39 0 1 "2.95 V" 1 "3 V" 1 "0.1 ns" 1 "1 ms" 1 "0.1 ns" 0 "0.1 ns" 0>
  <GND * 1 850 150 0 0 0 0>
  <C C4 1 810 300 -26 17 0 0 "10 pF" 1 "" 0 "neutral" 0>
  <R RL 1 930 360 17 -26 0 1 "50" 1 "26.85" 0 "0.0" 0 "0.0" 0 "26.85" 0 "european" 0>
  <GND * 1 930 390 0 0 0 0>
  <.TR TR1 1 60 540 0 71 0 0 "lin" 1 "0" 1 "20 ns" 1 "10001" 1 "Trapezoidal" 0 "2" 0 "1 ns" 0 "1e-16" 0 "150" 0 "0.001" 0 "1 pA" 0 "1 uV" 0 "26.85" 0 "1e-3" 0 "1e-6" 0 "1" 0 "CroutLU" 0 "no" 0 "yes" 0 "0" 0>
  <.FFT FFT1 1 300 540 0 75 0 0 "100 GHz" 1 "5 MHz" 1 "hanning" 1 "2" 0>
  <NutmegEq NutmegEq1 1 520 560 -27 16 0 0 "fft" 1 "spectrum_dBm=db(v(out))+10" 1>
  <SpiceOptions SpiceOptions1 1 760 560 -32 15 0 0 "" 0 "reltol=1e-4" 1>
</Components>
<Wires>
  <60 300 60 330 "" 0 0 0 "">
  <60 300 90 300 "" 0 0 0 "">
  <150 300 200 300 "" 0 0 0 "">
  <200 300 240 300 "" 0 0 0 "">
  <200 300 200 330 "" 0 0 0 "">
  <300 300 330 300 "" 0 0 0 "">
  <390 300 420 300 "" 0 0 0 "">
  <480 300 510 300 "" 0 0 0 "">
  <510 300 570 300 "base" 520 260 10 "">
  <510 240 510 300 "" 0 0 0 "">
  <510 60 510 180 "" 0 0 0 "">
  <570 360 570 420 "" 0 0 0 "">
  <570 420 660 420 "" 0 0 0 "">
  <630 300 690 300 "" 0 0 0 "">
  <690 270 690 300 "" 0 0 0 "">
  <690 60 690 210 "" 0 0 0 "">
  <510 60 690 60 "" 0 0 0 "">
  <690 60 850 60 "" 0 0 0 "">
  <850 60 850 90 "" 0 0 0 "">
  <690 300 780 300 "" 0 0 0 "">
  <840 300 930 300 "out" 850 260 10 "">
  <930 300 930 330 "" 0 0 0 "">
</Wires>
<Diagrams>
  <Rect 60 1030 460 280 3 #c0c0c0 1 00 0 0 2e-09 2e-08 0 -1.5 0.5 1.5 1 -1 0.5 1 315 0 225 1 0 0 "Time (s)" "Output (V)" "">
	<"ngspice/tran.v(out)" #0000ff 0 3 0 0 0>
  </Rect>
  <Rect 620 1030 460 280 3 #c0c0c0 1 00 0 0 1e+09 8e+09 0 -60 10 20 1 -1 0.5 1 315 0 225 1 0 0 "Frequency (Hz)" "Output (dBm)" "">
	<"ngspice/ac.spectrum_dbm" #0000ff 0 3 0 0 0>
  </Rect>
</Diagrams>
<Paintings>
  <Text 60 0 14 #000000 0 "2.4 GHz VCO, BFP420 and SMV1231">
</Paintings>
