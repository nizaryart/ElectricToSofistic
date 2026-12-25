# ElectricToSofistic: a 2.4 GHz synthesizer

A musical synthesizer whose notes come from microwave oscillators. Each note is a tiny frequency step around 2.4 GHz, brought down to a sound you can hear.

**[Play it in your browser](https://nizaryart.github.io/ElectricToSofistic/rack.html)** (Chrome, on a computer) · **[Read the report](report/Rapport_Synthetiseur_2.4GHz.pdf)** (PDF, in French)

![The synthesizer, played with the computer keyboard](figures/24_rack_keys.png)

This is my project for the "Circuits micro-ondes" (microwave circuits) module at ENSA de Fès. **Everything is designed and simulated: no circuit has been built yet.** The playable synthesizer uses equations; for the lead and the bass, they were checked against the simulated circuits.

## From 2.4 GHz to a note

An oscillator makes 2.4018 GHz. A mixer subtracts a fixed 2.4 GHz, which leaves 1.8 MHz. A counter divides that by 4096: 440 Hz, an A. To play another note, a phase-locked loop moves the oscillator (about 107 kHz for one semitone from here), in about 0.1 ms.

In the pictures below, each arrow goes from a part of the interface to the circuit behind it. "ch." is the chapter of the report.

### The lead
![The lead: each part of the interface and its circuit](figures/21_glance_lead.png)

### The bass
![The bass: each part of the interface and its circuit](figures/22_glance_bass.png)

### The pad
![The pad: each part of the interface and its circuit](figures/23_glance_pad.png)

## Main results (simulation)

| Part | Result |
|---|---|
| Amplifier, BFP420 | 13.9 dB of gain at 2.4 GHz, reflections below -21 dB, unconditionally stable from 0.1 to 6 GHz |
| Oscillator, same transistor | 2.4 GHz for a tuning voltage of 1.48 V |
| Protection of the oscillator | a change of load moved it by 721 MHz; 15 MHz remain behind the attenuator and the amplifier |
| Phase-locked loop, ADF4153 | about 0.1 ms to change note |
| Complete voice: envelope, filter, VCA | within 1.7 dB of the playable synthesizer in each octave (2.3 dB with distortion) |

**Known limits:** board effects and phase noise are not simulated, the mixer and the divider are ideal, and the pad is only partly designed. The full list is in chapter 13 of the report.

## Play

Open the online version, or download `rack.html` and open it in Chrome. Nothing to install.

| Key | What it does |
|---|---|
| Space | play, stop |
| N | turn the letter keys into notes |
| A S D F G H J, Q W E R T Y U | the 7 notes of the key, then the same notes one octave higher |
| Z, X | octave down, up |
| hold V | accent; two keys overlapping make a slide |
| L, B, P, K | play the lead, the bass, the pad (one key = one chord), the drums |

Your notes take the place of the loop, and the loop comes back when you stop. The **?** button shows the full help. To hear the simulated circuits themselves, listen to [`out/acid_voice_rack_then_circuit.wav`](out/acid_voice_rack_then_circuit.wav): the playable synthesizer first, then the circuits.

## What is in the repository

| Folder or file | Content |
|---|---|
| `rack.html`, `sound/` | the playable synthesizer and its sound engine |
| `report/` | the report and its source |
| `qucs/` | Qucs-S schematics: amplifier, oscillator, full chain, PLL, filter, envelope, VCA and distortion |
| `rf/` | microwave part: amplifier, oscillator, full chain, isolation between the sources |
| `pll/` | phase-locked loop and its loop filter |
| `filter/`, `envelope/`, `vca/`, `pad/` | audio circuits: diode ladder filter, envelope and accent, VCA and distortion, pad (in progress) |
| `figures/`, `out/` | pictures and sounds |
| `tools/` | test and build scripts |

The scripts need [uv](https://docs.astral.sh/uv/), Node.js and Qucs-S 26.2.99 (with ngspice). Some paths are written for my computer and must be changed on another one.

Made by Nizar Yartaoui. The fonts in `report/fonts/` are under the SIL Open Font License.
