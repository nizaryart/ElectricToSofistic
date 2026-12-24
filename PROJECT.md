# 2.4 GHz synth rack: project file

Last updated: 2026-12-24. Update this file at the end of every work step.

## START HERE (handover, 2026-12-24)
**Status:** the microwave part (graded) is designed and simulated. The live rack is accepted as the prototype. The diode ladder filter and the envelope + accent module exist as real circuits and were simulated together. Nothing is built yet.

**NEXT: a discussion, not work yet** (Nizar, 2026-12-24). Nizar will write "continue". Then talk through the three subjects below, in simple English, with a recommendation for each. Agree on the choice before building. The VCA stays the next circuit unless Nizar chooses otherwise.

*1. Technical side: how to improve it.* Ideas, not decisions:
- VCA, then distortion: the acid voice becomes complete, then one schematic from saw to output.
- PLL as a real design (loop filter values, phase margin, settling, spurs) instead of an ideal model. It is the weakest link between the microwave part and the music.
- The two 2.4 GHz sources are under 1 MHz apart: estimate how much isolation they need.
- C7 of 0.2 pF: find a matching network with larger values, or include the board's own capacitance.
- A small real prototype: filter + envelope on a breadboard; amplifier board measured against the simulation.

*2. A pad synth.* Nizar likes the idea. To discuss:
- Sound: slow attack, long release, 2 detuned oscillators per note, soft filter, wide stereo. It follows the chords and progressions that exist already.
- Rack: the engine (`sound/voice.js`) plays one note at a time. A pad needs 3 or 4 voices, and a real release (the VCA release is fixed at 6 ms today). One voice uses about 6 % CPU, so 4 voices about 25 %: a lighter version with one shared filter ("paraphonic") is worth comparing.
- Real build: one VCO + PLL per note is expensive. Alternative to check: one fixed 2.4 GHz source divided by 4096 (586 kHz), then by a whole number per note, like the old "string machines". Rounding error by hand calculation: under 1 cent at 440 Hz, about 3 cents near 2 kHz.
- Label it "buildable" or "software only".

*3. The rack: live visualisations and comfort.* Today it shows the RF pitch over 4 seconds, a fixed curve of the amplifier gain, step lights and mixer meters. Ideas:
- Filter curve that moves live with cutoff, resonance, envelope and accent (the best link to our circuit).
- Oscilloscope and spectrum, before and after the filter.
- Envelope and accent capacitor traces, as in `envelope.sch`.
- Signal path that lights up: PLL -> VCO -> mixer -> /4096 -> filter -> VCA, with the real values of the current note.
- Modular look with patch cables, later. Also: saving patterns, recording to WAV, MIDI keyboard.
- To do it, the engine must send its state (cutoff, envelope, accent) to the page about 30 to 60 times per second.

*Questions for Nizar:* what does the rack sound need (no feedback received yet)? Which music? Has the teacher agreed to the topic? Deadline, and simulation only or something built? Access to a VNA and spectrum analyser at school? Budget? Does Nizar own a TD-3-AM?

**What is left, in order**
1. ~~Envelope + accent circuit~~ done 2026-12-24
2. **VCA circuit** (next)
3. Distortion circuit
4. Rest of the audio path as circuits: /4096 divider with saw, square and sub outputs; slide switch in the PLL loop filter
5. Join the acid voice in one Qucs-S schematic and compare it with the rack
6. Instruments: pad (to discuss), drums or Nizar's own samples
7. Interface design, modular style (VCV Rack / Eurorack thinking), live visualisations
8. Build plan: exact parts, prices, power supply, RF PCB, tests
9. Report: **17 pages, audited 2026-12-24**, in French, `report/Rapport_Synthetiseur_2.4GHz.pdf` (Nizar wants a professional PDF). Update it after each new circuit. Then the presentation

**Target for steps 2 and 3** (what the rack does now, `sound/voice.js`)
| Block | Behaviour to reproduce |
|---|---|
| VCA | Rise about 1.5 ms, release about 6 ms. Level on a new note 1.0, falling to 0.62 while held (time constant about 3.4 s). Accent: up to 70 % louder, set by the Accent knob |
| Distortion | Gain 1 to 61, asymmetrical clipping, tone low-pass from 500 Hz to about 10 kHz |

