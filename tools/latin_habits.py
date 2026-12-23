#!/usr/bin/env python3
"""latin_habits.py - spelling habits of dated Latin manuscripts, read backward to a date.

Forward, one asks how a scribe of a given century would spell a word. Backward, one
asks which century best explains the spelling on the page: P(date | spelling). This is
the time-reversed reading, done with counts.

1. Each word written out in full is matched to its classical spelling, and thirteen
   habits are counted: e for ae, ci for ti, michi and nichil, mpn, d for t, y, f for ph,
   h lost or added, single for double letters, ae set where e belongs, and so on.
2. For every date from 775 to 1550 the rate of each habit is smoothed from the dated
   manuscripts around it.
3. A manuscript's own counts are then scored against every date.

Tested by hiding each dated manuscript in turn and dating it from the others.

    python3 tools/latin_habits.py --collect DIR   # recount from clones of the open corpora
    python3 tools/latin_habits.py                 # model and test, from the stored counts

DIR holds clones of rescribe/carolineminuscule-groundtruth, HTR-United/CREMMA-Medieval-LAT,
HTRomance-Project/medieval-latin, HTR-School-Vienna/2024--carolingian-latin,
HTR-School-Vienna/2024--late-medieval-latin and UniversalDependencies/UD_Latin-PROIEL
(Caesar, Cicero, Palladius and the Vulgate: the classical spellings).
Writes docs/data/latin-habits.json. Only counts are stored, no transcriptions.
"""
import collections, csv, glob, html, json, math, re, sys, unicodedata
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs/data/latin-habits.json"

# ------------------------------------------------------------------ the habits
def base(w): return w.lower().replace('v','u').replace('j','i').replace('æ','ae').replace('œ','oe')
def sk(w):
    w=base(w).replace('ę','e').replace('ae','e').replace('oe','e').replace('y','i').replace('ph','f').replace('ch','h').replace('h','').replace('k','c')
    w=re.sub(r'ti(?=[aeou])','ci',w).replace('mpn','mn').replace('mpt','mt').replace('mps','ms')
    w=re.sub(r'^(ad|ab|ob|sub|in|con|im|com)(?=[bcdfglmnpqrst])',lambda m:m[0][0] if m[0][0]!='c' else 'co',w) if len(w)>5 else w
    w=re.sub(r'(.)\1+',r'\1',w); return re.sub('d$','t',w)
def lexicon(files):
    c=collections.defaultdict(collections.Counter)
    for f in files:
        for l in open(f,encoding='utf8'):
            p=l.split('\t')
            if len(p)>3 and p[0].isdigit() and re.fullmatch('[A-Za-z]{3,}',p[1]): c[sk(p[1])][base(p[1])]+=1
    return {k:v for k,v in c.items()}
FE=['ae_e','ti_ci','nichil','mpn','assim','fin_dt','i_y','ph_f','h_lost','h_added','double','p_b_mt','e_ae']
def tags(w,LEX):
    """-> list of (feature, value 0/1): 1 = departs from the classical spelling"""
    b=base(w); k=sk(w); C=LEX.get(k)
    if not C: return []
    # classical forms of this skeleton; use a feature only where they all agree
    forms=[f for f,n in C.items() if n>=max(1,.15*sum(C.values()))]
    r=[]
    def f1(name,old,new):
        has=[bool(re.search(old,f)) for f in forms]
        if all(has):
            r.append((name,int(not re.search(old,b.replace('ę','ae') if name=='ae_e' else b) and bool(re.search(new,b)))))
    f1('ae_e','ae|oe','e')
    if all('ae' not in f and 'oe' not in f and 'e' in f for f in forms): r.append(('e_ae',int('ae' in b or 'oe' in b or 'ę' in b)))
    f1('ti_ci',r'ti(?=[aeou])',r'ci(?=[aeou])')
    if b in('mihi','michi','nihil','nichil'): r.append(('nichil',int('ch' in b)))
    f1('mpn',r'(?<!p)mn','mpn')
    if all(re.search('d$',f) for f in forms): r.append(('fin_dt',int(b[-1]=='t')))
    if all(re.search('t$',f) for f in forms) and k in('capt','aput','et','at','aut','inquit','caput','quot','tot'): r.append(('fin_dt',int(b[-1]=='d')))
    if all('y' not in f for f in forms) and 'i' in b+'' or 'y' in b:
        if all('y' not in f for f in forms) and any('i' in f for f in forms): r.append(('i_y',int('y' in b)))
    f1('ph_f','ph','f')
    if all('h' in f and 'ph' not in f and 'ch' not in f and 'th' not in f for f in forms) and b not in('mihi','michi','nihil','nichil'): r.append(('h_lost',int('h' not in b)))
    if all('h' not in f for f in forms): r.append(('h_added',int('h' in b)))
    if all(re.search(r'([bcdfglmnprst])\1',f) for f in forms): r.append(('double',int(not re.search(r'([bcdfglmnprst])\1',b))))
    f1('p_b_mt','mpt|mps|umt|ums','mt|ms|mpt')
    if re.match('(ad|in|con|im|com|a[cfglpst]|i[lr]|co[lr])',b) and len(b)>5:
        un=re.match(r'(ad[cfglpqst]|in[pbmlr]|con[pbmlr])',b); a=re.match(r'(ac[cq]|aff|agg|all|app|ass|att|im[pbm]|ill|irr|com[pbm]|coll|corr)',b)
        if un or a: r.append(('assim',int(bool(un))))
    return r

