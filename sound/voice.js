// Acid-style analog voice (AudioWorklet), inspired by the TB-303 / Behringer TD-3 family. 4x oversampled.
// Oscillators: the /4096 divider's counter gives the saw, a comparator the square, one more /2 the sub.
// Filter: 4-stage diode ladder. Neighbouring stages load each other, and the input pair and every diode saturate.
const OS = 4, CAL = 0.97;
// tanh(x)/x: how much a transistor pair or diode still conducts at signal level x
const sat = x => { const q = x * x; return q > 9 ? 1 / Math.sqrt(q) : (27 + q) / (27 + 9 * q); };
const th = x => x * sat(x);
// Step response of a type-II PLL (zeta > 1 for slides: a slower, well damped loop filter)
const pllStep = (t, wn, z) => {
  if (z < 1) { const d = Math.sqrt(1 - z * z), x = wn * d * t; return 1 - Math.exp(-z * wn * t) * (Math.cos(x) - z / d * Math.sin(x)); }
  const d = Math.sqrt(z * z - 1), a = Math.exp((d - z) * wn * t), b = Math.exp((-d - z) * wn * t); return 1 - ((a + b) - z / d * (a - b)) / 2;
};
const blep = (p, d) => p < d ? (p /= d, p + p - p * p - 1) : p > 1 - d ? (p = (p - 1) / d, p * p + p + p + 1) : 0;
// LFO: 0 sine, 1 triangle, 2 falling saw, 3 square (on/off), 4 random steps. Every shape starts high; the edges are rounded over 1.5 ms so they do not click
class Lfo {
  constructor() { this.ph = 0; this.r = 0; this.v = 0; this.at = -1; }
  next(sh, hz, t, sr) {
    if (this.at >= 0 && t >= this.at) { this.at = -1; this.ph = 0; this.r = 1; } else if ((this.ph += hz / sr) >= 1) { this.ph -= 1; this.r = Math.random() * 2 - 1; }
    const p = this.ph, x = sh === 1 ? Math.abs(4 * p - 2) - 1 : sh === 2 ? 1 - 2 * p : sh === 3 ? (p < .5 ? 1 : -1) : sh === 4 ? this.r : Math.cos(2 * Math.PI * p);
    this.v += (x - this.v) * Math.min(1, 1 / (.0015 * sr));
    return this.v;
  }
}
const square = (p, d) => { const q = p < .5 ? p + .5 : p - .5; return (p < .5 ? 1 : -1) + blep(p, d) - blep(q, d); };

