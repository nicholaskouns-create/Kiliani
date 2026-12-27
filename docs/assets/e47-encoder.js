/* E47 image encoder. One file, used by the page, by its worker and by tools/e47_image_benchmark.cjs.
   Carrier: V2 x V2 x V2 (dim 125). E47 = Casimir eigenspaces 6 and 30 (25 + 22 = 47).
   Part 1 learns a linear encoder and decoder through a chosen subspace. Part 2 is a rotation test on a steerable encoder. */
(function(root){"use strict";
const N=125,S=12,D=S*S,EIG=[0,2,6,12,20,30,42];
const rng=seed=>{let a=seed>>>0,spare=null;const u=()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};
  return{u,n(){if(spare!==null){const s=spare;spare=null;return s;}const r=Math.sqrt(-2*Math.log(1-u())),t=2*Math.PI*u();spare=r*Math.sin(t);return r*Math.cos(t);}};};
const mul=(A,B,n,k,m)=>{const O=new Float64Array(n*m);for(let i=0;i<n;i++)for(let l=0;l<k;l++){const a=A[i*k+l];if(a!==0)for(let j=0,o=i*m,b=l*m;j<m;j++)O[o+j]+=a*B[b+j];}return O;};
const T=(A,n,m)=>{const O=new Float64Array(n*m);for(let i=0;i<n;i++)for(let j=0;j<m;j++)O[j*n+i]=A[i*m+j];return O;};
const gram=(vs,len)=>{const out=[];for(const v0 of vs){const v=Float64Array.from(v0);for(let p=0;p<2;p++)for(const q of out){let d=0;for(let i=0;i<len;i++)d+=v[i]*q[i];for(let i=0;i<len;i++)v[i]-=d*q[i];}let s=0;for(const x of v)s+=x*x;s=Math.sqrt(s);if(s>1e-7)out.push(v.map(x=>x/s));}return out;};
const M=Int8Array.from({length:N},(_,k)=>(k/25|0)+(k/5|0)%5+k%5-6);
const cf=[2,Math.sqrt(6),Math.sqrt(6),2];
function ladder(v,up){const o=new Float64Array(N);for(let k=0;k<N;k++)if(v[k])for(const st of[25,5,1]){const m=(k/st|0)%5;if(up&&m<4)o[k+st]+=cf[m]*v[k];if(!up&&m>0)o[k-st]+=cf[m-1]*v[k];}return o;}
const casimir=v=>{const a=ladder(ladder(v,true),false);return a.map((x,i)=>x+M[i]*(M[i]+1)*v[i]);};
/* Orthonormal vectors of definite J and M: project each weight space onto the wanted eigenvalues with the Lagrange polynomial. */
function sectors(keep){const B=[],lab=[];for(const l of keep)for(let m=-6;m<=6;m++){const c=[];for(let k=0;k<N;k++)if(M[k]===m){let v=new Float64Array(N);v[k]=1;for(const t of EIG)if(t!==l){const w=casimir(v);v=w.map((x,i)=>(x-t*v[i])/(l-t));}let s=0;for(const x of v)s+=x*x;if(s>1e-12)c.push(v);}
  for(const q of gram(c,N)){B.push(q);lab.push([l,m]);}}return{B,lab};}
let e47=null;const E47=()=>e47||(e47=sectors([6,30]));
function basis(name,seed){const r=rng(seed);
  if(name==="e47")return E47().B; if(name==="alt")return sectors([2,6,42]).B;
  if(name==="full")return Array.from({length:N},(_,i)=>{const v=new Float64Array(N);v[i]=1;return v;});
  if(name==="random")return gram(Array.from({length:47},()=>Float64Array.from({length:N},()=>r.n())),N);
  const cnt={};for(const[,m]of E47().lab)cnt[m]=(cnt[m]||0)+1;const out=[];
  for(const m in cnt)out.push(...gram(Array.from({length:cnt[m]},()=>Float64Array.from({length:N},(_,k)=>M[k]==m?r.n():0)),N));return out;}
const projector=B=>{const P=new Float64Array(N*N);for(const b of B)for(let i=0;i<N;i++)if(b[i])for(let j=0;j<N;j++)P[i*N+j]+=b[i]*b[j];return P;};
/* images: {w,h,a: Float64Array, ink = 1} */
function normal(g,w,h){const s=Float64Array.from(g).sort(),lo=s[s.length*.02|0],hi=s[s.length*.98|0];return{w,h,a:Float64Array.from(g,x=>Math.min(1,Math.max(0,(hi-x)/(hi-lo||1))))};}
function patches(im,step=2){const out=[];for(let y=0;y+S<=im.h;y+=step)for(let x=0;x+S<=im.w;x+=step){const p=new Float64Array(D);let m=0,q=0;for(let i=0;i<D;i++){const v=im.a[(y+(i/S|0))*im.w+x+i%S];p[i]=v;m+=v;q+=v*v;}m/=D;if(q/D-m*m>.0144)out.push(p);}return out;}
function stats(ps,mean){const mu=mean||new Float64Array(D);if(!mean)for(const p of ps)for(let i=0;i<D;i++)mu[i]+=p[i]/ps.length;const C=new Float64Array(D*D);
  for(const p of ps)for(let i=0;i<D;i++){const a=(p[i]-mu[i])/ps.length;for(let j=i;j<D;j++)C[i*D+j]+=a*(p[j]-mu[j]);}for(let i=0;i<D;i++)for(let j=0;j<i;j++)C[i*D+j]=C[j*D+i];return{mu,C,n:ps.length};}
const quad=(A,C,n)=>{const AC=mul(A,C,n,D,D);let s=0;for(let i=0;i<n*D;i++)s+=AC[i]*A[i];return s;};
const resid=A=>{const R=new Float64Array(D*D);for(let i=0;i<D*D;i++)R[i]=(i%(D+1)===0?1:0)-A[i];return R;};
const rmse=(A,C)=>Math.sqrt(quad(resid(A),C,D)/D);
/* Loss: reconstruction error + share of the code outside the subspace. Covariances are sufficient, so every step sees every patch. */
function trainer(C,B,seed,steps){const r=rng(seed),P=projector(B),E=Float64Array.from({length:N*D},()=>r.n()/Math.sqrt(D)),Q=Float64Array.from({length:D*N},()=>r.n()/Math.sqrt(N));
  let tr=0;for(let i=0;i<D;i++)tr+=C[i*(D+1)]/D;const c=C.map(x=>x/tr);const m=[new Float64Array(N*D),new Float64Array(N*D)],v=[new Float64Array(N*D),new Float64Array(N*D)];let t=0,PE;
  return{step(){t++;PE=mul(P,E,N,N,D);const MC=mul(resid(mul(Q,PE,D,N,D)),c,D,D,D),gQ=mul(MC,T(PE,N,D),D,D,N),gE=mul(P,mul(T(Q,D,N),MC,N,D,D),N,N,D),out=mul(E.map((x,i)=>x-PE[i]),c,N,D,D);
      const lr=.01*.5*(1+Math.cos(Math.PI*t/steps)),b1=1-Math.pow(.9,t),b2=1-Math.pow(.999,t);
      for(let i=0;i<N*D;i++){const g0=-2*gE[i]/D+2*out[i]/D,g1=-2*gQ[i]/D;for(const[k,p,g]of[[0,E,g0],[1,Q,g1]]){m[k][i]=.9*m[k][i]+.1*g;v[k][i]=.999*v[k][i]+.001*g*g;p[i]-=lr*m[k][i]/b1/(Math.sqrt(v[k][i]/b2)+1e-8);}}},
    result(){PE=mul(P,E,N,N,D);return{A:mul(Q,PE,D,N,D),eta:C2=>quad(PE,C2,N)/quad(E,C2,N)};}};}
/* Best rank-r linear reconstruction (principal components), by block power iteration. */
function pca(C,r,iter=300){const g=rng(47);let V=gram(Array.from({length:r},()=>Float64Array.from({length:D},()=>g.n())),D);for(let k=0;k<iter;k++)V=gram(V.map(v=>mul(C,v,D,D,1)),D);const A=new Float64Array(D*D);for(const v of V)for(let i=0;i<D;i++)for(let j=0;j<D;j++)A[i*D+j]+=v[i]*v[j];return A;}
function rebuild(im,A,mu){const o=new Float64Array(im.w*im.h),n=new Float64Array(im.w*im.h),p=new Float64Array(D);for(let y=0;y+S<=im.h;y+=y+S===im.h?1:Math.min(4,im.h-S-y))for(let x=0;x+S<=im.w;x+=x+S===im.w?1:Math.min(4,im.w-S-x)){for(let i=0;i<D;i++)p[i]=im.a[(y+(i/S|0))*im.w+x+i%S]-mu[i];const q=mul(A,p,D,D,1);for(let i=0;i<D;i++){const k=(y+(i/S|0))*im.w+x+i%S;o[k]+=q[i]+mu[i];n[k]++;}}return{w:im.w,h:im.h,a:o.map((x,i)=>n[i]?x/n[i]:0)};}
/* Part 2. Six rings of 24 samples around a point; angular orders -2..2 on each ring; three drawn mixtures a,b,c in V2; code z = a x b x c.
   Turning the picture by t multiplies z[k] by exp(i M[k] t). Moduli in a basis of definite M cannot move. */
const R=[1,2,3,4,5,6],NT=24;
function sampleAt(im,x,y){x=Math.min(im.w-1,Math.max(0,x));y=Math.min(im.h-1,Math.max(0,y));const x0=Math.min(im.w-2,x|0),y0=Math.min(im.h-2,y|0),fx=x-x0,fy=y-y0,k=y0*im.w+x0;return(1-fy)*((1-fx)*im.a[k]+fx*im.a[k+1])+fy*((1-fx)*im.a[k+im.w]+fx*im.a[k+im.w+1]);}
function harmonics(im,x,y,ang,noise,r){const re=new Float64Array(30),io=new Float64Array(30);for(let k=0;k<6;k++)for(let t=0;t<NT;t++){const th=2*Math.PI*t/NT,s=sampleAt(im,x+R[k]*Math.cos(th+ang),y+R[k]*Math.sin(th+ang))+(noise?noise*r.n():0);for(let m=-2;m<=2;m++){const w=Math.sqrt(R[k])/NT;re[k*5+m+2]+=w*s*Math.cos(m*th);io[k*5+m+2]-=w*s*Math.sin(m*th);}}return[re,io];}
const mixture=r=>Array.from({length:180},()=>r.n());
function code([re,io],w){const a=new Float64Array(15),b=new Float64Array(15);for(let s=0;s<3;s++)for(let k=0;k<6;k++)for(let m=0;m<5;m++){const i=2*(s*30+k*5+m),u=w[i],v=w[i+1],h=k*5+m;a[s*5+m]+=u*re[h]-v*io[h];b[s*5+m]+=u*io[h]+v*re[h];}
  const zr=new Float64Array(N),zi=new Float64Array(N);for(let k=0;k<N;k++){const i=k/25|0,j=5+(k/5|0)%5,l=10+k%5,p=a[i]*a[j]-b[i]*b[j],q=a[i]*b[j]+b[i]*a[j];zr[k]=p*a[l]-q*b[l];zi[k]=p*b[l]+q*a[l];}return[zr,zi];}
const fingerprint=([zr,zi],B)=>{const f=B.map(b=>{let p=0,q=0;for(let k=0;k<N;k++)if(b[k]){p+=b[k]*zr[k];q+=b[k]*zi[k];}return Math.hypot(p,q);});const s=Math.hypot(...f)||1;return f.map(x=>x/s);};
const moduli=([re,io])=>{const f=Array.from(re,(x,i)=>Math.hypot(x,io[i])),s=Math.hypot(...f)||1;return f.map(x=>x/s);};
function points(im,n,r){const out=[];let guard=0;while(out.length<n&&guard++<n*200){const x=7+r.u()*(im.w-15),y=7+r.u()*(im.h-15);let m=0,q=0;for(let j=-5;j<=5;j++)for(let i=-5;i<=5;i++){const v=im.a[((y|0)+j)*im.w+(x|0)+i];m+=v/121;q+=v*v/121;}if(q-m*m>.04)out.push([x,y]);}return out;}
function retrieval(im,seed,noise,n,names){const r=rng(seed),pts=points(im,n,r),w=mixture(r),G=pts.map(([x,y])=>harmonics(im,x,y,0)),Q=pts.map(([x,y])=>harmonics(im,x,y,2*Math.PI*r.u(),noise,r)),zg=G.map(h=>code(h,w)),zq=Q.map(h=>code(h,w)),out={};
  const top=(q,g)=>{let ok=0;q.forEach((a,i)=>{let b=-1,k=-1;g.forEach((c,j)=>{let d=0;for(let t=0;t<a.length;t++)d+=a[t]*c[t];if(d>b){b=d;k=j;}});ok+=k===i;});return ok/q.length;};
  for(const nm of names){if(nm==="rings"){out[nm]=top(Q.map(moduli),G.map(moduli));continue;}const B=basis(nm,1000+seed);out[nm]=top(zq.map(z=>fingerprint(z,B)),zg.map(z=>fingerprint(z,B)));}return out;}
const api={N,S,D,rng,basis,sectors,E47,projector,mul,casimir,normal,patches,stats,trainer,pca,rmse,rebuild,harmonics,code,mixture,fingerprint,points,retrieval,M,
  decode(o){const b=typeof atob==="function"?Uint8Array.from(atob(o.b64),c=>c.charCodeAt(0)):Uint8Array.from(Buffer.from(o.b64,"base64"));return normal(b,o.w,o.h);}};
root.E47Image=api;if(typeof module!=="undefined")module.exports=api;
/* worker entry */
if(typeof WorkerGlobalScope!=="undefined"&&root instanceof WorkerGlobalScope)root.onmessage=({data:q})=>{try{if(q.kind==="train"){const tr=stats(q.train.flatMap(i=>patches(i))),te=stats(patches(q.test),tr.mu);const best=rmse(pca(tr.C,47,120),te.C);postMessage({kind:"start",best,ntrain:tr.n,ntest:te.n});
    for(const nm of q.names){const t=trainer(tr.C,basis(nm,q.seed+100),q.seed,q.steps);for(let s=1;s<=q.steps;s++){t.step();if(s%20===0||s===q.steps){const u=t.result();postMessage({kind:"tick",nm,s,err:rmse(u.A,te.C),eta:u.eta(te.C)});}}const u=t.result();postMessage({kind:"done",nm,err:rmse(u.A,te.C),eta:u.eta(te.C),picture:rebuild(q.test,u.A,tr.mu)});}
    postMessage({kind:"end"});}
  if(q.kind==="turn"){for(let s=0;s<q.runs;s++)postMessage({kind:"turn",s:s+1,out:retrieval(q.test,q.seed+s,q.noise,q.n,q.names)});postMessage({kind:"turned"});}}catch(e){postMessage({kind:"error",message:e.message});}};
})(typeof self!=="undefined"?self:globalThis);