# ------------------------------------------------------------------ the dated manuscripts
B=''; out={}
def alto(fs):
    L=[]
    for f in sorted(fs):
        t=open(f,encoding='utf8',errors='ignore').read()
        for tl in re.findall(r'<TextLine.*?</TextLine>',t,re.S):
            s=' '.join(re.findall(r'CONTENT="([^"]*)"',tl))
            if not s:
                m=re.findall(r'<Unicode>(.*?)</Unicode>',tl,re.S); s=m[-1] if m else ''
            L.append(html.unescape(s))
    return L
MARK=set("*:;'’⁊&ꝑꝓꝗꝙꝰꝯꝝꝵ÷ł")
def words(lines):
    """whole words written out in full: anything carrying an abbreviation sign is left out"""
    toks=[];carry=''
    for l in lines:
        l=unicodedata.normalize('NFC',l.replace('ſ','s').replace('ꝛ','r').replace('ɑ','a').replace('ꝺ','d').replace('ı','i').replace('ƺ','z').strip())
        ws=l.split()
        if carry and ws: ws[0]=carry+ws[0]
        carry=''
        if ws and ws[-1][-1:] in '-¬=⸗‐': carry=ws[-1][:-1]; ws=ws[:-1]
        toks+=ws
    r=[]
    for w in toks:
        w=re.sub(r"^[^\w]+|[.,!?·\"“”()\[\]¶/⁋|]+$",'',w).lower().replace('æ','ae').replace('œ','oe')
        if re.fullmatch(r'[a-zę]{3,}',w): r.append(w)
    return r
def add(i,lo,hi,place,xy,lines,kind,src,url=''):
    w=words(lines)
    if len(w)>=40: out[i]=dict(lo=lo,hi=hi,place=place,xy=xy,words=w,kind=kind,source=src,url=url)

