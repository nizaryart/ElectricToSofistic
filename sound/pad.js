// Pad synthesizer (AudioWorklet). Up to 14 notes at once, so a chord can fade out while the next one comes in.
// Buildable structure: every note is the 2.4 GHz source divided down (2.4 GHz / 600 / n), 2 oscillators and one VCA per note,
// then one shared diode ladder (our filter circuit) and a 3-line ensemble like the bucket-brigade chips of string machines.
{
const sat = x => { const q = x * x; return q > 9 ? 1 / Math.sqrt(q) : (27 + q) / (27 + 9 * q); };
const blep = (p, d) => p < d ? (p /= d, p + p - p * p - 1) : p > 1 - d ? (p = (p - 1) / d, p * p + p + p + 1) : 0;
const saw = (p, d) => 2 * p - 1 - blep(p, d);
const TAU = 2 * Math.PI, OS = 2, CAL = .97, NV = 14;
class PadSynth extends AudioWorkletProcessor {
  constructor() {
    super();
    this.p = { wave: .2, pw: .5, det: 10, sub: .3, air: 0, glide: 0, drift: .3, cut: 900, res: .2, drive: .2, track: .3, fenv: 1.5, fa: .8, fd: 2, fs: .5, a: .6, d: 1.5, s: .8, r: 1.8, rate: .25, lcut: .5, lpit: 0, lpw: .3, ens: .6, ensr: .5, lvol: 0, lshape: 0 };
    this.s = { ...this.p, cut: Math.log2(this.p.cut) }; this.q = [];
    this.v = Array.from({ length: NV }, () => ({ on: false, gate: 0, e: 0, st: 0, f: 0, ft: 0, a: Math.random(), b: Math.random(), h: Math.random(), w1: 0, w2: 0, g: 0, age: 0 }));
    this.fe = 0; this.fst = 3; this.lfo = new Lfo(); this.np = 0; this.kt = 0; this.ktT = 0; this.age = 0; this.nz = 0; this.wander = 0;
    this.y1 = this.y2 = this.y3 = this.y4 = this.s1 = this.s2 = this.s3 = this.s4 = this.fb = this.cl = this.e = this.hp = 0; this.z = new Float64Array(4);
    this.dl = new Float32Array(4096); this.di = 0; this.e1 = 0; this.e2 = 0; this.bl = 0; this.br = 0; this.bc = 0;
    this.bq = [0.5411961, 1.3065630].map(Q => { const w = TAU * .42 / OS, c = Math.cos(w), al = Math.sin(w) / 2 / Q, n = 1 + al; return [(1 - c) / 2 / n, (1 - c) / n, -2 * c / n, (1 - al) / n]; });
    this.live = false; this.from = 0; this.back = false;   // the same as in voice.js; back = the first chord of the loop after the hands starts like a new one
    this.port.onmessage = e => { const d = e.data; if (d.k) { this.live = true; this.chord(d.k); } if (d.up !== undefined) { this.live = false; this.from = d.up; this.back = true; this.chord({}); } if (d.p) Object.assign(this.p, d.p); if (d.n) { this.q.push(d.n); this.q.sort((a, b) => a.t - b.t); } if (d.lfo !== undefined) this.lfo.at = d.lfo; if (d.stop) { this.live = this.back = false; this.from = 0; this.q = []; for (const v of this.v) v.gate = 0; this.fst = 2; } };
  }
  chord(c) {      // c.f: the frequencies of the chord (none = release), c.trig: restart the filter envelope
    const F = c.f || [], left = [...F], old = this.v.filter(v => v.gate);
    for (const v of old) { const i = left.findIndex(f => Math.abs(f / v.ft - 1) < .002); if (i >= 0) { left.splice(i, 1); if (c.trig) v.st = 0; } else v.gate = 0; }   // notes common to both chords keep sounding
    const from = old.filter(v => !v.gate).map(v => v.f).sort((a, b) => a - b);
    left.sort((a, b) => a - b).forEach((f, i) => {
      const v = this.v.find(v => !v.on) || this.v.reduce((a, b) => (b.gate - a.gate || b.e - a.e) < 0 ? b : a);
      const near = from.length ? from[Math.min(i, from.length - 1)] : f;
      v.ft = f; v.f = this.p.glide > .005 ? near : f; if (!v.on) v.e = 0; v.on = true; v.gate = 1; v.st = 0; v.age = ++this.age; v.w1 = v.w2 = 0; v.nw = true;
    });
    if (F.length) { this.ktT = Math.log2(F.reduce((a, b) => a * b) ** (1 / F.length) / 261.6); if (c.trig) this.fst = 0; } else this.fst = 2;
  }
  process(_, outs) {
    const [L, R] = outs[0], sr = sampleRate, fs = sr * OS, p = this.p, s = this.s, z = this.z, [B0, B1] = this.bq, V = this.v, n = L.length, dl = this.dl;
    const rc = t => 1 - Math.exp(-1 / (Math.max(t, .0005) * sr)), sm = rc(.012), lc = Math.log2(p.cut);
    const kA = rc(p.a / 1.8), kD = rc(p.d / 2.3), kR = rc(p.r / 2.3), fA = rc(p.fa / 1.8), fD = rc(p.fd / 2.3), kG = p.glide > .005 ? rc(p.glide / 3) : 1;
    const hpk = 1 - Math.exp(-TAU * 80 / fs), dck = 1 - Math.exp(-TAU * 18 / fs), bbd = 1 - Math.exp(-TAU * 7500 / sr);
    for (let i = 0; i < n; i++) {
      const t = currentTime + i / sr; while (this.q.length && this.q[0].t <= t) { const c = this.q.shift(); if (this.live || c.t < this.from) continue; if (this.back && c.f?.length) { this.back = false; c.trig = 1; } this.chord(c); }
      for (const k in s) s[k] += ((k === 'cut' ? lc : p[k]) - s[k]) * sm;
      const lfo = this.lfo.next(p.lshape, p.rate, t, sr), trem = 1 - s.lvol * (1 - lfo) / 2;
      if (this.fst === 0) { this.fe += (1.2 - this.fe) * fA; if (this.fe >= 1) { this.fe = 1; this.fst = 1; } } else if (this.fst === 1) this.fe += (s.fs - this.fe) * fD; else this.fe -= this.fe * kR;
      this.kt += (this.ktT - this.kt) * rc(.05); this.wander += -this.wander * 1e-5 + (Math.random() - .5) * 4e-4 * s.drift;
      const vib = lfo * s.lpit / 1200, pw = Math.min(.95, Math.max(.05, s.pw + lfo * s.lpw * .45)), w0 = 1 - s.wave, hd = s.det / 2400;
      let any = false;
      for (const v of V) { if (!v.on) continue; any = true;
        if (!v.gate) { v.e -= v.e * kR; if (v.e < 2e-5) { v.on = false; v.e = 0; continue; } }
        else if (v.st === 0) { v.e += (1.2 - v.e) * kA; if (v.e >= 1) { v.e = 1; v.st = 1; } } else v.e += (s.s - v.e) * kD;
        v.f += (v.ft - v.f) * kG; if ((i & 15) === 0 || v.nw) { v.nw = false; v.w1 += -v.w1 * 2e-3 + (Math.random() - .5) * .3 * s.drift; v.w2 += -v.w2 * 2e-3 + (Math.random() - .5) * .3 * s.drift;
          v.d1 = v.f * 2 ** (vib - hd + v.w1 / 1200) / fs; v.d2 = v.f * 2 ** (vib + hd + v.w2 / 1200) / fs; } }
      const drv = .55 * (1 + 5 * s.drive * s.drive), mk0 = 1 / (1 + 2.2 * s.drive * s.drive);
      const oct = s.cut + s.fenv * this.fe + s.lcut * lfo + s.track * this.kt + this.wander, fc = Math.min(15000, Math.max(20, 2 ** oct)), g = Math.tan(Math.PI * fc * CAL / fs) / Math.SQRT2, g2 = 2 * g; this.oc = oct;
      const al = s.res * (2 - s.res), k = 21.7 * al * .97, mk = .86 * (1 + 1.6 * al) * mk0; let y = 0;
      if (any || Math.abs(this.hp) > 1e-7 || Math.abs(this.y4) > 1e-7) for (let j = 0; j < OS; j++) {
        let m = 0;
        for (const v of V) { if (!v.on) continue; const d1 = v.d1, d2 = v.d2, dh = v.f / fs / 2;
          if ((v.a += d1) >= 1) v.a -= 1; if ((v.b += d2) >= 1) v.b -= 1; if ((v.h += dh) >= 1) v.h -= 1;
          const sa = saw(v.a, d1), sb = saw(v.b, d2); let x = w0 * (sa + sb);
          if (s.wave > .001) { let q = v.a + pw; if (q >= 1) q -= 1; let r = v.b + pw; if (r >= 1) r -= 1; x += s.wave * .8 * (sa - saw(q, d1) + sb - saw(r, d2)); }   // two saws make a pulse of variable width
          if (s.sub > .001) { let q = v.h + .5; if (q >= 1) q -= 1; x += s.sub * .9 * (saw(v.h, dh) - saw(q, dh)); }
          m += x * v.e; if (s.air > .001) m += s.air * v.e * (Math.random() - .5) * .9; }
        m = m * .3 * drv + (Math.random() - .5) * 1e-5;
        // the diode ladder of sound/voice.js, shared by all the notes
        const y1 = this.y1, y2 = this.y2, y3 = this.y3, y4 = this.y4, G1 = g * sat(y1 - y2), G2 = g * sat(y2 - y3), G3 = g * sat(y3 - y4), G4 = g * sat(y4);
        const n4 = 1 / (1 + G3 + G4), b4 = G3 * n4, c4 = this.s4 * n4, n3 = 1 / (1 + G2 + G3 - G3 * b4), b3 = G2 * n3, c3 = (this.s3 + G3 * c4) * n3;
        const n2 = 1 / (1 + G1 + G2 - G2 * b3), b2 = G1 * n2, c2 = (this.s2 + G2 * c3) * n2, n1 = 1 / (1 + 2 * G1 * (1 - b2)), c1 = (this.s1 + 2 * G1 * c2) * n1, q1 = g2 * n1;
        const P = b4 * (b3 * (b2 * c1 + c2) + c3) + c4, Q = b4 * b3 * b2 * q1, gi = sat(this.e), x = m + al * (m - this.cl) + k * this.fb; this.cl += (m - this.cl) * hpk;
        const u = gi * (x - k * P) / (1 + gi * k * Q), v1 = c1 + q1 * u, v2 = b2 * v1 + c2, v3 = b3 * v2 + c3, v4 = b4 * v3 + c4;
        this.e = x - k * v4; this.fb += (v4 - this.fb) * hpk; this.s1 = 2 * v1 - this.s1; this.s2 = 2 * v2 - this.s2; this.s3 = 2 * v3 - this.s3; this.s4 = 2 * v4 - this.s4;
        this.y1 = v1; this.y2 = v2; this.y3 = v3; this.y4 = v4; this.hp += (v4 - this.hp) * dck; y = (v4 - this.hp) * mk;
        let c = B0, w = c[0] * y + z[0]; z[0] = c[1] * y - c[2] * w + z[1]; z[1] = c[0] * y - c[3] * w; y = w;
        c = B1; w = c[0] * y + z[2]; z[2] = c[1] * y - c[2] * w + z[3]; z[3] = c[0] * y - c[3] * w; y = w;
      }
      // ensemble: 3 delay lines, each swept by a slow and a fast wave, a third of a turn apart
      const N = 4095, di = this.di = (this.di + 1) & N; y *= trem; dl[di] = y;
      if ((this.e1 += (.15 + 1.2 * s.ensr * s.ensr) / sr) >= 1) this.e1 -= 1; if ((this.e2 += (3.5 + 4 * s.ensr) / sr) >= 1) this.e2 -= 1;
      const tap = q => { const d = sr * (.0085 + .0036 * Math.sin(TAU * (this.e1 + q)) + .00035 * Math.sin(TAU * (this.e2 + q))), a = Math.floor(d), f = d - a, A = dl[(di - a + 1) & N], B = dl[(di - a) & N], C = dl[(di - a - 1) & N], D = dl[(di - a - 2) & N];
        return B + .5 * f * (C - A + f * (2 * A - 5 * B + 4 * C - D + f * (3 * (B - C) + D - A))); };
      this.bl += (tap(0) - this.bl) * bbd; this.br += (tap(1 / 3) - this.br) * bbd; this.bc += (tap(2 / 3) - this.bc) * bbd;
      const dry = 1 - .55 * s.ens, wet = .75 * s.ens; L[i] = y * dry + wet * (this.bl + .45 * this.bc); if (R) R[i] = y * dry + wet * (this.br + .45 * this.bc);
      if (!(Math.abs(this.y4) < 1e3)) { this.y1 = this.y2 = this.y3 = this.y4 = this.s1 = this.s2 = this.s3 = this.s4 = this.fb = this.e = this.hp = this.cl = 0; z.fill(0); dl.fill(0); this.bl = this.br = this.bc = 0; }
    }
    // for the displays only: LFO, filter, and every sounding note (frequency, level, stage, held or fading)
    if (++this.np >= 8) { this.np = 0; this.port.postMessage({ l: this.lfo.v, p: this.lfo.ph, c: this.oc, e: this.fe, u: this.fst, en: this.e1, v: V.filter(v => v.on).map(v => [v.f, v.e, v.st, v.gate]) }); }
    return true;
  }
}
registerProcessor('pad-synth', PadSynth);
}
