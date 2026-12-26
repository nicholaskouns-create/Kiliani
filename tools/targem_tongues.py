#!/usr/bin/env python3
"""targem_tongues.py - teaches Targem Sumerian, Akkadian and Syriac.

    python3 tools/targem_tongues.py {sux,akk,syc} DIR [DIR ...]

sux  DIR = cdli-gh/Semi-Supervised-NMT-for-Sumerian-English, and
     DIR = cdli-gh/ETCSL2conll: the Oxford corpus of Sumerian literature as deposited, its
     translations set sentence by sentence against the lines, and a gloss for every word
akk  DIR = gaigutherz/Akkademia: Oracc sentences beside their English, with its own division
     into training, checking and test sentences (G. Gutherz et al., PNAS Nexus 2023)
syc  DIR = ETCBC/syrnt, DIR = ETCBC/peshitta, DIR = scrollmapper/bible_databases
     (Young's Literal and American Standard, both public domain)

Words are aligned in both directions (eflomal) and joined into phrases of one to four, as in
targem.py. Whole texts are held back: some to choose the weights, others, touched once, to test.
Writes docs/data/tongues/<language>.json.gz and docs/data/tongues/results.json.
"""
import collections, csv, glob, gzip, html, json, math, random, re, subprocess, sys, tempfile, unicodedata, itertools
from pathlib import Path
R = Path(__file__).resolve().parent.parent; TMP = Path(tempfile.mkdtemp()); OUT = R / "docs/data/tongues"
csv.field_size_limit(10**9)
fold = lambda s: unicodedata.normalize("NFKD", s.replace("ʾ", "").replace("ʿ", "").replace("ı", "i").replace("“", '"').replace("”", '"').replace("’", "'")).encode("ascii", "ignore").decode()
english = lambda s: re.findall(r"\d+(?:[.,/]\d+)*|[a-z]+(?:['-][a-z]+)*|\.\.\.|[.,;:?!]", fold(html.unescape(s)).lower())


def node(lang, sentences):
    """The same word splitting the page uses."""
    j = subprocess.run(["node", "-e", """const X=require(process.argv[1]),L=X.tongue({lang:process.argv[2]});let d='';process.stdin.on('data',c=>d+=c).on('end',()=>console.log(JSON.stringify(JSON.parse(d).map(s=>L.words(s).map(L.skel).filter(Boolean)))))""",
                        str(R / "docs/assets/targem.js"), lang], input=json.dumps(sentences), capture_output=True, text=True, check=True); return json.loads(j.stdout)


