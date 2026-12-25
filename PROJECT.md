# 2.4 GHz synth rack: project file

Last updated: 2026-12-24. Update this file at the end of every work step.

## START HERE (handover, 2026-12-25)
**Where we are**
| Part | State |
|---|---|
| Microwave part (graded): amplifier, oscillator, full chain | Designed, simulated, in Qucs-S |
| Isolation between the 2.4 GHz sources | Problem found, solved with 2 buffer cells (simulated) |
| PLL (ADF4153) | Designed, simulated pulse by pulse, in Qucs-S |
| Acid voice: envelope, accent, filter, VCA, distortion | Designed, simulated together, in Qucs-S |
| Pad circuits | **Step 1 of 5 done** (volume of the notes). Architecture decided |
| Rack (`rack.html`) | Lead, bass, pad, drums, mixer. **New design (2026-12-24): one window without scrolling, dark, moving graphs.** All 143 controls kept, sound unchanged. **Live keys (2026-12-25): the letter keys play over the loop, step 1 done.** Tested in Chrome, no errors |
| Report | **Rewritten 2026-12-24 as a path, then re-checked line by line, 37 pages:** page 3 = the project at a glance (the lead view in the middle, one arrow from each part to its circuit), same pages for the bass and the pad at the end of chapter 11; annex H = our attenuator by three methods of the course; each chapter = a question, the course, the calculation, the check, the next problem. PDF also in Windows Downloads |
| Built for real | Nothing yet |
| Git | Nizar commits and pushes **himself**: give him the commands, do not commit or push. On 2026-12-24 everything up to the arpeggio rate knob was pushed. Check with `git status -sb` |

**NEXT (2026-12-25): live playing. Step 1 (playing with the letter keys) is BUILT and tested; step 2 is REC.** Before REC: Nizar plays it and says how it feels, above all the **delay** between key and sound (see "Live playing: plan and state" below). If it feels late: rewrite the master section without look-ahead (-20 ms), then check that the sound stays the same. Pad step 2 (below) comes later.

**Repository public for a while (2026-12-25):** Nizar sends the report to the teacher as it is and continues as a personal project. He makes this same repository public for the teacher, then private again later (his choice, so do not propose a second repository again). The link is in the report (cover and summary). README with the first-glance pictures in English: `figures/21` to `24`, made again with `python report/figure_vue.py en`, texts in `report/vue_en.py`. The README links to GitHub Pages (`rack.html` online, tested from a web address): to turn on in Settings, Pages. When the repository is private again, both links stop working.

**New cover of the report (2026-12-25, chosen by Nizar, in the report):** a cubist line drawing. A man in black and cream looks to the left and listens; his headphone is a Smith chart, its red cable goes to the synthesizer, the circles behind him are a radio wave. Colour on the left, text on the right. Drawn by `report/couverture.py` -> `report/svg/couverture.svg` (vector, no photo, no logo). If the drawing moves, check the text positions in `rapport.typ`. He tried and rejected: the Minimoog photo, a version painted by hand, a version with colour on the face. Other ideas kept in `_covers/` (not in git): `o1.py` guitar, `o3.py` one single line, `o2c.svg` colour on the face.

**Last things done (2026-12-25):** report at 37 pages: first-glance pages (lead p. 3, bass p. 26, pad p. 27), annex G (matching) and annex H (attenuator by three methods of the course), course coverage checked page by page, two limits added (five sources at 2.4 GHz; 6 pad notes in the circuit, 14 in the rack). He found the first-glance page good. Still wanted in the report: one screenshot of the Qucs-S window, taken by him; new pictures of the rack after the live keys (then run `report/figure_vue.py` again).

**Later (circuits): pad step 2, the note generator.** What to do:
- Model the FPGA logic at 4 MHz: for each of the 6 notes, two saws (counters that restart after n clocks, detuned by another n), pulse with variable width, sub one octave down, mix, 1-bit output (sigma-delta), RC filter, then the VCA of step 1 (`pad/padvca.py`, input about +/-1.65 V).
- Compare the spectrum with the rack's oscillators (`sound/pad.js`), check noise, tuning of all notes, detune, vibrato (n rewritten by the microcontroller), and complete silence of a finished note.
- (`PDIV` in `rack.html` is already 600; largest pitch error 0.28 cent from C2 to C7.)
- Then steps 3 to 5 (section "Pad: architecture and circuits").

**What comes after, in order**
1. Pad circuits, steps 2 to 5
2. ~~Cleaner dashboard + live visualisations~~ done, to adjust with Nizar's remarks
3. Rest of the audio path as circuits: /4096 divider with saw, square and sub outputs
4. Study: 5 separate 2.4 GHz sources are needed today; how to go down to 3
5. Drums or Nizar's own samples; saving patterns, WAV recording, MIDI
6. Build plan: exact parts (check that each one can be bought), prices, power supply, RF PCB with shielding, tests
7. Report: later, add the rest of the pad and the build plan. ([Z] [Y] [h] matrices and the line section are done.)

