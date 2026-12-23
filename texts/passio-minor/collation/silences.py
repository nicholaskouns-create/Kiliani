#!/usr/bin/env python3
"""silences.py - does Emmerich's silence about a manuscript mean that it agrees with him?

Emmerich names a manuscript only where it departs from what he prints. The Vienna
codex (his V, ONB Cod. 552) has been read line by line on the page images, so for
that one manuscript the question can be put to the parchment.

Every place where Cod. 552 differs from his printed text in more than spelling is
listed and set against his notes:

    reported      a note there gives V's reading
    not named     a note there names other manuscripts, but not V
    no note       nothing marks the place

A second list holds what he reports of V that the parchment does not show.

    python3 -I silences.py        # writes data/vienna-silences.json
"""
from __future__ import annotations
import difflib, json, re, sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from build_model import printed, spelled


def vienna() -> list[tuple[str, str, bool]]:
    """(word, folio.line, holds a correction)"""
    out, folio, carry = [], "", None
    for l in (HERE / "vienna-552-transcription.md").read_text(encoding="utf-8").splitlines():
        if m := re.match(r"## (f\. \d+[rv])", l): folio = m[1]; continue
        m = re.match(r"(\d+) (.*)", l)
        if not (folio and m): continue
        t = re.sub(r"\{[^}]*\}", "", m[2])
        t = re.sub(r"〚[^〛]*〛", "", t).replace("&", "et").replace("?", "")
        t = re.sub(r"[()\[\]\\/]", "", t).replace("xpist", "christ")
        ws = [(w, f"{folio}, l. {m[1]}") for w in t.split()]
        if carry and ws: ws[0] = (carry[0] + ws[0][0], carry[1]); carry = None
        if ws and ws[-1][0].endswith("="): carry = (ws[-1][0][:-1], ws[-1][1]); ws = ws[:-1]
        out += ws
    i = next(i for i, w in enumerate(out) if w[0].lower() == "fuit")
    j = max(i for i, w in enumerate(out) if w[0] == "EXPLICIT")
    return out[i:j]


# Slips of the pen: a form that is no word, or a word written twice.
SLIPS = {"papo", "sepulcha", "erupat", "receserunt", "hetanam", "sequ"}

# Read place by place against his page and the parchment. Key: (what he prints, what V has)
# as the alignment gives them. None drops a place: it is spelling, or half of the next one.
BY_EYE = {
    ("vult venire", "uult"): None,
    ("", "uenire"): dict(emmerich="venire post me", vienna="post me uenire", kind="order"),
    ("", "sacrae"): dict(emmerich="statim sacrae", vienna="sacrae statim", kind="order"),
    ("sacrae ammonitioni", "ammonitione"): dict(emmerich="ammonitioni", notes=["4.12"], status="not named"),
    ("quoscunque", "quoscumque"): None, ("coniunx", "coniux"): None, ("atque", "adque"): None,
    ("unanimiter", "unianimiter"): None, ("infreneticus", "infreniticus"): None,
    ("Wirciburgensium", "uuirziburchgensium"): None,
    ("mihi fuerant", "fuerunt"): dict(notes=["6.32"], status="not named"),
    ("ipsorum putredine", "eorum putridine"): dict(emmerich="ipsorum", vienna="eorum", notes=["8.7"], status="not named"),
    ("illis,", "ipsis"): dict(notes=["8.30"], status="reported"),
    ("Factum", "Factumque"): dict(emmerich="Factum est quoque", vienna="Factumque est", notes=["9.9"], status="not named"),
    ("quoque", ""): None,
    ("sui", "suo"): dict(notes=["9.27"], status="reported"),
    ("Hetanum", "Hetanam"): dict(notes=["9.28"], status="not named"),
}

