# Report notes

Raw material for the report. Figures are in `figures/`.

## Sound design (figure 8)
**Goal.** An analog acid sound, inspired by the TB-303 and the Behringer TD-3 family.

**Problem found.** In the first rack, filter knobs were read only at the start of each note, and the filter was linear: no saturation, no edge-of-oscillation behaviour. It sounded static.

**Method.**
1. Signal source stays physical: the divide-by-4096 counter gives a square, its bits give a saw, one more divide-by-2 gives the sub-oscillator.
2. Filter: 4-stage diode ladder with saturation at the input pair and in every diode, solved at 4 x 48 kHz.
3. Envelope, accent (shorter decay, extra level, and a capacitor that charges when accents follow each other), distortion.
4. Slide: the microcontroller rewrites the PLL divider every 50 us, so the frequency glides instead of jumping. (A slower loop filter was the first idea; it would lose lock.)
5. Small random differences between notes in the filter, as in real analog parts. Pitch stays exact because the PLL locks it.

**Measured on the model (`sound/test_voice.mjs`).**
| Check | Result |
|---|---|
| Cutoff accuracy (ringing frequency at 100 % resonance) | within 5 % from 500 Hz to 8 kHz; 8 % low at 200 Hz, 17 % low at 100 Hz |
| Peak at 1 kHz cutoff, 85 % resonance | about 15 dB above the bass level |
| Slope | about 13 to 15 dB per octave between 2 and 4 kHz (1 kHz cutoff), softer than an ideal 4-pole filter |
| Aliasing, 1975 Hz saw | below -80 dB |
| Slide, 60 ms setting | 95 % of the way at 60 ms, 0.6 % overshoot |
| CPU | about 6 % per voice (test PC) |

**Update.** The rack filter was later matched to our own circuit (next section), so the table above describes the first version of the model.

## Diode ladder filter circuit (figures 10 and 11)
**Principle.** Diode-connected transistors behave as resistors controlled by current: r = 2 VT / I. With the capacitors they form 4 coupled low-pass stages, so one current moves the whole filter: f = sqrt(2) I / (8 pi VT C). For I = 12 uA and C = 33 nF this gives about 800 Hz; the simulated resonance is at 762 Hz.

**Blocks.** Input pair, ladder (Q3 to Q10), instrumentation amplifier, resonance feedback, 1 V per octave exponential converter (Q11, Q12).

**Errors found by simulation before building.**
1. The resonance feedback had the wrong sign: the circuit oscillated at 26 Hz with 8 V amplitude.
2. "1M" means 1 milliohm in SPICE: the ladder current was about 80 times too high.

**Results.**
| Check | Result |
|---|---|
| Slope | 20 dB per octave from 2 to 4 kHz, 23 from 4 to 8 kHz (762 Hz cutoff) |
| 1 V per octave | within 30 cents from 194 Hz to 6 kHz; 44 cents flat at 12 kHz, 156 at 22 kHz |
| Temperature | -5.6 cents per degree C at 0 V; at +3 V, -6.0 with the tempco resistor, -17.4 without |
| Unsorted transistors (2 mV rms) | cutoff 622 to 953 Hz, offset up to 1.7 V |
| Sorted transistors (0.3 mV rms) | cutoff 742 to 788 Hz, offset below 0.3 V |
| Rack model against circuit | about 1 dB on harmonics 1 to 8; up to 12 dB on the weak ones above |

**Limits.** Simplified op-amp model without its own noise. Not built yet.

## Envelope and accent circuit (figures 12 and 13)
**Role.** On each note the envelope opens the filter and lets it close again: this is the "wow" of an acid bass.

**Principle.** The rising gate sets a latch, which charges C1 towards 8 V through the Attack pot. At 7.27 V the latch flips and C1 empties through the Decay pot: t(10 %) = 2.3 R C. A tied note keeps the gate high, so the envelope does not restart: this is the slide.
The accent does two things: it shortens the decay (150 k in parallel), and it charges a second capacitor, C2 (time constant about 48 ms). C2 has no time to empty between close notes, so accents in a row open the filter more and more.

