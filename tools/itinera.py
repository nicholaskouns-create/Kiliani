#!/usr/bin/env python3
"""Write the Itinera section of Geographia Sacra from docs/geographia/itinera.json."""
import html, itertools, json, pathlib, re
D = pathlib.Path(__file__).resolve().parents[1] / "docs/geographia"
d = json.loads((D / "itinera.json").read_text(encoding="utf-8")); e = html.escape
def shot(i, cls):
    cap = f'<figcaption>{e(i["caption"])}</figcaption>' if i.get("caption") else ""
    return f'<figure class="{cls}"><a href="{e(i["full"])}"><img src="{e(i["src"])}" alt="{e(i["alt"])}" loading="lazy" decoding="async"></a>{cap}</figure>'
def since(v, up="", h="h5", at=False):
    """What a place means to the later study; site pages are linked from docs/, others in full."""
    n = v.get("since")
    if not n: return ""
    links = " · ".join(f'<a href="{e(l["url"] if "://" in l["url"] else up + l["url"])}">{e(l["label"])}</a>' for l in n["links"])
    where = f'<p class="since-at">{e(v["place"])}</p>' if at else ""
    return f'<aside class="since">{where}<{h}>{e(n["title"])}</{h}><p>{e(n["text"])}</p><p class="since-src">{links}</p></aside>'
def stop(v):
    i = v.get("image")
    pic = shot(i, "it-pic") if i else ""
    if v.get("more"): pic += '<div class="it-more">' + "".join(shot(x, "it-pic") for x in v["more"]) + "</div>"
    more = f' · <a href="{e(v["uri"])}">Read the story</a>' if v.get("uri") else ""
    arc = v.get("archive"); more += f' · <a href="{e(arc["url"])}">{e(arc["label"])}</a>' if arc else ""
    return (f'<li id="it-{v["id"]}"><h4>{e(v["place"])} <small>{e(v["country"])}</small></h4><p class="it-when">{e(v["when"])}</p>'
            f'<p class="it-why">{e(v["why"])}</p>{pic}<p>{e(v["text"])}</p><p class="it-src">{e(v["held"])}{more}</p>{since(v, "../")}</li>')
def note(y):
    n = d.get("notes", {}).get(y)
    return f'<li class="it-note"><h4>{e(n["title"])}</h4><p>{e(n["text"])}</p><p class="it-src">{e(n["held"])}</p></li>' if n else ""
years = "".join(f'<li class="it-year"><h3>{e(y)}</h3><ol>{note(y)}{"".join(map(stop, g))}</ol></li>' for y, g in itertools.groupby(d["visits"], key=lambda v: v["year"]))
B, E = "<!-- BEGIN itinera (tools/itinera.py) -->", "<!-- END itinera -->"
block = f'''{B}
<link rel="stylesheet" href="../assets/itinera.css"><section class="atlas-panel" id="itinera"><h2>Itinera</h2>
<p class="it-lead">The journeys of Nicholas Kouns, year by year. On the map each visit is a blue dot, and a line joins the stops of one trip.</p>
<ol class="it">{years}</ol>
<p class="it-src"><a href="itinera.json">The journeys, as data</a></p></section>
{E}
'''
p = D / "index.html"; t = p.read_text(encoding="utf-8")
if B in t: t = re.sub(re.escape(B) + r".*?" + re.escape(E) + r"\n", lambda m: block, t, flags=re.S)
else:
    a = "<!-- BEGIN ai witnesses"; assert t.count(a) == 1; t = t.replace(a, block + a)
    n = '<a href="#ai-witnesses">AI witnesses ↓</a>'; assert t.count(n) == 1, "nav link"; t = t.replace(n, '<a href="#itinera">Itinera ↓</a> · ' + n)
p.write_text(t, encoding="utf-8")
# The Watson page shows the same notes, each between its own markers.
W = D.parent / "watson-1987.html"; w = W.read_text(encoding="utf-8"); by = {v["id"]: v for v in d["visits"]}
w = re.sub(r"<!-- since ([\w -]+) -->.*?<!-- /since -->", lambda m: f"<!-- since {m[1]} -->" + "".join(since(by[i], h="h3", at=True) for i in m[1].split()) + "<!-- /since -->", w, flags=re.S)
W.write_text(w, encoding="utf-8")