class SynthVoice extends AudioWorkletProcessor {
  constructor() {
    super();
    this.p = { cut: 400, res: .5, env: 2, dec: .4, atk: .003, acc: .6, wave: 0, sub: 0, osc2: 0, det: 8, dist: 0, tone: .6, slide: .06, ana: .3, lshape: 0, lrate: 5, lvol: 0, lcut: 0, lpit: 0 };
    this.s = { cut: Math.log2(400), res: .5, env: 2, acc: .6, wave: 0, sub: 0, osc2: 0, dist: 0, tone: .6, lvol: 0, lcut: 0, lpit: 0 };
    this.lfo = new Lfo(); this.q = []; this.f = 0; this.f0 = 0; this.f1 = 0; this.tn = 0; this.lock = true; this.sl = false; this.off = 0; this.gate = 0;
    this.fe = 0; this.rise = 0; this.ae = 0; this.va = 0; this.isAcc = 0; this.ax = 0; this.a = Math.random(); this.b = Math.random(); this.h = 0;
    this.y1 = this.y2 = this.y3 = this.y4 = 0; this.s1 = this.s2 = this.s3 = this.s4 = 0; this.fb = 0; this.cl = 0; this.e = 0; this.hp = 0; this.hx = 0; this.t1 = 0;
    this.np = 0; this.wander = 0; this.nc = 0; this.nd = 1; this.z = new Float64Array(4);
    this.bq = [0.5411961, 1.3065630].map(Q => { const w = 2 * Math.PI * .42 / OS, c = Math.cos(w), al = Math.sin(w) / 2 / Q, n = 1 + al; return [(1 - c) / 2 / n, (1 - c) / n, -2 * c / n, (1 - al) / n]; });
    this.live = false; this.from = 0;   // live = a key is held: the loop's notes are dropped. from = after the hands, the loop is heard again from this time
    this.port.onmessage = e => { const d = e.data; if (d.k) { this.live = true; this.on({ ...d.k, t: currentTime, len: 1e9 }); } if (d.up !== undefined) { this.live = false; this.from = d.up; this.gate = 0; } if (d.p) Object.assign(this.p, d.p); if (d.n) this.q.push(d.n); if (d.lfo !== undefined) this.lfo.at = d.lfo; if (d.stop) { this.q = []; this.gate = 0; this.live = false; this.from = 0; } };
  }
  on(n) {
    this.f0 = this.f || n.f; this.f1 = n.f; this.tn = n.t; this.off = n.t + n.len; this.lock = false; this.isAcc = n.acc ? 1 : 0;
    this.sl = !!n.sl && this.gate > 0;
    if (!this.sl) { this.rise = 1; const r = () => (Math.random() * 2 - 1) * this.p.ana; this.nc = r() * .1; this.nd = 1 + r() * .12; }  // no two analog notes are identical
    this.gate = 1;
  }
  process(_, outs) {
    const o = outs[0][0], sr = sampleRate, fs = sr * OS, p = this.p, s = this.s, z = this.z, [B0, B1] = this.bq;
    const rc = t => 1 - Math.exp(-1 / (Math.max(t, .0003) * sr)), sm = rc(.006), kA = rc(p.atk / 2), kUp = rc(.0015), kR = rc(.006), kV = rc(1.2), kX = rc(.045);
    const lc = Math.log2(p.cut), r2 = 2 ** (p.det / 1200), hpk = 1 - Math.exp(-2 * Math.PI * 80 / fs), dck = 1 - Math.exp(-2 * Math.PI * 25 / fs);
    for (let i = 0; i < o.length; i++) {
      const t = currentTime + i / sr;
      while (this.q.length && this.q[0].t <= t) { const n = this.q.shift(); if (!this.live && n.t >= this.from) this.on(n); }
      if (this.gate && t >= this.off) this.gate = 0;
      for (const k in s) s[k] += ((k === 'cut' ? lc : p[k]) - s[k]) * sm;          // knobs act at once, without clicks
      if (!this.lock) { const x = t - this.tn, u = this.sl ? .25 / p.slide : 5e4;     // slide: narrow loop filter
        if (x * u > (this.sl ? 60 : 9)) { this.lock = true; this.f = this.f1; } else this.f = Math.max(1, this.f0 + (this.f1 - this.f0) * pllStep(x, u, this.sl ? 6 : .8)); }
      // filter envelope; an accent puts 150 k in parallel with the decay knob (envelope/env.py)
      if (this.rise) { this.fe += (1.1 - this.fe) * kA; if (this.fe >= 1) { this.fe = 1; this.rise = 0; this.va = 1; } }
      else { const d = this.isAcc ? 1 / (1 / p.dec + 1 / .345) : p.dec; this.fe -= this.fe * (1 - Math.exp(-2.3 / (d * this.nd * sr))); }
      // the accent charges a capacitor: accents in a row push the filter higher and higher
      this.ax += ((this.isAcc * this.gate ? this.fe * 1.6 : 0) - this.ax) * kX;
      this.va -= this.va * kV * .35;
      this.ae += ((this.gate ? (.62 + .38 * this.va) * (1 + this.isAcc * s.acc * .7) : 0) - this.ae) * (this.gate ? kUp : kR);
      const lf = this.lfo.next(p.lshape, p.lrate, t, sr), trem = 1 - s.lvol * (1 - lf) / 2;   // full depth with the square: sound on, sound off
      this.wander += -this.wander * 3e-5 + (Math.random() - .5) * 5e-4 * p.ana;
      const oct = s.cut + s.env * (this.fe - .25) + s.acc * this.ax * (.8 + 1.6 * s.res * (2 - s.res)) + this.nc + this.wander + s.lcut * lf; this.oc = oct;
      const fc = Math.min(16000, Math.max(20, 2 ** oct)), g = Math.tan(Math.PI * fc * CAL / fs) / Math.SQRT2, g2 = 2 * g;
      const al = s.res * (2 - s.res), k = 21.7 * al, ci = al, drv = .87,   // values from our circuit, filter/vcf.py
        d1 = this.f * 2 ** (s.lpit * lf / 1200) / fs, d2 = d1 * r2, dh = d1 / 2, w0 = 1 - s.wave;
      const dg = 1 + 60 * s.dist * s.dist, dm = Math.min(1, s.dist * 8), mk = .86 * (1 + 1.6 * al), tk = 1 - Math.exp(-2 * Math.PI * 500 * 2 ** (s.tone * 4.3) / fs);
      let y = 0;
      for (let j = 0; j < OS; j++) {
        if ((this.a += d1) >= 1) this.a -= 1; if ((this.b += d2) >= 1) this.b -= 1; if ((this.h += dh) >= 1) this.h -= 1;
        let m = w0 * (2 * this.a - 1 - blep(this.a, d1)) + s.wave * square(this.a, d1) * .7;
        if (s.osc2 > .001) m = .75 * (m + s.osc2 * (w0 * (2 * this.b - 1 - blep(this.b, d2)) + s.wave * square(this.b, d2) * .7));
        if (s.sub > .001) m += s.sub * square(this.h, dh) * .7;
        m = m * drv + (Math.random() - .5) * 1e-4;
        // diode ladder, trapezoidal integration, feedback solved without delay
        const y1 = this.y1, y2 = this.y2, y3 = this.y3, y4 = this.y4, G1 = g * sat((y1 - y2)), G2 = g * sat((y2 - y3)), G3 = g * sat((y3 - y4)), G4 = g * sat(y4);
        const n4 = 1 / (1 + G3 + G4), b4 = G3 * n4, c4 = this.s4 * n4;
        const n3 = 1 / (1 + G2 + G3 - G3 * b4), b3 = G2 * n3, c3 = (this.s3 + G3 * c4) * n3;
        const n2 = 1 / (1 + G1 + G2 - G2 * b3), b2 = G1 * n2, c2 = (this.s2 + G2 * c3) * n2;
        const n1 = 1 / (1 + 2 * G1 * (1 - b2)), c1 = (this.s1 + 2 * G1 * c2) * n1, q1 = g2 * n1;
        const P = b4 * (b3 * (b2 * c1 + c2) + c3) + c4, Q = b4 * b3 * b2 * q1, gi = sat(this.e), x = m + ci * (m - this.cl) + k * this.fb; this.cl += (m - this.cl) * hpk;
        const u = gi * (x - k * P) / (1 + gi * k * Q), v1 = c1 + q1 * u, v2 = b2 * v1 + c2, v3 = b3 * v2 + c3, v4 = b4 * v3 + c4;
        this.e = x - k * v4; this.fb += (v4 - this.fb) * hpk;
        this.s1 = 2 * v1 - this.s1; this.s2 = 2 * v2 - this.s2; this.s3 = 2 * v3 - this.s3; this.s4 = 2 * v4 - this.s4;
        this.y1 = v1; this.y2 = v2; this.y3 = v3; this.y4 = v4;
        this.hp += (v4 - this.hp) * dck; y = (v4 - this.hp) * mk * this.ae * trem;           // coupling capacitor, then VCA
        if (dm > .001) { const w = th(y * dg + .25) - .2448; this.t1 += (w - this.t1) * tk; y += (this.t1 * .42 - y) * dm; }
        let c = B0, v = c[0] * y + z[0]; z[0] = c[1] * y - c[2] * v + z[1]; z[1] = c[0] * y - c[3] * v; y = v;
        c = B1; v = c[0] * y + z[2]; z[2] = c[1] * y - c[2] * v + z[3]; z[3] = c[0] * y - c[3] * v; y = v;
      }
      o[i] = th(y);
      if (!(Math.abs(this.y4) < 1e3)) { this.y1 = this.y2 = this.y3 = this.y4 = this.s1 = this.s2 = this.s3 = this.s4 = this.fb = this.e = this.hp = this.t1 = 0; z.fill(0); }
    }
    // for the displays only, 47 times per second: LFO, its phase, filter position (octaves), filter envelope and its stage, volume, accent capacitor
    if (++this.np >= 8) { this.np = 0; this.port.postMessage({ l: this.lfo.v, p: this.lfo.ph, c: this.oc, e: this.fe, u: this.rise, a: this.ae, x: this.ax }); }
    return true;
  }
}
registerProcessor('synth-voice', SynthVoice);