**Design choice.** The peak is 8 V, not 10 V: an op-amp on +/-12 V may only reach about 9 V in a bad case. The threshold comes from the same 8 V regulator as the charge, so the latch always flips.

**Results.**
| Check | Result |
|---|---|
| Attack, shortest and at the 300 ms setting | 1.2 ms and 361 ms to the peak |
| Decay knob 50 ms / 400 ms / 2 s | 51 / 399 / 1997 ms; accented 44 / 185 / 294 ms |
| 4 accents in a row (Accent 100 %, resonance 70 %) | cutoff push 2.79, 3.15, 3.18, 3.18 octaves (2.26 without accent) |
| 30 builds (R 1 %, C 5 %, regulator 4 %) | decay 380 to 417 ms for 400, peak 7.70 to 8.29 V |
| Temperature, 5 to 45 C (semiconductors only) | no visible change |
| Current from the 8 V regulator | 1.4 mA at rest, 20 mA peak |
| Envelope + filter circuits against the rack, acid bass line | within about 1 dB per octave band, 63 Hz to 8 kHz |

**Limits.** Simulated, not built. Op-amp swing and part tolerances are assumed values. This first sound comparison used the rack's volume curve; the complete voice, with the real VCA, is below.

## PLL (figure 14)
**Role.** It turns a note into an exact frequency hop. **Parts:** ADF4153, 20 MHz reference, five-part loop filter, our VCO.
**Method.** Component values chosen from standard series, stability by the open loop (Bode), then a simulation of every pulse: phase detector, charge pump with 2 % mismatch and leakage, third-order sigma-delta divider, our VCO's slope.
**Results.** Crossover 18.9 kHz, phase margin 54 degrees (at least 52.8 over 300 builds). Hops settle within 5 cents in 73 to 122 us. Lines at 2.4 GHz about -60 dBc; the division by 4096 lowers them by 72 dB.
**Course link.** The 180 ohm resistor that feeds the chip is a power division; the two-cell buffer below is a cascade of [T] matrices.

## Isolation between the two 2.4 GHz sources
**Problem found by simulation.** An oscillator that receives a little of another signal of almost the same frequency locks onto it. Our bass notes are only 0.17 to 0.45 MHz away from their reference. With a single buffer cell the lock range is +/-560 kHz: A1 locks and the sound disappears (checked on the full circuit).
**Solution.** Two identical pad + amplifier cells in cascade: S12 goes from -37.2 to -74.4 dB while the gain changes by -0.5 dB. Lock range +/-8 kHz.
**Main message for the oral.** This is why the buffer amplifier exists, and why S12 matters as much as S21.
**Limits.** 25 dB of isolation in the mixer is assumed. Leaks through the board and the supply are not simulated.

## VCA and distortion (figure 15)
**Role.** The VCA gives each note its volume; the distortion adds harmonics. **Principle.** In the LM13700, the gain is proportional to a control current. The volume contour is made from the gate, a slowly charging capacitor and the accent.
**Results.** Volume shape within 3 % of the rack, gain 3.15, distortion of the VCA 0.06 % at normal level, 83 dB between noise and signal, stable from 5 to 45 C. Complete voice (4 circuits) against the rack: within 1.7 dB per octave band clean, 2.3 dB distorted.
**Limits.** Own LM13700 model, checked on two datasheet values (transconductance, peak current). The noise of the op-amps is not included.

