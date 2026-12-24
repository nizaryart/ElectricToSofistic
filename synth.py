#!/usr/bin/env python3
"""Arpeggiator -> 2.4 GHz frequency-hopping PLL -> mixer -> /4096 -> filter -> WAV.

The 2.4 GHz carrier is not sampled directly: each PLL is simulated by its frequency
deviation around F_LO (baseband-equivalent model), using a linear 2nd-order loop.

Run:  uv run --with numpy --with scipy --with matplotlib synth.py --help
"""
import argparse, os
import numpy as np
from scipy import signal
from scipy.io import wavfile

F_LO = 2.4e9        # fixed PLL 2 (Hz)
DIV = 4096          # audio divider
F_PFD = 4e6         # phase-detector frequency (from the shared quartz)
MOD = 4000          # fractional modulus -> 1 kHz frequency step
FS = 48_000         # audio rate
OS = 16             # oversampling for the PLL simulation
FSIM = FS * OS

CHORDS = {"min": (0, 3, 7), "maj": (0, 4, 7), "min7": (0, 3, 7, 10),
          "maj7": (0, 4, 7, 11), "sus4": (0, 5, 7), "dim": (0, 3, 6)}
NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def name(m): return f"{NAMES[m % 12]}{m // 12 - 1}"
def note_hz(m): return 440.0 * 2 ** ((m - 69) / 12)


def parse_note(s):
    s = s.strip().upper()
    return NAMES.index(s[:-1]) + 12 * (int(s[-1]) + 1)


def arpeggio(root, chord, pattern, octaves, steps, rng):
    up = [root + 12 * o + i for o in range(octaves) for i in CHORDS[chord]]
    if pattern == "random":
        return [int(n) for n in rng.choice(up, steps)]
    seq = {"up": up, "down": up[::-1], "updown": up + up[-2:0:-1]}[pattern]
    return [seq[i % len(seq)] for i in range(steps)]


def pll_program(hz):
    """Note -> (N, FRAC, actual RF frequency). RF is quantised to F_PFD/MOD."""
    k = round((F_LO + hz * DIV) / (F_PFD / MOD))
    return k // MOD, k % MOD, k * F_PFD / MOD


def loop_filter(bw, zeta=0.8):
    """Closed-loop H(s) of a type-II 2nd-order PLL whose -3 dB bandwidth is bw."""
    a = 1 + 2 * zeta**2
    wn = 2 * np.pi * bw / np.sqrt(a + np.sqrt(a * a + 1))
    return signal.bilinear([2 * zeta * wn, wn**2], [1, 2 * zeta * wn, wn**2], FSIM)


def pll(f_cmd, bw, L1M, rng):
    """Output frequency deviation for a commanded deviation, plus VCO noise."""
    b, a = loop_filter(bw)
    zi = signal.lfilter_zi(b, a) * f_cmd[0]
    out = signal.lfilter(b, a, f_cmd, zi=zi)[0]
    if L1M is not None:                         # 1/f^2 VCO noise = white FM
        sf = 2 * (1e6) ** 2 * 10 ** (L1M / 10)  # one-sided Hz^2/Hz
        n = rng.normal(0, np.sqrt(sf * FSIM / 2), len(f_cmd))
        out = out + n - signal.lfilter(b, a, n)  # loop high-passes VCO noise
    return out


def ladder(x, cutoff, res):
    """Two cascaded state-variable low-pass stages (24 dB/oct), time-varying cutoff."""
    g = np.tan(np.pi * np.clip(cutoff, 20, FS * 0.45) / FS)
    y = x
    for k in (2 - 1.8 * res, 1.4):
        s1 = s2 = 0.0
        out = np.empty_like(y)
        for i, (v, gi) in enumerate(zip(y.tolist(), g.tolist())):
            a1 = 1 / (1 + gi * (gi + k))
            v1 = a1 * (s1 + gi * (v - s2))
            v2 = s2 + gi * v1
            s1, s2 = 2 * v1 - s1, 2 * v2 - s2
            out[i] = v2
        y = out
    return y


def simulate(a):
    rng = np.random.default_rng(1)
    notes = arpeggio(parse_note(a.root), a.chord, a.pattern, a.octaves, a.bars * 16, rng)
    n_step = round(60 / a.bpm / 4 * FS)
    prog = [pll_program(note_hz(m)) for m in notes]
    cmd = np.repeat([p[2] - F_LO for p in prog], n_step * OS).astype(float)

    f1 = pll(cmd, a.loop_bw, a.vco_noise, rng)
    f2 = pll(np.zeros_like(cmd), 20e3, a.vco_noise, rng)
    f_if = (f1 - f2) * (1 + a.ref_ppm * 1e-6)            # mixer, shared quartz
    phase = np.cumsum(f_if) / FSIM / DIV                 # divider, in audio cycles
    square = np.where(phase % 1 < 0.5, 1.0, -1.0)
    osc = signal.resample_poly(square, 1, OS)[: n_step * len(notes)]

    t = np.arange(n_step) / FS
    gate = a.gate * n_step / FS
    amp = np.minimum(t / 0.003, 1) * np.where(t < gate, 1, np.exp(-(t - gate) / 0.01))
    cut = a.cutoff * (1 + a.env * np.exp(-t / a.decay))
    voice = ladder(osc, np.tile(cut, len(notes)), a.res) * np.tile(amp, len(notes))
    d = round(3 * n_step)                                # dotted-eighth echo
    for _ in range(2):
        voice[d:] += 0.3 * np.concatenate([voice[:-d]])
    return notes, prog, cmd, f1, f_if, 0.8 * voice / np.max(np.abs(voice)), n_step