**Questions still open for Nizar:** the deadline (the report cover says December 2026)? What to change in the sound, and which music? Ready-made LFO effects ("trance gate", "dubstep bass"): offered, no answer.

**Do not bring up again** (Nizar, 2026-12-24): the teacher's agreement, the presentation, building a real circuit for the grade.

**How Nizar likes to work:** talk first when he asks to talk, and do not change anything until he says yes. Short, simple English. Explain what to click. Document after each step.

**Git:** branch `main`, private repository https://github.com/nizaryart/ElectricToSofistic. **No line about Claude in commits or pull requests** (Nizar's rule). Before a commit: `bash tools/qucs_sync.sh`. The push uses the Windows GitHub login (repository setting). From a script: `WSLENV=GCM_INTERACTIVE GCM_INTERACTIVE=never GIT_TERMINAL_PROMPT=0 git push`. Before making it public: hide the commit email, and check the names in the report.

**Method that works:** Python script that writes an ngspice netlist -> checks (including temperature and part tolerances) -> generated Qucs-S schematic, run and compared with the script -> values copied into the rack -> figure -> this file and `REPORT_NOTES.md`.

**What the course covers** (`Downloads/Micro-ondes.pdf`, scanned handwritten notes of a student, read 2026-12-24): [Z], [Y], [h], [T], [S] matrices, line section, unilateral gain G1 G0 G2, LC matching on the Smith chart with reduced x and b, K and stability circles, cascade with [T], noise (title only). No microstrip, no oscillator, no PLL. `rf/cours.py` redoes our amplifier and chain with these methods.

**Audit of 2026-12-24.** Amplifier: 0.5 dB compression at its real drive (-4.6 dBm), +10.9 dBm at 1 dB compression, 13.94 to 13.88 dB from 0 to 50 C, noise figure 4.1 dB. Matching adds under 0.5 dB of gain; its real use is to remove reflections. The chain divides load changes seen by the oscillator by 75 ([T] cascade), frequency pulling by 48 (transient).

**Weak points left:** no board parasitics (C7 0.2 pF is NOT critical: 0.3 pF more still gives -18 dB, checked in `rf/ligne.py`); mixer and divider ideal; isolation between the 2.4 GHz sources needs shielding, not simulated; **number of 2.4 GHz sources: 5** (two lead oscillators, bass, fixed 2.400 and 2.398 GHz), so 5 PLLs and 5 oscillators to build. To study: one common fixed source for lead and bass, and dropping the 2nd lead oscillator, would leave 3.

**Keep in mind**
- Nizar writes in simple English. Use short, plain explanations, and say what to click and what to expect.
- Keep every existing control; add, do not remove.
- Test the rack from its real `file://wsl.localhost/...` path: Chrome refuses `blob:` scripts there, so the engine loads from a `data:` URL.
- After editing `sound/voice.js` or `sound/pad.js`, run `python3 sound/build.py`, then recheck the mix (target about -14 LUFS).
- Qucs-S: write `1000k`, not `1M`. Oscillator runs need `reltol=1e-4`. A library part's pins come out as 1 = top left, 2 = top right, 3 = bottom left.
- C: is almost full (about 7 GB free). D: has room.
- Say clearly what is simulated, modelled or only assumed.

**Tools** (from the `synth` folder)
| Command | Use |
|---|---|
| `bash tools/rack_test.sh` | Tests the rack in headless Chrome, two parts at a time (90 s): every style and pad sound, the chord buttons, the LFO, the arpeggio rate, then mouse + keyboard + graphs. Trust the note counts only when "audio clock" is near 100 %: with more copies at once this laptop falls behind (old page too: 82 %) |
| `bash tools/rack_shot.sh wave:pad:1536x739` | Pictures of the rack while it plays (style:view:size), with errors, picture rate, and texts that do not fit. Nizar's window is about 1536 x 700 to 740 |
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
- A rack of instruments: arpeggiator lead, bass, pad, drums. We refine it together, step by step. Work with Nizar: talk first when he asks to talk, build when he says yes.

## The idea
Lead and bass: each note is a frequency hop of a 2.4 GHz synthesizer. Mixing it with a fixed 2.4 GHz signal and dividing by 4096 gives the audio note. Pad: each note is the fixed 2.4 GHz source divided by a whole number (frequency division, no hop).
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
- [x] PLL designed with a real chip and real loop filter; isolation problem found and solved with a second buffer cell; VCA and distortion designed; the whole acid voice runs as circuits (2026-12-24)
- [x] Pad in the rack, tested in Chrome in all 4 styles
- [x] New rack design: one window, moving graphs, nothing removed (2026-12-24)
- [x] Rack: pad notes and chords chosen by hand in the key, "Same chords as the others" on pad and lead, LFO (tremolo, wobble, vibrato) on lead, bass and pad, arpeggio rate
- [x] Pad circuits, step 1: volume of the notes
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

