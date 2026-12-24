#!/usr/bin/env python3
"""targem.py - teaches the Aramaic translator from the Talmud and its literal English.

The William Davidson English marks its literal words in bold. Those words are set beside the
Aramaic of the same passage, aligned word by word in both directions (eflomal, R. Ostling and
J. Tiedemann), and joined into phrases of one to four words. Each phrase keeps P(english |
aramaic) and P(aramaic | english). docs/assets/targem.js does the translating.
Gittin, Menachot, Yoma, Taanit and Sanhedrin are left out, to test it.

    pip install eflomal
    python3 tools/targem.py DIR     # DIR: Sefaria-Export-Archive, commit 3f10136, folder json

Text and translation: The William Davidson Talmud (Koren, Steinsaltz), Sefaria, CC BY-NC. The
table made from them, docs/data/talmud/targem.json.gz, carries the same licence.
"""
import collections, glob, gzip, html, json, math, re, subprocess, sys, tempfile, unicodedata
from pathlib import Path
R = Path(__file__).resolve().parent.parent; TMP = Path(tempfile.mkdtemp())
if len(sys.argv) < 2: sys.exit(__doc__)
D = sys.argv[1]; TEST = {"Gittin", "Menachot", "Yoma", "Taanit", "Sanhedrin"}; MIN, TOP = 4, 2; n = collections.Counter()
FIN = str.maketrans("ךםןףץ", "כמנפצ")
def clean(s):
    s = re.sub(r"<[^>]*>", " ", s); s = re.sub(r"[\u0591-\u05c7]", "", s.replace("\u05be", " "))
    return re.sub(r"\([^)]*\)|\[[^\]]*\]", " ", s)
def words(s): return re.findall(r"[א-ת]+(?:[\"״'׳][א-ת]*)?", clean(s))
def skel(w):
    w = re.sub("[\"״'׳]", "", w).translate(FIN)
    if len(w) < 3: return w
    b = w[0] + re.sub("[יו]", "", w[1:-1]) + w[-1]
    b = re.sub("ה$", "א", b)
    return b
def flat(t, pre=()):
    if isinstance(t, str): yield pre, t
    elif isinstance(t, list):
        for i, x in enumerate(t): yield from flat(x, pre + (i,))
def daf(i): return f"{i//2+1}{'ab'[i%2]}"
def lit(s):
    s=re.sub(r'<sup.*?</sup>|<i class="footnote">.*?</i>','',s,flags=re.S); b=re.findall(r'<(?:b|strong)>(.*?)</(?:b|strong)>',s,re.S); t=html.unescape(re.sub('<[^>]*>','',' '.join(b)))
    return re.findall(r"[a-z]+(?:['’-][a-z]+)*|[.,;:?!]",unicodedata.normalize('NFKD',t).encode('ascii','ignore').decode().lower())
A=open(TMP/'train.arc','w');E=open(TMP/'train.en','w');TS=[]
for f in sorted(glob.glob(D+'/json/Talmud/Bavli/Seder */*/English/William Davidson Edition - English.json')):
    e=json.load(open(f));a=json.load(open(f.replace('/English/','/Hebrew/').replace('Edition - English','Edition - Aramaic')));n[e.get('license')]+=1;n[a.get('license')]+=1
    x={r:s for r,s in flat(a['text'])};y={r:s for r,s in flat(e['text'])}
    for r in x:
        if r not in y: n['no english']+=1;continue
        w=words(x[r]);l=lit(y[r])
        if not w or not l: n['empty']+=1;continue
        rf=f"{e['title']} {daf(r[0])}:{r[1]+1}"
        if e['title'] in TEST: TS.append((rf,w,l));n['test']+=1
        elif len(w)<=90 and len(l)<=160: n['train']+=1;A.write(' '.join(map(skel,w))+'\n');E.write(' '.join(l)+'\n')
        else: n['long']+=1
A.close(); E.close(); print(dict(n))
subprocess.run(["eflomal-align", "-s", TMP/"train.arc", "-t", TMP/"train.en", "-f", TMP/"fwd.al", "-r", TMP/"rev.al", "-m", "3"], check=True)
ph=collections.defaultdict(collections.Counter);ec=collections.Counter();bi=collections.Counter();un=collections.Counter()
for s,t,a,b in zip(open(TMP/'train.arc'),open(TMP/'train.en'),open(TMP/'fwd.al'),open(TMP/'rev.al')):
    s=s.split();t=t.split();P=lambda l:{tuple(map(int,x.split('-'))) for x in l.split()};F,R=P(a),P(b)
    A=F&R;U=F|R  # grow-diag
    ch=True
    while ch:
        ch=False
        for i,j in sorted(A):
            for d in((-1,0),(1,0),(0,-1),(0,1),(-1,-1),(1,1),(-1,1),(1,-1)):
                k=(i+d[0],j+d[1])
                if k in U and k not in A and (not any(x[0]==k[0] for x in A) or not any(x[1]==k[1] for x in A)): A.add(k);ch=True
    S=collections.defaultdict(list);T=collections.defaultdict(list)
    for i,j in A:S[i].append(j);T[j].append(i)
    for i in range(len(s)):
        lo=99999;hi=-1
        for k in range(i,min(len(s),i+4)):
            if S[k]: lo=min(lo,min(S[k]));hi=max(hi,max(S[k]))
            if hi<0 or hi-lo>=8 or any(not(i<=x<=k) for j in range(lo,hi+1) for x in T[j]): continue
            f=' '.join(s[i:k+1]);l=lo
            while l>=0 and lo-l<=1:
                h=hi
                while h<len(t) and h-hi<=2 and h-l<9:
                    e=' '.join(t[l:h+1])
                    ph[f][e]+=1/((1+lo-l+h-hi));ec[e]+=1/((1+lo-l+h-hi))
                    h+=1
                    if h<len(t) and T[h]:break
                l-=1
                if l>=0 and T[l]:break
    w=['<s>']+t+['</s>']
    for x,y in zip(w,w[1:]):bi[x,y]+=1
    un.update(w)
print('source phrases',len(ph));out={}
for f,c in ph.items():
    tot=sum(c.values());n=f.count(' ')+1
    if n>1 and tot<MIN: continue
    L=[]
    for e,v in c.items():
        if tot>4 and v<1.01: continue
        L.append((round(math.log(v/(tot+.4)),2),round(math.log(v/(ec[e]+.4)),2),e))
    L.sort(key=lambda x:-(x[0]+.5*x[1]));L=L[:6 if n==1 else TOP]
    if L: out[f]=[[e,p,q] for p,q,e in L]
voc=sorted(un,key=lambda x:-un[x]);ix={w:i for i,w in enumerate(voc)}
lm={}
for (x,y),v in bi.items():
    if v>=3: lm.setdefault(x,{})[y]=round(math.log(v/un[x]),2)
N=sum(un.values());d=dict(phrases=out,uni={w:round(math.log(v/N),2) for w,v in un.items() if v>=2},bi=lm)
b=json.dumps(d,ensure_ascii=False,separators=(',',':')).encode();z=gzip.compress(b,9,mtime=0);(R/'docs/data/talmud/targem.json.gz').write_bytes(z);print(len(out),'kept',len(b)/1e6,len(z)/1e6,'MB gz')
