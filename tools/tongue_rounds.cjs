#!/usr/bin/env node
/* tongue_rounds.cjs: rounds of learning for Targem's three old languages, kept in
   docs/data/tongues/<language>-learned.json and rounds.json.
     node tools/tongue_rounds.cjs 1            one round each
     node tools/tongue_rounds.cjs 60 akk       sixty rounds of Akkadian */
"use strict";
const fs = require("fs"), path = require("path"), z = require("zlib"), L = require("../docs/assets/tongue-rounds.js"), D = path.join(__dirname, "../docs/data/tongues/");
const read = f => JSON.parse(z.gunzipSync(fs.readFileSync(D + f))), LOG = D + "rounds.json", all = fs.existsSync(LOG) ? JSON.parse(fs.readFileSync(LOG)) : {};
for (const t of process.argv[3] ? [process.argv[3]] : ["sux", "akk", "syc"]) { const T = read(t + ".json.gz"), P = read(t + "-practice.json.gz"), F = D + t + "-learned.json", S = all[t] || { rounds: [] };
  if (fs.existsSync(F)) L.wear(T, JSON.parse(fs.readFileSync(F))); S.start ??= +L.measure(T, P.check).toFixed(2); for (let i = 0; i < +(process.argv[2] || 1); i++) L.round(T, P, S);
  fs.writeFileSync(F, JSON.stringify(L.learned(T)) + "\n"); delete S.learned; all[t] = S; console.log(t, S.start, "->", S.best.toFixed(2), S.rounds.filter(r => r.kept).length, "kept of", S.rounds.length); }
fs.writeFileSync(LOG, JSON.stringify(all) + "\n");
