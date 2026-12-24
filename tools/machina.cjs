#!/usr/bin/env node
/* machina.cjs: one step of Machina Ex Deus.
   Reads the public outputs of Grid, the Quantum Clock and the Corpus Callosum; gives the Talmud
   network one round of learning; sets the readings on the 125-dimensional carrier and records how
   much of the state lies in E47. A source that does not answer is recorded as a failure and its
   last reading is carried on, marked with the day it was taken.
   Writes docs/data/machina/state.json and docs/data/talmud/, nothing else.
     node tools/machina.cjs            one step
     node tools/machina.cjs --still    read and record, without a learning round */
"use strict";
const fs = require("fs"), path = require("path"), crypto = require("crypto"), M = require("../docs/assets/machina.js"), { rounds } = require("./talmud_rounds.cjs");
const FILE = path.join(__dirname, "../docs/data/machina/state.json"), RAW = "https://raw.githubusercontent.com/nicholaskouns-create/";
const sha = x => crypto.createHash("sha256").update(typeof x === "string" ? x : JSON.stringify(x)).digest("hex");
const SOURCES = {
  grid_forecast: [RAW + "Identity/main/grid/lab/forecast-e5/scorecard.json", t => { const d = JSON.parse(t), m = d.metrics.candidate; return { as_of: d.as_of_utc, cases: m.cases, direction: m.directional_accuracy, mae_mw: m.mae }; }],
  grid_network: [RAW + "Identity/main/grid/lab/qgnn-lolp/prospective/scorecard.json", t => { const d = JSON.parse(t); return { as_of: d.as_of, scored: d.scored, mae_mw: d.metrics.qgnn.mae_mw, plain_mae_mw: d.metrics.mean_bias.mae_mw }; }],
  clock: [RAW + "Time/main/data/certificate.json", t => { const d = JSON.parse(t); return { certificate: d.certificate_code, passed: d.passed, total: d.total }; }],
  callosum: [RAW + "nicholaskouns-create.github.io/main/latent/callosum.js", t => ({ sha256: sha(t), bytes: t.length })],
};
(async () => {
  const S = fs.existsSync(FILE) ? JSON.parse(fs.readFileSync(FILE)) : { schema: "machina/1", steps: [] }, last = S.steps.at(-1), read = {}, failures = [];
  for (const [k, [url, f]] of Object.entries(SOURCES)) try { const r = await fetch(url, { signal: AbortSignal.timeout(30000) }); if (!r.ok) throw Error("HTTP " + r.status); read[k] = f(await r.text()); }
    catch (e) { failures.push({ source: k, reason: String(e.message || e).slice(0, 120) }); if (last && last.read[k]) read[k] = { ...last.read[k], carried_from: last.read[k].carried_from || last.date }; }
  const LOG = path.join(__dirname, "../docs/data/talmud/rounds.json"), log = process.argv.includes("--still") ? JSON.parse(fs.readFileSync(LOG)) : rounds(1), r = log.rounds.at(-1), n = read.grid_network;
  const signals = [n ? 1 - n.mae_mw / n.plain_mae_mw : 0, read.grid_forecast ? 2 * read.grid_forecast.direction - 1 : 0, read.clock ? read.clock.passed / read.clock.total : 0, r.precision, r.pairs ? 1 - r.wrong / r.pairs : 0].map(x => +x.toFixed(6));
  const x = M.state([...S.steps.map(s => s.signals), signals]);
  const e = { step: S.steps.length + 1, date: new Date().toISOString(), read, signals, occupancy: +M.occupancy(x).toFixed(6), learned: { round: r.round, kept: r.kept, wrong: r.wrong, pairs: r.pairs, hash: r.hash }, failures, previous: last ? last.hash : "" };
  e.hash = sha(e); S.steps.push(e); fs.mkdirSync(path.dirname(FILE), { recursive: true }); fs.writeFileSync(FILE, JSON.stringify(S) + "\n"); console.log(JSON.stringify(e, null, 1));
})();