# What he gives for V, and what stands on the page of the codex.
NOT_ON_THE_PARCHMENT = [
    dict(note="3.2", says="scottorum", codex="scottica", where="f. 107v, l. 4"),
    dict(note="4.3", says="atque arnuuale", codex="& arnuuuale", where="f. 108r, l. 2"),
    dict(note="4.27", says="adque (terrae)", codex="et terrae", where="f. 108r, l. 15"),
    dict(note="7.5", says="ieiuniis et orationibus unanimiter", codex="ieiuniis et orationib(us) leti", where="f. 109v, l. 17"),
    dict(note="9.18", says="ergo viderant, without cum", codex="ergo cum uiderant", where="f. 111v, l. 5"),
    dict(note="9.25", says="finiret", codex="finiebat", where="f. 111v, l. 13"),
]

def main():
    pages, notes = printed()
    P = [(w, pg) for pg in pages for w in pages[pg]]
    start = {}; n = 0
    for pg in pages: start[pg] = n; n += len(pages[pg])
    at = sorted((start[pg] + k, pg, no) for (pg, no), k in notes.items())      # index just after the noted word
    V = vienna()
    a, b = [spelled(w) for w, _ in P], [spelled(w) for w, _ in V]
    raw = [list(o) for o in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if o[0] != "equal"]
    ops = []
    for o in raw:                                   # a word taken out here and put in close by has moved
        if "".join(a[o[1]:o[2]]) == "".join(b[o[3]:o[4]]): continue
        if ops:
            q = ops[-1]
            if o[1] - q[2] <= 7 and Counter(a[q[1]:o[2]]) == Counter(b[q[3]:o[4]]):
                q[2], q[4], q[0] = o[2], o[4], "order"; continue
        ops.append(o)
    variants = json.loads((HERE / "data/variants.json").read_text(encoding="utf-8"))
    rows = []
    for tag, i1, i2, j1, j2 in ops:
        near = [(pg, no) for k, pg, no in at if i1 <= k <= max(i2, i1 + 1) + (1 if tag != "order" else 0)]
        v = " ".join(w for w, _ in V[j1:j2])
        got = [x for x in variants if (x["page_printed"], x["lemma_no"]) in near and "V" in x["witnesses"]]
        named = [x for x in variants if (x["page_printed"], x["lemma_no"]) in near and spelled("".join(x["reading"].split())) == spelled("".join(v.split()))]
        if v.lower() in SLIPS or tag == "insert" and j1 and b[j1:j2] == b[j1 - (j2 - j1):j1]: kind = "slip"
        elif tag == "order": kind = "order"
        elif tag == "delete": kind = "omission"
        elif tag == "insert": kind = "addition"
        else: kind = "wording"
        fix = BY_EYE.get((" ".join(w for w, _ in P[i1:i2]), v), BY_EYE.get((" ".join(w for w, _ in P[i1:i2]).rstrip(",.;"), v), {}))
        if fix is None: continue
        rows.append(dict(page=P[min(i1, len(P) - 1)][1], emmerich=" ".join(w for w, _ in P[i1:i2]), vienna=v,
                         after=" ".join(w for w, _ in P[max(0, i1 - 3):i1]), where=V[min(j1, len(V) - 1)][1], kind=kind,
                         notes=[f"{pg}.{no}" for pg, no in near],
                         status="reported" if got else "not named" if near else "no note") | fix)
    return rows

if __name__ == "__main__":
    rows = main()
    for r in rows:
        r["emmerich"] = r["emmerich"].strip(",.;:"); r["vienna"] = r["vienna"].lower()
    real = [r for r in rows if r["kind"] != "slip"]
    count = Counter(r["status"] for r in real)
    out = dict(note="Every place where Vienna, ONB Cod. 552 differs from Emmerich's printed text in more than spelling, "
                    "and whether his notes say so. Generated by silences.py.",
               summary=dict(places=len(real), **{k.replace(" ", "_"): count[k] for k in ("reported", "not named", "no note")},
                            slips=len(rows) - len(real), given_for_V_but_not_on_the_parchment=len(NOT_ON_THE_PARCHMENT)),
               places=rows, not_on_the_parchment=NOT_ON_THE_PARCHMENT)
    (HERE / "data/vienna-silences.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(out["summary"])