Levels: gate and accent 10 V, envelope 0 to 8 V, cutoff input 1 V per octave (0 V = 762 Hz), audio +/-5 V. On the acid line the filter output is 0.30 V rms, 0.87 V peak, so the VCA needs a gain of about 5.

**Git:** branch `main`, private repository https://github.com/nizaryart/ElectricToSofistic. **No line about Claude in commits or pull requests** (Nizar's rule). Before a commit: `bash tools/qucs_sync.sh`. The push uses the Windows GitHub login (repository setting). From a script: `WSLENV=GCM_INTERACTIVE GCM_INTERACTIVE=never GIT_TERMINAL_PROMPT=0 git push`. Before making it public: hide the commit email, and check the names in the report.

**Method that works:** Python script that writes an ngspice netlist -> checks (including temperature and part tolerances) -> generated Qucs-S schematic, run and compared with the script -> values copied into the rack -> figure -> this file and `REPORT_NOTES.md`.

**What the course covers** (`Downloads/Micro-ondes.pdf`, scanned handwritten notes of a student, read 2026-12-24): [Z], [Y], [h], [T], [S] matrices, line section, unilateral gain G1 G0 G2, LC matching on the Smith chart with reduced x and b, K and stability circles, cascade with [T], noise (title only). No microstrip, no oscillator, no PLL. `rf/cours.py` redoes our amplifier and chain with these methods.

**Audit of 2026-12-24.** Amplifier: 0.5 dB compression at its real drive (-4.6 dBm), +10.9 dBm at 1 dB compression, 13.94 to 13.88 dB from 0 to 50 C, noise figure 4.1 dB. Matching adds under 0.5 dB of gain; its real use is to remove reflections. The chain divides load changes seen by the oscillator by 75 ([T] cascade), frequency pulling by 48 (transient).

**Weak points left:** C7 0.2 pF; no board parasitics; PLL, mixer, divider ideal; two 2.4 GHz sources under 1 MHz apart may disturb each other; VCA and distortion not designed.

**Keep in mind**
- Nizar writes in simple English. Use short, plain explanations, and say what to click and what to expect.
- Keep every existing control; add, do not remove.
- Test the rack from its real `file://wsl.localhost/...` path: Chrome refuses `blob:` scripts there, so the engine loads from a `data:` URL.
- After editing `sound/voice.js`, run `python3 sound/build.py`, then recheck the mix (target about -14 LUFS).
- Qucs-S: write `1000k`, not `1M`. Oscillator runs need `reltol=1e-4`. A library part's pins come out as 1 = top left, 2 = top right, 3 = bottom left.
- C: is almost full (about 7 GB free). D: has room.
- Say clearly what is simulated, modelled or only assumed.

**Tools** (from the `synth` folder)
| Command | Use |
|---|---|
| `bash tools/rack_test.sh shot` | Plays every style in headless Chrome; prints errors and levels; screenshot in `/tmp/synth_tools/rack.png` |
| `bash tools/rack_record.sh NAME` | Records every instrument and measures the mix |
| `bash tools/qucs_sync.sh` | Copies the Qucs-S schematics into `qucs/`. Run before each commit |
| `bash tools/qucs_run.sh SCHEMATIC FIGURE.png` | Runs a Qucs-S schematic and renders it |
| `uv run --no-project --with numpy SCRIPT.py` | Runs the Python scripts (add `--with matplotlib`, `scipy` or `scikit-rf` when needed) |

## What we want
- A graded project for the "Circuits micro-ondes" module (ENSA Fès, Pr. Essaqy) that may continue as a personal project.
- A synthesizer that makes music, played **live**, with the microwave part designed properly behind it.
- **It is the simulation of something to build** (Nizar, 2026-12-24): cover every perspective, and only add blocks that real parts can do.
- Sound: analog character, inspired by the Behringer TD-3 family (TB-303 style acid bass). Interface design comes last. New features are added to the existing ones; do not remove a control without asking.
- Think in modules like VCV Rack / Eurorack: separate modules, patch cables, control voltages (Nizar, 2026-12-24). Levels: audio +/-5 V, 1 V per octave, envelopes 0 to 8 V (10 V is too close to the limit of a TL074 on +/-12 V), gates 10 V.
- Document the sound design professionally in the report too (`REPORT_NOTES.md`).
- Keep the graded part within the module: [S] matrix, gain, matching, Smith chart, stability, (noise).
- A rack of instruments: arpeggiator lead, bass, drum samples. We refine it together, step by step.

