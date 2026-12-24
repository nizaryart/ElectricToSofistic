// Offline checks of voice.js. Writes filter.json for the report figure. Run: node sound/test_voice.mjs
import fs from 'node:fs';
const SR = 48000, src = fs.readFileSync(new URL('voice.js', import.meta.url), 'utf8');
let clock = 0, K; const load = new Function('AudioWorkletProcessor', 'registerProcessor', 'G', src.replaceAll('currentTime', 'G.t').replaceAll('sampleRate', '48000'));
const G = { t: 0 }; load(class { constructor() { this.port={postMessage(){}}; } }, (n, k) => K = k, G);
export function mk(p) {
  G.t = 0; const v = new K(); Object.assign(v.p, { ana: 0, env: 0, acc: 0, dec: 50 }, p); for (const k in v.s) v.s[k] = k === 'cut' ? Math.log2(v.p.cut) : v.p[k];
  return { v, run(sec, at) { const N = Math.ceil(sec * SR / 128) * 128, o = new Float32Array(N); for (let i = 0; i < N; i += 128) { at?.(G.t, v); v.process(0, [[o.subarray(i, i + 128)]]); G.t += 128 / SR; } return o; } };
}
const amp = (x, f, a, b) => { let r = 0, q = 0, n = b - a; for (let i = 0; i < n; i++) { const w = .5 - .5 * Math.cos(2 * Math.PI * i / n), ph = 2 * Math.PI * f * i / SR; r += x[a + i] * w * Math.cos(ph); q += x[a + i] * w * Math.sin(ph); } return 4 * Math.hypot(r, q) / n; };
const db = x => 20 * Math.log10(x + 1e-12), rms = x => Math.sqrt(x.reduce((a, y) => a + y * y, 0) / x.length), note = (f, o) => ({ t: 0, f, len: 100, acc: false, ...o });
const go = (p, f, sec = 1) => { const h = mk(p); h.v.q.push(note(f)); return h.run(sec); };
console.log('self-oscillation at resonance 100 %: wanted -> measured');
for (const fc of [100, 200, 500, 1000, 3000, 8000]) { const h = mk({ cut: fc, res: 1 }); h.v.q.push(note(1e-3)); h.v.a = .5; h.v.s4 = .3; h.v.on = () => { h.v.f = 1e-6; h.v.gate = 1; h.v.off = 99; h.v.va = 1; }; const x = h.run(2).slice(SR); const z = []; for (let i = 1; i < x.length; i++) if (x[i - 1] < 0 && x[i] >= 0) z.push(i - x[i] / (x[i] - x[i - 1])); console.log(' ', fc, z.length > 9 ? ((z.length - 1) / (z.at(-1) - z[0]) * SR).toFixed(1) : 'none', 'rms', rms(x).toFixed(3)); }
const out = {}; const q = go({ cut: 16000, res: 0 }, 50, 2);
for (const r of [0, .3, .6, .85]) { const x = go({ cut: 1000, res: r }, 50, 2), c = []; for (let n = 1; n * 50 < 12000; n = n < 60 ? n + 1 : Math.ceil(n * 1.04)) c.push([n * 50, db(amp(x, n * 50, SR / 2, SR * 1.5)) - db(amp(q, n * 50, SR / 2, SR * 1.5))]); out[r] = c;
  const at = f => c.reduce((a, b) => Math.abs(b[0] - f) < Math.abs(a[0] - f) ? b : a)[1], pk = c.reduce((a, b) => b[1] > a[1] ? b : a); console.log(`res ${r}: 100 Hz ${at(100).toFixed(1)} dB, peak ${pk[1].toFixed(1)} dB at ${pk[0]} Hz, 2k->4k ${(at(4000) - at(2000)).toFixed(1)} dB/oct, 4k->8k ${(at(8000) - at(4000)).toFixed(1)}`); }
const L = (n, f) => console.log(n, [0, .25, .5, .75, 1].map(d => { const x = f(d).slice(SR / 2); return rms(x).toFixed(3) + '/' + Math.max(...x.map(Math.abs)).toFixed(2); }).join('  '));
L('rms/peak vs resonance ', d => go({ cut: 800, res: d }, 55)); L('rms/peak vs distortion', d => go({ cut: 800, res: .6, dist: d }, 55));
{ const h = mk({ cut: 200, res: .3 }); h.v.q.push(note(110)); const x = h.run(1.2, (t, v) => { if (t >= .5) v.p.cut = 5000; }); console.log('cutoff moved during a held note, 1.1 kHz:', db(amp(x, 1100, 14400, 24000)).toFixed(1), '->', db(amp(x, 1100, 26400, 48000)).toFixed(1), 'dB'); }
{ const x = go({ cut: 16000, res: 0 }, 1975); let w = 0; for (let f = 150; f < 18000; f += 97) { const n = f / 1975; if (Math.abs(n - Math.round(n)) * 1975 > 40) w = Math.max(w, amp(x, f, SR / 2, SR)); } console.log('worst aliasing, saw 1975 Hz:', (db(w) - db(amp(x, 1975, SR / 2, SR))).toFixed(1), 'dB'); }
{ const h = mk({ slide: .06 }); h.v.q.push(note(110, { len: .5 }), note(220, { t: .3, sl: true, len: 1.7 })); const f = []; h.run(.81, (t, v) => f.push([t, v.f])); const at = t => f.reduce((a, b) => Math.abs(b[0] - t) < Math.abs(a[0] - t) ? b : a)[1].toFixed(1); console.log('slide 110->220 Hz at +10, 30, 60, 120, 300, 490 ms:', [.31, .33, .36, .42, .6, .79].map(at).join(' '), 'max', Math.max(...f.map(a => a[1])).toFixed(1)); }
{ const h = mk({ env: 3, dec: .4, acc: 1, res: .8, cut: 300 }); for (let i = 0; i < 6; i++) h.v.q.push(note(55, { t: i * .125, len: .08, acc: i > 1 })); const m = [0, 0, 0, 0, 0, 0]; h.run(.75, (t, v) => { const i = Math.min(5, Math.floor(t / .125)); m[i] = Math.max(m[i], v.ax); }); console.log('accent build-up over 6 steps:', m.map(x => x.toFixed(2)).join(' ')); }
{ const h = mk({ osc2: 1, sub: .5, ana: 1, dist: .5, res: .8 }); h.v.q.push(note(110)); h.run(3); const t = performance.now(); const x = h.run(10); console.log('CPU per voice:', ((performance.now() - t) / 100).toFixed(1), '% of real time; finite:', x.every(Number.isFinite)); }
fs.writeFileSync(new URL('filter.json', import.meta.url), JSON.stringify(out));
