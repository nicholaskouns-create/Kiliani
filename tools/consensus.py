#!/usr/bin/env python3
"""consensus.py - the agreement operator of the Passio minor witnesses, with an exact certificate.

At every place where Emmerich's notes record a substantive difference (another word,
words left out or added, another order), the seven witnesses fall into groups: the
manuscripts that share a reading. Spelling, second hands and his remarks are left out.

Each place i gives an averaging projector P_i on the seven witnesses: it replaces a
witness's value by the mean over the witnesses that read with it. P_i is symmetric
and idempotent. The agreement operator is their mean,

    S = (1/n) * sum_i P_i,

symmetric, positive semidefinite, with eigenvalues in [0, 1]. A vector is fixed by S
exactly when it is constant on every group at every place, so the consensus space is

    E = projector onto ker(I - S),   K = I - S.

Iterating S averages the disagreement away: S^m -> E, and because S is symmetric,
||S^m - E|| = lambda_2^m exactly, where lambda_2 is the largest eigenvalue below 1.
lambda_2 is a property of the tradition: how strongly one grouping of the witnesses
recurs from place to place. Its eigenvector is that grouping.

Certificate, in exact rational arithmetic (proved, not computed in floats):

    E + K Q = I,   K E = 0,   Q E = 0,   K Q = Q K,

with Q = (K + E)^-1 - E. Then every v with Kv = 0 satisfies v = Ev + QKv = Ev, so
ker K lies in im E; and KE = 0 gives im E in ker K. Hence im E = ker K, exactly.

Depth of a reading: for the set of witnesses that carry it, take its indicator
vector x, remove the consensus part, y = x - Ex, and set depth = y'Sy / y'y in [0, 1].
A reading whose grouping recurs across the text has high depth; one that splits the
witnesses in a way nothing else repeats has low depth.

Two operators are built, because Emmerich's silence about a manuscript is not
agreement (silences.py):

    A  Emmerich's convention: a witness he does not name reads his printed text.  ASSUMED.
    B  the same, with Vienna (V) taken from the parchment wherever it has been read:
       V is moved to its actual reading at the 'not named' places, given its own
       group at the substantive 'no note' places, and returned to the printed text
       where he gives V a reading the parchment does not show. Slips of the pen are
       left out. For the other six witnesses silence is still ASSUMED to be agreement.

    python3 -I tools/consensus.py          # writes docs/data/consensus.json
    python3 -I tools/consensus.py --check  # change nothing; exit 1 if the file is stale
"""
from __future__ import annotations
import json, re, sys, unicodedata
from fractions import Fraction
from pathlib import Path
import numpy as np
import sympy as sp

R = Path(__file__).resolve().parent.parent
VAR = R / "texts/passio-minor/collation/data/variants.json"
SIL = R / "texts/passio-minor/collation/data/vienna-silences.json"
OUT = R / "docs/data/consensus.json"
WIT = ["Sg", "V", "M1", "M2", "Ad", "W", "P"]
NAME = {"Sg": "St Gallen 566", "V": "Vienna 552", "M1": "Clm 4585", "M2": "Clm 4332", "Ad": "Admont 412", "W": "Würzburg M.p.th.f. 64", "P": "Pommersfelden 2896"}
KINDS = {"wording", "omission", "order"}


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    s = re.sub(r"deest|[^a-z ]", " ", s).replace("v", "u").replace("ae", "e").replace("j", "i")
    return " ".join(s.split())


def places_A() -> dict[str, list[tuple[str, frozenset]]]:
    """note id -> [(reading, witnesses)], substantive readings only, each witness once."""
    out: dict[str, list] = {}
    for v in json.loads(VAR.read_text(encoding="utf-8")):
        if not v["parsed"] or v["kind"] not in KINDS or not v["witnesses"]: continue
        key = f'{v["page_printed"]}.{v["lemma_no"]}'
        have = {w for _, ws in out.get(key, []) for w in ws}
        ws = frozenset(w for w in v["witnesses"] if w in WIT and w not in have)
        if ws: out.setdefault(key, []).append((v["reading"], ws))
    return out


def places_B(A):
    B = {k: list(v) for k, v in A.items()}
    S = json.loads(SIL.read_text(encoding="utf-8"))
    log = []
    def drop_v(k):
        B[k] = [(r, ws - {"V"}) for r, ws in B[k] if ws - {"V"}]
    for x in S["not_on_the_parchment"]:
        k = x["note"]
        if k in B and any("V" in ws for _, ws in B[k]):
            drop_v(k); log.append(f"{k}: V returned to the printed text (the parchment has {x['codex']})")
    extra = 0
    for p in S["places"]:
        if p["kind"] == "slip" or p["status"] == "reported": continue
        if p["status"] == "no note":
            extra += 1; B[f"V+{extra}"] = [(p["vienna"] or f'without {p["emmerich"]}', frozenset({"V"}))]
            log.append(f'{p["where"]}: new place, V alone ({p["vienna"] or "omits " + p["emmerich"]})'); continue
        k = next((n for n in p["notes"] if n in B), None)
        if k is None:
            extra += 1; B[f"V+{extra}"] = [(p["vienna"], frozenset({"V"}))]; log.append(f'{p["where"]}: V alone'); continue
        drop_v(k)
        tgt = norm(p["vienna"])
        hit = None
        for i, (r, ws) in enumerate(B[k]):
            nr = norm(r)
            if (tgt and nr == tgt) or (not tgt and p["kind"] == "omission" and norm(p["emmerich"]) in nr):
                hit = i; break
        if hit is None: B[k].append((p["vienna"] or f'without {p["emmerich"]}', frozenset({"V"}))); log.append(f'{k}: V given its own group ({p["vienna"]})')
        else: B[k][hit] = (B[k][hit][0], B[k][hit][1] | {"V"}); log.append(f'{k}: V joins {sorted(B[k][hit][1])} in {B[k][hit][0]}')
    return B, log


