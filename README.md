# ElectricToSofistic

A synthesizer whose notes are frequency hops of a 2.4 GHz oscillator. Project for the "Circuits micro-ondes" module, ENSA de Fès.

**Everything is simulated: no circuit has been built yet.**

| Open | What it is |
|---|---|
| `rack.html` | The live synthesizer. Open it in Chrome |
| `report/Rapport_Synthetiseur_2.4GHz.pdf` | The report, in French |
| `PROJECT.md` | Plan, status, decisions and values. Start here |
| `qucs/` | Qucs-S schematics: amplifier, oscillator, full chain, filter, envelope |
| `out/acid_rack_then_circuit.wav` | The acid bass line: rack first, then the simulated circuits |

| Folder | Content |
|---|---|
| `rf/` | Microwave part: amplifier, oscillator, full chain |
| `filter/`, `envelope/` | Diode ladder filter, envelope and accent |
| `sound/` | Sound engine of the rack |
| `report/`, `figures/` | Report source and figures |
| `tools/` | Test and build scripts |

The scripts need [uv](https://docs.astral.sh/uv/), Node.js and Qucs-S 26.2.99 (with ngspice). Some paths are written for one PC and must be changed on another one.

The fonts in `report/fonts/` are under the SIL Open Font License.