def report(a, notes, prog, cmd, f1, f_if, n_step):
    print(f"{'note':5}{'audio Hz':>10}{'N':>6}{'FRAC':>6}{'RF GHz':>14}{'error cents':>13}")
    for m, (N, F, rf) in sorted({m: p for m, p in zip(notes, prog)}.items()):
        got = (rf - F_LO) / DIV
        print(f"{name(m):5}{note_hz(m):10.2f}{N:6}{F:6}{rf/1e9:14.6f}{1200*np.log2(got/note_hz(m)):13.2f}")
    # settling: noiseless hop, time until within 1 cent for good
    w = n_step * OS
    k = max(range(1, len(notes)), key=lambda i: abs(cmd[i * w] - cmd[i * w - 1]))
    clean = pll(cmd[(k - 1) * w:(k + 1) * w], a.loop_bw, None, None)[w:]
    bad = np.flatnonzero(np.abs(clean / cmd[k * w] - 1) > 2 ** (1 / 1200) - 1)
    ts = (bad[-1] + 1) / FSIM if len(bad) else 0
    late = "  (does NOT settle within the step)" if ts > 0.99 * w / FSIM else ""
    print(f"\nstep {n_step/FS*1e3:.1f} ms | largest hop {name(notes[k-1])}->{name(notes[k])} "
          f"settles to 1 cent in {ts*1e6:.0f} us{late}")
    return k, ts


def plots(a, notes, cmd, f1, f_if, audio, n_step, k, ts, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#c3c2b7", "axes.grid": True, "grid.color": "#e1e0d9",
                         "text.color": "#0b0b0b", "axes.labelcolor": "#52514e",
                         "xtick.color": "#52514e", "ytick.color": "#52514e",
                         "axes.titlelocation": "left", "axes.titleweight": "bold"})
    C = "#2a78d6"
    w = n_step * OS
    fig, ax = plt.subplots(3, 1, figsize=(10, 9.5), layout="constrained")
    show = min(16, len(notes))
    s = slice(0, show * w, 64)
    ax[0].plot(np.arange(len(cmd))[s] / FSIM, f1[s] / 1e6, color=C, lw=2)
    for i in range(show):
        ax[0].annotate(name(notes[i]), ((i + .5) * w / FSIM, cmd[i * w] / 1e6), (0, 6),
                       textcoords="offset points", ha="center", fontsize=9)
    ax[0].margins(y=.12)
    ax[0].set(title="PLL 1 frequency hops (first bar)", xlabel="Time (s)", ylabel="Offset from 2.4 GHz (MHz)")
    span = min(max(4 * ts, 1e-4), w / FSIM)
    n0, n1 = k * w - int(.2 * span * FSIM), k * w + int(span * FSIM)
    ax[1].plot((np.arange(n0, n1) - k * w) / FSIM * 1e6, f1[n0:n1] / 1e6, color=C, lw=2)
    ax[1].axvline(ts * 1e6, color="#898781", lw=1, ls="--")
    ax[1].annotate(f"within 1 cent: {ts*1e6:.0f} µs", (ts * 1e6, .5), (6, 0), xycoords=("data", "axes fraction"),
                   textcoords="offset points")
    ax[1].set(title=f"Settling of the largest hop, {name(notes[k-1])} to {name(notes[k])}",
              xlabel="Time after hop (µs)", ylabel="Offset (MHz)")
    f, p = signal.welch(audio, FS, nperseg=8192)
    ax[2].semilogx(f[1:], 10 * np.log10(p[1:] / p.max() + 1e-12), color=C, lw=2)
    ax[2].set(title="Audio spectrum", xlabel="Frequency (Hz)", ylabel="Level (dB, relative to peak)",
              xlim=(50, 20000), ylim=(-100, 5))
    fig.savefig(path, dpi=130)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--root", default="A3", help="e.g. A3, C#4")
    p.add_argument("--chord", default="min", choices=CHORDS)
    p.add_argument("--pattern", default="updown", choices=["up", "down", "updown", "random"])
    p.add_argument("--octaves", type=int, default=2, choices=[1, 2, 3])
    p.add_argument("--bpm", type=float, default=120)
    p.add_argument("--bars", type=int, default=4)
    p.add_argument("--gate", type=float, default=.7, help="note length, 0-1")
    p.add_argument("--cutoff", type=float, default=700)
    p.add_argument("--env", type=float, default=5, help="filter envelope amount")
    p.add_argument("--decay", type=float, default=.07)
    p.add_argument("--res", type=float, default=.6, help="0-1")
    p.add_argument("--loop-bw", type=float, default=20e3, help="PLL 1 bandwidth (Hz); ~10 gives glide")
    p.add_argument("--vco-noise", type=float, default=-120, help="VCO phase noise, dBc/Hz at 1 MHz")
    p.add_argument("--ref-ppm", type=float, default=0, help="quartz error")
    p.add_argument("--name", default="arp")
    a = p.parse_args()
    notes, prog, cmd, f1, f_if, audio, n_step = simulate(a)
    k, ts = report(a, notes, prog, cmd, f1, f_if, n_step)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
    os.makedirs(out, exist_ok=True)
    wavfile.write(f"{out}/{a.name}.wav", FS, (audio * 32767).astype(np.int16))
    plots(a, notes, cmd, f1, f_if, audio, n_step, k, ts, f"{out}/{a.name}.png")
    print(f"wrote {out}/{a.name}.wav and .png ({len(audio)/FS:.1f} s)")


if __name__ == "__main__":
    main()
