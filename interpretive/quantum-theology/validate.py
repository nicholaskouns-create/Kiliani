"""Quantum Theology reproducible numerical exhibit (Python 3 + NumPy)."""
import numpy as n

I=n.eye(2); X=n.array([[0,1],[1,0]]); Z=n.diag([1,-1])
H=(X+Z)/n.sqrt(2)
a=n.array([1.,0,0,0]); c=n.array([1.,0,0,1])/n.sqrt(2)
P=n.outer(c,c); K=n.eye(4)-(n.kron(X,X)+n.kron(Z,Z))/2
T=n.eye(4)-2*K/17
w,v=n.linalg.eigh(T)
D=(v*n.sqrt(n.maximum(0,1-w*w)))@v.T
U=n.block([[T,D],[D,-T]])
CNOT=n.eye(4)[[0,1,3,2]]
q=CNOT@n.kron(H,I)@a
rho=n.outer(q,q)
marginal=n.trace(rho.reshape(2,2,2,2),axis1=1,axis2=3)
B=n.sqrt(2)*(n.kron(X,X)+n.kron(Z,Z))
print("K spectrum",n.linalg.eigvalsh(K),"T spectrum",w)
print("prep",n.linalg.norm(q-c),"projector",n.linalg.norm(P@T-P),
      "dilation",n.linalg.norm(U.T@U-n.eye(8)),"CHSH",q@B@q,
      "local",marginal,"analytic residual",(.5**.5)*(15/17)**220)
assert n.allclose(q,c) and n.allclose(U.T@U,n.eye(8))
assert n.allclose(marginal,I/2) and n.allclose(P@T,P)
assert n.isclose(q@B@q,2*n.sqrt(2))
# Full spin-2 tensor carrier: construct highest-weight multiplicity space.
m=n.arange(-2,3)
jp=n.diag(n.sqrt(6-m[:-1]*(m[:-1]+1)),k=-1)
jz=n.diag(m); i=n.eye(5)
def total(j):
    return n.kron(n.kron(j,i),i)+n.kron(n.kron(i,j),i)+n.kron(n.kron(i,i),j)
Jp=total(jp); Jm=Jp.T; Jz=total(jz)
Cas=Jz@Jz+(Jp@Jm+Jm@Jp)/2
ev,V=n.linalg.eigh(Cas)
W=V[:,n.isclose(ev,6)|n.isclose(ev,30)]; P47=W@W.T
inds=n.where(n.diag(Jz)==2)[0]
_,s,vh=n.linalg.svd(Jp[:,inds],full_matrices=True)
B0=n.eye(125)[:,inds]@vh.T[:,n.sum(s>1e-10):]
# First four multiplicity vectors encode 00,01,10,11.
b=(B0[:,0]+B0[:,3])/n.sqrt(2)
cols=[b]
for k in range(4):
    cols.append(Jm@cols[-1]/n.sqrt((4-k)*(k+1)))
F=n.array(cols).T; Q=F@F.T
print("rank47",W.shape[1],"mult2",B0.shape[1],"rank5",n.trace(Q),
      "nested",n.linalg.norm(P47@Q-Q),"commute",n.linalg.norm(Jp@Q-Q@Jp),
      "idempotent",n.linalg.norm(Q@Q-Q))
assert W.shape[1]==47 and B0.shape[1]==5
assert n.linalg.matrix_rank(Q)==5
assert n.allclose(Q@Q,Q) and n.allclose(P47@Q,Q)
assert n.allclose(Jp@Q,Q@Jp) and n.allclose(Jz@Q,Q@Jz)
print("PASS")
