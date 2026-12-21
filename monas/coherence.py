"""MONAS: documentary coherence and complementary residuals."""
import numpy as np

def documentary_monad(x, operators, tol=1e-10):
    x=np.asarray(x,dtype=float)
    if x.ndim!=1 or not np.isfinite(x).all(): raise ValueError("finite vector required")
    n=len(x)
    K=np.zeros((n,n))
    for D,W in operators:
        D,W=np.asarray(D,float),np.asarray(W,float)
        if D.ndim!=2 or D.shape[1]!=n or W.shape!=(D.shape[0],D.shape[0]): raise ValueError("shape mismatch")
        if not np.allclose(W,W.T) or np.min(np.linalg.eigvalsh(W))<=0: raise ValueError("W must be positive definite")
        K+=D.T@W@D
    eigenvalues,V=np.linalg.eigh(K)
    basis=V[:,eigenvalues<=tol]
    P=basis@basis.T
    Q=np.eye(n)-P
    c,r=P@x,Q@x
    return dict(invariant=c,etns=r,projector=P,residual_projector=Q,spectrum=eigenvalues,kernel_dimension=basis.shape[1],residual_energy=float(r@r),reconstruction_error=float(np.linalg.norm(x-c-r)))

ONTOLOGIES=("textual","palaeographic","chronological","institutional","juridical","territorial","genealogical","liturgical","material")
STATES={"attested":1,"contradicted":-1}
def triangulate(records,tol=1e-10):
    """Compare explicitly aligned observations, never impute missing evidence.
    Each record needs proposition, ontology, source, locus, family, status.
    Family is an explicit transmission cluster, not inferred independence.
    """
    groups={}
    for r in records:
        for key in ("proposition","ontology","source","locus","family","status"):
            if not r.get(key): raise ValueError("missing "+key)
        if r["ontology"] not in ONTOLOGIES: raise ValueError("unknown ontology")
        groups.setdefault(r["proposition"],[]).append(r)
    out={}
    for key,rows in groups.items():
        obs=[r for r in rows if r["status"] in STATES]
        n=len(obs)
        if not n:
            out[key]={"observations":rows,"status":"unobserved"}
            continue
        x=np.array([STATES[r["status"]] for r in obs],float)
        D=[]; weights=[]
        counts={f:sum(r["family"]==f for r in obs) for f in {r["family"] for r in obs}}
        for i in range(n):
            for j in range(i+1,n):
                if obs[i]["family"]==obs[j]["family"]: continue
                d=np.zeros(n);d[i]=1;d[j]=-1
                D.append(d);weights.append(1/(counts[obs[i]["family"]]*counts[obs[j]["family"]]))
        result=documentary_monad(x,[(np.array(D),np.diag(weights))] if D else [],tol)
        out[key]={"observations":rows,"coordinates":obs,"families":len(counts),"status":"compared" if D else "no_cross_family_comparison",**{k:v.tolist() if isinstance(v,np.ndarray) else v for k,v in result.items()}}
    return out

def cross_ontology_residual(xi,xj,M,mask):
    xi,xj,M,mask=np.asarray(xi,float),np.asarray(xj,float),np.asarray(M,float),np.asarray(mask,bool)
    r=xj-M@xi
    return {"observed_indices":np.flatnonzero(mask).tolist(),"residual":r[mask].tolist(),"energy":float(r[mask]@r[mask])}