def collect(folder):
    global B
    B = folder.rstrip("/") + "/"
    XY={'Regensburg':(49.01,12.10),'Salzburg':(47.80,13.04),'Freising':(48.40,11.75),'Benediktbeuern':(47.70,11.41),'Tegernsee':(47.71,11.76),'Prüll':(49.00,12.08),'Constance':(47.66,9.18),'Swabia':(48.4,10.0),'Bavaria':(48.6,12.0)}
    R={'bsb00046285':(800,825,'Regensburg'),'bsb00046500':(1000,1099,'Regensburg'),'bsb00046557':(1049,1075,'Regensburg'),'bsb00047183':(818,818,'Salzburg'),'bsb00050531':(1000,1099,None),'bsb00054504':(800,830,'Bavaria'),'bsb00065407':(900,900,'Constance'),'bsb00065409':(900,900,'Freising'),'bsb00065410':(900,900,'Swabia'),'bsb00065411':(790,800,'Freising'),'bsb00065763':(800,899,'Constance'),'bsb00071185':(800,899,'Benediktbeuern'),'bsb00071369':(790,810,'Freising'),'bsb00072162':(1100,1100,'Tegernsee'),'bsb00073147':(800,899,None),'bsb00095929':(1100,1100,'Regensburg'),'bsb00104168':(1100,1199,'Prüll')}
    for k,(a,b,p) in R.items():
        d=B+'carolineminuscule-groundtruth/'+k
        sm=re.search(r'Shelfmark: (.*)',open(d+'/metadata.txt').read())[1]
        add(sm.strip(),a,b,p,XY.get(p),[l for f in glob.glob(d+'/*.txt') if 'metadata' not in f for l in open(f,encoding='utf8')],'rescribe','Rescribe, Caroline Minuscule ground truth',f'https://www.digitale-sammlungen.de/view/{k}')
    OX={'Southern France':(43.6,2.5),'Padoue/Bologne':(44.95,11.6),'Wettingen':(47.46,8.32),'Naples/Florence':(42.3,12.7),'France':(48.0,2.5),'Montpellier/Italy':None,'Bohemia':(50.08,14.44),'Milan, Lombardy':(45.46,9.19),'San Gimignano':(43.47,11.04),'Brügge':(51.21,3.22),'Bavaria':(48.6,12.0),'Padoue':(45.41,11.88)}
    for r in csv.DictReader(open(B+'CREMMA-Medieval-LAT/data-registry.csv')):
        fs=[f for f in glob.glob(B+'CREMMA-Medieval-LAT/'+r['Folder']+'/*.xml') if 'METS' not in f]
        c=[f for f in fs if 'chocomufin' in f]; fs=c or fs
        if not fs: print('none',r['Folder']); continue
        p=r['Origin'] if r['Origin'] in OX else None
        add(re.sub('[†‡] *','',r['Shelfmark ID']),int(r['notBefore']),int(r['notAfter']),p,OX.get(p),alto(fs),'cremma','CREMMA Medii Aevi',r['Link'])
    rd=open(B+'medieval-latin/README.md').read()
    for m in re.finditer(r'^\| \[(.*?)\]\((.*?)\)\s*\| \[📁\]\((.*?)\)\s*\|.*?\|.*?\|\s*(\d+) \|',rd,re.M):
        c=int(m[4]); fs=glob.glob(B+'medieval-latin/'+m[3]+'/*.chocomufin.xml') or glob.glob(B+'medieval-latin/'+m[3]+'/*.xml')
        if fs and m[1] not in out: add(m[1],c*100-100,c*100-1,None,None,alto(fs),'htromance','HTRomance medieval Latin',m[2])
    t=open(B+'2024--carolingian-latin/ONB_940.xml').read()
    b=t[t.index('<text'):]; b=re.sub(r'<lb[^>]*break=.no.[^>]*/>','¬\n',b); b=re.sub(r'<lb[^>]*/>|</?p[^>]*>|</?ab[^>]*>','\n',b); b=html.unescape(re.sub(r'<choice>.*?<expan>(.*?)</expan>.*?</choice>',r'\1',b,flags=re.S)); b=re.sub('<[^>]*>','',b)
    add('ÖNB 940',800,821,'Salzburg',XY['Salzburg'],b.split('\n'),'onb','HTR Winter School, Vienna','https://manuscripta.at/hs_detail.php?ID=10262')
    for n in ('4135','4680'):
        add('ÖNB '+n,1400,1499,'Vienna',(48.21,16.37),alto(glob.glob(B+f'2024--late-medieval-latin/ONB_{n}/**/*.xml',recursive=True)),'onb','HTR Winter School, Vienna','https://github.com/HTR-School-Vienna/2024--late-medieval-latin')

    LEX = lexicon(glob.glob(B + "UD_Latin-PROIEL/*.conllu"))
    def count(ws):
        K, N = collections.Counter(), collections.Counter()
        for w in ws:
            for h, v in tags(w, LEX): N[h] += 1; K[h] += v
        return {h: [K[h], N[h]] for h in FE if N[h]}
    dated = [dict(id=i, lo=d["lo"], hi=d["hi"], place=d["place"], xy=d["xy"], words=len(d["words"]),
                  counts=count(d["words"]), source=d["source"], url=d["url"]) for i, d in out.items()]
    return sorted(dated, key=lambda d: (d["lo"] + d["hi"], d["id"])), {k: [n, len(ws), count(ws), dt] for k, (n, ws, dt) in kiliani().items()}

def kiliani():
    """The manuscripts of the two Passions read in full lines for this archive."""
    t = (ROOT / "texts/passio-minor/collation/vienna-552-transcription.md").read_text(encoding="utf-8")
    s = ""
    for l in t[t.index("\n## f. "):].splitlines():
        if re.match(r"^\d+ ", l):
            l = re.sub(r"\{[^}]*\}|〚[^〛]*〛", "", re.sub(r"^\d+ ", "", l)).rstrip()
            s += l[:-1] if l.endswith("=") else l + " "
    full = lambda x: re.findall(r"[a-zę]{3,}", x.lower().replace("æ", "ae"))
    M = json.loads((ROOT / "docs/data/maior-closing.json").read_text(encoding="utf-8"))
    out = {"V552": ("Vienna, Cod. 552", [w.lower() for w in s.replace("\\", "").replace("/", "").split() if re.fullmatch(r"[A-Za-zę]{3,}", w)], [825, 849])}
    out["V8565"] = ("Vatican, Vat. lat. 8565", full(" ".join(w.get("v", "") + " " + " ".join(a["w"] for a in w.get("add", [])) for w in M["words"])), [1050, 1150])
    for k, name, d in (("Br", "Brussels, KBR 9290", [1100, 1199]), ("Wi", "Windberg, Clm 22242", [1100, 1199]), ("Li", "Baumgartenberg, Linz Hs. 378", [1200, 1299])):
        out[k] = (name, full(M["more_manuscripts"][k]["text"]), d)
    return out

