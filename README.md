# ElectricToSofistic

A synthesizer whose notes come from 2.4 GHz oscillators: frequency hops for the lead and the bass, frequency division for the pad. Project for the "Circuits micro-ondes" module, ENSA de Fès.

**Everything is simulated: no circuit has been built yet.**

| Open | What it is |
|---|---|
| `rack.html` | The live synthesizer, in one window. Open it in Chrome (picture: `figures/17_rack.png`) |
| `report/Rapport_Synthetiseur_2.4GHz.pdf` | The report, in French |
| `PROJECT.md` | Plan, status, decisions and values. Start here |
| `qucs/` | Qucs-S schematics: amplifier, oscillator, full chain, PLL, filter, envelope, VCA and distortion |
| `out/acid_voice_rack_then_circuit.wav` | The acid bass line: rack then simulated circuits, clean then distorted |

| Folder | Content |
|---|---|
| `rf/` | Microwave part: amplifier, oscillator, full chain, isolation between the sources |
| `pll/` | PLL and its loop filter |
| `filter/`, `envelope/`, `vca/` | Diode ladder filter, envelope and accent, VCA and distortion |
| `pad/` | Pad circuits (in progress) |
| `sound/` | Sound engine of the rack |
| `report/`, `figures/` | Report source and figures |
| `tools/` | Test and build scripts |

The scripts need [uv](https://docs.astral.sh/uv/), Node.js and Qucs-S 26.2.99 (with ngspice). Some paths are written for one PC and must be changed on another one.

The fonts in `report/fonts/` are under the SIL Open Font License.
