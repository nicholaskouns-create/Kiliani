#!/usr/bin/env python3
"""name_locator.py - does the scribe's spelling of WUERZBURG say where the book was made?

Latin spelling did not find a manuscript's place (latin_habits.py). A German name inside
the Latin might, since a scribe writes it as his own region does. The city's name ends
three ways in the witnesses: -burg / -purg (g), -burc (c), -burch / -purch (ch).

Every occurrence read is kept, so a manuscript that writes the name more than once with
different endings (Tegernsee, Clm 18955) is shown as it is. Readings come from the leaves
themselves or from Emmerich's apparatus (1896), as each entry's source says.

Tests on the manuscripts whose origin, or old home, is recorded:
  1. which endings are written in Bavaria and Austria (lon > 11 E, lat < 49.5 N): exact
     hypergeometric chance that every -burch writer falls there;
  2. each manuscript hidden in turn and placed at the mean position of the others that share
     its endings, against the mean of all others; 20000 shuffles of the endings.
A first version (22 Dec 2026) claimed -burg only north of 49.7 N and predicted -burc/-burch
for Reichenau. Readings made after it was published kept the northern half and broke the
southern half; RESULTS records each one against what was predicted.

    python3 -I tools/name_locator.py     # run after build_exact.py and before skins.py
"""
import json, math, random, re, statistics as st
from pathlib import Path
R = Path(__file__).resolve().parent.parent
LP, PAGE, OUT = R/"docs/geographia/local-places.json", R/"docs/geographia/index.html", R/"docs/data/name-locator.json"
E = "Emmerich 1896"
# manuscript, passion, [(spelling, ending, source)], origin, basis, lat, lon, map label
W = [
 ("St Gallen 566","shorter",[("uuirziburc","c",E)],"St Gallen","library",47.42,9.37,"St. Gallen"),
 ("Vienna 552","shorter",[("uuirziburch","ch",E)],"Bavaria","catalogue",48.8,12.0,"Vienna"),
 ("Clm 4585","shorter",[("uuirziburc","c",E)],"Regensburg","IRHT",49.02,12.10,None),
 ("Admont 412","shorter",[("uuirzpurch","ch",E)],"Admont","library",47.58,14.46,"Admont"),
 ("Würzburg 64","shorter",[("uuirziburg","g",E)],"Würzburg","library",49.79,9.95,"Würzburg"),
 ("Pommersfelden 2896","shorter",[("wirzeburg","g",E)],"Fritzlar","Emmerich",51.13,9.27,"Pommersfelden"),
 ("Vat. lat. 8565","longer",[("uuirziburg","g",E)],"Malmedy","repertory",50.43,6.03,"Vatican"),
 ("Clm 22242","longer",[("wirziburch","ch",E)],"Windberg","repertory",48.94,12.75,"Munich"),
 ("Linz 378","longer",[("wirzburc","c",E)],"Baumgartenberg","repertory",48.21,14.74,"Linz"),
 ("Bamberg, Hist. 139","longer",[("wirceburc","c",E+" p. 13"),("wirzeburc","c",E+" p. 25")],"Bamberg","library",49.89,10.89,None),
 ("Admont 393","longer",[("wirzburc","c",E+" p. 13"),("wirzburc","c",E+" p. 25")],"Admont","library",47.58,14.46,None),
 ("Clm 18955","longer",[("uuirziburg","g",E+" p. 13"),("guirziburch","ch",E+" p. 14"),("uuirziburc","c",E+" p. 25")],"Tegernsee","repertory",47.71,11.76,None),
 ("Karlsruhe, Aug. perg. 84","longer",[("uuirziburg","g",E+" p. 13")],"Reichenau","library",47.70,9.06,None),
 ("Frankfurt, Ms. Barth. 3","shorter",[("Wirziburg","g","leaf f. 164r")],"Frankfurt, St Bartholomew","old library",50.11,8.68,None),
 ("Trier, HS 689/251","shorter",[("…zeburg","g","leaf, DFG viewer p. 293")],"Trier, St Matthias","old library",49.75,6.64,None)]