## The idea
Each note is a frequency hop of a 2.4 GHz synthesizer. Mixing it with a fixed 2.4 GHz signal and dividing by 4096 gives the audio note.
Main message: **the same transistor (BFP420) is an amplifier or an oscillator, depending on what we add and how we load it.**

- Graded: 2.4 GHz oscillator (VCO) + matched buffer amplifier.
- Demo, simple blocks: arpeggiator, PLLs, mixer, divider, filter, envelope, drums.

## Where we are
- [x] Python model: arpeggio -> PLL -> mixer -> /4096 -> WAV (`synth.py`)
- [x] Architecture and schematics (`figures/`)
- [x] BFP420 model from the Infineon datasheet, checked: |S21|2 17.2 dB (typ 17), Gms 20.4 dB (typ 21) at 1.8 GHz
- [x] Stability at 2.4 GHz: alone K = 1.05; Rstab 10 ohm K = 1.49; C2 1 pF K = -0.95 alone, **-0.28 with the real Re = 47 ohm in parallel** (|S11| 1.36, still oscillates)
- [x] Amplifier designed: 13.9 dB, S11 -21.2 dB, S22 -21.4 dB, K 1.55, K > 1 from 0.1 to 6 GHz
- [x] Amplifier in Qucs-S, same result as our ngspice scripts
- [x] Live rack, first version: lead, bass, drums (`rack.html`)
- [x] Oscillator designed: 2.4 GHz at Vtune 1.48 V, +10.4 dBm, 103 MHz/V, 2.28 to 2.56 GHz over 0.25 to 3 V
- [x] Oscillator in Qucs-S: starts up, peak at 2.396 GHz (`oscillator.sch`)
- [x] Buffer role shown: load 25 to 200 ohm moves the VCO 721 MHz directly, 15 MHz through pad + amplifier
- [x] Rack shows the real Vtune of each note (display only, it does not change the sound)
- [x] Full chain in Qucs-S (`full_chain.sch`): 2.4 GHz at Vtune 1.51 V, about +9.2 dBm, 2nd harmonic 28 dB below the carrier (14 dB at the oscillator)
- [x] Note hops checked on the full circuit without a PLL: right order and size, but 49 to 78 cents flat (part may be simulation error). This is why a PLL is needed.
- [x] Analog-style voice (`sound/voice.js`): diode ladder, accent, slide, distortion, sub, 2nd oscillator; knobs act live
- [x] Rack: Acid style, accent and slide steps, mute on every sound, key + scale + chord types + progressions, PLL on/off button (VCO drift -242.5 kHz per degree C, from ngspice)
- [x] Mix: analog-style drums, channel strips (EQ, pan, reverb), ping-pong echo, glue compressor, limiter, loudness meter. All styles near -14 LUFS
- [x] Fixed: after a browser freeze, missed steps no longer play all at once
- [x] Rack accepted by Nizar as the prototype dashboard for now (2026-12-24)
- [x] Diode ladder filter designed with real parts (`filter/`, `diode_ladder.sch` in Qucs-S); the rack filter now uses the circuit's values and matches it within about 1 dB on the first 8 harmonics (110 Hz saw, resonance 60 %)
- [x] Envelope + accent designed with real parts (`envelope/`, `envelope.sch`). Envelope + filter circuits played the acid bass line: within about 1 dB of the rack in every octave band from 63 Hz to 8 kHz (`out/acid_rack_then_circuit.wav`)
- [x] Rack follows the circuit: an accent shortens the decay as a 150 k resistor in parallel does (was: limited to 200 ms), and its push follows the resonance pot's curve
- [ ] Next steps: see START HERE

