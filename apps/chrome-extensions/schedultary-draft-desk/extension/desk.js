import {kinds,names,key,monthly,recommend,ownership,pressure} from './engine.js';
import {sheetState,sheetLabel} from './sheet-feed.js';
import {bindGuide} from './manual-guide.js';
const $=id=>document.getElementById(id),date=d=>new Date(d+'T12:00Z').toLocaleDateString('en-US',{weekday:'short',month:'short',day:'numeric',timeZone:'UTC'}),money=n=>'$'+n.toLocaleString(),say=t=>$('notice').textContent=t;
const opt=(v,t)=>new Option(t,v);let p,s,h=[],busy=false,source='schedultary',feed;
const readState=()=>source==='sheets'?sheetState(s,feed):s;
function tag(t,v){const n=document.createElement(t);n.textContent=v;return n}
function button(t,fn,c){const b=tag('button',t);b.onclick=fn;if(c)b.className=c;return b}
function write(){const {board,...desk}=s;return chrome.storage.local.set({desk,undo:h}).catch(()=>say('Local save failed. Keep panel open.'))}
function act(fn){h.push(JSON.stringify({mark:s.mark,rank:s.rank,round:s.round,rule:s.rule,goals:s.goals,soccer:s.soccer}));if(h.length>35)h.shift();fn();write();draw()}
function mark(id,status){act(()=>{s.mark[id]={status,round:s.round,at:Date.now()}})}
function row(k,d,why,mode){const id=key(k,d),box=tag('div','');box.className='row';box.append(tag('b',date(d)+' · '+money(readState().board?.[id]?.pay??p.slots[k][d])));if(why)box.append(tag('small',why));const a=tag('div','');a.className='act';const state=readState(),auto=state.board?.[id],entry=ownership(state)[id],ob=auto?{v:auto.status,at:auto.at}:state.seen[id];a.append(tag('small',entry?(entry.status+' · '+(entry.source||'local correction')):(!ob?'Not verified':ob.v+' seen '+new Date(ob.at).toLocaleTimeString([],{hour:'2-digit',minute:'2-digit'}))));
 const manual=tag('details','');manual.className='manual';manual.append(tag('summary','Correct locally'),button('Mine',()=>mark(id,'mine'),'mine'),button('Taken',()=>mark(id,'taken')));if(s.mark[id])manual.append(button('Undo correction',()=>act(()=>delete s.mark[id])));if(source!=='sheets')a.append(manual);
 const arr=s.rank[k],i=arr.indexOf(d);
 if(mode==='rank'){for(const [v,j]of [['↑',i-1],['↓',i+1]]){const b=button(v,()=>act(()=>{[arr[i],arr[j]]=[arr[j],arr[i]]}));b.disabled=!arr[j];a.append(b)}a.append(button('Park',()=>act(()=>arr.splice(i,1))))}
 if(mode==='available')a.append(button('Rank',()=>act(()=>arr.push(d))));box.append(a);return box}
