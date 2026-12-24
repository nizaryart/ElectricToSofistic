# Report notes

Raw material for the report. Figures are in `figures/`.

## Sound design (figure 8)
**Goal.** An analog acid sound, inspired by the TB-303 and the Behringer TD-3 family.

**Problem found.** In the first rack, filter knobs were read only at the start of each note, and the filter was linear: no saturation, no edge-of-oscillation behaviour. It sounded static.

**Method.**
1. Signal source stays physical: the divide-by-4096 counter gives a square, its bits give a saw, one more divide-by-2 gives the sub-oscillator.
2. Filter: 4-stage diode ladder with saturation at the input pair and in every diode, solved at 4 x 48 kHz.
3. Envelope, accent (shorter decay, extra level, and a capacitor that charges when accents follow each other), distortion.
4. Slide: the PLL switches to a slower loop filter, so the frequency glides instead of jumping. This links the RF design to the music.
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

**Limits.** Simulated, not built. Op-amp swing and part tolerances are assumed values. The sound comparison uses the rack's volume curve for both, because the VCA comes next.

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

After mixing, the 4 styles are between -14.2 and -14.4 LUFS with true peaks below -1.6 dB.

**Limit.** Measurements show balance, not taste: the final decisions are made by listening.

## Why the PLL matters (demo)
In ngspice the free-running VCO drifts by -242.5 kHz per degree C (7 to 47 C; the varactor's own temperature change is not modelled). A4 is only 1.802 MHz above 2.4 GHz, so one degree moves it by about 2.5 semitones. The rack's PLL button lets people hear this.

## To write
- RF part: transistor model, stability, amplifier, oscillator, full chain (figures 1 to 7, values in `PROJECT.md`).