## Decisions
| Topic | Decision | Why |
|---|---|---|
| Software | Qucs-S 26.2.99 (C:) + Python + browser | ADS not available on the PC; Qucs-S covers the module |
| Out of scope | Simulated phase noise, harmonic balance, layout/EM | Outside the module |
| Transistor | BFP420, VCE about 2 V, IC about 20 mA | Suits 2.4 GHz, full datasheet model |
| Model file | `rf/bfp420.lib`, not Qucs-S's `Transistors` library | That library entry has wrong BR and IKR, and no package |
| Emitter resistor | Re = 47 ohm for the oscillator (22 ohm nearly stops it) | \|S11\| 1.36 vs 1.02 |

## Amplifier values (3 V supply)
C5 10 pF, C6 1.3 pF, L4 1.2 nH, Rstab 10 ohm, Rb2 6.8 k, Rc 47 ohm, Lc2 22 nH, C7 0.2 pF, L5 1.8 nH, C8 10 pF.
RL4 0.45 and RL5 0.68 ohm represent inductor losses (Q = 40). Rc removes a low-frequency instability (K < 1 below 0.8 GHz without it).

## Oscillator values (3 V supply)
Rt 2.2 k, D1 SMV1231 (`rf/smv1231.lib`, matches the datasheet C(V) within about 2 % from 0 to 3 V), C1 5.6 pF, L1 8.2 nH (RL1 3.09 ohm, Q = 40), C2 1 pF, Re 47, Rb1 3.6 k, Lc1 22 nH, C4 10 pF.
L2 and C3 were dropped: the transistor is already unstable with a 50 ohm load (Zin about -30 - j79 ohm at 2.4 GHz).
Pad between oscillator and amplifier: 75 / 130 / 75 ohm (pi, 14.45 dB), so the amplifier is not overdriven. Full chain: 2.4 GHz at 1.51 V, 103.9 MHz/V, 2.276 to 2.550 GHz over 0.25 to 3 V.
With L1, C1 and C2 all 5 % off, 2.4 GHz stays inside the tuning range.

## Filter values (+/-12 V)
Ladder: C2, C3, C4 33 nF, C1 18 nF, Q1 to Q10 BC547. Input Rin 82 k, 1 k to the 3 V bias. Output amplifier gain 99 (Rg 1 k, 10 k, 10 k / 47 k).
Resonance: 100 k pot, Rs1 4.7 k, Rs2 100 k (keeps some bass), Cfb 470 nF, Rfb 3.3 k. Whistles at maximum.
Cutoff: 0 V = 762 Hz, 1 V per octave, Q11/Q12 matched, Rref 1 M, Rdv 53.9 k (use 47 k + 10 k trimmer), 1 k tempco resistor (+3300 ppm).

## Envelope + accent values (+/-12 V, 78L08 for 8 V)
C1 1 uF film: attack 470 ohm + 250 k log pot (1 ms to over 300 ms), decay 22 k + 1 M log pot (50 ms to 2.3 s). Accent puts 150 k in parallel with the decay.
Latch: Ct 4.7 nF, 47 k, threshold 22 k / 220 k (7.27 V), 15 k feedback. Buffer 2 k / 20 k gives 8 V.
Accent: 4.7 k + 43 k into C2 1 uF; 10 k pot, 470 k, second half of the 100 k resonance pot, 47 k. Sum: 160 k, 100 k, 100 k / 105 k; offset 10 k / 1.1 k.
Parts: 5 x BC547, 1 x BC557, 4 x 1N4148, 5 op-amp sections (one TL074 + one of the two free sections in the filter).
Sequencer rules: 10 V gate; tied notes keep the gate high (slide); accent line goes high and low together with the gate. A 3.3 V microcontroller needs a level shifter: with a 3.3 V gate, a new note only restarts the envelope once it has almost died out.
Simulation: use `method=gear`. The default method makes the latch stop some attacks too early.
SPICE trap: write 1000k, not 1M. In SPICE, M means milli.

## PLL numbers
PFD 4 MHz, step 1 kHz (MOD 4000), loop bandwidth 20 kHz, settles in about 0.1 ms. Lead reference 2.400 GHz, bass 2.398 GHz.

## Simulation accuracy
Oscillator runs need `reltol=1e-4`. The default 1e-3 shifts the frequency by up to 100 MHz.

