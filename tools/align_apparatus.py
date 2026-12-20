"""Rank witness-specific candidate line matches; never assert verified readings."""
import argparse, collections, difflib, json, pathlib
from acquire_witnesses import ROOT, write
from index_manuscript_lines import normalize
def main():
    p=argparse.ArgumentParser(); p.add_argument("--lines",type=pathlib.Path,default=ROOT/"research/witness-cache/lines.json"); p.add_argument("--out",type=pathlib.Path,default=ROOT/"research/witness-cache/candidates.json"); a=p.parse_args()
    lines=json.loads(a.lines.read_text())["lines"]; rows=json.loads((ROOT/"docs/data/variant-witness-resolver.json").read_text())["readings"]
    by=collections.defaultdict(list)
    for l in lines: by[l["witness"]].append(l)
    results=[]
    for r in rows:
        q=normalize(r.get("reading") or ""); ranked=[]
        if q:
            for l in by[r["witness"]]:
                words=l["normalized"].split(); n=len(q.split())
                score=max((difflib.SequenceMatcher(None,q," ".join(words[i:i+n])).ratio() for i in range(len(words))),default=0)
                if score>=.85: ranked.append((score,l))
        ranked.sort(key=lambda x:-x[0])
        results.append(dict(r,candidates=[dict(l,score=round(s,4),status="candidate") for s,l in ranked[:5]]))
    write(a.out,{"results":results}); print(f"{len(results)} relationships; {sum(bool(r['candidates']) for r in results)} with candidates")
if __name__=="__main__": main()