# read, but no origin recorded here: shown, not used in the tests
OPEN = [("Clm 4332","shorter",[("wirzipurch","ch",E)],None),
        ("Bern 598","longer",[("wirciburc","c",E+" p. 13"),("wirziburc","c",E+" p. 25")],None),
        ("Emmerich's W, longer Passion","longer",[("wirtzeburg","g",E+" p. 13")],None),
        ("Wolfenbüttel, 38 Weiss.","shorter",[("wirziburg","g","leaf f. 112r")],"Wolfenbüttel")]
ADJ = [("St Gallen 566","uuirziburgensium"),("Vienna 552","Wirciburchgensium")]
# readings made after the first version was published, against what it said
RESULTS = [("Frankfurt, Ms. Barth. 3","north, so -burg","Wirziburg","held"),
           ("Trier, HS 689/251","north, so -burg","…zeburg","held"),
           ("Karlsruhe, Aug. perg. 84 (Reichenau)","-burc or -burch","uuirziburg","failed"),
           ("Clm 18955 (Tegernsee), two more places","-burc, as at p. 25","-burg at p. 13, -burch at p. 14","the manuscript writes all three")]
PREDICT = {"-burg": ["Trier, HS 1372/138 (St Martin, Trier)","Cologne, W 320 (St Pantaleon)","Hamburg, in scrin. 1c (St Pantaleon, Cologne)","Brussels, Bollandistes 72 (Mönchengladbach)","Wolfenbüttel, 475 Helmst. (Lamspringe)"],
           "-burch or -burc": ["Vienna, Cod. 577 (Niederaltaich)"], "-burch, so a Bavarian or Austrian home": ["Clm 4332, origin not recorded here"]}
def d(a, b):
    r = math.radians; h = math.sin(r(b[0]-a[0])/2)**2+math.cos(r(a[0]))*math.cos(r(b[0]))*math.sin(r(b[1]-a[1])/2)**2
    return 12742*math.asin(math.sqrt(h))
P = [(w[5], w[6]) for w in W]; S = [frozenset(o[1] for o in w[2]) for w in W]; N = len(W)
mean = lambda X: (st.mean(x[0] for x in X), st.mean(x[1] for x in X))
def loo(lab): return [d(P[i], mean([P[j] for j in range(N) if j != i and lab[j] & lab[i]] or [P[j] for j in range(N) if j != i])) for i in range(N)]
e = loo(S); b = [d(P[i], mean(P[:i]+P[i+1:])) for i in range(N)]
se = [p[1] > 11 and p[0] < 49.5 for p in P]; nse = sum(se)
ch = [i for i in range(N) if "ch" in S[i]]; assert all(se[i] for i in ch)
chance = math.comb(nse, len(ch))/math.comb(N, len(ch))
g_out = sum("g" in S[i] for i in range(N) if not se[i]); n_out = N-nse
g_in = [W[i][0] for i in range(N) if se[i] and "g" in S[i]]
rnd = random.Random(1); hit = 0
for _ in range(20000):
    l = S[:]; rnd.shuffle(l); hit += st.mean(loo(l)) <= st.mean(e)+1e-9
p = hit/20000
occ = lambda o: [dict(zip(("spelling","ending","source"), x)) for x in o]
OUT.write_text(json.dumps({"note": "The spelling of Würzburg as a locator of the manuscript. Generated by tools/name_locator.py.",
 "witnesses": [dict(manuscript=w[0], passion=w[1], readings=occ(w[2]), origin=w[3], basis=w[4], lat=w[5], lon=w[6]) for w in W],
 "origin_not_recorded": [dict(manuscript=o[0], passion=o[1], readings=occ(o[2])) for o in OPEN],
 "adjective": [dict(manuscript=a, spelling=b_) for a, b_ in ADJ],
 "burch_only_in_bavaria_austria": {"bavaria_austria": nse, "all": N, "burch_writers": len(ch), "chance": round(chance, 4), "noticed_before_tested": True},
 "burg_outside_bavaria_austria": {"write_burg": g_out, "of": n_out}, "burg_inside_bavaria_austria": g_in,
 "hidden_in_turn_km": {"by_name_mean": round(st.mean(e)), "ignoring_name_mean": round(st.mean(b)), "by_name_median": round(st.median(e)), "ignoring_name_median": round(st.median(b)), "shuffles_as_good": p},
 "results_after_first_version": [dict(zip(("manuscript","said","read","outcome"), r)) for r in RESULTS],
 "predictions": PREDICT}, ensure_ascii=False, indent=1)+"\n", encoding="utf-8")