## Limits to state honestly
- The comparison of the circuits with the rack uses the rack's volume curve, because the VCA is not designed yet.
- The filter and the envelope are simulated, not built. TL074 model is simplified; its own noise is not included.
- The live rack is a real-time model, not ngspice running live. Its amplifier curve is a stored ngspice result and does not change the sound.
- The PLL is an ideal linear model: no spurs. VCO noise is inaudible after /4096.
- C7 is only 0.2 pF: a real board's tracks could add as much.

## Build view (candidate parts, to verify before buying)
| Block | Real parts |
|---|---|
| Arpeggiator, sequencer, drums | Microcontroller, e.g. Raspberry Pi Pico |
| PLL control | Fractional-N PLL chip for an external VCO, e.g. ADF4153, + quartz reference |
| VCO, pad, amplifier | Our design: 2 x BFP420, SMV1231. Needs a proper RF PCB |
| Fixed 2.4 GHz | Second PLL |
| Mixer | Small 2.4 GHz mixer, to choose |
| Divide by 4096 | 74HC4040 (12-stage counter): square output; its top bits + R-2R resistors give the saw |
| Sub-oscillator | One more divide by 2 (74HC74) |
| Slide | Switch the PLL to a slower loop filter |
| Filter | **Designed:** 12 x BC547 (sorted into matched pairs), 2 x TL074, +/-12 V supply |
| Envelope, accent | **Designed:** 5 x BC547, BC557, 4 x 1N4148, TL074, 78L08. Resonance pot must be a dual 100 k |
| VCA | OTA such as LM13700 |
| Distortion | Op-amp + clipping diodes |
| Mixer, EQ | Op-amps; simple bass/treble controls instead of full EQ on every channel |
| Echo, reverb | Echo chip such as PT2399; reverb from a spring tank or a small DSP |

Cost to remember: each oscillator needs its own VCO + PLL. Lead with 2 oscillators + bass = 3 of them. Dropping the 2nd lead oscillator saves one.

## Open questions
- Which sound does Nizar want to perfect first, and does he own a TD-3-AM (a recording would help match it)?
- Has the teacher agreed to "a 2.4 GHz frequency-hopping synthesizer, demonstrated with music"?
- Simulation only, or a prototype? Deadline? Alone or in a group?
- The video link Nizar mentioned never came through.

## Files
| File | What |
|---|---|
| `rack.html` | Live rack (open in Chrome) |
| `live.html` | First live version, lead only |
| `synth.py` | Detailed audio + PLL simulation, writes to `out/` |
| `filter/vcf.py`, `check.py`, `compare.py` | Filter circuit, its checks, and the comparison with the rack |
| `envelope/env.py`, `check_env.py` | Envelope + accent circuit and its checks |
| `envelope/voice_compare.py`, `plot_env.py` | Plays the acid line through both circuits and through the rack; figure 13 |
| `envelope/make_qucs_env.py` | Qucs-S envelope schematic |
| `filter/make_qucs_vcf.py`, `opamp.lib` | Qucs-S filter schematic |
| `sound/voice.js` | Synth voice engine. After editing it, run `python3 sound/build.py` |
| `sound/test_voice.mjs`, `plot_filter.py` | Checks and report figure for the voice |
| `sound/plot_mix.py`, `out/mix_*.wav` | Mix figure and recordings of the rack, before and after |
| `report/rapport.typ` | The report (Typst). `bash report/build.sh` builds the PDF; `bash report/build.sh figures` also redraws the French figures |
| `REPORT_NOTES.md` | Material for the report |
| `rf/analyse.py`, `plot_stability.py` | S-parameters, K, stability |
| `rf/match_amp.py`, `final_amp.py` | Matching, final amplifier check |
| `rf/osc.py`, `final_osc.py` | Oscillator simulation, tuning curve, load pulling |
| `rf/cours.py` | Amplifier and chain with the course's methods, noise, cascade |
| `rf/final_chain.py` | Full chain tuning curve and note hops |
| `rf/make_qucs.py`, `make_qucs_osc.py`, `make_qucs_chain.py` | Generate the Qucs-S schematics |
| `figures/` | Report figures, made by `draw.py` and the rf scripts |
| `C:\Users\pc\QucsWorkspace\Synth_prj` | Qucs-S project: `amplifier.sch`, `oscillator.sch`, `full_chain.sch`, `diode_ladder.sch`, `envelope.sch` |
