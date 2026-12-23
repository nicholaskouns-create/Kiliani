#!/usr/bin/env python3
"""consensus_stress.py - do the patterns of tools/consensus.py survive?

1. Resampling: draw the places again with replacement, 5000 times.
2. Silence: give the six manuscripts not yet read on the parchment extra, unreported
   differences at random places, at Vienna's rate (19 unreported for 29 reported) and
   at twice that rate, 2000 times each. Half join a named group, half stand alone.

    python3 tools/consensus_stress.py      # prints the counts; seed fixed
"""
import sys, collections, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import consensus as c
W=c.WIT;A=c.places_A();B,_=c.places_B(A);r=np.random.default_rng(1896)
def P(g):
    return np.array([[float(x) for x in q] for q in c.projector(g)[0]])
def top(S):
    l,v=np.linalg.eigh(S);o=np.argsort(-l)[1:4];return tuple(W[np.argmax(abs(v[:,j]))] for j in o),l[o]
for n,X in(('A',A),('B',B)):
    M=np.array([P(g) for g in X.values()]);C=collections.Counter();L=[]
    for _ in range(5000):
        t,l=top(M[r.integers(0,len(M),len(M))].mean(0));C[t]+=1;L.append(l)
    print(n,'bootstrap',C.most_common(5),'first W',sum(v for k,v in C.items() if k[0]=='W')/5000,np.percentile(L,[2.5,97.5],axis=0).round(3).tolist())
print('V',sum('V' in ws for g in A.values() for _,ws in g))
for rate in(19/29,2*19/29):
  C=collections.Counter()
  for _ in range(2000):
    X={k:list(g) for k,g in B.items()};ks=[k for k in X if not k.startswith('V+')]
    for w in W:
        if w=='V':continue
        cited=sum(w in ws for g in A.values() for _,ws in g)
        free=[k for k in ks if not any(w in ws for _,ws in A[k])]
        for k in r.choice(free,min(len(free),round(cited*rate)),replace=False):
            g=X[k]
            if g and r.random()<.5:
                i=r.integers(len(g));g[i]=(g[i][0],g[i][1]|{w})
            else:g.append(('x',frozenset({w})))
    C[top(np.mean([P(g) for g in X.values()],0))[0]]+=1
  print('silence',round(rate,2),C.most_common(5),'first W',sum(v for k,v in C.items() if k[0]=='W')/2000)
# V with M2: before/after
for n,X in(('A',A),('B',B)):
    print(n,'V&M2',sum({'V','M2'}<=ws for g in X.values() for _,ws in g),{w:sum({'V',w}<=ws for g in X.values() for _,ws in g) for w in W if w!='V'})
