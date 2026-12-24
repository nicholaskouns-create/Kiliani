/* The page of Machina Ex Deus: the cube, the readings, the rounds, and a round run here. */
(async () => {
"use strict";
const $ = i => document.getElementById(i), RAW = "https://raw.githubusercontent.com/nicholaskouns-create/Kiliani/main/docs/data/", M = MACHINA;
const get = async (f, as = "json") => { for (const b of [RAW, "../data/"]) try { const r = await fetch(b + f, { cache: "no-cache" }); if (r.ok) return await r[as](); } catch {} return null; };
const [S, R] = await Promise.all([get("machina/state.json"), get("talmud/rounds.json")]);
if (!S || !R) { $("occl").textContent = "The engine's record could not be loaded. Reload the page to try again."; return; }
const last = S.steps.at(-1), day = s => new Date(s).toLocaleDateString("en", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });
/* the cube */
const start = M.state(S.steps.map(s => s.signals)), P = M.project(start), Q0 = Math.hypot(...start.map((v, i) => v - P[i])); let x = start, n = 0;
const cv = $("cv"), g = cv.getContext("2d");
function draw() { const top = Math.max(...start.map(Math.abs)); g.clearRect(0, 0, 720, 640);
  for (let a = 4; a >= 0; a--) for (let c = 0; c < 5; c++) for (let b = 0; b < 5; b++) { const v = x[25 * a + 5 * b + c] / top, px = 360 + (b - a) * 72, py = 500 - c * 88 - (a + b) * 34 + 60, r = 5 + 21 * Math.sqrt(Math.min(1, Math.abs(v)));
    g.beginPath(); g.arc(px, py, r, 0, 7); g.fillStyle = v >= 0 ? "#246b9a" : "#934526"; g.globalAlpha = .9 - a * .1; g.fill(); g.globalAlpha = 1; g.lineWidth = 1.5; g.strokeStyle = "#f6f4ed"; g.stroke(); }
  const o = M.occupancy(x), q = Math.hypot(...x.map((v, i) => v - P[i])); $("occ").textContent = (o * 100).toFixed(1) + "%"; $("occl").textContent = "of the state lies in E₄₇, the 47 dimensions that last.";
  $("left").textContent = n ? "After " + n + (n > 1 ? " steps" : " step") + " the part that fades is down to " + (q / Q0 * 100).toPrecision(3) + "% of what it was. The law promises at most " + ((15 / 17) ** n * 100).toPrecision(3) + "%." : "Today's state, " + day(last.date) + ". An even spread over all 125 would give 37.6%."; }
const go = k => { while (k--) { x = M.step(x); n++; } draw(); }; $("one").onclick = () => go(1); $("ten").onclick = () => go(10); $("back").onclick = () => { x = start; n = 0; draw(); }; draw();
/* the readings */
const r = last.read, I = "https://nicholaskouns-create.github.io/", pc = v => (v * 100).toFixed(1) + "%", mw = v => Math.round(v).toLocaleString("en") + " MW";
const from = k => r[k].carried_from ? " Carried on from " + day(r[k].carried_from) + ", when it last answered." : "";
[r.grid_forecast && ["Grid, the forecast", I + "Identity/grid/", "Called the direction of electricity demand right " + pc(r.grid_forecast.direction) + " of the time over " + r.grid_forecast.cases + " cases, with a mean error of " + mw(r.grid_forecast.mae_mw) + "." + from("grid_forecast")],
 r.grid_network && ["Grid, the quantum network", I + "Identity/grid/forecast/global/#qgnn-adequacy", "Mean error " + mw(r.grid_network.mae_mw) + " on " + r.grid_network.scored + " forecasts sealed before the hour, against " + mw(r.grid_network.plain_mae_mw) + " for a plain correction." + from("grid_network")],
 r.clock && ["The Quantum Clock", I + "Time/", r.clock.passed + " of " + r.clock.total + " checks pass on its certificate." + from("clock")],
 r.callosum && ["The Corpus Callosum", I + "latent/callosum.html", "Its bridge code is read and fingerprinted: " + r.callosum.sha256.slice(0, 12) + "." + from("callosum")]]
 .filter(Boolean).forEach(([t, u, s]) => { const li = document.createElement("li"), a = document.createElement("a"), p = document.createElement("span"); a.href = u; a.textContent = t; p.textContent = s; li.append(a, p); $("src").append(li); });
/* the rounds */
const V = R.rounds, lo = Math.min(...V.map(v => v.precision)) - .004, hi = Math.max(...V.map(v => v.precision)) + .004, X = i => 44 + i * 334 / Math.max(1, V.length - 1), Y = v => 170 - (v - lo) / (hi - lo) * 150;
$("ch").innerHTML = [lo + .004, hi - .004].map(v => `<path d="M44 ${Y(v)}H378" stroke="#d9dfd6"/><text x="38" y="${Y(v) + 4}" text-anchor="end">${v.toFixed(3)}</text>`).join("") + `<path d="${V.map((v, i) => (i ? "L" : "M") + X(i).toFixed(1) + " " + Y(v.precision).toFixed(1)).join("")}" fill="none" stroke="#934526" stroke-width="2"/>` + V.map((v, i) => `<circle cx="${X(i).toFixed(1)}" cy="${Y(v.precision).toFixed(1)}" r="3.4" fill="${v.kept ? "#934526" : "#f6f4ed"}" stroke="#934526" stroke-width="1.6"><title>Round ${v.round}</title></circle>`).join("") + `<text x="44" y="192">round 1</text><text x="378" y="192" text-anchor="end">round ${V.length}</text>`;
const seen = V.reduce((a, v) => a + v.passages, 0), bad = V.reduce((a, v) => a + v.wrong, 0), aside = V.filter(v => !v.kept).length, c = v => v.toLocaleString("en");
$("sum").textContent = V.length + " rounds, " + c(seen) + " of " + c(R.passages) + " passages read. " + aside + " updates were set aside. When no new passage is left, it goes on with its failures.";
/* a round, here */
$("run").onclick = async () => { $("run").disabled = true; $("out").textContent = "Loading the passages, 3 MB…";
  try { const b = await fetch("../data/talmud/passages.json.gz"), all = await new Response(b.body.pipeThrough(new DecompressionStream("gzip"))).json(), st = await get("talmud/state.json");
    $("out").textContent = "Judging, then learning…"; const src = `importScripts(${JSON.stringify(new URL("../assets/qgnn.js", location.href).href)});onmessage=({data:[all,S,size]})=>{const q=all.map(QGNN.expand),L=q.filter(x=>x.set==='learn'),C=q.filter(x=>x.set==='check').flatMap(x=>x.c),T=q.filter(x=>x.set==='test').flatMap(x=>x.c),i=S.n*size,r=QGNN.round(S,L.slice(i,i+size),L.slice(0,i+size),C,47+S.n);postMessage({...r.report,n:r.state.n,before:QGNN.precision(T,S.theta),after:QGNN.precision(T,r.state.theta)})}`;
    const w = new Worker(URL.createObjectURL(new Blob([src], { type: "text/javascript" })));
    w.onmessage = ({ data: d }) => { $("out").textContent = "Round " + d.n + ", in your browser: " + (d.pairs ? d.wrong + " of " + c(d.pairs) + " new pairs judged wrong. " : "no new passages were left, so it learned from its failures. ") + (d.kept ? "The update was kept. " : "The update was set aside. ") + "Held-out precision " + d.before.toFixed(4) + ", then " + d.after.toFixed(4) + ". The engine takes the same round itself at its next step."; $("run").disabled = false; w.terminate(); };
    w.onerror = () => { $("out").textContent = "The round did not finish in this browser. Try again, or on a computer."; $("run").disabled = false; }; w.postMessage([all, st, R.size]);
  } catch { $("out").textContent = "The passages could not be loaded. Try again."; $("run").disabled = false; } };
/* the failures */
const F = ((await get("talmud/failures.jsonl", "text")) || "").trim().split("\n").filter(Boolean).map(l => JSON.parse(l)), L = s => { const a = document.createElement("a"); a.href = "https://www.sefaria.org/" + s.replace(/ (\d+[ab]):(\d+)$/, ".$1.$2").replace(/ /g, "_"); a.textContent = s; return a; };
F.slice(-200).sort((a, b) => Math.abs(b.p - b.y) - Math.abs(a.p - a.y)).slice(0, 8).forEach(f => { const li = document.createElement("li"); li.append(L(f.q), " and ", L(f.c), f.y ? ": a listed parallel, and it gave it only " + pc(f.p) + "." : ": not a listed parallel, and it was " + pc(f.p) + " sure."); $("fl").append(li); });
$("fn").textContent = "The eight surest mistakes among the latest 200. The ledger holds " + c(F.length) + ".";
})();
