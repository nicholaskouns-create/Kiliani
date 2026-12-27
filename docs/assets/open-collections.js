(() => {
'use strict';
const $=id=>document.getElementById(id), dialog=document.querySelector('dialog');
const make=(type,t='')=>{const n=document.createElement(type); n.textContent=t;return n};
const link=(text,href)=>{const a=make('a',text);a.href=href;return a};
const file=id=>'https://drive.google.com/file/d/'+id+'/view';
const folder=id=>'https://drive.google.com/drive/folders/'+id;
const size=b=>b>=1e6?(b/1e6).toFixed(2)+' MB':b>=1000?(b/1000).toFixed(1)+' kB':b+' B';
let data,url,cacheKey,cache,generation=0;
async function bytes(path){
 if(cacheKey===path)return cache;
 const res=await fetch(path);
 if(!res.ok)throw Error('Source unavailable. Try the original archive.');
 const a=new Uint8Array(await res.arrayBuffer());
 cacheKey=path;cache=a;return a;
}
async function expand(a,format){
 const stream=new Blob([a]).stream().pipeThrough(new DecompressionStream(format));
 return new Uint8Array(await new Response(stream).arrayBuffer());
}
async function openSource(group,row){
 const [name,length,hash,offset,direct]=row, ticket=++generation;
 $('filename').textContent=name.split('/').pop();
 $('save').hidden=true;$('preview').textContent='';$('result').textContent='Opening source…';dialog.showModal();
 try{
  let a=await bytes(direct||group.zip);
  if(offset){
   const [start,count,method]=offset;
   a=a.subarray(start,start+count);
   if(method===8)a=await expand(a,'deflate-raw');
  }
  if(a[0]===31&&a[1]===139)a=await expand(a,'gzip');
  const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',a)),x=>x.toString(16).padStart(2,'0')).join('');
  if(digest!==hash||a.length!==length)throw Error('File integrity check failed. Use the original archive.');
  if(ticket!==generation)return;
  $('result').textContent=size(length)+' · SHA-256 verified';
  url=URL.createObjectURL(new Blob([a],{type:'application/octet-stream'}));
  $('save').href=url;$('save').download=$('filename').textContent;$('save').hidden=false;
  $('preview').textContent=new TextDecoder().decode(a.slice(0,45000))+(length>45000?'\n… Download for the complete file.':'');
 }catch(e){if(ticket===generation)$('result').textContent=e.message+' Open the collection in Drive if your browser cannot decompress it.'}
}
$('close').onclick=()=>dialog.close();
dialog.onclose=()=>{generation++;if(url)URL.revokeObjectURL(url)};
function item(name,sub,b,action){
 const div=make('div');div.className='row';
 const n=make('span',name);n.append(make('small',sub));
 div.append(n,make('span',size(b)),action);return div;
}
const label=k=>k.replaceAll('-',' ').replace(/^./,x=>x.toUpperCase());
let matches=[],pos=0;
function more(){
 for(const [k,g,row] of matches.slice(pos,pos+40)){
  const [name,b,,offset,direct,id]=row;
  const action=offset||direct?make('button','Open file'):id?link('Open in Drive ↗',file(id)):link('Open parts ↗',folder(g.folder));
  if(offset||direct)action.onclick=()=>openSource(g,row);
  $('list').append(item(name,label(k),b,action));
 }
 pos+=40;$('more').hidden=pos>=matches.length;
}
function render(){
 const k=$('group').value,q=$('find').value.toLowerCase().trim().split(/\s+/);
 $('folders').replaceChildren();$('list').replaceChildren();pos=0;matches=[];
 for(const [key,g] of Object.entries(data.groups)){
  if(k&&key!==k)continue;
  if(k){
   $('folders').append(link('Expanded folder ↗',folder(g.folder)));
   if(g.zip)$('folders').append(link('Original ZIP',g.zip));
   if(g.original)$('folders').append(link('Source on Drive ↗',file(g.original)));
  }
  for(const row of g.files)if(q.every(t=>(label(key)+' '+row[0]).toLowerCase().includes(t)))matches.push([key,g,row]);
 }
 $('summary').textContent=matches.length.toLocaleString()+(matches.length===1?' file · ':' files · ')+size(matches.reduce((n,x)=>n+x[2][1],0));
 more();
}
fetch('assets/open-collections.json').then(r=>r.json()).then(d=>{
 data=d;
 for(const k of Object.keys(d.groups).sort())$('group').add(new Option(label(k)+' ('+d.groups[k].files.length+')',k));
 for(const [name,id,b] of d.drive.sort((a,b)=>a[0].localeCompare(b[0])))$('originals').append(item(name,'Source',b,link('Drive ↗',file(id))));
 $('group').onchange=render;$('find').oninput=render;$('more').onclick=more;render();
}).catch(()=>{$('summary').textContent='Index unavailable. Open the expanded collections above.'});
})();
