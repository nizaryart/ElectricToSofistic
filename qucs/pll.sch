<Qucs Schematic 24.1.0>
<Properties>
  <View=-20,0,1760,1010,0.8,0,0>
  <Grid=10,10,1>
  <DataSet=pll.dat>
  <DataDisplay=pll.dpl>
  <OpenDisplay=0>
  <Script=pll.m>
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
  <S4Q_V Vnote 1 60 330 18 -6 0 1 "DC 0.9011 AC 1 PULSE(0.9011 1.8022 20u 0.1u 0.1u 1 2)" 0 "" 0 "" 0 "" 0 "" 0>
  <GND * 1 60 360 0 0 0 0>
  <VCCS Gerr 1 250 300 -30 40 0 0 "1.6667 mS" 1 "0" 0>
  <GND * 1 310 270 0 0 0 0>
  <C Cint 1 380 360 17 -26 0 1 "1 uF" 1 "" 0 "neutral" 0>
  <GND * 1 380 390 0 0 0 0>
  <VCCS Gcp 1 500 360 -30 40 0 0 "0.625 mS" 1 "0" 0>
  <GND * 1 450 390 0 0 0 0>
  <GND * 1 560 330 0 0 0 0>
  <C C1 1 620 420 17 -26 0 1 "1.5 nF" 1 "" 0 "neutral" 0>
  <GND * 1 620 450 0 0 0 0>
  <R R2 1 730 420 17 -26 0 1 "1.2k" 1 "26.85" 0 "0.0" 0 "0.0" 0 "26.85" 0 "european" 0>
  <C C2 1 730 500 17 -26 0 1 "22 nF" 1 "" 0 "neutral" 0>
  <GND * 1 730 530 0 0 0 0>
  <R R3 1 820 390 -20 -56 0 0 "1.2k" 1 "26.85" 0 "0.0" 0 "0.0" 0 "26.85" 0 "european" 0>
  <C C3 1 900 420 17 -26 0 1 "470 pF" 1 "" 0 "neutral" 0>
  <GND * 1 900 450 0 0 0 0>
  <VCVS Evco 1 1010 420 -30 40 0 0 "102.6" 1 "0" 0>
  <GND * 1 960 450 0 0 0 0>
  <GND * 1 1060 450 0 0 0 0>
  <R Rl 1 1100 420 17 -26 0 1 "1k" 1 "26.85" 0 "0.0" 0 "0.0" 0 "26.85" 0 "european" 0>
  <GND * 1 1100 450 0 0 0 0>
  <.AC AC1 1 60 620 0 43 0 0 "log" 1 "100 Hz" 1 "1 MHz" 1 "401" 1 "no" 0>
  <.TR TR1 1 260 620 0 71 0 0 "lin" 1 "0" 1 "300 us" 1 "3001" 1 "Trapezoidal" 0 "2" 0 "1 ns" 0 "1e-16" 0 "150" 0 "0.001" 0 "1 pA" 0 "1 uV" 0 "26.85" 0 "1e-3" 0 "1e-6" 0 "1" 0 "CroutLU" 0 "no" 0 "yes" 0 "0" 0>
  <NutmegEq NutmegEq1 1 60 820 -27 16 0 0 "ac" 1 "loop_dB=db(v(fout)/(v(fcmd)-v(fout)))" 1 "loop_phase=180/pi*cph(v(fout)/(v(fcmd)-v(fout)))" 1 "closed_dB=db(v(fout))" 1>
</Components>
<Wires>
  <60 270 60 300 "fcmd" 80 235 5 "">
  <60 270 190 270 "" 0 0 0 "">
  <190 270 220 270 "" 0 0 0 "">
  <180 330 220 330 "fout" 170 335 5 "">
  <280 270 310 270 "" 0 0 0 "">
  <280 330 380 330 "perr" 400 295 5 "">
  <380 330 470 330 "" 0 0 0 "">
  <450 390 470 390 "" 0 0 0 "">
  <530 330 560 330 "" 0 0 0 "">
  <530 390 620 390 "cp" 570 355 5 "">
  <620 390 730 390 "" 0 0 0 "">
  <730 390 790 390 "" 0 0 0 "">
  <730 450 730 470 "" 0 0 0 "">
  <850 390 900 390 "vtune" 905 355 5 "">
  <900 390 980 390 "" 0 0 0 "">
  <960 450 980 450 "" 0 0 0 "">
  <1040 450 1060 450 "" 0 0 0 "">
  <1040 390 1100 390 "fout" 1110 355 5 "">
  <1100 390 1140 390 "" 0 0 0 "">
</Wires>
<Diagrams>
  <Rect 560 940 460 340 3 #c0c0c0 1 10 0 100 1 1e+06 0 -80 20 80 1 -1 0.5 1 315 0 225 1 0 0 "Frequency (Hz)" "Open loop, blue. Closed loop, red (dB)" "">
	<"ngspice/ac.loop_db" #0000ff 0 3 0 0 0>
	<"ngspice/ac.closed_db" #ff0000 0 3 0 0 0>
  </Rect>
  <Rect 1150 940 460 340 3 #c0c0c0 1 00 0 0 5e-05 0.0003 0 0.8 0.2 2.2 1 -1 0.5 1 315 0 225 1 0 0 "Time (s)" "Offset from 2.4 GHz (MHz)" "">
	<"ngspice/tran.v(fout)" #0000ff 0 3 0 0 0>
  </Rect>
  <Rect 1290 460 400 300 3 #c0c0c0 1 10 0 100 1 1e+06 0 -270 30 -90 1 -1 0.5 1 315 0 225 1 0 0 "Frequency (Hz)" "Loop phase (degrees)" "">
	<"ngspice/ac.loop_phase" #0000ff 0 3 0 0 0>
  </Rect>
</Diagrams>
<Paintings>
  <Text 60 60 13 #000000 0 "PLL: ADF4153 + LOOP FILTER + VCO.   1 V = 1 MHz above 2.4 GHz">
  <Text 40 180 13 #000000 0 "NOTE">
  <Text 40 205 10 #000000 0 "A3 to A4: 0.901 to 1.802">
  <Text 260 110 13 #000000 0 "DIVIDER /600 + PHASE DETECTOR">
  <Text 260 135 10 #000000 0 "frequency error adds up into a phase error (V = turns)">
  <Text 480 200 13 #000000 0 "CHARGE PUMP, 0.625 mA">
  <Text 620 280 13 #000000 0 "LOOP FILTER">
  <Text 980 280 13 #000000 0 "VCO, 102.6 MHz per volt">
</Paintings>
