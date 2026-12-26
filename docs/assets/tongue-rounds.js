/* tongue-rounds.js: one round of learning for Targem's Sumerian, Akkadian or Syriac.
   It translates passages it was not trained on, sees where another reading of a phrase would have
   come nearer the published translation, and leans that way. The change stays only if a second set
   of passages, never practised on, comes out better, and each half of that set does too. A change that does not is set aside and kept
   in the record with its score. Runs the same in a browser and in Node. */
(function (g) {
"use strict";
const X = typeof require !== "undefined" ? require("./targem.js") : g.TARGEM;
const rng = a => () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const out = P => P.map(p => p.english).join(" ").replace(/[‹›]/g, "");
/* BLEU, four words deep, against every translation given */
function bleu(H, R) { const m = [0, 0, 0, 0], n = [0, 0, 0, 0]; let c = 0, r = 0;
  H.forEach((h, i) => { const t = h.split(" ").filter(Boolean), F = R[i].map(x => x.split(" ")); c += t.length; r += F.map(f => f.length).reduce((a, b) => Math.abs(b - t.length) < Math.abs(a - t.length) ? b : a);
    for (let k = 1; k <= 4; k++) { const G = new Map(), top = new Map(); for (let j = 0; j + k <= t.length; j++) { const q = t.slice(j, j + k).join(" "); G.set(q, (G.get(q) || 0) + 1); }
      for (const f of F) { const L = new Map(); for (let j = 0; j + k <= f.length; j++) { const q = f.slice(j, j + k).join(" "); L.set(q, (L.get(q) || 0) + 1); } for (const [q, v] of L) top.set(q, Math.max(top.get(q) || 0, v)); }
      for (const [q, v] of G) { m[k - 1] += Math.min(v, top.get(q) || 0); n[k - 1] += v; } } });
  return m.some(x => !x) ? 0 : 100 * Math.exp(m.reduce((a, x, k) => a + Math.log(x / n[k]) / 4, 0)) * (c < r ? Math.exp(1 - r / c) : 1); }
const measure = (T, C) => bleu(C.map(x => out(X.translate(T, x[0]))), C.map(x => x[1]));
/* learned: {weights, lean: {phrase: {english: amount}}} */
function wear(T, L) { if (!L) return T; T.weights = { ...T.weights, ...L.weights }; for (const [f, o] of Object.entries(L.lean)) for (const q of T.phrases[f] || []) if (o[q[0]]) q[3] = o[q[0]]; return T; }
function round(T, D, S) { const n = S.rounds.length + 1, R = rng(n * 7919 + 47), t0 = Date.now(); S.learned ??= { weights: {}, lean: {} }; const half = [0, 1].map(k => D.check.filter((_, i) => i % 2 === k)), before = half.map(h => measure(T, h)); S.best ??= measure(T, D.check);
  const was = S.best, undo = []; let seen = 0, wrong = 0, kind;
  if (n % 3 === 0) { kind = "weights"; const w = { ...X.W, ...T.weights }, k = ["lm", "word", "back", "phrase"][Math.floor(R() * 4)], v = +(w[k] + (R() - .5) * (k === "lm" ? .2 : .6)).toFixed(3), old = T.weights; T.weights = { ...T.weights, [k]: v }; undo.push(() => { T.weights = old; }); }
  else { kind = "readings"; const V = new Map(), sway = (o, d) => V.set(o, (V.get(o) || 0) + d);
    for (let i = 0; i < 240; i++) { const [s, refs] = D.practice[Math.floor(R() * D.practice.length)], P = X.translate(T, s), ref = new Set(refs.join(" ").split(" ")), fit = e => { const w = e.split(" ").filter(x => /[a-z0-9]/.test(x)); return w.length ? w.reduce((a, x) => a + (ref.has(x) ? 1 : -.7), 0) : -.1; };
      for (const p of P) { const O = p.how === "table" && T.phrases[p.key]; if (!O) continue; seen++; const used = O.find(o => o[0] === p.english); if (!used) continue; let best = used, b = fit(used[0]); for (const o of O) if (fit(o[0]) > b + .05) { best = o; b = fit(o[0]); } if (best !== used) { wrong++; sway(best, .12); sway(used, -.12); } else if (b > 0) sway(used, .02); } }
    for (const [o, d] of V) { const old = o[3]; o[3] = +Math.max(-2.5, Math.min(2.5, (old || 0) + d)).toFixed(3); undo.push(() => { if (old === undefined) o.length = 3; else o[3] = old; }); } }
  const got = measure(T, D.check), kept = got > was && half.every((h, k) => measure(T, h) > before[k]); if (kept) S.best = got; else undo.forEach(f => f());
  const e = { round: n, kind, kept, bleu: +got.toFixed(2), best: +S.best.toFixed(2), seen, wrong, ms: Date.now() - t0 }; S.rounds.push(e); return e; }
function learned(T) { const lean = {}; for (const [f, O] of Object.entries(T.phrases)) for (const o of O) if (o[3]) (lean[f] ??= {})[o[0]] = o[3]; return { weights: T.weights, lean }; }
const API = { round, measure, bleu, wear, learned, out };
if (typeof module !== "undefined" && module.exports) module.exports = API; else g.TONGUES = API;
})(typeof globalThis !== "undefined" ? globalThis : this);
