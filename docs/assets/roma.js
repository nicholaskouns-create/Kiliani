'use strict';
(() => {
  const get = id => document.getElementById(id);
  const say = message => get('state').textContent = message;
  const days = [...document.querySelectorAll('article')];
  const forms = new Map();
  const schema = 'kiliani.roma.2027.v1';
  const base = 'https://nicholaskouns-create.github.io/Kiliani/';
  const image = 'https://digi.vatlib.it/iiifimage/MSS_Vat.lat.8565/Vat.lat.8565_0382_pa_0375.jp2/full/full/0/default.jpg';
  let dirty = false, pending = 0;
  function changed() { dirty = true; say('Unsaved work · download the complete notebook before leaving.'); }
  window.addEventListener('beforeunload', e => {
    if (dirty || pending) { e.preventDefault(); e.returnValue = true; }
  });
  function download(name, data, mime="application/json") {
    if (pending) { alert('Wait for the photos to finish loading.'); return; }
    const link = document.createElement('a');
    link.href = URL.createObjectURL(new Blob([typeof data === "string" ? data : JSON.stringify(data,null,2)],{type:mime}));
    link.download = name;
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 60000);
  }
  function record(id) {
    const form = forms.get(id);
    return {date:id, ...Object.fromEntries(form.fields.map(el => [el.name,el.value])), photos:form.photos};
  }
  function read(file) {
    return new Promise((resolve,reject) => {
      const r = new FileReader();
      r.onerror = reject;
      r.onload = () => resolve({name:file.name,data:r.result});
      r.readAsDataURL(file);
    });
  }
  const valid = p => typeof p?.name === 'string' && typeof p.data === 'string' &&
    /^data:image\/(jpeg|png|webp|heic|heif);base64,[a-z0-9+/]+=*$/i.test(p.data);
  for (const day of days) {
    const id = day.id;
    const pane = day.querySelector('.entry');
    const locus = id === '2027-03-10';
    pane.insertAdjacentHTML('beforeend',`
      <label>Manuscript, shelfmark or object<input name="object"></label>
      <label>Evidence<select name="evidence"><option>Question</option><option>Printed edition</option><option>Catalogue</option><option>Digital image</option><option>Original examined</option><option>Interpretation</option><option>Unavailable</option></select></label>
      <label>Observation<textarea name="observation" rows="4"></textarea></label>
      <label>Alternative reading or follow-up<textarea name="alternative" rows="2"></textarea></label>
      <label>Rights and restrictions<input name="rights"></label>
      <label>Annotation target URL<input name="target" type="url"></label>
      <label>Attach permitted photos<input type="file" multiple accept="image/jpeg,image/png,image/webp,image/heic,image/heif"></label>
      <div class="photos"></div><p role="status"></p><div class="refs"><button>Download day</button><button>Export W3C annotation</button></div>`);
    const fields = [...pane.querySelectorAll('[name]')];
    const form = {fields,photos:[]};
    forms.set(id,form);
    const note = pane.querySelector('[role=status]');
    const defaultTarget = locus ? image : day.querySelector('.refs a').href;
    form.reset = data => {
      for (const el of fields) el.value = data?.[el.name] ?? (el.name === 'target' ? defaultTarget : el.name === 'evidence' ? 'Question' : '');
      form.photos = data?.photos ?? [];
      show();
    };
    function show() {
      const box = pane.querySelector('.photos');
      box.replaceChildren();
      form.photos.forEach((photo,i) => {
        const a = document.createElement('a'), remove = document.createElement('button');
        a.download = photo.name;
        a.href = photo.data;
        a.textContent = photo.name;
        remove.textContent = 'Remove';
        remove.onclick = () => { form.photos.splice(i,1); show(); changed(); };
        box.append(a,remove,document.createElement('br'));
      });
      note.textContent = form.photos.length+' photos · save changes before leaving.';
    }
    form.reset();
    pane.oninput = changed;
    const pick = pane.querySelector('[type=file]');
    pick.onchange = async () => {
      pending++;
      pick.disabled = true;
      note.textContent = 'Reading files…';
      try {
        const photos = await Promise.all([...pick.files].map(read));
        if (!photos.every(valid)) throw Error();
        form.photos.push(...photos);
        show(); changed();
      } catch { note.textContent = 'Could not add this selection. Use JPEG, PNG, WebP, HEIC or HEIF.'; }
      finally { pending--; pick.value=''; pick.disabled=false; }
    };
    const [save,annotate] = pane.querySelectorAll('.refs button');
    save.onclick = () => download(id+'.json',{schema,days:[record(id)]});
    annotate.onclick = () => {
      const item = record(id);
      if (!item.observation.trim() && !item.alternative.trim()) { note.textContent='Enter an observation or alternative first.'; return; }
      try { if (new URL(item.target).protocol !== 'https:') throw Error(); }
      catch { note.textContent='Enter an absolute HTTPS target.'; return; }
      const target = locus && item.target === image ?
        {type:'SpecificResource',source:image,selector:{type:'FragmentSelector',conformsTo:'http://www.w3.org/TR/media-frags/',value:'xywh=pixel:1390,1777,835,101'}} : item.target;
      const value = [item.date,item.object,item.evidence,item.observation,item.alternative && 'Alternative / follow-up · '+item.alternative,item.rights].filter(Boolean).join('\n');
      download(id+'-annotation.json',{'@context':'http://www.w3.org/ns/anno.jsonld',type:'Annotation',motivation:'commenting',body:{type:'TextualBody',value,format:'text/plain'},target});
    };
  }
  get('save').onclick = () => {
    if (pending) return say('Wait for photos to finish loading.');
    download('Kiliani-Roma-2027.json',{schema,agenda:base+'data/roma-2027.json',days:days.map(d=>record(d.id))});
    dirty=false; say('Download requested. Verify the file before closing.');
  };
  get('restore').onchange = async e => {
    const input = e.target;
    if (!input.files.length) return;
    try {
      const data = JSON.parse(await input.files[0].text());
      if (data.schema!==schema || !Array.isArray(data.days) || !data.days.length ||
          new Set(data.days.map(d=>d.date)).size!==data.days.length ||
          !data.days.every(d=>forms.has(d.date) && Array.isArray(d.photos) && d.photos.every(valid) &&
          forms.get(d.date).fields.every(el=>typeof d[el.name]==='string' &&
            (el.tagName!=='SELECT' || [...el.options].some(o=>o.value===d[el.name]))))) throw Error();
      if (pending) return say('Wait for photos to finish loading.');
      if (!confirm('Replace entries for '+data.days.length+' matching date(s)? Save any work you wish to keep first.')) return;
      for (const d of data.days) forms.get(d.date).reset(d);
      if (data.days.length===days.length) dirty=false;
      say('Loaded '+data.days.length+' day(s). Open a date’s observations to review.');
    } catch { say('Could not read a Rome notebook or day file. Check the file and try again.'); }
    finally { input.value=''; }
  };
  const columns = ['date','object','evidence','observation','alternative','rights','target'];
  get('csv').onclick = () => {
    const quote = text => '"' + text.replace(/^([\s]*[=+@-])/, "'$1").replaceAll('"','""') + '"';
    const rows = days.map(day => {
      const data = record(day.id);
      return columns.map(k=>quote(data[k])).join(',');
    });
    download('Roma-notes.csv',[columns.join(','),...rows].join('\r\n'),'text/csv');
  };
  get('tei').onclick = () => {
    const xml = new DOMParser().parseFromString(
      '<TEI xmlns="http://www.tei-c.org/ns/1.0"><teiHeader><fileDesc><titleStmt><title>Roma MMXXVII · Field notes</title></titleStmt><publicationStmt><p>Private working copy</p></publicationStmt><sourceDesc><p>Independent field notebook</p></sourceDesc></fileDesc></teiHeader><text><body/></text></TEI>', 'application/xml');
    const add = (parent,name) => parent.appendChild(xml.createElementNS(xml.documentElement.namespaceURI,name));
    for (const day of days) {
      const data = record(day.id);
      const div = add(xml.querySelector('body'),'div');
      div.setAttribute('n',day.id);
      add(div,'head').textContent = day.querySelector('h2').textContent;
      for (const name of columns.slice(1)) {
        if (!data[name]) continue;
        const note = add(add(div,'p'),'note');
        note.setAttribute('type',name);
        note.textContent = data[name];
      }
    }
    download('Roma-notes.xml',new XMLSerializer().serializeToString(xml),'application/tei+xml');
  };
  get('print').onclick = () => window.print();
})();