## Live playing: plan and state (2026-12-25)
**His request:** QWERTY keyboard. Keep everything as it is; "when i play, the note i play goes and when i remove my hands it loops like we have". And a record / save-note switch: when on, what he plays is recorded and loops in sync. "Let s reason to do it correctly."

**Decided with him ("okay do these"):** his note replaces the loop; only the notes of the key; the loop comes back after one beat of silence, on a beat; the changes to the first plan below.

### Step 1: playing (done)
| Key | What it does (Keys on) |
|---|---|
| N, or the **Keys** button | turns the letter keys on and off; off = the rack as before |
| A S D F G H J / Q W E R T Y U | the 7 notes of the key / one octave higher. Pad: one key = one whole chord. Drums: A S D F = kick, snare, clap, hat, on top of the loop |
| Z X | octave down, up (kept for each instrument, at most 2) |
| hold V | accent (not Shift: 5 presses open the Sticky Keys window of Windows) |
| second key while the first is down | slide; releasing it slides back |
| L B P M, **K** drums, **O** 2.4 GHz | views. K and O always work; D and R open views only when Keys is off |
| Space, 1 to 7, 0 | as before |

- The keys play the instrument of the open view; in the mixer and the 2.4 GHz view, the last one. A strip above the steps shows the keys, the note names, the notes of the current chord (coloured) and the state; it can be played with the mouse.
- **How the loop hides:** the rack goes on sending the loop's notes. The engine drops them while a key is down (message `k`) and, after the last key (message `up`), until a given time. So nothing has to be cancelled, whatever is already waiting. The pad's chord is now sent at every step, so it can come back in the middle of a held chord.
- **Return:** one beat of silence, counted from what the ears hear (output delay subtracted), then the next beat: 0.5 to 1 s at 120 BPM. The first idea, "on the next beat", was wrong: simulated phrases (120 BPM, human timing) show the loop jumping in between 47 to 50 % of notes played on every beat; with one beat of silence, 0 %.
- Works with the rack stopped too; the graphs, the PLL numbers and the notes follow the hands.
- **Checked:** without keys the engine gives exactly the same samples as before (lead, bass, pad); `PART=keys PORT=8756 bash tools/rack_test.sh` tests all of it in Chrome; loop back 0.00 ms from a beat.
- Real build: same thing, the microcontroller sends another N to the PLL (0.1 ms).

### The delay, measured (hidden and muted Chrome, his PC)
About **75 ms** from key to sound: 50 ms Chrome and Windows (10 + 40, may differ with his headphones), **20 ms our own master section** (each compressor looks 6 ms ahead, each 4x waveshaper 4 ms: 4 + 6 + 6 + 4), about 5 ms the page. 10 ms is comfortable, 20 ms already worse (Jack et al.). The 20 ms can be removed by writing the master as our own block without look-ahead; the sound must then be compared. Wired headphones, not Bluetooth.

### Step 2: REC (next)
- **Enter** = REC on / off at any moment; if the rack is stopped, 4 clicks first. Loop of 4 bars like the chords (choice 1, 2, 4).
- Notes go to the nearest 1/16 (with the swing). Keep the real time of the key too, so that this can be changed later.
- Tap along to a few clicks once: the average difference is subtracted from every recorded note.
- A new note replaces the old one at the same step. **The silence after the hands hides only the original pattern, never notes already saved**; otherwise adding one note would erase two beats of the first take.
- **Backspace** = removes the last phrase (from the first key until the loop comes back), again = the one before. The original pattern is a separate layer, never erased.
- Loops are saved in the browser by themselves (today nothing survives closing the page).
- Each saved note: step, degree of the key + octave (so it follows a change of key), length, accent, slide.
- Traps: a note played a little early must not sound twice in the same pass; a note just before the end of the loop belongs to its first step.
- Later: "keep that" key = saves what was just played even with REC off (Capture in Ableton Live).

**After REC:** 3. mutes, solo, sweep (hold), fill (hold), break (hold, back on the first beat of the next bar), tap tempo, each waiting for the beat, with free keys (C, I, comma, ...); 4. six scenes; 5. WAV recording; 6. MIDI controller if he has one (not answered: assume none). Then new pictures of the rack for the report (`report/figure_vue.py`).

