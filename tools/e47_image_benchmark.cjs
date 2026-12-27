#!/usr/bin/env node
/* Reruns the E47 image benchmark and writes docs/data/e47-image/results.json.  node tools/e47_image_benchmark.cjs */
const fs=require("fs"),path=require("path"),X=require("../docs/assets/e47-encoder.js"),dir=path.join(__dirname,"../docs/data/e47-image");
const L=JSON.parse(fs.readFileSync(path.join(dir,"lines.json"),"utf8")),im=n=>X.decode(L.find(l=>l.name.startsWith(n)));
const ms=v=>{const m=v.reduce((a,b)=>a+b)/v.length;return{mean:m,sd:Math.sqrt(v.reduce((a,b)=>a+(b-m)**2,0)/(v.length-1))};};
const SEEDS=5,STEPS=400,RUNS=20,NPTS=300,tr=X.stats(L.filter(l=>l.role==="train").flatMap(l=>X.patches(X.decode(l))));
const sets={brussels:im("brussels-f138v-promise"),linz:im("linz"),windberg:im("windberg")},te={};for(const k in sets)te[k]=X.stats(X.patches(sets[k]),tr.mu);
const P=X.projector(X.basis("e47")),PP=X.mul(P,P,125,125,125),idem=Math.max(...PP.map((x,i)=>Math.abs(x-P[i]))),trace=P.filter((_,i)=>i%126===0).reduce((a,b)=>a+b);
const best=X.pca(tr.C,47,2000),out={carrier:125,rank:X.basis("e47").length,trace,idempotence_defect:idem,train_patches:tr.n,test_patches:Object.fromEntries(Object.entries(te).map(([k,v])=>[k,v.n])),seeds:SEEDS,steps:STEPS,best_rank47:Object.fromEntries(Object.entries(te).map(([k,v])=>[k,X.rmse(best,v.C)])),spread:Object.fromEntries(Object.entries(te).map(([k,v])=>[k,X.rmse(new Float64Array(X.D*X.D),v.C)])),learned:{},turn:{runs:RUNS,letters:NPTS,test:"brussels-f138v-promise",noise:{}}};
for(const nm of["e47","alt","weight","random","full"]){const e={brussels:[],linz:[],windberg:[]},eta=[];for(let s=0;s<SEEDS;s++){const t=X.trainer(tr.C,X.basis(nm,100+s),s,STEPS);for(let k=0;k<STEPS;k++)t.step();const u=t.result();for(const k in te)e[k].push(X.rmse(u.A,te[k].C));eta.push(u.eta(te.brussels.C));}
  out.learned[nm]={error:Object.fromEntries(Object.entries(e).map(([k,v])=>[k,ms(v)])),concentration:ms(eta)};console.log(nm,JSON.stringify(out.learned[nm]));}
for(const noise of[0,.1,.2,.4]){const a={};for(let s=0;s<RUNS;s++){const r=X.retrieval(sets.brussels,s,noise,NPTS,["e47","alt","weight","random","full","rings"]);for(const k in r)(a[k]=a[k]||[]).push(r[k]);}out.turn.noise[noise]=Object.fromEntries(Object.entries(a).map(([k,v])=>[k,ms(v)]));out.turn.noise[noise].e47_minus_full=ms(a.e47.map((x,i)=>x-a.full[i]));out.turn.noise[noise].e47_better_than_full_runs=a.e47.filter((x,i)=>x>a.full[i]).length;console.log(noise,JSON.stringify(out.turn.noise[noise]));}
fs.writeFileSync(path.join(dir,"results.json"),JSON.stringify(out,null,1)+"\n");console.log({best:out.best_rank47,trace,idem,n:tr.n,t:out.test_patches});