function showReview(open){
 const enabled=source==='sheets',frame=$('turn-frame'),toggle=$('review-toggle');
 $('turn-link').hidden=!enabled;
 if(open&&enabled&&!frame.hasAttribute('src'))frame.src='turn.html';
 frame.hidden=!enabled||!open;
 toggle.setAttribute('aria-expanded',String(!frame.hidden));
 toggle.textContent=frame.hidden?'Review my picks':'Hide pick review';
}
function draw(){showReview(!$('turn-frame').hidden);drawSupply();const state=readState(),marks=ownership(state),sum=monthly(p,state);$('source').value=source;$('sync').textContent=source==='sheets'?'Refresh sheet':'Read board';$('source-help').textContent=source==='sheets'?'Read-only feed · edit the real workbook directly. Turn limits are not inferred from cell assignments.':'Dated picks update automatically from the visible draft. Make actual picks in Schedultary.';$('months').replaceChildren(...Object.keys(s.goals).sort().map(m=>{const n=tag('div',new Date(m+'-15T12:00Z').toLocaleDateString('en-US',{month:'short',timeZone:'UTC'})+' '+money(sum[m]||0)+' / '+money(s.goals[m]));n.className='chip';return n}));$('round').textContent='Your turn '+s.round;$('undo').disabled=!h.length;$('best').replaceChildren();
 for(const k of kinds){const a=tag('article',''),n=Object.entries(marks).filter(([id,v])=>v.round===s.round&&v.status==='mine'&&id.startsWith(k+'|')).length;a.append(tag('h3',names[k]+(source==='sheets'?'':(' · '+n+'/2'))));const rec=recommend(p,state,k);for(const x of rec.slice(0,3))a.append(row(k,x.d,x.reason,''));if(!rec.length)a.append(tag('p',n>=2?'Category filled this turn.':'No eligible ranked option. Review other dates below.'));$('best').append(a)}
 const k=$('kind').value,f=$('filter').value,ds=f==='rank'?s.rank[k]:Object.keys(p.slots[k]).filter(d=>f==='ledger'?(marks[key(k,d)]||s.board?.[key(k,d)]?.status==='unavailable'):!s.rank[k].includes(d)&&!marks[key(k,d)]).sort();$('rows').replaceChildren(...ds.map(d=>row(k,d,'',f)));$('rule').value=s.rule;$('soccer').value=s.soccer;
 for(const input of $('goals').querySelectorAll('input'))if(document.activeElement!==input)input.value=s.goals[input.dataset.month]}
async function scan(force=false){if(busy||!p)return;busy=true;try{
 if(source==='sheets'){if(force)$('live').textContent='Checking Google Sheets…';await chrome.runtime.sendMessage({type:'refresh-sheet',force});if(source==='sheets')$('live').textContent=sheetLabel(feed);return}
 const [t]=await chrome.tabs.query({active:true,currentWindow:true}),r=await chrome.tabs.sendMessage(t.id,{type:'scan',config:{room:p.room,draftName:p.draftName,ownerName:p.ownerName,year:Object.keys(p.goals)[0].slice(0,4)}});
 if(r.room!==p.room){$('live').textContent='Not reading this room · showing last observations';return}
 await chrome.runtime.sendMessage({type:'observed',report:r});
 const n=Object.keys(r.facts||{}).length;
 const known=Object.values(ownership(s)).filter(x=>x.status==='mine').length;
 $('live').textContent=(n?'Watching draft · '+n+' visible shift records':'Watching draft · no dated shift records visible here')+' · '+(r.confirmed!=null?'site confirms '+r.confirmed+(known!==r.confirmed?' ('+known+' identified here)':'')+' · ':'')+new Date().toLocaleTimeString();
 }catch{$('live').textContent=source==='sheets'?sheetLabel({...feed,checkedAt:Date.now(),problem:true}):'Last observations only · open the Schedultary draft tab.'}finally{busy=false}}
function drawSupply(){
 const data=pressure(p,readState());$('supply').replaceChildren(...Object.entries(data).sort().map(([m,x])=>{
 const el=tag('details','');el.className='supply';el.dataset.level=x.level;
 const title=tag('summary',new Date(m+'-15T12:00Z').toLocaleDateString('en-US',{month:'short',timeZone:'UTC'})+' · '+x.level+' — '+x.days.length+' preferred dates'+(x.lost?' · '+x.lost+' lost':''));
 const subtitle=tag('small',x.short?money(x.short)+' short even if all remaining preferred picks land':x.gap?money(x.cushion)+' preferred cushion over target':'Monthly target reached');
 const blocks=tag('div','');blocks.className='weeks';
 for(let b=0;b<5;b++){const count=x.days.filter(d=>Math.floor((+d.slice(-2)-1)/7)===b).length;
 const cell=tag('span',count+'');cell.dataset.density=Math.min(3,count);if(b*7+1>new Date(+m.slice(0,4),+m.slice(5),0).getDate()){cell.textContent='–';cell.title='No dates in this bin';blocks.append(cell);continue}cell.title='Days '+(b*7+1)+'–'+Math.min(b*7+7,new Date(+m.slice(0,4),+m.slice(5),0).getDate())+': '+count+' remaining preferred dates';blocks.append(cell)}
 const detail=tag('p',x.open+' last seen open · '+x.unverified+' not verified open · '+x.lost+' preferred dates lost. '+x.backups+' other eligible dates outside the remaining rank list; '+x.easier+' fit the weekday, soccer, late-Thursday and planned-workweek preferences.');
 title.append(subtitle,blocks);el.append(title,detail,tag('small','Remaining preferred dates: '+(x.days.map(date).join(' · ')||'none')));
 if(expanded.has(m))el.open=true;el.ontoggle=()=>{if(!el.isConnected)return;if(el.open)expanded.add(m);else expanded.delete(m)};return el;
 }))}
