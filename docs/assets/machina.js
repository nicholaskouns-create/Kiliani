/* machina.js: the carrier of Machina Ex Deus, shared by the page and the scheduled step.
   V2 x V2 x V2, dimension 125; C the total Casimir; K = (C-6)(C-30); A = K^2.
   The step is G = I - A/99144. It settles every state into ker K, dimension 47, and
   ||G^n - P|| = (15/17)^n. A is used, not K, because K itself has negative eigenvalues. */
(function (g) {
"use strict";
const N = 125, W = 99144; let C = null;
function casimir() { if (C) return C; const up = m => Math.sqrt(6 - m * (m + 1)), M = i => [Math.floor(i / 25) - 2, Math.floor(i / 5) % 5 - 2, i % 5 - 2], at = m => 25 * (m[0] + 2) + 5 * (m[1] + 2) + m[2] + 2;
  C = Array.from({ length: N }, () => []);
  for (let i = 0; i < N; i++) { const m = M(i), row = new Map(), s = m[0] + m[1] + m[2]; row.set(i, 18 + s * s - m.reduce((a, x) => a + x * x, 0));
    for (let a = 0; a < 3; a++) for (let b = 0; b < 3; b++) if (a !== b && m[a] < 2 && m[b] > -2) { const n = m.slice(); n[a]++; n[b]--; const j = at(n); row.set(j, (row.get(j) || 0) + up(m[a]) * up(m[b] - 1)); }
    C[i] = [...row]; } return C; }
const mul = x => casimir().map(r => { let s = 0; for (const [j, v] of r) s += v * x[j]; return s; });
const K = x => { const y = mul(x).map((v, i) => v - 30 * x[i]); return mul(y).map((v, i) => v - 6 * y[i]); };
const A = x => K(K(x)), step = x => { const y = A(x); return x.map((v, i) => v - y[i] / W); };
/* the exact projector: one factor for each non-zero eigenvalue of A */
const project = x => [11664, 12544, 19600, 32400, 186624].reduce((y, l) => { const z = A(y); return y.map((v, i) => v - z[i] / l); }, x);
const dot = (x, y) => x.reduce((a, v, i) => a + v * y[i], 0), occupancy = x => { const n = dot(x, x); return n ? dot(project(x), project(x)) / n : 0; };
/* five signals over the last five steps, five functions of each: 5 x 5 x 5 */
const state = rows => { const x = new Array(N).fill(0); rows.slice(-5).forEach((r, t) => r.slice(0, 5).forEach((s, c) => { const v = Math.tanh(s); [v, v * v, v * v * v, Math.sin(v), Math.cos(v) - 1].forEach((f, k) => x[25 * t + 5 * c + k] = f); })); return x; };
const API = { N, casimir, K, A, step, project, dot, occupancy, state };
if (typeof module !== "undefined" && module.exports) module.exports = API; else g.MACHINA = API;
})(typeof globalThis !== "undefined" ? globalThis : this);