sp = lambda o: " / ".join(dict.fromkeys(x[0] for x in o))
D = json.loads(LP.read_text(encoding="utf-8"))
for m in D["manuscripta"]:
    w = next((w for w in W if w[7] and m["label"].startswith(w[7])), None)
    o = next((o for o in OPEN if o[3] and m["label"].startswith(o[3])), None)
    m["description"] = re.sub(r" · Würzburg spelled [^·]*(?= · |$)", "", m["description"]); m.pop("name", None)
    if w or o:
        nm, rd, org = (w[0], w[2], w[3]) if w else (o[0], o[2], "origin not recorded")
        m["name"] = {"manuscript": nm, "spelling": sp(rd), "origin": org}
        a, *z = re.split(r"(?= · (?:Skin:|Clock ))", m["description"], maxsplit=1)
        m["description"] = a+f" · Würzburg spelled {sp(rd)} ({nm}, {org})"+(z[0] if z else "")
LP.write_text(json.dumps(D, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
X = lambda lo: (lo-5)*(372/11)+8; Y = lambda la: (51.6-la)*(230/4.6)+8; col = {"g": "#934526", "c": "#477c9b", "ch": "#103b3c"}
off = {"Clm 4585": (0, -9), "Bamberg, Hist. 139": (8, 4), "Würzburg 64": (8, 14), "Vienna 552": (-8, 5), "Clm 22242": (8, 4), "Vat. lat. 8565": (0, -9),
       "Clm 18955": (0, -10), "Admont 412": (0, 20), "St Gallen 566": (8, 14), "Karlsruhe, Aug. perg. 84": (-8, -7), "Trier, HS 689/251": (8, 12), "Frankfurt, Ms. Barth. 3": (8, -6), "Linz 378": (-8, 4)}
       "Clm 18955": (0, 18), "Admont 412": (-8, 21), "St Gallen 566": (8, 14), "Karlsruhe, Aug. perg. 84": (-8, -7), "Trier, HS 689/251": (8, 12), "Frankfurt, Ms. Barth. 3": (-8, -6)}
end = lambda w, k: "-" + ("purch" if k == "ch" and any("purch" in x[0] for x in w[2]) else "bur"+k)
dots = ""
for w in W:
    x, y = X(w[6]), Y(w[5]); ks = sorted(S[W.index(w)], key="g c ch".split().index)
    if w[0] == "Admont 393": dots += f'<circle cx="{x+9:.0f}" cy="{y:.0f}" r="5" fill="{col["c"]}"/>'; continue
    if len(ks) == 1: dots += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="5" fill="{col[ks[0]]}"/>'
    else:
        for j, k in enumerate(ks): dots += f'<circle cx="{x+(j-1)*7:.0f}" cy="{y:.0f}" r="4" fill="{col[k]}"/>'
    ox, oy = off.get(w[0], (8, 4)); an = "end" if ox < 0 else ("middle" if ox == 0 else "start")
    tag = "".join(f'<tspan fill="{col[k]}" font-weight="700"> {end(w, k)}</tspan>' for k in ks)
    dots += f'<text x="{x+ox:.0f}" y="{y+oy:.0f}" text-anchor="{an}" fill="#33403a">{w[3].split(",")[0]}{tag}</text>'
res = "".join(f"<li>{r[0]}: expected {r[1]}, reads <i>{r[2]}</i> — <strong>{r[3]}</strong>.</li>" for r in RESULTS)
sec = f'''<!-- BEGIN name locator (tools/name_locator.py) -->
<style>#name p{{max-width:44rem;line-height:1.55}}#name svg{{display:block;width:100%;max-width:680px;height:auto;margin:14px 0}}#name svg text{{font:11px system-ui,sans-serif;paint-order:stroke;stroke:#faf8f2;stroke-width:3px}}#name li{{line-height:1.5;margin:4px 0}}</style>
<section class="atlas-panel" id="name"><h2>What he called the city</h2>
<p>Latin spelling could not say where a book was made. One German word can say something: the name of Würzburg. The scribes had no Latin rule for it, so they wrote what they knew. Every place the name was read is kept here, and one book, Tegernsee&#8217;s, writes it three ways.</p>
<svg viewBox="0 0 390 246" role="img" aria-label="{N} manuscripts at their homes. Endings in -burch stand only in Bavaria and Austria. Endings in -burg stand across the north and west, and at Reichenau and once at Tegernsee in the south."><path d="M{X(11):.0f} {Y(49.5):.0f}V246M{X(11):.0f} {Y(49.5):.0f}H390" stroke="#b5c0b7" stroke-dasharray="3 4" fill="none"/>{dots}</svg>
<p><strong>-burch is written only in Bavaria and Austria.</strong> All {len(ch)} books that write it — Vienna, Admont 412, Windberg and Tegernsee — have their homes there, among {nse} of the {N} located here: chance alone would do that 1 time in {round(1/chance)}. The pattern was seen before it was tested. Two of them, Admont 412 and the unplaced Clm 4332, also write <i>p</i> for <i>b</i> (-purch).</p>
<p><strong>-burg is the form of the north and west:</strong> {g_out} of the {n_out} books outside Bavaria and Austria write it, at Würzburg, Fritzlar, Malmedy, Frankfurt, Trier and Reichenau; St Gallen and Bamberg write <i>-burc</i>. It is not confined there: Tegernsee writes <i>uuirziburg</i> once, beside <i>-burch</i> and <i>-burc</i>. <i>-burc</i> runs through the south and reaches Bamberg.</p>
<p>With each of the {N} manuscripts hidden in turn, its endings place it on average {round(st.mean(e))} km from home, against {round(st.mean(b))} km without them. Shuffled endings do as well {p*100:.1f}% of the time.</p>
<p><strong>Read after the first version of this test was published:</strong></p>
<ul>{res}</ul>
<p><strong>What it predicts now,</strong> for manuscripts not yet read here:</p>
<ul>{"".join(f"<li><i>{k}</i>: {'; '.join(v)}</li>" for k, v in PREDICT.items())}</ul>
<p>Also read, without a recorded home: Clm 4332 <i>wirzipurch</i>, Bern 598 <i>wirciburc</i> and <i>wirziburc</i>, Emmerich&#8217;s W for the longer Passion <i>wirtzeburg</i>, Wolfenbüttel 38 Weiss. <i>wirziburg</i>. The adjective follows its own path: St Gallen <i>uuirziburgensium</i>, Vienna <i>Wirciburchgensium</i>. The home is the recorded origin where a catalogue gives one, and otherwise the old library. Readings are from the leaves where the source says so, and otherwise from Emmerich&#8217;s apparatus.</p>
<p><a href="../data/name-locator.json">The spellings, as data</a> · <a href="https://github.com/nicholaskouns-create/Kiliani/blob/main/tools/name_locator.py">The method</a></p></section>
<!-- END name locator -->
'''
s = PAGE.read_text(encoding="utf-8"); s = re.sub(r"<!-- BEGIN name locator .*?<!-- END name locator -->\n", "", s, flags=re.S)
a = "<!-- BEGIN skins "; assert s.count(a) == 1; PAGE.write_text(s.replace(a, sec+a), encoding="utf-8")
print(N, "SE", nse, "ch", len(ch), "chance", round(chance, 4), "g out", g_out, n_out, "g in", g_in, "km", round(st.mean(e)), round(st.mean(b)), "p", p)
