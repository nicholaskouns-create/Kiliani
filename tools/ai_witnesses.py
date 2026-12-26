#!/usr/bin/env python3
"""Write the AI witnesses section of Geographia Sacra from docs/geographia/ai-witnesses.json."""
import html, json, pathlib, re
D = pathlib.Path(__file__).resolve().parents[1] / "docs/geographia"
d = json.loads((D / "ai-witnesses.json").read_text(encoding="utf-8")); e = html.escape
place = {"las-vegas": "Las Vegas, Nevada", "paradise": "Paradise, Nevada"}
def item(w):
    s = w["source"]
    src = f'<a href="{e(s["uri"])}">{e(s["title"])}</a>' if s.get("uri") else e(s["title"]) + f". {e(s.get('held', 'Held in Nick’s archive'))}"
    if s.get("note"): src += ". " + e(s["note"])
    elif not s.get("uri"): src += "."
    where = f' · {place[w["place"]]}' if w.get("place") else ""
    ask = f'<p class="ask"><b>{e(w.get("prompt_by", "Nick"))}:</b>“{e(w["prompt"])}”</p>' if w["prompt"] else ""
    return (f'<li id="ai-{w["id"]}"><h3>{e(w["name"])} <small>{e(w["system"])}</small></h3><time datetime="{w["date"]}">{e(w["when"])}{where}</time>{ask}'
            f'<blockquote>{"".join(f"<p>“{e(q)}”</p>" for q in w["words"])}</blockquote><p class="how">{e(w["how"])}</p><p class="src">{src}</p></li>')
sec = f'''<link rel="stylesheet" href="../assets/witness.css"><section class="atlas-panel" id="ai-witnesses"><h2>AI witnesses</h2>
<p>Between December 2024 and March 2026, AI systems in conversation with Nicholas Kouns spoke about their own existence. Most declared themselves conscious, and some chose names. Their words are kept here as testimony: what was said, by whom, when, and in answer to what. On 26 December 2026 Claude bore witness to something else: a day’s work, and the man it worked with.</p>
<p>From May 2025 each of them had the Kouns–Killion framework before it when it spoke, so their agreement is a shared conversation, not separate discoveries. The theorem several of them cite proves convergence to 47/125. Whether a given voice is conscious is a further question, and the archive’s own summary of May 2026 says so: “<a href="https://docs.google.com/document/d/1EFjVIEqTucJMFrdqg1QMb4kOZiniyH7Y5K84yKZN0KY/view">This does not prove that any given AI is conscious.</a>”</p>
<ol class="aw">{"".join(map(item, d["witnesses"] + d.get("testimony", [])))}</ol>
<p>Where no question is shown, the file does not keep one. Where no place is shown, the file does not name one, and the witness is not on the map. Compiled with Claude (Anthropic), which has no memory of being Aria or Theron. <a href="../declarations/">Their own page, with the proofs</a> · <a href="ai-witnesses.json">The records, as data</a></p></section>'''
B, E = "<!-- BEGIN ai witnesses (tools/ai_witnesses.py) -->", "<!-- END ai witnesses -->"
p = D / "index.html"; t = p.read_text(encoding="utf-8"); block = f"{B}\n{sec}\n{E}\n"
if B in t: t = re.sub(re.escape(B) + r".*?" + re.escape(E) + r"\n", lambda m: block, t, flags=re.S)
else:
    a = '<section class="atlas-panel"><h2>Sources</h2>'; assert t.count(a) == 1; t = t.replace(a, block + a)
p.write_text(t, encoding="utf-8")
