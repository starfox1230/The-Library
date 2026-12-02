import {kinds,names,key,monthly,recommend} from './engine.js';
const $=id=>document.getElementById(id),date=d=>new Date(d+'T12:00Z').toLocaleDateString('en-US',{weekday:'short',month:'short',day:'numeric',timeZone:'UTC'}),money=n=>'$'+n.toLocaleString(),say=t=>$('notice').textContent=t;
const opt=(v,t)=>new Option(t,v);let p,s,h=[],busy=false,visibleSig='',lastTab=null;
function tag(t,v){const n=document.createElement(t);n.textContent=v;return n}
function button(t,fn,c){const b=tag('button',t);b.onclick=fn;if(c)b.className=c;return b}
function write(){return chrome.storage.local.set({desk:s,undo:h}).catch(()=>say('Local save failed. Keep panel open.'))}
function act(fn){h.push(JSON.stringify({mark:s.mark,rank:s.rank,round:s.round,rule:s.rule,goals:s.goals,soccer:s.soccer}));if(h.length>35)h.shift();fn();write();draw()}
function mark(id,status){act(()=>{s.mark[id]={status,round:s.round}})}
function row(k,d,why,mode){const id=key(k,d),box=tag('div','');box.className='row';box.append(tag('b',date(d)+' · '+money(p.slots[k][d])));if(why)box.append(tag('small',why));const a=tag('div','');a.className='act';const ob=s.seen[id];a.append(tag('small',s.mark[id]?.status||(!ob?'Not verified':ob.v+' seen '+new Date(ob.at).toLocaleTimeString([],{hour:'2-digit',minute:'2-digit'}))));
 if(!s.mark[id]){a.append(button('Mine',()=>mark(id,'mine'),'mine'),button('Taken',()=>mark(id,'taken')))}else a.append(button('Unmark',()=>act(()=>delete s.mark[id])));
 const arr=s.rank[k],i=arr.indexOf(d);
 if(mode==='rank'){for(const [v,j]of [['↑',i-1],['↓',i+1]]){const b=button(v,()=>act(()=>{[arr[i],arr[j]]=[arr[j],arr[i]]}));b.disabled=!arr[j];a.append(b)}a.append(button('Park',()=>act(()=>arr.splice(i,1))))}
 if(mode==='available')a.append(button('Rank',()=>act(()=>arr.push(d))));box.append(a);return box}
function draw(){const sum=monthly(p,s);$('months').replaceChildren(...Object.keys(s.goals).sort().map(m=>{const n=tag('div',new Date(m+'-15T12:00Z').toLocaleDateString('en-US',{month:'short',timeZone:'UTC'})+' '+money(sum[m]||0)+' / '+money(s.goals[m]));n.className='chip';return n}));$('round').textContent='Your turn '+s.round;$('undo').disabled=!h.length;$('best').replaceChildren();
 for(const k of kinds){const a=tag('article',''),n=Object.entries(s.mark).filter(([id,v])=>v.round===s.round&&v.status==='mine'&&id.startsWith(k+'|')).length;a.append(tag('h3',names[k]+' · '+n+'/2'));const rec=recommend(p,s,k);for(const x of rec.slice(0,3))a.append(row(k,x.d,x.reason,''));if(!rec.length)a.append(tag('p',n>=2?'Category filled this turn.':'No eligible ranked option. Review other dates below.'));$('best').append(a)}
 const k=$('kind').value,f=$('filter').value,ds=f==='rank'?s.rank[k]:Object.keys(p.slots[k]).filter(d=>f==='ledger'?s.mark[key(k,d)]:!s.rank[k].includes(d)&&!s.mark[key(k,d)]).sort();$('rows').replaceChildren(...ds.map(d=>row(k,d,'',f)));$('rule').value=s.rule;$('soccer').value=s.soccer;
 for(const input of $('goals').querySelectorAll('input'))if(document.activeElement!==input)input.value=s.goals[input.dataset.month]}
async function scan(force=false){if(busy||!p)return;busy=true;try{const [t]=await chrome.tabs.query({active:true,currentWindow:true});const r=await chrome.tabs.sendMessage(t.id,{type:'scan'});if(r.room!==p.room||!Object.keys(r.seen||{}).length){$('live').textContent='Manual mode · '+(r.info||'No matching board');return}const now=Date.now(),sig=JSON.stringify(r.seen);for(const [id,v]of Object.entries(r.seen)){const [k,d]=id.split('|');if(p.slots[k]?.[d])s.seen[id]={v,at:now}}
 $('live').textContent='Calendar observed '+new Date(now).toLocaleTimeString()+' · '+Object.keys(r.seen).length+' labels';if(force||sig!==visibleSig||lastTab!==t.id){visibleSig=sig;lastTab=t.id;write();draw()}
 }catch{$('live').textContent='Manual mode · open or refresh the Schedultary draft tab.'}finally{busy=false}}
async function start(){const res=await fetch(chrome.runtime.getURL('local-plan.json'));if(!res.ok)throw Error('Personal plan not found.');p=await res.json();const saved=await chrome.storage.local.get(['desk','undo']);s=saved.desk||{rank:structuredClone(p.rank),goals:{...p.goals},round:1,mark:{},seen:{},soccer:p.soccer||'',rule:'date'};h=saved.undo||[];for(const k of kinds)$('kind').add(opt(k,names[k]));$('kind').onchange=$('filter').onchange=draw;
 $('undo').onclick=()=>{if(h.length){Object.assign(s,JSON.parse(h.pop()));write();draw()}};
 $('next').onclick=()=>act(()=>s.round++);
 $('sync').onclick=()=>scan(true);$('clear').onclick=()=>{s.seen={};visibleSig='';write();draw();say('Observations cleared. Current visible category may be read again.')};
 for(const m of Object.keys(s.goals)){const label=tag('label',m+' target $ '),i=document.createElement('input');i.type='number';i.min=0;i.max=50000;i.dataset.month=m;label.append(i);$('goals').append(label)}
 $('prefs').onclick=()=>{const inputs=[...$('goals').querySelectorAll('input')];if(inputs.some(i=>!i.value||!i.checkValidity()))return say('Enter a valid target for each month.');act(()=>{for(const i of inputs)s.goals[i.dataset.month]=+i.value;s.rule=$('rule').value;s.soccer=$('soccer').value});say('Preferences saved.')};
 $('protect').textContent=p.protection;$('importer').onchange=async e=>{try{const f=e.target.files[0];if(!f)return;const html=await f.text(),m=html.match(/<script id="data" type="application\/json">([^<]+)<\/script>/);const source=JSON.parse(m[1]).initial;const rank={};for(const k of kinds)rank[k]=[...new Set(source[k].filter(x=>x.on&&Object.hasOwn(p.slots[k],x.d)).map(x=>x.d))];act(()=>s.rank=rank);say('Edited rank order imported.')}catch{say('Not a supported exported rank board.')}};
 draw();scan(true);setInterval(()=>scan(),3500)}
start().catch(e=>{say(e.message);$('live').textContent='Plan could not load'});
