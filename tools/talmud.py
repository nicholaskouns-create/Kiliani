#!/usr/bin/env python3
"""talmud.py - passages that repeat across the Babylonian Talmud.

1. One spelling. Every word is brought to a skeleton N(s): vowel points, final letters, silent
   yod and vav, and a closing he for aleph are set aside. N(N(s)) = N(s) for every form, the
   fixed-point law of N. S. Kouns's lexical attractor (LEX-C02).
2. Candidates. For each passage, the passages that share its rare words.
3. Reading backward. A time-reversed language model scores P(passage | candidate), from the last
   word to the first: given the word that follows, which word stood before it in the candidate?
   Scoring the query given the answer follows Varun et al., Time-Reversal Provides Unsupervised
   Feedback to LLMs (NeurIPS 2024, arXiv 2412.02626); here the model is made of counts.
4. A graph of the seven rarest words, for the network in docs/assets/qgnn.js. A word found only by
   its two rarest letters still counts a little; the two letters are the signature of Shmidman,
   Koppel and Porat, Identification of Parallel Passages Across a Large Hebrew/Aramaic Corpus
   (JDMDH 2018, arXiv 1602.08715).

The answers are the parallels of the Mesorat HaShas as linked by Sefaria. An unlisted passage that
shares six words in a row is neither right nor wrong: it goes to the list of finds.

    python3 -I tools/talmud.py DIR     # DIR: Sefaria-Export-Archive, commit 3f10136, folders json and links

Text: Wikisource Talmud Bavli, CC BY-SA. Writes docs/data/talmud/passages.json.gz and parallels.json.
"""
import collections, csv, glob, gzip, json, math, random, re, sys
from pathlib import Path
import numpy as np, scipy.sparse as sp
R = Path(__file__).resolve().parent.parent; OUT = R / "docs/data/talmud"
TEST = {"Gittin", "Menachot", "Yoma", "Taanit", "Sanhedrin"}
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
def bavli(D):
    for f in sorted(glob.glob(glob.escape(D) + "/json/Talmud/Bavli/Seder */*/Hebrew/Wikisource Talmud Bavli.json")):
        d = json.load(open(f, encoding="utf8"))
        for (i, *r), s in flat(d["text"]):
            yield f"{d['title']} {daf(i)}:{r[0]+1}", s
def targum(D, kind):
    p = {"onkelos": "Onkelos/Torah/Onkelos {b}/Hebrew/Onkelos {b}.json", "jonathan": "Targum Jonathan/Torah/Targum Jonathan on {b}/Hebrew/Targum Jonathan on {b}.json"}[kind]
    for b in ("Genesis", "Exodus", "Leviticus", "Numbers", "Deuteronomy"):
        d = json.load(open(f"{D}/json/Tanakh/Targum/" + p.format(b=b), encoding="utf8"))
        acc = collections.defaultdict(list)
        for r, s in flat(d["text"]): acc[r[:2]].append(s)
        for (c, v), s in acc.items(): yield f"{b} {c+1}:{v+1}", " ".join(s)

if len(sys.argv) < 2: sys.exit(__doc__)
D = sys.argv[1]
B=list(bavli(D)); ref=[r for r,_ in B]; raw=[words(s) for _,s in B]; W=[[skel(x) for x in w] for w in raw]; ix={}
for i,r in enumerate(ref): ix.setdefault(r,i)
n=n_all=len(B); voc={}; 
for w in W:
    for x in w: voc.setdefault(x,len(voc))
V=len(voc); I=[np.array([voc[x] for x in w],int) for w in W]
df=np.zeros(V); cf=np.zeros(V)
for w in I: df[np.unique(w)]+=1; np.add.at(cf,w,1)
N=cf.sum(); idf=np.log(n/df); pu=cf/N
# letters: signature by two rarest letters
lc=collections.Counter(ch for x in voc for ch in x); 
sig=[''.join(sorted(sorted(set(x),key=lambda c:lc[c])[:2])) for x in voc]
rows=np.concatenate([np.full(len(np.unique(w)),i) for i,w in enumerate(I)]); cols=np.concatenate([np.unique(w) for w in I])
keep=df[cols]<n*.12; M=sp.csr_matrix((idf[cols[keep]],(rows[keep],cols[keep])),shape=(n,V)); nr=np.sqrt(M.multiply(M).sum(1)).A1+3.; M=sp.diags(1/nr)@M; MT=M.T.tocsr()
gold=collections.defaultdict(set); m=0; miss=0
for f in sorted(glob.glob(D+'/links/links[0-9]*.csv')):
    for r in csv.reader(open(f,encoding='utf8')):
        if len(r)>6 and r[2]=='mesorat hashas':
            def span(x):
                a=re.match(r'(.+ \d+[ab]):(\d+)(?:-(\d+))?$',x)
                if not a: return []
                return [ix[k] for k in (f'{a[1]}:{j}' for j in range(int(a[2]),int(a[3] or a[2])+1)) if k in ix]
            a,b=span(r[0]),span(r[1])
            if a and b:
                m+=1
                for x in a: gold[x].update(b)
                for x in b: gold[x].update(a)
            else: miss+=1
