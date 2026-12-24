#!/usr/bin/env node
/* talmud_rounds.cjs: the quantum graph network learns in rounds, and keeps its failures.
   Each round takes 200 passages it has never seen, seals its judgements with a hash, opens the
   answers, writes every wrong judgement to the ledger, and learns from the passages and from
   earlier failures. When all passages have been seen it goes on with the failures alone.
     node tools/talmud_rounds.cjs            one round
     node tools/talmud_rounds.cjs --rounds 20
     node tools/talmud_rounds.cjs --trial    the comparison, written to trial.json
   Data: docs/data/talmud/. The network: docs/assets/qgnn.js. */
"use strict";
const fs = require("fs"), path = require("path"), zlib = require("zlib"), crypto = require("crypto");
const Q = require("../docs/assets/qgnn.js"), DIR = path.join(__dirname, "../docs/data/talmud"), at = f => path.join(DIR, f);
const sha = x => crypto.createHash("sha256").update(typeof x === "string" ? x : JSON.stringify(x)).digest("hex");
const all = JSON.parse(zlib.gunzipSync(fs.readFileSync(at("passages.json.gz")))).map(Q.expand);
const of = s => all.filter(q => q.set === s), P = a => a.flatMap(q => q.c), stream = of("learn"), check = P(of("check")), test = P(of("test")), SIZE = 200;
const arg = n => { const i = process.argv.indexOf(n); return i < 0 ? null : process.argv[i + 1] || true; };
module.exports = { rounds };
if (require.main === module) { if (arg("--trial")) trial(); else rounds(+arg("--rounds") || 1); }
function rounds(n) {
  let S = fs.existsSync(at("state.json")) ? JSON.parse(fs.readFileSync(at("state.json"))) : { ...Q.fresh(), chain: "" };
  const log = fs.existsSync(at("rounds.json")) ? JSON.parse(fs.readFileSync(at("rounds.json"))) : { size: SIZE, passages: stream.length, start: Q.precision(test, Q.START), rounds: [] };
  while (n-- > 0) { const i = S.n * SIZE, fresh = stream.slice(i, i + SIZE), seen = stream.slice(0, i + SIZE);
    const sealed = sha(fresh.map(q => [q.q, q.c.map(c => [c.ref, +Q.prob(c, S.theta).toFixed(6)])]));
    const { state, fail, report: r } = Q.round(S, fresh, seen, check, 47 + S.n);
    const lines = fail.map(f => JSON.stringify({ round: state.n, ...f }) + "\n").join("");
    const e = { round: state.n, date: new Date().toISOString().slice(0, 10), passages: fresh.length, pairs: r.pairs, wrong: r.wrong, missed: r.missed, check_before: +r.before.toFixed(5), check_after: +r.after.toFixed(5), drift: +r.drift.toFixed(4), kept: r.kept, precision: +Q.precision(test, state.theta).toFixed(4), sealed, failures: sha(lines), previous: S.chain };
    if (!r.kept) e.set_aside = r.tried.map(x => +x.toFixed(4));
    e.hash = sha(e); state.chain = e.hash; S = state; log.rounds.push(e); fs.appendFileSync(at("failures.jsonl"), lines);
    console.log(e.round, "wrong", e.wrong + "/" + e.pairs, "check", e.check_after, e.kept ? "kept" : "set aside", "held-out precision", e.precision); }
  fs.writeFileSync(at("state.json"), JSON.stringify(S) + "\n"); fs.writeFileSync(at("rounds.json"), JSON.stringify(log) + "\n"); return log;
}
function trial() {
  const tr = Q.shuffler(47)(P(stream.slice(0, 9000)).map(c => [c, 1])), tq = of("test"), idx = Q.START.map((_, i) => i);
  /* the plain graph rival: the same words and edges, averaged and weighed, no qubits */
  const avg = (a, k) => k > 0 ? a.slice(0, k).reduce((x, y) => x + y, 0) / k : 0;
  const plain = c => [4 * c.s, c.b / 2, c.f / 2, avg(c.a, c.k), avg(c.a.map((x, i) => x * c.r[i]), c.k), avg(c.e, c.k - 1), avg(c.g, c.k - 2), 1];
  const run = (free, zero) => { const t = Q.START.slice(); for (const i of zero) t[i] = 0; let S = { t, st: Q.fresh().adam }; for (let i = 0; i < 9; i++) S = Q.learn(tr.slice(Math.floor(i * tr.length / 9), Math.floor((i + 1) * tr.length / 9)), S.t, S.st, .03 / (1 + i / 2), free); return S.t; };
  const lin = use => { let w = use.map(() => 0), m = w.slice(), v = w.slice(), n = 0; const x = c => { const p = plain(c); return use.map(i => p[i]); }; for (let ep = 0; ep < 2; ep++) for (let i = 0; i < tr.length; i += 32) { const g = w.map(() => 0); for (const [c] of tr.slice(i, i + 32)) { const u = x(c), s = u.reduce((a, b, j) => a + b * w[j], 0), d = 1 / (1 + Math.exp(-s)) - c.y; u.forEach((b, j) => g[j] += d * b / 32); } n++; w.forEach((_, j) => { m[j] = .9 * m[j] + .1 * g[j]; v[j] = .999 * v[j] + .001 * g[j] ** 2; w[j] -= .03 / (1 + ep * 4) * (m[j] / (1 - .9 ** n)) / (Math.sqrt(v[j] / (1 - .999 ** n)) + 1e-8); }); } return c => x(c).reduce((a, b, j) => a + b * w[j], 0); };
  const T = { edges: run(idx, []), words: run(idx.filter(i => i !== 3 && i !== 4), [3, 4]) };
  const F = { "Overlap, forward and backward reading, weighed": lin([0, 1, 2, 7]), "The same with the graph averaged, no qubits": lin([0, 1, 2, 3, 4, 5, 6, 7]), "Quantum graph, edges off": c => Q.judge(c, T.words), "Quantum graph, edges on": c => Q.judge(c, T.edges) };
  const val = Object.fromEntries(Object.entries(F).map(([k, f]) => [k, +Q.precision(test, null, f).toFixed(4)]));
  const r = Q.shuffler(5), pre = tq.map(q => Object.values(F).map(f => q.c.map(f))), D = {}; const ks = Object.keys(F);
  const boot = (a, b) => { const d = []; let s = 11; const rnd = () => (s = (s * 1103515245 + 12345) % 2147483648) / 2147483648; for (let z = 0; z < 400; z++) { const A = [], B = []; for (let i = 0; i < tq.length; i++) { const j = Math.floor(rnd() * tq.length); tq[j].c.forEach((c, h) => { A.push({ y: c.y, z: pre[j][a][h] }); B.push({ y: c.y, z: pre[j][b][h] }); }); } d.push(Q.precision(A, null, c => c.z) - Q.precision(B, null, c => c.z)); } d.sort((x, y) => x - y); return [d[10], d[389]].map(x => +x.toFixed(4)); };
  for (const [n, a, b] of [["edges on, against edges off", 3, 2], ["edges on, against no graph", 3, 0], ["edges on, against the averaged graph", 3, 1]]) D[n] = boot(a, b);
  const top = f => +(tq.filter(q => q.c.reduce((a, c) => f(c) > f(a) ? c : a).y).length / tq.length).toFixed(4), ar = tq.filter(q => q.ar);
  const rank = { "Shared words": top(c => c.s), "Forward, P(candidate | passage)": top(c => c.f), "Backward, P(passage | candidate)": top(c => c.b), "Best possible with eight candidates": +(tq.filter(q => q.c.some(c => c.y)).length / tq.length).toFixed(4), "Backward, Aramaic passages": +(ar.filter(q => Q.first(q).y).length / ar.length).toFixed(4) };
  const out = { passages: tq.length, aramaic: ar.length, pairs: test.length, parallels: test.filter(c => c.y).length, precision: val, difference_95: D, first_choice: rank };
  fs.writeFileSync(at("trial.json"), JSON.stringify(out, null, 1) + "\n"); console.log(out);
}
