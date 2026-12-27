/* Page logic for vatican-study/image-lab.html */
(async()=>{"use strict";
const X=E47Image,$=i=>document.getElementById(i),pc=(x,d=1)=>(100*x).toFixed(d)+"%",base="../data/e47-image/",NAME={e47:"E₄₇",alt:"Its twin, 47",weight:"Same weights, 47",random:"Random, 47",full:"All 125",rings:"90 ring strengths"};
const[L,R]=await Promise.all(["lines.json","results.json"].map(f=>fetch(base+f).then(r=>r.json())));
const row=(k,c)=>`<tr${k==="e47"?' class="us"':""}><th scope="row">${NAME[k]}</th>${c.map(x=>`<td>${x}</td>`).join("")}</tr>`,kept=(e,s)=>1-(e/s)**2;
const table=(E,s,note,best)=>{$("tab").innerHTML=Object.keys(E).map(k=>row(k,[pc(kept(E[k][0],s)),pc(E[k][1])])).join("");$("tabn").textContent=note;$("bestk").textContent=pc(kept(best,s));};
const saved=k=>table(Object.fromEntries(["e47","alt","weight","random","full"].map(n=>[n,[R.learned[n].error[k].mean,R.learned[n].concentration.mean]])),R.spread[k],`Mean of ${R.seeds} trainings on ${R.train_patches.toLocaleString("en")} squares of 12 by 12, tested on ${R.test_patches[k].toLocaleString("en")} new ones.`,R.best_rank47[k]);
saved("brussels");
const T=R.turn.noise,tt=T2=>$("tt").innerHTML=["e47","alt","weight","random","full","rings"].map(k=>row(k,T2.map(t=>pc(t[k].mean??t[k],0)))).join("");
tt([T["0"],T["0.1"],T["0.2"]]);
$("gain").innerHTML=`<b>With more grain, E₄₇ finds ${pc(T["0.2"].e47.mean,0)} of the letters. All 125 numbers find ${pc(T["0.2"].full.mean,0)}, and a random 47 finds ${pc(T["0.2"].random.mean,0)}.</b> E₄₇ beat the full 125 in ${T["0.2"].e47_better_than_full_runs} runs out of ${R.turn.runs}: the smaller space leaves some of the grain behind.`;
function paint(c,im){c.width=im.w;c.height=im.h;const g=c.getContext("2d"),d=g.createImageData(im.w,im.h);for(let i=0;i<im.a.length;i++){const t=Math.min(1,Math.max(0,im.a[i]));d.data[4*i]=236-190*t;d.data[4*i+1]=226-192*t;d.data[4*i+2]=206-180*t;d.data[4*i+3]=255;}g.putImageData(d,0,0);}
const line=n=>X.decode(L.find(l=>l.name===n)),train=L.filter(l=>l.role==="train").map(X.decode);let test,learn=train,own=false,W=null;
function choose(n){const l=L.find(q=>q.name===n);test=X.decode(l);learn=train;own=false;paint($("orig"),test);$("cred").textContent=`${l.shelf}. ${l.licence}`;$("pics").innerHTML="";saved(n.split("-")[0]);}
choose($("what").value);$("what").onchange=()=>{halt();choose($("what").value);};
$("file").onchange=async e=>{const f=e.target.files[0];if(!f)return;halt();try{const b=await createImageBitmap(f),w=Math.min(560,b.width),h=Math.round(b.height*w/b.width),c=document.createElement("canvas");c.width=w;c.height=Math.min(h,320);const g=c.getContext("2d",{willReadFrequently:true});g.drawImage(b,0,0,w,h);
  const d=g.getImageData(0,0,w,c.height).data,a=new Float64Array(w*c.height);for(let i=0;i<a.length;i++)a[i]=.299*d[4*i]+.587*d[4*i+1]+.114*d[4*i+2];const im=X.normal(a,w,c.height),cut=Math.floor(w*.65),part=(x0,x1)=>{const o={w:x1-x0,h:im.h,a:new Float64Array((x1-x0)*im.h)};for(let y=0;y<im.h;y++)for(let x=x0;x<x1;x++)o.a[y*o.w+x-x0]=im.a[y*w+x];return o;};
  const l=part(0,cut),t=part(cut,w);if(X.patches(l).length<200||X.patches(t).length<60)throw 0;learn=[l];test=t;own=true;paint($("orig"),im);$("cred").textContent="Your photograph. It learns from the left two thirds and is tested on the rest.";$("pics").innerHTML="";$("say").textContent="Ready. Press Train it here.";}catch{$("say").textContent="That picture has too little writing in it, or could not be read. Try a close crop of a few lines.";}};
function halt(){if(W){W.terminate();W=null;}$("go").disabled=false;$("again").disabled=false;$("stop").hidden=true;}
$("stop").onclick=()=>{halt();$("say").textContent="Stopped.";};
$("go").onclick=()=>{halt();$("go").disabled=true;$("stop").hidden=false;$("pics").innerHTML="";const names=["e47","random","full","alt","weight"],E={},steps=400;let best=1,note="";const s=X.rmse(new Float64Array(X.D*X.D),X.stats(X.patches(test),X.stats(learn.flatMap(i=>X.patches(i))).mu).C);
  W=new Worker("../assets/e47-encoder.js");W.onerror=()=>{halt();$("say").textContent="Your browser could not run the training. The saved results are below.";};
  W.onmessage=({data:m})=>{if(m.kind==="start"){best=m.best;note=`Trained just now on your device: ${m.ntrain.toLocaleString("en")} squares, tested on ${m.ntest.toLocaleString("en")} new ones.`;}
    if(m.kind==="tick")$("say").textContent=`${NAME[m.nm]}: step ${m.s} of ${steps}. Kept ${pc(kept(m.err,s))}. In the space ${pc(m.eta)}.`;
    if(m.kind==="done"){E[m.nm]=[m.err,m.eta];if(m.nm==="e47"||m.nm==="full"){const f=document.createElement("figure"),c=document.createElement("canvas"),t=document.createElement("figcaption");paint(c,m.picture);t.innerHTML=`<b>${m.nm==="e47"?"Rebuilt from E₄₇.":"Rebuilt from all 125."}</b> Kept ${pc(kept(m.err,s))}.`;f.append(c,t);f.style.marginBottom="1rem";$("pics").append(f);}
      table(Object.fromEntries(["e47","alt","weight","random","full"].filter(k=>E[k]).map(k=>[k,E[k]])),s,note,best);}
    if(m.kind==="error"){halt();$("say").textContent="The training stopped: "+m.message;}
    if(m.kind==="end"){halt();$("say").textContent="Done. The table below now shows your run.";}};
  W.postMessage({kind:"train",train:learn,test,names,seed:own?1:0,steps});};
/* turning letter */
const page=line("brussels-f138v-promise"),B1=X.basis("e47"),B2=X.basis("random",47),mix=X.mixture(X.rng(3)),pts=X.points(page,60,X.rng(11));let n=0,a0,b0;
const fp=t=>{const z=X.code(X.harmonics(page,pts[n][0],pts[n][1],t),mix);return[X.fingerprint(z,B1),X.fingerprint(z,B2)];},moved=(a,b)=>Math.sqrt(a.reduce((s,x,i)=>s+(x-b[i])**2,0));
function bars(c,f,col,ref){const g=c.getContext("2d");g.clearRect(0,0,940,150);const m=Math.max(...ref)*1.25;f.forEach((x,i)=>{g.fillStyle=col;const h=Math.min(1,x/m)*140;g.fillRect(4+i*20,148-h,14,h);});}
/* The slider turns the picture by t; each frame is resampled from the photograph. */
function turn(){const d=+$("ang").value,t=d*Math.PI/180,[a,b]=fp(-t);$("deg").textContent=d+"°";bars($("f1"),a,"#8c2f27",a0);bars($("f2"),b,"#103b3c",b0);$("c1").textContent=pc(moved(a,a0),0);$("c2").textContent=pc(moved(b,b0),0);
  const c=$("let"),g=c.getContext("2d"),q=80,im=g.createImageData(q,q),o={w:page.w,h:page.h,a:page.a};for(let y=0;y<q;y++)for(let x=0;x<q;x++){const u=(x-q/2)/q*18,v=(y-q/2)/q*18,k=4*(y*q+x),r=Math.hypot(u,v);if(r>8.6){im.data[k+3]=0;continue;}const X0=pts[n][0]+u*Math.cos(t)+v*Math.sin(t),Y0=pts[n][1]-u*Math.sin(t)+v*Math.cos(t),xi=Math.min(o.w-2,Math.max(0,X0|0)),yi=Math.min(o.h-2,Math.max(0,Y0|0)),fx=Math.min(1,Math.max(0,X0-xi)),fy=Math.min(1,Math.max(0,Y0-yi)),p=yi*o.w+xi,s=(1-fy)*((1-fx)*o.a[p]+fx*o.a[p+1])+fy*((1-fx)*o.a[p+o.w]+fx*o.a[p+o.w+1]);im.data[k]=236-190*s;im.data[k+1]=226-192*s;im.data[k+2]=206-180*s;im.data[k+3]=255;}
  const s=document.createElement("canvas");s.width=s.height=q;s.getContext("2d").putImageData(im,0,0);g.clearRect(0,0,240,240);g.drawImage(s,0,0,240,240);}
function letter(){[a0,b0]=fp(0);turn();}
$("ang").oninput=turn;$("next").onclick=()=>{n=(n+1)%pts.length;letter();};letter();
$("again").onclick=()=>{halt();$("again").disabled=true;const acc=[],noises=[0,.1,.2];let k=0;const seed=1000+Math.floor(Math.random()*1e6);W=new Worker("../assets/e47-encoder.js");const send=()=>W.postMessage({kind:"turn",test:page,seed,noise:noises[k],n:300,runs:3,names:["e47","alt","weight","random","full","rings"]});
  W.onerror=()=>{halt();$("sayt").textContent="Your browser could not run it. The saved results stand above.";};
  W.onmessage=({data:m})=>{if(m.kind==="turn"){(acc[k]=acc[k]||[]).push(m.out);$("sayt").textContent=`Round ${k*3+m.s} of 9.`;}if(m.kind==="error"){halt();$("sayt").textContent=m.message;}if(m.kind==="turned"){if(++k<3)return send();halt();tt(acc.map(v=>Object.fromEntries(Object.keys(v[0]).map(q=>[q,v.reduce((s,o)=>s+o[q],0)/v.length]))));$("sayt").textContent=`Done. The table shows three fresh runs from your device, seed ${seed}.`;}};send();};
})();