def projector(groups):
    """Exact averaging projector for one place. Unnamed witnesses form the printed-text group."""
    named = set().union(*[ws for _, ws in groups]) if groups else set()
    parts = [ws for _, ws in groups] + ([frozenset(set(WIT) - named)] if set(WIT) - named else [])
    n = len(WIT); M = [[Fraction(0)] * n for _ in range(n)]
    for g in parts:
        ix = [WIT.index(w) for w in g]
        for a in ix:
            for b in ix: M[a][b] = Fraction(1, len(ix))
    return M, parts


def analyse(places):
    n = len(WIT); S = [[Fraction(0)] * n for _ in range(n)]; groups = {}
    for k, g in places.items():
        M, parts = projector(g); groups[k] = (g, parts)
        for a in range(n):
            for b in range(n): S[a][b] += M[a][b] / len(places)
    Ss = sp.Matrix(n, n, lambda a, b: sp.Rational(S[a][b].numerator, S[a][b].denominator))
    I = sp.eye(n); K = I - Ss
    ker = K.nullspace()
    Bk = sp.Matrix.hstack(*ker)
    E = Bk * (Bk.T * Bk).inv() * Bk.T
    Q = (K + E).inv() - E
    cert = {
        "E + KQ = I": (E + K * Q - I).is_zero_matrix,
        "KE = 0": (K * E).is_zero_matrix,
        "QE = 0": (Q * E).is_zero_matrix,
        "KQ = QK": (K * Q - Q * K).is_zero_matrix,
        "E^2 = E, E' = E": ((E * E - E).is_zero_matrix and (E - E.T).is_zero_matrix),
        "S' = S": (Ss - Ss.T).is_zero_matrix,
    }
    D = sp.ilcm(*[sp.fraction(x)[1] for x in list(Ss) + list(Q) + list(E)])
    Sf = np.array(Ss.evalf(30).tolist(), dtype=float); Ef = np.array(E.evalf(30).tolist(), dtype=float)
    lam, vec = np.linalg.eigh(Sf); order = np.argsort(-lam); lam, vec = lam[order], vec[:, order]
    l2 = float(lam[len(ker)])
    res = []
    P = np.eye(n)
    for m in range(1, 21):
        P = P @ Sf; r = float(np.linalg.norm(P - Ef, 2)); res.append([m, r, l2 ** m, abs(r - l2 ** m)])
    reads = []
    for k, (g, parts) in groups.items():
        for r, ws in g:
            x = np.array([1.0 if w in ws else 0.0 for w in WIT]); y = x - Ef @ x
            if y @ y < 1e-12: continue
            reads.append({"place": k, "reading": r, "witnesses": [w for w in WIT if w in ws], "depth": round(float(y @ Sf @ y / (y @ y)), 4)})
    reads.sort(key=lambda d: -d["depth"])
    x = sp.symbols("x"); cp = sp.factor_list(Ss.charpoly(x).as_expr())
    facs = [(str(f), int(e), int(sp.degree(f, x))) for f, e in cp[1]]
    l2deg = next(d for f, e, d in facs if any(abs(complex(r) - l2) < 1e-9 for r in sp.Poly(sp.sympify(f), x).nroots(n=30)))
    axes = []
    for j in range(len(ker), min(len(ker) + 3, n)):
        v = vec[:, j]; v = v * (1 if v[np.argmax(np.abs(v))] > 0 else -1)
        axes.append({"eigenvalue": round(float(lam[j]), 6), "loadings": {w: round(float(v[i]), 4) for i, w in enumerate(WIT)}})
    return {
        "places": len(places),
        "consensus_dimension": len(ker),
        "certificate": {k: bool(v) for k, v in cert.items()},
        "common_denominator": int(D),
        "S_exact": [[str(x) for x in Ss.row(a)] for a in range(n)],
        "eigenvalues": [round(float(x), 6) for x in lam],
        "lambda_2": round(l2, 6),
        "characteristic_polynomial_factors": facs,
        "lambda_2_degree": l2deg,
        "axes": axes,
        "residual": [[m, round(r, 10), round(p, 10), float(f"{d:.1e}")] for m, r, p, d in res],
        "deepest_single": [d for d in reads if len(d["witnesses"]) == 1][:6],
        "deepest_shared": [d for d in reads if len(d["witnesses"]) > 1][:12],
        "shallowest_shared": [d for d in reads if len(d["witnesses"]) > 1][-6:],
    }


def build():
    A = places_A(); B, log = places_B(A)
    return {
        "note": "Agreement operator of the seven Passio minor witnesses and its exact certificate. Generated by tools/consensus.py.",
        "witnesses": {w: NAME[w] for w in WIT},
        "status": {
            "certificate": "proved: identities checked in exact rational arithmetic",
            "eigenvalues, residual, grouping, depth": "computed in floating point from the exact matrix",
            "silence of the six other witnesses": "assumed to be agreement with Emmerich's printed text (shown false for V in 19 of 48 places)",
        },
        "A_emmerich": analyse(A),
        "B_vienna_from_parchment": analyse(B),
        "B_changes": log,
    }


if __name__ == "__main__":
    out = json.dumps(build(), ensure_ascii=False, indent=1) + "\n"
    if "--check" in sys.argv:
        ok = OUT.exists() and OUT.read_text(encoding="utf-8") == out
        print("consensus:", "current" if ok else "stale"); sys.exit(0 if ok else 1)
    OUT.write_text(out, encoding="utf-8"); print("wrote", OUT.relative_to(R))