print('segments',n,'words',int(N),'links used',m,'not placed',miss,'segments with a parallel',len(gold))
def reverse_lm(q,c,cset,cprev,lam=(.45,.35)):
    """mean log-likelihood ratio of q given c, read from the last word to the first:
    after the word that follows, which word came before it in c? else, is it in c? else, the corpus."""
    s=0; L=len(c)
    for t in range(len(q)-1,-1,-1):
        w=q[t]; nx=q[t+1] if t+1<len(q) else -1
        pb=cprev.get(nx); pb=(pb.get(w,0)/sum(pb.values())) if pb else 0
        p=lam[0]*pb+lam[1]*cset.get(w,0)/L+(1-lam[0]-lam[1])*pu[w]
        s+=math.log(p/pu[w])
    return s/len(q)
stats={}
def stat(j):
    if j not in stats:
        c=I[j]; cs=collections.Counter(c.tolist()); cp=collections.defaultdict(collections.Counter)
        for a,b in zip(c[:-1],c[1:]): cp[int(b)][int(a)]+=1
        stats[j]=(cs,cp)
    return stats[j]
def feats(q,j):
    c=I[j]; qi=I[q]; cs,cp=stat(j); u=[]; seen=set()
    for t in np.argsort(-idf[qi],kind='stable'):
        if qi[t] not in seen: seen.add(qi[t]); u.append(int(t))
        if len(u)==7: break
    u.sort(); pos={}; 
    for k,x in enumerate(c): pos.setdefault(int(x),[]).append(k)
    sp_=collections.defaultdict(list)
    for k,x in enumerate(c): sp_[sig[x]].append(k)
    cr=raw[j]; a=[];ps=[];r=[]
    for t in u:
        w=int(qi[t]); P=pos.get(w)
        if P: v=1. if any(cr[k]==raw[q][t] for k in P) else .8
        else: P=sp_.get(sig[w]); v=.35 if P else 0.; 
        a.append(v); ps.append(P or []); r.append(min(1,idf[w]/10))
    def edge(x,y):
        if not ps[x] or not ps[y]: return 0.
        g=u[y]-u[x]; d=min(abs((b-a_)-g) for a_ in ps[x] for b in ps[y]); return math.exp(-d/6)*min(a[x],a[y])
    k=len(u); e1=[edge(x,x+1) for x in range(k-1)]; e2=[edge(x,x+2) for x in range(k-2)]
    qc=qi.tolist(); qs=stat(q)
    return a+[0]*(7-k),r+[0]*(7-k),e1+[0]*(7-k),e2+[0]*(7-k),reverse_lm(qc,c,cs,cp),reverse_lm(c.tolist(),qi,qs[0],qs[1]),k
RUN=6
def grams(i,k=RUN):
    w=I[i].tolist(); return {tuple(w[t:t+k]) for t in range(len(w)-k+1)}
G=[None]*n
def g6(i):
    if G[i] is None: G[i]=grams(i)
    return G[i]
# language: log-odds of each word, Targum against Hebrew Bible; tested on Numbers, which it does not see
def bag(it): return collections.Counter(skel(x) for _,s in it for x in words(s))
def heb(books):
    for b in books:
        d=json.load(open(glob.glob(D+f'/json/Tanakh/Torah/{b}/Hebrew/Tanach with Text Only.json')[0],encoding='utf8'))
        for r,s in flat(d['text']): yield r,s
tr=[b for b in ('Genesis','Exodus','Leviticus','Deuteronomy')]
A=bag(x for k in('onkelos','jonathan') for x in targum(D,k) if not x[0].startswith('Numbers')); H=bag(heb(tr)); sa,sh=sum(A.values()),sum(H.values())
lo=lambda x: math.log((A[x]+.5)/(sa+.5*V))-math.log((H[x]+.5)/(sh+.5*V))
def aram(w): return sum(lo(x) for x in w)/max(1,len(w))
ta=[aram([skel(x) for x in words(s)])>0 for r,s in targum(D,'jonathan') if r.startswith('Numbers')]; th=[aram([skel(x) for x in words(s)])<0 for r,s in heb(['Numbers'])]
print('language test on Numbers: Aramaic',np.mean(ta).round(4),len(ta),'Hebrew',np.mean(th).round(4),len(th))
finds={}
random.seed(47); ids=[i for i in gold if len(I[i])>=6]; random.shuffle(ids)
K=8; POOL=60; out=[]; rec=collections.Counter(); S=1000
for b in range(0,len(ids),S):
    bl=ids[b:b+S]; sc=(M[bl]@MT).toarray()
    for z,q in enumerate(bl):
        s=sc[z]; s[q]=-1; pool=np.argpartition(-s,POOL)[:POOL]; pool=pool[np.argsort(-s[pool])]; top=[]
        for j in pool:
            j=int(j)
            if j in gold[q]: top.append(j)
            elif g6(q)&g6(j): finds[tuple(sorted((q,j)))]=1
            else: top.append(j)
        top=top[:K]
        y=[int(j in gold[q]) for j in top]; rec['n']+=1; rec['r1']+=y[0]; rec['r8']+=any(y)
        cand=[]
        for j,yy in zip(top,y):
            a,r,e1,e2,bk,fw,k=feats(q,int(j)); cand.append([ref[j],round(float(s[j]),4),round(bk,3),round(fw,3),[round(v,2) for v in a],[round(v,2) for v in r],[round(v,2) for v in e1],[round(v,2) for v in e2],yy])
        out.append(dict(q=ref[q],k=k,ar=int(aram(W[q])>0),c=cand))