def sux(dirs):
    d = dirs[0] / "dataset/original"; P = {}
    text = "\n".join(x[0] for x in csv.reader(open(d / "all_sum_parallel.csv", encoding="utf-8", errors="replace")) if x) + "\n" + open(d / "all_sum_parallel.csv", encoding="utf-8", errors="replace").read() + "\n" + (d / "sumerian_translated.atf").read_text(errors="replace")
    here = line = comp = None
    for l in text.splitlines():
        l = l.strip().strip('"')
        if m := re.match(r"&([PQ]\d+)", l): here, comp, line = m[1], None, None
        elif m := re.match(r">>\s*(Q\d+)", l): comp = m[1]
        elif m := re.match(r"[\w'.]+\.\s+(.*)", l): line = m[1]
        elif (m := re.match(r"#tr\.en:\s*(.+)", l)) and line and (comp or here):
            s = re.sub(r"\(\$.*?\$\)", " ", line).replace(",", "")
            e = re.sub(r"\bxxx+\b", " ... ", m[1]).strip()
            if e and s: P.setdefault((s, e), comp or here)
            line = None
    ids = sorted(set(P.values())); random.Random(47).shuffle(ids)
    lit = [i for i in ids if i[0] == "Q"]; adm = [i for i in ids if i[0] == "P"]
    test = set(lit[:len(lit)//12] + adm[:len(adm)//12]); dev = set(lit[len(lit)//12:len(lit)//8] + adm[len(adm)//12:len(adm)//8])
    rows = [("test" if i in test else "dev" if i in dev else "train", s, e, "literature" if i[0] == "Q" else "tablets") for (s, e), i in P.items()]
    # ETCSL: a composition held back in one source is held back in the other
    e2 = dirs[1]; Q = {}
    for x in csv.DictReader(open(e2 / "out/crosswalk.csv")):
        for q in re.findall(r"Q\d+", x["composite_nos"] or ""): Q.setdefault(x["etcsl_key"], q)
    files = {re.sub(r"^c\.|\.atf$", "", f.name): f for f in sorted((e2 / "out_notebook/atf_etcsl").glob("*.atf"))}
    side = {k: "test" if Q.get(k) in test else "dev" if Q.get(k) in dev else "train" for k in files}
    free = [k for k in files if Q.get(k) not in set(ids)]; random.Random(47).shuffle(free)
    for i, k in enumerate(free): side[k] = "test" if i % 12 == 0 else "dev" if i % 24 == 1 else "train"
    if "--no-etcsl-english" not in sys.argv:
        for k, f in files.items():
            here = []
            for l in f.read_text().splitlines():
                if m := re.match(r"[\w'.]+\.\s+(.*)", l): here.append(m[1])
                elif (m := re.match(r"#tr\.en:\s*(.+)", l)) and here:
                    rows.append((side[k], " ".join(here), m[1].replace("……", " ... "), "Oxford literature")); here = []
    elif "--no-etcsl-english" in sys.argv:
        for k, f in files.items():
            if side[k] != "test": continue
            here = []
            for l in f.read_text().splitlines():
                if m := re.match(r"[\w'.]+\.\s+(.*)", l): here.append(m[1])
                elif (m := re.match(r"#tr\.en:\s*(.+)", l)) and here: rows.append(("test", " ".join(here), m[1].replace("……", " ... "), "Oxford literature")); here = []
    print("ETCSL compositions", collections.Counter(side.values()))
    gl = collections.Counter()
    for f in sorted((e2 / "data/ota/extracted/etcsl/transliterations").glob("*.xml")):
        if side.get(f.name[2:-4], "train") != "train": continue
        for w in re.findall(r"<w ([^>]*)>", f.read_text(errors="replace")):
            a = dict(re.findall(r'(\w+)="([^"]*)"', w)); g = re.sub(r"^to (be )?", "", a.get("label", ""))
            if a.get("form") and g and "X" not in a["form"]:
                s = re.sub(r"&([a-z]);", r"\1", html.unescape(a["form"].replace("&c;", "š").replace("&g;", "g").replace("&s;", "s").replace("&aleph;", "").replace("&hr;", ""))).replace("c", "š").replace("j", "g")
                gl[s, g] += 1
    rows += [("train", s, g, "gloss") for (s, g), n in gl.items() for _ in range(min(3, n))]
    return rows


def akk(dirs):
    d = dirs[0] / "NMT_input"; r = []
    for n, k in (("train", "train"), ("valid", "dev"), ("test", "test")):
        r += [(k, a, b, "Oracc") for a, b in zip(open(d / f"{n}.tr"), open(d / f"{n}.en"))]
    seen = {a.strip() for k, a, b, _ in r if k == "train"}
    return [x for x in r if x[0] == "train" or x[1].strip() not in seen]


NAMES = {"Song_of_Songs": "Song of Solomon", "Nehemia": "Nehemiah", "Revelation": "Revelation of John"}
def syc(dirs):
    B = {}
    for v in ("YLT", "ASV"):
        for b, c, n, t in csv.reader(subprocess.run(["git", "-C", dirs[2], "show", f"HEAD:formats/csv/{v}.csv"], capture_output=True, text=True, check=True).stdout.splitlines()):
            B.setdefault((b, c, n), []).append(t)
    books = {b for b, _, _ in B}; rows = []; lost = []
    for f in sorted(glob.glob(str(dirs[0] / "plain/0.1/*.txt")) + glob.glob(str(dirs[1] / "plain/0.2/*.txt"))):
        n = Path(f).stem; m = re.match(r"(.*)_(\d)$", n) or re.match(r"(\d)_(.*)$", n)
        b = NAMES.get(n, n.replace("_", " "))
        if m: q, x = (m[2], m[1]) if m[2].isdigit() else (m[1], m[2]); b = next((z for z in books if z in (f"{'I'*int(q)} {x}", f"{q} {x}")), b)
        if b not in books: lost.append(n); continue
        c, cur, V = "1", None, {}
        for l in open(f, encoding="utf-8"):
            l = l.strip()
            if m := re.match(r"(?:Chapter|\w[\w ]*?)\s+(\d+)$", l): c, cur = m[1], None
            elif m := re.match(r"(\d+)\s+(.*)", l): cur = (c, m[1]); V[cur] = m[2]
            elif cur and l: V[cur] += " " + l
        k = "test" if b in ("Jonah", "Amos", "John") else "dev" if b in ("Ruth", "Philippians", "Haggai", "Hosea", "Romans", "Joshua") else "train"
        rows += [(k, s, "\t".join(B[b, c, n]) if k != "train" else e, b) for (c, n), s in V.items() if (b, c, n) in B for e in (B[b, c, n] if k == "train" else [""])]
    print("no English counterpart:", lost); return rows


def table(lang, pairs, low):
    a, b = TMP / "s", TMP / "t"
    a.write_text("\n".join(" ".join(s) for s, _ in pairs) + "\n"); b.write_text("\n".join(" ".join(t) for _, t in pairs) + "\n")
    subprocess.run(["eflomal-align", "-s", a, "-t", b, "-f", TMP / "f", "-r", TMP / "r", "-m", "3"], check=True, stderr=subprocess.DEVNULL)
    ph = collections.defaultdict(collections.Counter); ec = collections.Counter(); bi = collections.Counter(); un = collections.Counter()
    for (s, t), x, y in zip(pairs, open(TMP / "f"), open(TMP / "r")):
        P = lambda l: {tuple(map(int, z.split("-"))) for z in l.split()}; F, Q = P(x), P(y); A = F & Q; U = F | Q; ch = True
        while ch:
            ch = False
            for i, j in sorted(A):
                for d in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (-1, 1), (1, -1)):
                    k = (i + d[0], j + d[1])
                    if k in U and k not in A and (not any(z[0] == k[0] for z in A) or not any(z[1] == k[1] for z in A)): A.add(k); ch = True
        S = collections.defaultdict(list); T = collections.defaultdict(list)
        for i, j in A: S[i].append(j); T[j].append(i)
        for i in range(len(s)):
            lo, hi = 9**9, -1
            for k in range(i, min(len(s), i + 4)):
                if S[k]: lo = min(lo, *S[k]); hi = max(hi, *S[k])
                if hi < 0 or hi - lo >= 8 or any(not i <= z <= k for j in range(lo, hi + 1) for z in T[j]): continue
                f = " ".join(s[i:k+1]); l = lo
                while l >= 0 and lo - l <= 1:
                    h = hi
                    while h < len(t) and h - hi <= 2 and h - l < 9:
                        e = " ".join(t[l:h+1]); v = 1 / (1 + lo - l + h - hi); ph[f][e] += v; ec[e] += v; h += 1
                        if h < len(t) and T[h]: break
                    l -= 1
                    if l >= 0 and T[l]: break
        if len(t) > 1 or lang == "akk":
            w = ["<s>"] + t + ["</s>"]; bi.update(zip(w, w[1:])); un.update(w)
    out = {}
    for f, c in ph.items():
        tot = sum(c.values()); n = f.count(" ") + 1
        if n > 1 and tot < low: continue
        L = sorted(((round(math.log(v / (tot + .4)), 2), round(math.log(v / (ec[e] + .4)), 2), e) for e, v in c.items() if tot <= 4 or v >= 1.01), key=lambda x: -(x[0] + .5 * x[1]))[:6 if n == 1 else 2]
        if L: out[f] = [[e, p, q] for p, q, e in L]
    lm = {}
    for (x, y), v in bi.items():
        if v >= 2: lm.setdefault(x, {})[y] = round(math.log(v / un[x]), 2)
    N = sum(un.values()); return dict(lang=lang, phrases=out, uni={w: round(math.log(v / N), 2) for w, v in un.items() if v >= 2}, bi=lm)


def draft(T, sentences, weights):
    p = TMP / "T.json"; p.write_text(json.dumps(T, ensure_ascii=False))
    j = subprocess.run(["node", "-e", """const X=require(process.argv[1]),T=JSON.parse(require('fs').readFileSync(process.argv[2]));let d='';process.stdin.on('data',c=>d+=c).on('end',()=>{const q=JSON.parse(d);console.log(JSON.stringify(q.w.map(w=>q.s.map(s=>{const P=X.translate(T,s,{...X.W,...w});return [P.map(p=>p.english).join(' ').replace(/[‹›]/g,''),P.filter(p=>p.how==='unknown').length,P.reduce((a,p)=>a+p.words.length,0)]}))))})""",
                        str(R / "docs/assets/targem.js"), str(p)], input=json.dumps({"s": sentences, "w": weights}), capture_output=True, text=True, check=True); return json.loads(j.stdout)


def score(H, refs):
    import sacrebleu
    k = max(map(len, refs)); refs = [[r[min(i, len(r)-1)] for r in refs] for i in range(k)]
    return round(sacrebleu.corpus_bleu(H, refs, tokenize="none", force=True).score, 1), round(sacrebleu.corpus_chrf(H, refs).score, 1)


def main():
    lang = sys.argv[1]; args = [Path(x) for x in sys.argv[2:] if x[0] != "-"]; rows = {"sux": sux, "akk": akk, "syc": syc}[lang](args)
    src = node(lang, [r[1] for r in rows]); D = collections.defaultdict(list)
    for (k, s, e, g), w in zip(rows, src):
        t = [english(x) for x in e.split("\t")]
        if w and t[0] and (k != "train" or (len(w) <= 90 and len(t[0]) <= 140)): D[k].append((s, w, t, g))
    print({k: len(v) for k, v in D.items()})
    train = [(w, t[0]) for _, w, t, _ in D["train"]]; OUT.mkdir(parents=True, exist_ok=True); T = table(lang, train, 3 if lang == "syc" else 2)
    R1 = lambda X: [[" ".join(t) for t in x[2]] for x in X]
    random.Random(5).shuffle(D["dev"]); dev = D["dev"][:min(900, len(D["dev"]) // 2)]
    (OUT / f"{lang}-practice.json.gz").write_bytes(gzip.compress(json.dumps(dict(check=[[" ".join(x[0].split()), [" ".join(t) for t in x[2]]] for x in dev], practice=[[" ".join(x[0].split()), [" ".join(t) for t in x[2]]] for x in D["dev"][len(dev):]]), ensure_ascii=False, separators=(",", ":")).encode(), 9, mtime=0))
    (TMP.parent / f"targem-test-{lang}.json").write_text(json.dumps([[" ".join(x[0].split()), [" ".join(t) for t in x[2]], x[3]] for x in D["test"]], ensure_ascii=False)); grid = [dict(lm=a, word=b, back=c, phrase=d) for a, b, c, d in itertools.product((.15, .25, .4), (1.1, 1.6, 2.1), (.25, .5, 1), (-1, -.3))]
    best = max(((score([h[0] for h in H], R1(dev))[0], i) for i, H in enumerate(draft(T, [x[0] for x in dev], grid)))); T["weights"] = grid[best[1]]; print("dev", best[0], T["weights"])
    test = D["test"]; H = draft(T, [x[0] for x in test], [T["weights"]])[0]; bleu, chrf = score([h[0] for h in H], R1(test))
    groups = {}
    for g in sorted({x[3] for x in test}):
        ix = [i for i, x in enumerate(test) if x[3] == g]; q = score([H[i][0] for i in ix], [R1(test)[i] for i in ix]); groups[g] = dict(passages=len(ix), bleu=q[0], chrf=q[1])
    from difflib import SequenceMatcher
    res = dict(train=len(train), checked=len(D["dev"]), tested=len(test), bleu=bleu, chrf=chrf, dev_bleu=best[0], unknown=round(100 * sum(h[1] for h in H) / sum(h[2] for h in H), 1), phrases=len(T["phrases"]), groups=groups, weights=T["weights"])
    pick = random.Random(12).sample([i for i in range(len(test)) if 5 <= len(test[i][1]) <= 16], 8)
    res["samples"] = [dict(source=re.sub(r"\s+", " ", test[i][0]).strip(), draft=H[i][0], published=R1(test)[i][0]) for i in pick]
    OUT.mkdir(parents=True, exist_ok=True); z = gzip.compress(json.dumps(T, ensure_ascii=False, separators=(",", ":")).encode(), 9, mtime=0); (OUT / f"{lang}.json.gz").write_bytes(z); res["bytes"] = len(z)
    f = OUT / "results.json"; A = json.loads(f.read_text()) if f.exists() else {}; A[lang] = res; f.write_text(json.dumps(A, ensure_ascii=False, indent=1) + "\n"); print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__": main()
