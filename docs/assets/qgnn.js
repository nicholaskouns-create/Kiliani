/* qgnn.js: a seven-qubit graph network that judges whether two passages are parallels. The same file runs in
   the page and in the scheduled round (tools/talmud_rounds.mjs).
   Seven qubits hold the seven rarest words of a passage, in order. A qubit turns by how well its
   word is found in the candidate. Neighbours are joined by a controlled phase when their words
   stand in the candidate in the same order and at the same distance.
   RY(a) on every word, CRZ on every edge, RY(b) on every word, then <Z> and <ZZ> are read. */
(function (g) {
"use strict";
const N = 7, D = 128, OMEGA = 47 / 125;
const re = new Float64Array(D), im = new Float64Array(D);
const NAMES = ["turn", "turn by match", "turn by rare match", "phase, next word", "phase, next but one", "second turn", "second turn by match", "read Z", "read ZZ", "overlap", "read backward", "read forward", "threshold"];
const START = [0.3, 1.2, 0.3, 0.8, 0.4, 0.4, 0.3, 0.3, 0.3, 1, 1, 0.1, -3];
/* graph: {a: match, r: rarity, e: next-word edges, g: next-but-one edges, k: words} */
function circuit(G, t) {
  const k = G.k; re.fill(0); im.fill(0); re[0] = 1; let size = 1;
  for (let i = 0; i < k; i++) { const x = (t[0] + t[1] * G.a[i] + t[2] * G.a[i] * G.r[i]) / 2, c = Math.cos(x), s = Math.sin(x); for (let b = 0; b < size; b++) { re[b + size] = s * re[b]; re[b] *= c; } size *= 2; }
  for (let b = 0; b < size; b++) { let p = 0;
    for (let i = 0; i + 1 < k; i++) if (b >> i & 1) p += (b >> (i + 1) & 1 ? .5 : -.5) * t[3] * G.e[i];
    for (let i = 0; i + 2 < k; i++) if (b >> i & 1) p += (b >> (i + 2) & 1 ? .5 : -.5) * t[4] * G.g[i];
    im[b] = re[b] * Math.sin(p); re[b] *= Math.cos(p); }
  for (let i = 0; i < k; i++) { const x = (t[5] + t[6] * G.a[i]) / 2, c = Math.cos(x), s = Math.sin(x), m = 1 << i;
    for (let b = 0; b < size; b++) if (!(b & m)) { const d = b | m, u = re[b], v = im[b]; re[b] = c * u - s * re[d]; im[b] = c * v - s * im[d]; re[d] = s * u + c * re[d]; im[d] = s * v + c * im[d]; } }
  let z = 0, zz = 0, norm = 0; const each = new Array(k).fill(0);
  for (let b = 0; b < size; b++) { const p = re[b] * re[b] + im[b] * im[b]; norm += p; let q = 0;
    for (let i = 0; i < k; i++) { const s = b >> i & 1 ? -1 : 1; each[i] += p * s; if (i + 1 < k) q += s * (b >> (i + 1) & 1 ? -1 : 1); } zz += p * q; }
  for (const v of each) z += v; return { z: z / k, zz: k > 1 ? zz / (k - 1) : 0, each, norm };
}
const plain = (c, t) => t[9] * 4 * c.s + t[10] * c.b / 2 + t[11] * c.f / 2;
function score(c, t) { const o = circuit(c, t); return 3 * (t[7] * o.z + t[8] * o.zz) + plain(c, t); }
/* the judge: is this pair a parallel at all? t[12] is its threshold */
const judge = (c, t) => score(c, t) + t[12], prob = (c, t) => 1 / (1 + Math.exp(-judge(c, t)));
const loss = (c, t) => { const x = judge(c, t); return Math.log1p(Math.exp(c.y ? -x : x)); };
const wrong = (c, t) => (judge(c, t) > 0) !== (c.y === 1);
const mean = (S, t) => S.reduce((a, c) => a + loss(c, t), 0) / S.length;
/* average precision: pairs sorted by the judge, how clean the list is on the way down */
function precision(S, t, f) { const v = S.map(c => [f ? f(c) : judge(c, t), c.y]).sort((a, b) => b[0] - a[0]); let h = 0, a = 0; v.forEach((x, i) => { if (x[1]) { h++; a += h / (i + 1); } }); return a / h; }
/* the ranker: the time-reversed model reads the passage from its last word to its first */
const first = q => q.c.reduce((a, c) => c.b > a.b ? c : a);
const drift = (a, b) => 1 - Math.hypot(...a.map((x, i) => x - b[i])) / (Math.hypot(...b) + 1e-12);
const expand = q => ({ q: q.q, ar: q.ar, set: q.set, c: q.c.map(c => ({ ref: c[0], s: c[1], b: c[2], f: c[3], a: c[4], r: c[5], e: c[6], g: c[7], y: c[8], k: q.k })) });
function shuffler(seed) { let s = seed; const r = () => (s = (s * 1103515245 + 12345) % 2147483648) / 2147483648; return a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }; }
/* learn from [pair, weight] in small sets, central differences and Adam */
function learn(S, t, st, lr, free) { const B = 32, h = 1e-4; t = t.slice(); st = { n: st.n, m: st.m.slice(), v: st.v.slice() }; free = free || t.map((_, i) => i);
  for (let i = 0; i < S.length; i += B) { const b = S.slice(i, i + B), g = t.map(() => 0); let w = 0;
    for (const [c, k] of b) { w += k; for (const j of free) { const u = t[j]; t[j] = u + h; const x = loss(c, t); t[j] = u - h; g[j] += k * (x - loss(c, t)) / (2 * h); t[j] = u; } }
    st.n++; for (const j of free) { const x = g[j] / w; st.m[j] = .9 * st.m[j] + .1 * x; st.v[j] = .999 * st.v[j] + .001 * x * x; t[j] -= lr * (st.m[j] / (1 - .9 ** st.n)) / (Math.sqrt(st.v[j] / (1 - .999 ** st.n)) + 1e-8); } }
  return { t, st }; }
/* one round. fresh: passages not seen before; seen: all passages so far, fresh ones included.
   Judge first, then look at the answers, then learn. Every failure returns, weighted by how
   common failures really are, so the network does not come to expect a trap everywhere. */
function round(S, fresh, seen, check, seed) { const sh = shuffler(seed), P = a => a.flatMap(q => q.c), t = S.theta, now = P(fresh), fail = [];
  for (const q of fresh) for (const c of q.c) if (wrong(c, t)) fail.push({ q: q.q, c: c.ref, p: +prob(c, t).toFixed(3), y: c.y });
  const f = [], o = []; for (const c of P(seen)) (wrong(c, t) ? f : o).push(c);
  const nf = f.length, no = o.length, F = sh(f).slice(0, 800), O = sh(o).slice(0, 800), n = (nf + no) / (F.length + O.length);
  const set = sh(now.map(c => [c, 1]).concat(F.map(c => [c, nf / F.length / n]), O.map(c => [c, no / O.length / n])));
  const L = learn(set, t, S.adam, .03 / (1 + S.n / 6)), before = mean(check, t), after = mean(check, L.t), d = drift(L.t, t), keep = after <= before + .002 && (S.n === 0 || d >= OMEGA);
  return { state: { n: S.n + 1, theta: keep ? L.t : t, adam: keep ? L.st : S.adam }, fail, report: { pairs: now.length, wrong: fail.length, missed: fail.filter(x => x.y).length, before, after, drift: d, kept: keep, tried: L.t } }; }
const fresh = () => ({ n: 0, theta: START.slice(), adam: { n: 0, m: START.map(() => 0), v: START.map(() => 0) } });
const API = { N, OMEGA, NAMES, START, circuit, score, judge, prob, wrong, mean, precision, first, drift, expand, learn, round, fresh, shuffler };
if (typeof module !== "undefined" && module.exports) module.exports = API; else g.QGNN = API;
})(typeof globalThis !== "undefined" ? globalThis : this);