**Research (2026-12-25):** [Ableton Live manual, Recording New Clips](https://www.ableton.com/en/manual/recording-new-clips/): the record button switches between playback ("you can play along without being recorded") and overdub ("the notes you play are added into the looping clip"), record quantization, undo removes the last take, count-in, Capture MIDI adds what was just played. [KeyStep Pro review, Sound on Sound](https://www.soundonsound.com/reviews/arturia-keystep-pro): overdub or overwrite; after its loop effect "playback resumes at the point it would have reached if uninterrupted". [Jack et al. 2018](https://qmro.qmul.ac.uk/xmlui/bitstream/handle/123456789/44614/Jack%20Action-sound%20Latency%202018%20Accepted.pdf?sequence=1), percussion: 10 ms acceptable, 20 ms or 10 +/- 3 ms worse. Not found: how these machines mix live keys with a running loop, so rules 1, 2 and 6 are ours.

## Pad (2026-12-24, `sound/pad.js`)
Up to 5 notes per chord, 14 sounding at once so that chords overlap; notes common to two chords keep sounding. Per note: 2 oscillators (saw to pulse, variable width) + sub + VCA. Shared: diode ladder, LFO, 3-line ensemble; then mixer strip and its own 4 s hall. About 11 to 19 % CPU (test PC).
Live controls: 6 sounds (starting points: strings, moving pulse, dark drone, slow sweep, glass, stab), 4 voicings, added 7th / 9th, octave, step row (play / hold / fade), 26 sound knobs, ducking, volume, mute, mixer strip.
**Notes chosen by hand** (Nizar's request: freedom, always in the key, without adding complexity): a Chord row (the 7 chords of the key + Auto, keyboard 1 to 7 and 0) and a Notes row (the 7 notes of the key; lit = playing, click to add or remove). It acts at the next step, and follows the key and scale. Choosing a Style returns to Auto.
**"Same chords as the others" button, on the pad and on the lead** (Nizar's request). On: it shares one chord with the others, and a chord clicked there moves everybody, bass included. Off: it keeps its own chord. The lead then shows the same Chord and Notes rows as the pad, and its arpeggio uses those notes. Start: lead on, pad off. Turning the pad off gives the progression back to the others.

## Pad: architecture and circuits (started 2026-12-24, `pad/`, figure 16)
Fixed 2.4 GHz source -> / 600 inside its own PLL chip -> 4 MHz -> note generator in a small FPGA (6 notes, each / n) -> 6 volume controls added together -> our diode ladder -> ensemble (3 delay chips) -> mixer.

**Choices and why** (research of 2026-12-24)
- **Divider: no extra chip.** The uPB1507 (/256) chosen first is obsolete, with no stock at DigiKey. The ADF4153 already divides 2.4 GHz by 600, and its MUXOUT pin can output that signal ("N DIVIDER OUTPUT", datasheet Rev. G, Table 9). Rounding error: 0.1 cent at 440 Hz, 0.43 at 2 kHz, 0.87 at 4 kHz. To check on the real chip: the width of the pulses. To say honestly: this 4 MHz is locked to the quartz, as the 2.4 GHz itself is. Spare solution: HMC363S8GE (/8, DC to 12 GHz, listed as active) followed by a counter.
- **Envelopes, LFO and filter movement computed by the microcontroller.** One knob must act on all the notes at once; analog envelopes would need 6-gang pots. The Roland Juno-106 does the same: its firmware updates the envelopes 238 times per second (source: guide of the KR-106 emulator). Ours: 3,800 times. The sound itself stays analog (VCA, filter), so the pad needs no separate LFO circuit.
- **6 voices instead of 5.** Three LM13700 contain 6 amplifiers, so the sixth is almost free (the Juno also has 6). The rack lets 14 notes fade together. Fading notes cut at a chord change, all keys and progressions of the rack: chords of 3 notes, none; 4 notes with "Smooth changes", 0.45 on average (1.36 with 5 voices); 4 notes in the other voicings, about 1.5; 5 notes, 0.9 to 3. With 8 voices (4 chips), none for 3 and 4 notes. **Recommendation: 6 voices, the rack stays as it is, and the limit is written in the report.** Nizar has not confirmed yet.
- **Note generator in an FPGA** (Tang Nano 9K board or similar, free tools), one output pin per note, 1-bit signal + RC filter. Because a wave always lasts a whole number of clock periods, its unwanted frequencies fall exactly on its own harmonics, so nothing sounds out of tune. The other way, one analog saw circuit per oscillator as in the Juno (Pico DCO projects), would need 12 of them.
- **Ensemble:** V3207 (1024 stages) covers our 4.6 to 12.5 ms with a clock of 41 to 113 kHz.

**Plan:** 1. ~~volume of the notes~~ done; 2. **next: note generator** (saw, pulse, sub, logic simulation; it must also silence a finished note; then change the rack's constant from / 256 to / 600, `PCK` in `rack.html`, inaudible); 3. chord through the ladder: overload, level, the Drive knob; 4. cutoff control from the microcontroller (envelope + wobble); 5. whole chord against the rack, Qucs-S schematics, report.

**Step 1, values:** Raspberry Pi Pico (RP2040), 12-bit PWM at 30.5 kHz with the rounding error carried over; per note 4.7 k + 100 nF, 4.7 k + 47 nF, 10 k, one op-amp section + BC557, half an LM13700 (10 k, 2 x 1 k, 22 k), 1 uF; one common op-amp with 39 k. For 6 notes: 3 x LM13700, 2 x TL074, 6 x BC557.

**Step 1, results** (`check_padvca.py`; the rack's values are read inside `pad.js`)
- Volume against the rack: 0.02 to 0.15 % rms on slow sounds, 0.9 % on the stab. The smoothing delays everything by about 1 ms: on the 5 ms attack this is a 21 % difference for an instant, only a time shift.
- Steps in the quiet tail: -98 to -116 dB (-85 dB without the error carry-over). PWM ripple -64 dB, at 30.5 kHz.
- Gain follows the control down to 0.1 %. Distortion 0.07 to 0.31 %. Six notes with real part errors: 0.19 dB apart. Noise of 6 notes 72 dB below 1 V rms.
- On/off click of a silent note: 12 mV, 27 mV with a 2 mV offset, for a note of about 1 V.
- Limit: an op-amp offset of up to 10 mV lets a stopped note through at about -50 dB. This is why the note generator must silence it.

**Sources:** [thea.codes, Juno oscillators](https://blog.thea.codes/the-design-of-the-juno-dco/), [KR-106 guide](https://kayrock.org/kr106/guide.html), [pico-dco](https://github.com/polykit/pico-dco), [uPB1507 at DigiKey](https://www.digikey.com/en/products/detail/cel/UPB1507GV-E1/262756), [HMC363](https://www.analog.com/en/products/hmc363s8g.html), [V3207](https://www.coolaudio.com/docs/COOLAUDIO_V3207_DATASHEET.pdf). Not found: how a real Juno-106 treats a fading note when it needs its voice.

## Rack design (2026-12-24)
**What Nizar asked:** keep everything, think only of the design, one window instead of a long page, graphs that move and show what happens, style like the Vital synthesizer as a starting point, clean.

**Layout**
- Top bar: Play, style, key, scale, chords, tempo, swing, chord of the moment, output wave, loudness, help (?).
- Left: Lead, Bass, Pad, Drums, Mixer, 2.4 GHz. Each one shows its live signal, its volume and a mute button. A click (or L, B, P, D, M, R) opens it in the middle.
- Middle, same order everywhere: upper row = path of the sound (2.4 GHz source, oscillator, filter, distortion or space, output), lower row = what plays and moves it (notes, envelope, LFO).
- Bottom: all the steps of all the instruments, PLL outputs, spectrum.

**Every graph shows real values, no animation for decoration**
- Filter: the real response of our diode ladder (same equations as `sound/voice.js`, checked against the engine to 0.1 dB; where the filter sings by itself, the loop gain is limited as saturation does). Bright curve = where the filter is now, dashed = where the knob is, grey = spectrum of the sound.
- Envelope and LFO dots, bars of the pad's notes and the white arcs around the knobs come from the sound engine, 47 times per second.
- Hop of the PLL in slow motion, notes played, distortion curve with the part in use, echo, ensemble, drums, ducking, equalizer of each channel, meters.
- 2.4 GHz view: the whole chain with live values (N, Vtune, GHz, MHz, Hz), carriers, VCO curve and buffer gain (ngspice).

**Handling:** knobs: drag, Shift = fine, wheel, double-click = value of the style. The filter curve and the envelope points can be dragged. Steps: drag to paint, right-click to clear.

**Checks:** 143 controls before and after, 568 style values identical, engine output identical sample by sample, loudness within 0.4 dB (random notes), 61 graphs without error, no scrolling from 1300 x 570 upward. About 2 ms of drawing per picture, 60 per second. If the computer is slow, notes are prepared up to 0.4 s ahead (0.14 s normally) and the graphs slow down first.

## Arpeggio rate (2026-12-24)
**This is the effect Nizar was trying to remember:** the speed of the arpeggio, not the tempo. Made the way he asked: **one knob with the note values marked on it** (1/2, 1/4, 1/4T, 1/8, 1/8T, 1/16, 1/16T, 1/32; T = triplet) and a **Lock** button.
- Lock on (start, at 1/16, the old behaviour): the knob only stops on the marks, and the notes stay exactly on the beat. The lead reads its 16 steps, accents and slides at that speed; triplets restart the steps at each bar; 1/16 and 1/32 follow the swing.
- Lock off: the knob glides between the marks, the marks stay visible, and the notes are not tied to the beat. The readout gives the notes per second. The knob keeps its place when the tempo changes, so the speed follows the tempo.
- A click on a mark goes to it. Switching the lock on goes to the nearest mark. Bass, pad and drums never change.

Checked in Chrome at 180 BPM with 30 % swing: right number of notes, timing error 0.000 ms when locked, 12.000 per second measured for 12 when free (`rack_test.sh`, part rate). Real build: only the microcontroller's program. At 1/32 and 128 BPM a note lasts 59 ms, the PLL needs about 0.1 ms.

## LFO, one for each of lead, bass and pad (2026-12-24)
Added while we were looking for the name of the arpeggio rate; Nizar keeps it. He chose **tremolo** (sound on/off, with its own speed, not the tempo). Knobs: Tremolo (volume), Wobble (filter, up to 4 octaves), Vibrato (pitch, up to 50 cents); the pad also has pulse width. Shapes: sine, triangle, falling saw, square (on/off), random. Rate: free from 0.03 to 20 Hz, or tied to the bar (1 bar to 1/32, triplets). A lamp shows the real wave: the engines now send it to the page about 45 times per second, which is the start of the live visualisations.
Amounts start at 0 on lead and bass, so the old sound is unchanged. `node sound/test_lfo.mjs` and `rack_test.sh` (part lfo): 3.00 and 7.02 per second measured for 3 and 7 Hz, 3.99 for 1/8 at 120 BPM, full silence between pulses.
Real build: a slow wave computed by the microcontroller (as for the pad); tremolo = into the VCA control, wobble = into the filter's 1 V per octave input, vibrato = rewriting the PLL divider. **Not simulated as a circuit.**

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

## Physics worked out for the report (2026-12-24, `rf/parcours.py`, `ligne.py`, `condition.py`, `tampon.py`)
- **TP1 link:** Nizar's TP1 ends with "adaptation bilaterale simultanee, puis lignes microruban": the project does both, then adds the oscillator.
- **One formula for both circuits:** Zin = Z11 + Zb + Ze - (Z12+Ze)(Z21+Ze)/(Z22+Ze+ZL). 10 ohm in the base: 29.3 + j7.3 (amplifier). 47 ohm // 1 pF in the emitter: 37.4 - 66.4 = -29.0 (oscillator).
- **Matrices read as physics:** Z12 = 2 ohm + 0.30 nH (emitter; model 1.92 ohm, 0.28 nH), Y12 = 0.20 pF (collector-base; model 0.19), h21 = 8.5 at -120 degrees, fT about 20 GHz.
- **Separate or simultaneous matching:** 14.01 or 14.08 dB. Matching brings only 0.4 dB here, 10 dB in TP1.
- **Line version of the amplifier** (`amplifier_lignes.sch`, same result in Qucs-S): 0.9 pF + 24.1 degrees (4.6 mm on FR4) at the input, 22.3 degrees (4.3 mm) + 8.2 nH at the output. 13.98 dB, -22.3 / -20.0 dB, K at least 1.39, two components fewer. The full chain keeps the coil version.
- **Oscillation by hand:** 2.433 GHz and 1.05 ns growth, against 2.442 GHz and 1.08 ns in ngspice; tuning curve within 0.9 to 1.8 %.
- **Load 25 to 200 ohm moves the oscillator by:** nothing 721 MHz, amplifier alone 332, attenuator alone 25, both 15. Reason: the change seen by the oscillator is S12 x S21 x (change of the load). S12.S21 = -8.9 dB (amplifier), -29.0 (attenuator), -37.8 (both).
- **15 MHz is still more than one note:** the load is protected, not perfect. The mixer should vary much less, and the PLL corrects the rest.
- **Why -21 dB and not zero reflection:** the matching cells alone give under -40 dB; the 10 pF coupling capacitors (6.6 ohm) and the bias network bring it to about -22 dB.
- **Oscillation conditions:** "product of reflections > 1 with zero phase" and "total R < 0, total X = 0" are the same only in steady state; at start-up they are close (1.26 at 4 degrees).
- All these are recalculated by `rf/verif_rapport.py`.
- **Course coverage checked page by page (2026-12-25):** all 7 chapters of the notes are used. Added that day: full gain formula GT, output reflection, source stability circle, pi network, transfer matrix ABCD, S matrix of a parallel element, [S] to [T] and back. Attenuator: 0.1895 = -14.45 dB by all three methods.

## PLL (designed 2026-12-24, `pll/`, `pll.sch`)
ADF4153, numbers from its datasheet Rev. G (Nizar's copy in Downloads). Reference 20 MHz / 5 = PFD 4 MHz, MOD 4000, step 1 kHz, prescaler 8/9, RSET 5.1 k, charge pump 0.625 mA, VP 5 V, low spur mode.
Loop filter: C1 1.5 nF, R2 1.2 k + C2 22 nF, R3 1.2 k, C3 470 pF. Crossover 18.9 kHz, phase margin 54.2 degrees, closed loop 31.6 kHz. Same result in Qucs-S.
- 300 builds (C 5 %, R 1 %, pump 5 %, Kvco 15 %): margin 52.8 to 55.4 degrees, crossover 16 to 22 kHz.
- Hops of 0.17 to 7.2 MHz: within 5 cents in 73 to 122 us, no cycle slip (phase error at most 22 ns of 250).
- Spurs in the pulse-by-pulse model: about -55 to -65 dBc at 2.4 GHz, so about -130 dBc after /4096 (the division takes off 72 dB).
- Pitch error of the 1 kHz step: up to 1.2 cents on the lead, 4.1 on the lowest bass notes.
- The chip accepts -8 to 0 dBm: a 180 ohm resistor from the output gives it about -5 dBm.
- **Slide corrected:** a slow loop filter cannot do it. An octave would build up about 15 turns of phase error, the detector handles 1. Instead the microcontroller rewrites the divider every 50 us along the same curve: 1.4 cents rms from the rack's slide. The rack's sound does not change.
- Lead reference 2.400 GHz, bass 2.398 GHz.

## Isolation between the 2.4 GHz sources (found 2026-12-24, `rf/isolation*.py`)
**Problem:** each oscillator is only 0.17 to a few MHz from its fixed reference. If the reference leaks into it, it locks onto it and the note disappears. ngspice: a leak of -42 dBm at the oscillator pulls it over about +/-2 MHz, and this range halves every 6 dB. With one pad + amplifier and an ASSUMED 25 dB of isolation in the mixer, the leak is -53 dBm: range +/-560 kHz. Checked on the full chain: A1 on the bass (225 kHz away) locks.
**Fix: two pad + amplifier cells in cascade** ([T] matrices): S12 -37.2 to -74.4 dB, gain only -1.1 dB, K 2955. Leak -90 dBm, range +/-8 kHz. Checked on the full chain with a leak 37 dB lower: no lock.
This needs shielding and separate supplies, because other paths (board, supply) must stay below -90 dBm too. Reserve idea: divide by more than 4096, which moves the notes further from the reference.

## VCA + distortion values (designed 2026-12-24, `vca/`, `vca.sch`)
VCA: LM13700 (own model `ota.lib`: 9320 uS against 9600 typical, peak 490 uA against 500). Contour: R1 1 M, C1 3.3 uF + R2 820 k, accent 10 k pot + 680 k, 620 k to ground, 6.8 nF. Follower with 1N4148, 4.7 k, 220 nF, 27 k into a BC557. Input 1 uF + 10 k, 2 x 1 k, diodes fed by 22 k, output 120 k. Offset trimmer through 1 M.
Distortion: 75 k / 8.2 k, gain 1 + 60 k pot / 1 k, 2.2 k, one 1N4148 against two, tone 1.6 to 32 k with 10 nF, output gain 4.3. Bypass switch.
- Volume shape within 3 % of the rack; gain 3.15; THD 0.06 % at 0.3 V, 0.65 % at 3 V; gain 3.18 to 3.12 from 5 to 45 C; 12 builds 3.11 to 3.23; click 35 mV; noise 83 dB below 3 V rms.
- **Whole acid voice as circuits** (envelope + filter + VCA + distortion) against the rack: within 1.7 dB per octave band clean, 2.3 dB with 34 % distortion (`out/acid_voice_rack_then_circuit.wav`: rack then circuit, clean, then distorted).

## Simulation accuracy
Oscillator runs need `reltol=1e-4`. The default 1e-3 shifts the frequency by up to 100 MHz.

## Limits to state honestly
- The filter, the envelope, the VCA, the distortion and the PLL are simulated, not built. TL074 model is simplified; its own noise is not included.
- The live rack is a real-time model, not ngspice running live. Its amplifier curve is a stored ngspice result and does not change the sound.
- The rack uses a simple PLL curve; `pll/` has the detailed model. VCO noise (assumed value) is inaudible after /4096. The mixer's 25 dB isolation is an assumption.

## Build view (candidate parts, to verify before buying)
| Block | Real parts |
|---|---|
| Arpeggiator, sequencer, drums | Microcontroller, e.g. Raspberry Pi Pico |
| PLL control | Fractional-N PLL chip for an external VCO, e.g. ADF4153, + quartz reference |
| VCO, pad, amplifier | Our design with **two** pad + amplifier cells: 3 x BFP420, SMV1231. Needs a proper RF PCB and shielding |
| Fixed 2.400 and 2.398 GHz | Two more VCO + PLL. The first one also feeds the pad (MUXOUT pin, 4 MHz) |
| Mixer | Small 2.4 GHz mixer, to choose |
| Divide by 4096 | 74HC4040 (12-stage counter): square output; its top bits + R-2R resistors give the saw |
| Sub-oscillator | One more divide by 2 (74HC74) |
| Slide | The microcontroller rewrites the PLL divider every 50 us |
| Filter | **Designed:** 12 x BC547 (sorted into matched pairs), 2 x TL074, +/-12 V supply |
| Envelope, accent | **Designed:** 5 x BC547, BC557, 4 x 1N4148, TL074, 78L08. Resonance pot must be a dual 100 k |
| VCA | **Designed:** half an LM13700, 1 x TL074, BC557, 2 x 1N4148 |
| Distortion | **Designed:** 1 x TL074, 3 x 1N4148, bypass switch |
| Pad | Raspberry Pi Pico, FPGA board (Tang Nano 9K, about 15 to 22 dollars), 3 x LM13700, 2 x TL074, 6 x BC557, ladder filter as above |
| Pad ensemble | 3 x V3207 delay chip (Coolaudio, still made, often out of stock) + clock drivers |
| Mixer, EQ | Op-amps; simple bass/treble controls instead of full EQ on every channel |
| Echo, reverb | Echo chip such as PT2399; reverb from a spring tank or a small DSP |

Cost to remember: each moving oscillator needs its own VCO + PLL: lead with 2 oscillators + bass = 3. The two fixed frequencies (2.400 and 2.398 GHz) need 2 more. Total 5; see "Weak points left" for how to save some. The pad adds none: it uses the fixed 2.400 GHz source.

## Open questions
- See START HERE for the main ones. Also: does Nizar own a TD-3-AM (a recording would help match it)? Alone or in a group (the report cover shows only his name)?
- The video link Nizar mentioned at the start never came through.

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
| `pad/padvca.py`, `check_padvca.py`, `draw_arch.py` | Pad circuits, step 1, and the architecture drawing (`fr` for the report) |
| `pad/count_cut_notes.mjs` | Counts the fading notes that a pad with 5, 6, 8 or 10 voices would cut |
| `sound/test_lfo.mjs` | Checks of the LFO |
| `sound/pad.js`, `test_pad.mjs` | Pad engine and its checks |
| `out/acid_voice_rack_then_circuit.wav` | The whole acid voice: rack then circuit, clean then distorted |
| `sound/test_voice.mjs`, `plot_filter.py` | Checks and report figure for the voice |
| `sound/plot_mix.py`, `out/mix_*.wav` | Mix figure and recordings of the rack, before and after |
| `report/rapport.typ` | The report (Typst). `bash report/build.sh` builds the PDF; `bash report/build.sh figures` also redraws the French figures |
| `REPORT_NOTES.md` | Material for the report |
| `rf/analyse.py`, `plot_stability.py` | S-parameters, K, stability |
| `rf/match_amp.py`, `final_amp.py` | Matching, final amplifier check |
| `rf/osc.py`, `final_osc.py` | Oscillator simulation, tuning curve, load pulling |
| `rf/cours.py` | Amplifier and chain with the course's methods, noise, cascade |
| `rf/parcours.py`, `ligne.py`, `condition.py`, `tampon.py` (+ json) | Physics of the report: matrices, line section, oscillation by hand, buffer comparison |
| `rf/verif_attenuateur.py` | Attenuator by [Z], ABCD and [S]/[T], source circle, full gain formula |
| `report/couverture.py` | Draws the cover of the report (`svg/couverture.svg`), run by `bash report/build.sh figures` |
| `report/figure_vue.py` | The three first-glance pages (lead, bass, pad). Uses `report/svg/rack.png`, `rack_basse.png`, `rack_nappe.png` (1920 x 924, from `SCALE=1.25 bash tools/rack_shot.sh acid:bass:1536x739`; a small graph can be empty in such a picture because the window is resized at the last moment, the rack itself is fine): **after any change of the rack's design, take a new picture, then run it again** (the frames are placed in pixels of that picture) |
| `rf/verif_rapport.py` | Independent check of the report's claims, from the S-parameters only |
| `rf/make_qucs_lignes.py` | Writes `amplifier_lignes.sch` |
| `report/figures_parcours.py` | Figures of those calculations (`build.sh figures` runs it) |
| `figures/17_rack.png`, `18_rack_rf.png`, `19_rack_bass.png`, `20_rack_pad.png` | Pictures of the rack, used in the report |
| `pll/pll.py`, `check_pll.py`, `make_qucs_pll.py` | PLL design, pulse-by-pulse simulation, checks, Qucs-S schematic |
| `rf/isolation.py`, `isolation_chain.py`, `isolation_fix.py` | Leak between the 2.4 GHz sources: limit, check on the full chain, cascade fix |
| `vca/vca.py`, `check_vca.py`, `voice_full.py`, `make_qucs_vca.py` | VCA + distortion, checks, whole voice against the rack, Qucs-S schematic |
| `tools/qucs_read.py` | Reads Qucs-S result files |
| `rf/final_chain.py` | Full chain tuning curve and note hops |
| `rf/make_qucs.py`, `make_qucs_osc.py`, `make_qucs_chain.py` | Generate the Qucs-S schematics |
| `figures/` | Report figures, made by `draw.py` and the rf scripts |
| `C:\Users\pc\QucsWorkspace\Synth_prj` | Qucs-S project: `amplifier.sch`, `oscillator.sch`, `full_chain.sch`, `diode_ladder.sch`, `envelope.sch`, `pll.sch`, `vca.sch` |