## Pad
**Principle.** Up to 5 notes per chord. Each note = 2.4 GHz / 600 / n, with n a whole number, like the old string machines but from a microwave source. The division by 600 is already inside the ADF4153. The pitch error is below 0.5 cent up to 2 kHz. The pad notes are not frequency hops: they show frequency division, the lead and the bass show the hops.
**Sound.** 2 oscillators + sub per note, one diode ladder shared by the chord, a 3-line ensemble, a hall reverb. 6 starting sounds, 26 sound knobs, 4 voicings, added 7th and 9th.
**Circuits (figure 16).** The microcontroller computes the envelopes and the LFO, because one knob must act on 6 notes; the volume and the filter stay analog. Step 1 is simulated: volume within 0.15 % of the rack on slow sounds, 0.9 % on the stab, distortion at most 0.31 %, 6 notes within 0.19 dB of each other.
**Status.** Works in the rack. Still to design: note generator, chord through the filter, cutoff control, comparison of a whole chord.
**A choice corrected by research.** The first divider chip (uPB1507) is obsolete: check the availability of each part before the build.

## Interface of the rack (figure 17)
One window. The upper row follows the real signal path: 2.4 GHz source, divider and oscillator, diode filter, distortion, output. The graphs show values of the running model, not animations: the filter curve is the small-signal response of our diode ladder (0.1 dB from the engine), recalculated while the envelope moves it.
The "2.4 GHz" view shows, for each note, the PLL division N, the tuning voltage, the VCO frequency, the difference after the mixer and the note after / 4096. Useful for the report: one picture explains the whole project.

## Arpeggio rate
The lead can play 2 to 32 notes per bar while the other instruments stay the same. One knob carries the note values as marks: free between them, or locked on them (then exactly on the beat, 0.000 ms of error). In the real build this is only a program in the microcontroller.

## LFO
**Role.** A slow wave that moves the volume (tremolo), the filter (wobble) or the pitch (vibrato), with its own speed or tied to the bar. On the lead and the bass, the vibrato would be made at 2.4 GHz by the PLL.
**Checked in the rack:** 3.00 and 7.03 cuts per second for 3 and 7 Hz, complete silence between them. Not simulated as a circuit.

## Mixing (figure 9)
**Method.** 8 s of each style recorded from the running rack, each instrument separately, then measured: loudness (ITU-R BS.1770), true peak, level per frequency band, stereo width.

**Problems measured.** Gap between 2 and 8 kHz; drum noise concentrated around 16 kHz; kick and bass at the same level in the same octave (63 Hz); fully mono.

**Actions.**
| Action | Why |
|---|---|
| New drum synthesis (pitch sweep + click, shaped noise, 6 square waves for the hi-hat) | Fix the source before the EQ |
| Lead and bass filters opened, treble raised | Fill the 2 to 8 kHz gap |
| Low cut on every channel (lead 200 Hz, hi-hat 4 kHz) | Leave the low end to kick and bass |
| Kick ducks the bass, and the lead by half as much | Kick and bass share the octave in turn |
| Kick and bass centred; hi-hat, lead, echo and reverb wider | Solid low end, space on top |
| Light 2:1 compressor, limiter, ceiling near -1 dB | Hold the mix together without squashing it |

**Results (Acid).**
| | Before | After |
|---|---|---|
| Loudness | -11.3 LUFS | -14.2 LUFS |
| Level in the 2 kHz octave | -40 dB | -29 dB |
| Level in the 4 kHz octave | -40 dB | -34 dB |
| Crest factor (punch) | 10.5 dB | 13.8 dB |
| Stereo | mono | side 22 dB below mid |

After mixing, the 4 styles were between -14.2 and -14.4 LUFS with true peaks below -1.6 dB. With the pad added: -13.8 to -15.0 LUFS, true peaks below -1.7 dB.

**Limit.** Measurements show balance, not taste: the final decisions are made by listening.

## Why the PLL matters (demo)
In ngspice the free-running VCO drifts by -242.5 kHz per degree C (7 to 47 C; the varactor's own temperature change is not modelled). A4 is only 1.802 MHz above 2.4 GHz, so one degree moves it by about 2.5 semitones. The rack's PLL button lets people hear this.

## To write
- Everything above is in the report (37 pages, rewritten as a path from the course to the instrument, then re-checked; page 3 = first glance (lead), bass and pad at the end of chapter 11; annex G = full matching calculation; annex H = attenuator by three methods). Next: the rest of the pad, then the build plan.