# ------------------------------------------------------------------ the model
G = np.arange(775, 1551, 5.)
BW, CAP, RHO = 60, 60, .15          # years of smoothing; words counted at most per habit; scribal unevenness
_lg = np.vectorize(math.lgamma)
def arr(c): return np.array([c.get(h, [0, 0])[0] for h in FE], float), np.array([c.get(h, [0, 0])[1] for h in FE], float)
def rates(rows):
    W = np.array([np.exp(-.5 * ((G - (r["lo"] + r["hi"]) / 2) / BW) ** 2) for r in rows])
    kn = [arr(r["counts"]) for r in rows]
    n = np.array([np.minimum(b, CAP) for a, b in kn]); k = np.array([a * np.minimum(b, CAP) / np.maximum(b, 1) for a, b in kn])
    p0 = (k.sum(0) + .5) / (n.sum(0) + 1)
    return (W.T @ k + 2 * p0) / (W.T @ n + 2)
def backward(counts, rows):
    P = rates(rows); k, n = arr(counts); s = np.minimum(n, CAP) / np.maximum(n, 1); k = k * s; n = np.minimum(n, CAP); L = np.zeros(len(G))
    for j in range(len(FE)):
        if n[j]:
            m = (1 - RHO) / RHO; a = P[:, j] * m; b = (1 - P[:, j]) * m
            L += _lg(k[j] + a) - _lg(a) + _lg(n[j] - k[j] + b) - _lg(b) - _lg(n[j] + a + b) + _lg(a + b)
    p = np.exp(L - L.max()); return p / p.sum()
def q(p, a): return int(G[min(np.searchsorted(p.cumsum(), a), len(G) - 1)])
def school(c):
    k, n = c.get("ae_e", [0, 0])
    if n < 5: return None
    return "ae kept" if k / n <= .2 else "e throughout" if k / n >= .8 else "mixed"

if __name__ == "__main__":
    if "--collect" in sys.argv:
        dated, ours = collect(sys.argv[sys.argv.index("--collect") + 1])
    else:
        old = json.loads(OUT.read_text(encoding="utf-8")); dated = old["dated"]
        ours = {k: [v["name"], v["words"], v["counts"], v["catalogue"]] for k, v in old["kiliani"].items()}
    gap = lambda x, d: max(d["lo"] - x, x - d["hi"], 0)
    miss, base, held = [], [], 0
    for d in dated:
        rest = [r for r in dated if r is not d]; p = backward(d["counts"], rest)
        miss.append(gap(q(p, .5), d)); base.append(gap(float(np.median([(r["lo"] + r["hi"]) / 2 for r in rest])), d))
        held += not (q(p, .9) < d["lo"] or q(p, .1) > d["hi"])
    j = FE.index("ae_e"); R = rates(dated)
    cent = []
    for a, b in ((790, 900), (901, 1000), (1001, 1100), (1101, 1200), (1201, 1300), (1301, 1400), (1401, 1500), (1501, 1600)):
        rows = [d for d in dated if a <= (d["lo"] + d["hi"]) / 2 <= b and d["counts"].get("ae_e", [0, 0])[1]]
        k = sum(min(1, 60 / d["counts"]["ae_e"][1]) * d["counts"]["ae_e"][0] for d in rows); n = sum(min(60, d["counts"]["ae_e"][1]) for d in rows)
        if n: cent.append(dict(years=[a, b], manuscripts=len(rows), e_for_ae=round(k / n, 2)))
    K = {}
    for key, (name, words, c, cat) in ours.items():
        p = backward(c, dated)
        K[key] = dict(name=name, words=words, catalogue=cat, counts=c, spelling=school(c), spelled_like=[q(p, .1), q(p, .5), q(p, .9)],
                      agrees=not (q(p, .9) < cat[0] or q(p, .1) > cat[1]))
    out = dict(note="Spelling habits of dated Latin manuscripts, and the date each Kiliani manuscript's spelling points to. Generated by tools/latin_habits.py; counts only.",
               habits=FE, test=dict(manuscripts=len(dated), median_miss_years=round(float(np.median(miss))), mean_miss_years=round(float(np.mean(miss))),
               guessing_the_middle_median=round(float(np.median(base))), guessing_the_middle_mean=round(float(np.mean(base))), range_80_held=round(held / len(dated), 2)),
               e_for_ae_by_date=[[int(g), round(float(r), 3)] for g, r in zip(G, R[:, j])][::5], centuries=cent, kiliani=K, dated=dated)
    OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")).replace('{"id"', '\n{"id"') + "\n", encoding="utf-8")
    print(out["test"]); print(cent)
    for k, v in K.items(): print(k, v["catalogue"], v["spelled_like"], v["spelling"], v["agrees"])