print({k:v/rec['n'] for k,v in rec.items() if k!='n'},rec['n'])
for nm,f in {'forward cosine':1,'reverse LM P(q|c)':2,'forward LM P(c|q)':3}.items(): print(nm,'top-1',np.mean([max(o['c'],key=lambda c:c[f])[8] for o in out]).round(4))
print('sum of both', np.mean([max(o['c'],key=lambda c:c[2]+c[3])[8] for o in out]).round(4))

# ---- parallels no link joins ---------------------------------------------------------------
F=[(ref[a],ref[b]) for a,b in finds]
pg=lambda r:re.sub(r':.*','',r)
bible=set()
for f in glob.glob(D+'/json/Tanakh/*/*/Hebrew/Tanach with Text Only.json'):
    for _,s in flat(json.load(open(f,encoding='utf8'))['text']):
        w=[skel(x) for x in words(s)]
        for i in range(len(w)-3): bible.add(tuple(w[i:i+4]))
linked=set();amud=re.compile(r'^(.+) (\d+)([ab])')
def pages(x):
    m=re.match(r'^(.+?) (\d+)([ab])(?::\d+)?(?:-(?:(\d+)([ab]))?(?::?\d+)?)?$',x)
    if not m: return []
    a=int(m[2])*2+(m[3]=='b');b=int(m[4])*2+(m[5]=='b') if m[4] else a
    return [f"{m[1]} {i//2}{'ab'[i%2]}" for i in range(a,min(b,a+6)+1)]
for f in sorted(glob.glob(D+'/links/links[0-9]*.csv')):
    for r in csv.reader(open(f,encoding='utf8')):
        if len(r)>6 and r[5]=='Talmud' and r[6]=='Talmud':
            for a in pages(r[0]):
                for b in pages(r[1]): linked.add((a,b));linked.add((b,a))
print('linked page pairs',len(linked),'candidate pairs',len(F))
def run(a,b):
    best=(0,0,0);prev={}
    ib=collections.defaultdict(list)
    for j,x in enumerate(b): ib[x].append(j)
    for i,x in enumerate(a):
        cur={}
        for j in ib.get(x,()):
            cur[j]=prev.get(j-1,0)+1
            if cur[j]>best[0]: best=(cur[j],i,j)
        prev=cur
    return best
T=lambda r:re.sub(r' \d+[ab]:\d+$','',r)
kept=[];c=collections.Counter()
for a,b in F:
    c['all']+=1
    if (pg(a),pg(b)) in linked or pg(a)==pg(b): c['page already linked or same page']+=1;continue
    n,i,j=run(W[ix[a]],W[ix[b]]);seg=W[ix[a]][i-n+1:i+1]
    nb=sum(tuple(seg[k:k+4]) in bible for k in range(n-3))/max(1,n-3)
    if nb>.3: c['mostly a Bible verse']+=1;continue
    kept.append((n,a,b));c['kept']+=1;c['kept, other tractate']+=T(a)!=T(b);c['kept>=10 other tractate']+=(T(a)!=T(b) and n>=10);c['kept>=20']+=n>=20
print(dict(c)); X=[]
for n,a,b in sorted(kept,reverse=True):
    if T(a)==T(b) or n<10: continue
    k,i,j=run(W[ix[a]],W[ix[b]]); X.append([n,a,b," ".join(raw[ix[a]][i-k+1:i+1])])
forms={x for w in raw for x in w}; law=sum(skel(skel(x))!=skel(x) for x in forms)
(OUT/"parallels.json").write_text(json.dumps(dict(note="Pairs of passages in different tractates that share ten or more words in a row, where no link of any kind in Sefaria's export of 22 March 2026 joins the two pages. Words are compared by skeleton. Text: Wikisource Talmud Bavli, CC BY-SA.",
  corpus=dict(tractates=len({T(r) for r in ref}),passages=n_all,words=int(N),forms=len(forms),skeletons=len(set(map(skel,forms))),law_broken=law),six_words=c["kept, other tractate"],pairs=X),ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
P=[]; k=0
for q in out:
    if T(q["q"]) in TEST: s="test"
    elif any(x[8] and T(x[0]) in TEST for x in q["c"]): continue
    else: k+=1; s="check" if k<=500 else "learn"
    P.append(dict(set=s,**q))
(OUT/"passages.json.gz").write_bytes(gzip.compress(json.dumps(P,ensure_ascii=False,separators=(",",":")).replace("0.0,","0,").replace("1.0,","1,").encode(),9,mtime=0))
print(len(X),"pairs of ten words;",len(P),"passages;",len(forms),"forms to",len(set(map(skel,forms))),"skeletons, law broken",law)