const expanded=new Set();
async function start(){const res=await fetch(chrome.runtime.getURL('local-plan.json'));if(!res.ok)throw Error('Personal plan not found.');p=await res.json();bindGuide($('manual-guide'),p);const saved=await chrome.storage.local.get(['desk','undo','board','sourceMode','sheetFeed']);s=saved.desk||{rank:structuredClone(p.rank),goals:{...p.goals},round:1,mark:{},seen:{},soccer:p.soccer||'',rule:'date'};s.board=saved.board||{};h=saved.undo||[];source=saved.sourceMode||'schedultary';feed=saved.sheetFeed;
 chrome.storage.onChanged.addListener((changes,area)=>{if(area!=='local')return;if(changes.board)s.board=changes.board.newValue||{};const prev=feed;if(changes.sheetFeed)feed=changes.sheetFeed.newValue;if(changes.sourceMode){source=changes.sourceMode.newValue||'schedultary';draw();scan(true)}else if(changes.board&&source!=='sheets'||changes.sheetFeed&&source==='sheets'&&prev?.changeAt!==feed?.changeAt)draw();if(source==='sheets'&&changes.sheetFeed)$('live').textContent=sheetLabel(feed)});
 const frame=$('turn-frame');
 $('review-toggle').onclick=()=>showReview(frame.hidden);
 window.addEventListener('message',e=>{
 const height=e.data?.height;
 if(e.source===frame.contentWindow&&e.origin===location.origin&&e.data?.kind==='review-height'&&Number.isFinite(height)&&height>0&&height<=5000)frame.style.height=Math.ceil(height)+'px';
 });
 $('source').onchange=e=>{chrome.storage.local.set({sourceMode:e.target.value})};for(const k of kinds)$('kind').add(opt(k,names[k]));$('kind').onchange=$('filter').onchange=draw;
 $('undo').onclick=()=>{if(h.length){Object.assign(s,JSON.parse(h.pop()));write();draw()}};
 $('next').onclick=()=>act(()=>s.round++);
 $('sync').onclick=()=>scan(true);$('clear').onclick=()=>{if(source==='sheets'){say('The Google Sheets feed is refreshed from the workbook.');return}s.seen={};chrome.storage.local.remove('board');write();draw();say('Observations cleared. Current visible category may be read again.')};
 for(const m of Object.keys(s.goals)){const label=tag('label',m+' target $ '),i=document.createElement('input');i.type='number';i.min=0;i.max=50000;i.dataset.month=m;label.append(i);$('goals').append(label)}
 $('prefs').onclick=()=>{const inputs=[...$('goals').querySelectorAll('input')];if(inputs.some(i=>!i.value||!i.checkValidity()))return say('Enter a valid target for each month.');act(()=>{for(const i of inputs)s.goals[i.dataset.month]=+i.value;s.rule=$('rule').value;s.soccer=$('soccer').value});say('Preferences saved.')};
 $('protect').textContent=p.protection;$('importer').onchange=async e=>{try{const f=e.target.files[0];if(!f)return;const html=await f.text(),m=html.match(/<script id="data" type="application\/json">([^<]+)<\/script>/);const source=JSON.parse(m[1]).initial;const rank={};for(const k of kinds)rank[k]=[...new Set(source[k].filter(x=>x.on&&Object.hasOwn(p.slots[k],x.d)).map(x=>x.d))];act(()=>s.rank=rank);say('Edited rank order imported.')}catch{say('Not a supported exported rank board.')}};
 draw();scan(true);setInterval(()=>scan(),3500)}
start().catch(e=>{say(e.message);$('live').textContent='Plan could not load'});
