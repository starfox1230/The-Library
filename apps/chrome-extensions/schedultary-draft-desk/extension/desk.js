import {kinds,names,key,monthly,ownership,pressure,holidayRuleFor,dateBlock} from './engine.js';
import {sheetConfig,sheetShiftTarget,sheetState,sheetCheckIntervalMs,sheetPollTickMs} from './sheet-feed.js';
import {bindSheetStatus} from './sheet-status.js';
import {bindGuide} from './manual-guide.js';
import {bindCellLink,copyAssignee} from './cell-clipboard.js';
import {ledgerRows,ledgerTotals} from './ledger.js';
import {bindPickReview} from './pick-review.js';
import {roundPlan} from './round-plan.js';
import {turnAction} from './turn-control.js';
const $=id=>document.getElementById(id),date=d=>new Date(d+'T12:00Z').toLocaleDateString('en-US',{weekday:'short',month:'short',day:'numeric',timeZone:'UTC'}),money=n=>'$'+n.toLocaleString(),say=t=>$('notice').textContent=t;
const opt=(v,t)=>new Option(t,v);let p,s,h=[],busy=false,source='schedultary',feed;
import {bindSched,schedState,schedCommand} from './sched-status.js';
import {readDraftTab} from './reconnect.js';
let session;
const schedStatus=bindSched($('sheet-status'));
function makeJump(label,k,d){
 label.classList.add('sched-date');label.tabIndex=0;label.setAttribute('role','button');
 label.onclick=async()=>{try{say(await schedCommand('show',k,d))}catch(e){say(e.message)}};
 label.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();label.click()}};
}
const sheetsStatus=bindSheetStatus($('sheet-status'));
const pickReview=bindPickReview({container:$('turn-link'),toggle:$('review-toggle'),frame:$('turn-frame')});
let plans={},localRounds,turnBusy=false;
const readState=()=>{const prefs={...s,rule:holidayRuleFor(s)};return source==='sheets'?sheetState(prefs,feed,localRounds):schedState(p,prefs,session,plans.schedultary?.assigned)};
function tag(t,v){const n=document.createElement(t);n.textContent=v;return n}
function button(t,fn,c){const b=tag('button',t);b.onclick=fn;if(c)b.className=c;return b}
function write(){const {board,...desk}=s;return chrome.storage.local.set({desk,undo:h}).catch(()=>say('Local save failed. Keep panel open.'))}
function act(fn){h.push(JSON.stringify({mark:s.mark,rank:s.rank,schedRound:s.schedRound||null,round:s.round,rule:s.rule,holidayRuleOverride:!!s.holidayRuleOverride,goals:s.goals,soccer:s.soccer}));if(h.length>35)h.shift();fn();write();draw()}
function mark(id,status){act(()=>{s.mark[id]={status,round:readState().round,at:Date.now()}})}
function row(k,d,why,mode){const id=key(k,d),box=tag('div','');box.className='row';box.append(tag('b',date(d)+' · '+money(readState().board?.[id]?.pay??p.slots[k][d])));if(source!=='sheets')makeJump(box.firstChild,k,d);if(why)box.append(tag('small',why));const a=tag('div','');a.className='act';const state=readState(),auto=state.board?.[id],entry=ownership(state)[id],ob=auto?{v:auto.status,at:auto.at}:state.seen[id];a.append(tag('small',entry?(entry.status+' · '+(entry.source||'local correction')):(!ob?'Not verified':ob.v+' seen '+new Date(ob.at).toLocaleTimeString([],{hour:'2-digit',minute:'2-digit'}))));
 const manual=tag('details','');manual.className='manual';manual.append(tag('summary','Correct locally'),button('Mine',()=>mark(id,'mine'),'mine'),button('Taken',()=>mark(id,'taken')));if(s.mark[id])manual.append(button('Undo correction',()=>act(()=>delete s.mark[id])));if(source!=='sheets')a.append(manual);
 const arr=s.rank[k],i=arr.indexOf(d);
 if(mode==='rank'){for(const [v,j]of [['↑',i-1],['↓',i+1]]){const b=button(v,()=>act(()=>{[arr[i],arr[j]]=[arr[j],arr[i]]}));b.disabled=!arr[j];a.append(b)}a.append(button('Park',()=>act(()=>arr.splice(i,1))))}
 if(mode==='available')a.append(button('Rank',()=>act(()=>arr.push(d))));box.append(a);return box}
const ledgerMonth=m=>new Date(m+'-15T12:00Z').toLocaleDateString('en-US',{month:'long',year:'numeric',timeZone:'UTC'});
function ledgerSummary(rows){
 const {counts,pay,missingPay}=ledgerTotals(rows);
 return [rows.length+(rows.length===1?' shift':' shifts'),...kinds.filter(k=>counts[k]).map(k=>names[k]+' '+counts[k]),money(pay)+(missingPay?' known gross':' listed gross'),missingPay?missingPay+' without listed pay':null].filter(Boolean).join(' · ');
}
function drawLedger(state){
 const all=ledgerRows(p,state,{owner:'all'}),mine=all.filter(item=>item.status==='mine');
 $('ledger-badge').textContent=mine.length+' mine';
 const month=$('ledger-month'),previous=month.value;
 month.replaceChildren(opt('all','All months'),...[...new Set([...Object.keys(s.goals),...all.map(item=>item.date.slice(0,7))])].sort().map(m=>opt(m,ledgerMonth(m))));
 month.value=[...month.options].some(option=>option.value===previous)?previous:'all';
 const rows=ledgerRows(p,state,{owner:$('ledger-owner').value,kind:$('ledger-kind').value,month:month.value});
 $('ledger-total').textContent=rows.length?ledgerSummary(rows):'No recorded assignments for this filter.';
 $('ledger-help').textContent=source==='sheets'?'From the latest Sheets read. The workbook does not record draft order or rounds.':'From dated assignments observed in Schedultary and your local corrections. Rounds appear only when known.';
 let config;if(source==='sheets')try{config=sheetConfig(p)}catch{}
 const groups=new Map();
 for(const item of rows){
 const m=item.date.slice(0,7);if(!groups.has(m))groups.set(m,[]);groups.get(m).push(item);
 }
 const host=$('ledger-rows'),scroll=host.scrollTop;
 host.replaceChildren(...[...groups].map(([m,items])=>{
 const group=document.createElement('section');group.className='ledger-month';
 group.append(tag('h3',ledgerMonth(m)),tag('small',ledgerSummary(items)));
 for(const item of items){
 const entry=tag('div','');entry.className='row';const title=names[item.kind]+' · '+date(item.date),target=sheetShiftTarget(config,item.kind,item.date,state.board?.[key(item.kind,item.date)]);
 const label=tag(target?'a':'strong',title);
 if(target){
 label.href=target.url;label.target='_blank';label.rel='noopener';
 const name=config.claimName||p.ownerName;
 bindCellLink(label,name,async()=>{
 const copied=await copyAssignee(name);
 try{
 const result=await chrome.runtime.sendMessage({type:'sheet-jump',kind:item.kind,date:item.date});
 if(!result?.ok)throw Error(result?.message||'Could not open the cell.');
 say(copied?'Copied '+name+' to the clipboard.':'Cell opened, but the clipboard was unavailable.');
 }catch(e){say(e.message)}
 });
 }
 if(source!=='sheets')makeJump(label,item.kind,item.date);
 const owner=item.status==='mine'?'Yours':item.assignee||'Taken';
 const detail=[owner,item.pay!=null?money(item.pay):'Pay not listed',item.round?(item.source==='local correction'?'Local turn ':'Round ')+item.round:null,item.source].filter(Boolean);
 entry.append(label,tag('small',detail.join(' · ')));group.append(entry);
 }
 return group;
 }));
 host.scrollTop=scroll;
}
function draw(){pickReview.render(source==='sheets');drawSupply();const state=readState(),marks=ownership(state),sum=monthly(p,state),isSheets=source==='sheets';schedStatus(p,state,!isSheets);$('source').value=source;$('sync').hidden=true;$('live').hidden=isSheets;sheetsStatus.render(feed,isSheets);$('source-help').textContent=isSheets?'Checks about every '+sheetCheckIntervalMs/1000+' seconds while visible. Use Check now if a change hasn’t appeared yet.':'Suggestions are local. Autodraft uses Site rankings. Click a date to locate it, not to submit.';$('months').replaceChildren(...Object.keys(s.goals).sort().map(m=>{const n=tag('div',new Date(m+'-15T12:00Z').toLocaleDateString('en-US',{month:'short',timeZone:'UTC'})+' '+money(sum[m]||0)+' / '+money(s.goals[m]));n.className='chip';return n}));$('round').textContent=(session?.round&&!isSheets?'Draft round ':'Local round ')+state.round;$('undo').disabled=!h.length;$('best').replaceChildren();
 $('next').textContent=isSheets?turnAction(feed,s.round).label:'Next turn';$('next').hidden=!isSheets&&!!session?.round;$('next').disabled=turnBusy;$('undo').disabled=!h.length||!!feed?.activeTurn;
 const groups=roundPlan(p,state,plans[source],1).rounds[0].groups;
 for(const k of kinds){const a=tag('article',''),n=groups[k].filter(x=>x.mode==='confirmed').length;a.append(tag('h3',names[k]+(!isSheets||feed?.activeTurn||n?' · '+n+'/2':'')));const rec=groups[k].filter(x=>x.mode==='suggested'||x.mode==='pinned');for(const x of rec)a.append(row(k,x.date,x.mode==='pinned'?'Pinned':'',''));if(!rec.length)a.append(tag('p',n>=2?'Category filled this turn.':'No eligible ranked option. Review other dates below.'));$('best').append(a)}
 drawLedger(state);
 const k=$('kind').value,f=$('filter').value,ds=f==='rank'?(isSheets?state.rank[k]:s.rank[k].filter(d=>!dateBlock(p,d)&&p.slots[k][d])):Object.keys(p.slots[k]).filter(d=>!dateBlock(p,d)&&!s.rank[k].includes(d)&&!marks[key(k,d)]).sort();$('rows').replaceChildren(...ds.map(d=>row(k,d,'',f)));$('rule').value=state.rule;$('soccer').value=s.soccer;
 for(const input of $('goals').querySelectorAll('input'))if(document.activeElement!==input)input.value=s.goals[input.dataset.month]}
async function scan(force=false){if(busy||!p||source==='sheets'&&!force&&document.hidden)return;busy=true;try{
 if(source==='sheets'){await chrome.runtime.sendMessage({type:'refresh-sheet',force});return}
 const [t]=await chrome.tabs.query({active:true,currentWindow:true}),r=await readDraftTab(t,{room:p.room,draftName:p.draftName,ownerName:p.ownerName,year:Object.keys(p.goals)[0].slice(0,4)});
 if(r.room!==p.room){$('live').textContent='Not reading this room · showing last observations';return}
 await chrome.runtime.sendMessage({type:'observed',report:r});
 const n=Object.keys(r.facts||{}).length;
 const known=Object.values(ownership(s)).filter(x=>x.status==='mine').length;
 $('live').textContent=(n?'Watching draft · '+n+' visible shift records':'Watching draft · no dated shift records visible here')+' · '+(r.confirmed!=null?'site confirms '+r.confirmed+(known!==r.confirmed?' ('+known+' identified here)':'')+' · ':'')+new Date().toLocaleTimeString();
 }catch{if(source==='sheets')sheetsStatus.render({...feed,checkedAt:Date.now(),problem:true},true);else $('live').textContent='Disconnected · showing cached picks. Open Schedultary or refresh it between turns.'}finally{busy=false}}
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
async function start(){const res=await fetch(chrome.runtime.getURL('local-plan.json'));if(!res.ok)throw Error('Personal plan not found.');p=await res.json();await chrome.runtime.sendMessage({type:'prepare-preferences'});bindGuide($('manual-guide'),p);const saved=await chrome.storage.local.get(['desk','undo','board','sourceMode','sheetFeed','schedSession']);session=saved.schedSession;s=saved.desk||{rank:structuredClone(p.rank),rankRevision:p.rankRevision,goals:{...p.goals},round:1,mark:{},seen:{},soccer:p.soccer||''};s.board=saved.board||{};h=saved.undo||[];source=saved.sourceMode||'schedultary';feed=saved.sheetFeed;
 plans=(await chrome.storage.local.get('draftRoundPlans')).draftRoundPlans||{};localRounds=plans.sheets?.assigned;
 chrome.storage.onChanged.addListener((changes,area)=>{if(area!=='local')return;
 if(changes.draftRoundPlans){plans=changes.draftRoundPlans.newValue||{};localRounds=plans.sheets?.assigned}
 if(changes.schedSession)session=changes.schedSession.newValue;
 const roundChanged=changes.desk&&(changes.desk.newValue?.round!==s.round||changes.desk.newValue?.schedRound!==s.schedRound);
 if(roundChanged&&changes.desk.newValue)Object.assign(s,changes.desk.newValue);
 if(changes.board)s.board=changes.board.newValue||{};
 const prev=feed;if(changes.sheetFeed)feed=changes.sheetFeed.newValue;
 if(changes.sourceMode){source=changes.sourceMode.newValue||'schedultary';draw();scan(true)}
 else if(roundChanged||changes.draftRoundPlans||(changes.board||changes.schedSession)&&source!=='sheets'||source==='sheets'&&changes.sheetFeed&&prev?.changeAt!==feed?.changeAt)draw();
 else if(source==='sheets'&&changes.sheetFeed)sheetsStatus.render(feed,true)
 });
 const calendarFrame=$('sidebar-calendar');
 window.addEventListener('message',e=>{
 if(e.source===calendarFrame.contentWindow&&e.origin===location.origin&&e.data?.kind==='show-pick-review'&&source==='sheets')pickReview.open();
 });
 $('source').onchange=e=>{chrome.storage.local.set({sourceMode:e.target.value})};for(const k of kinds)$('kind').add(opt(k,names[k]));$('kind').onchange=$('filter').onchange=draw;
 for(const k of kinds)$('ledger-kind').add(opt(k,names[k]));
 for(const id of ['ledger-owner','ledger-kind','ledger-month'])$(id).onchange=()=>drawLedger(readState());
 $('undo').onclick=()=>{if(h.length){Object.assign(s,{holidayRuleOverride:false},JSON.parse(h.pop()));write();draw()}};
 $('next').onclick=async()=>{if(source!=='sheets'){if(!session?.round)act(()=>s.schedRound=readState().round+1);return}if(turnBusy)return;
 turnBusy=true;draw();try{const ok=await chrome.runtime.sendMessage({type:'sheet-turn',action:turnAction(feed,s.round).action,round:s.round});
 say(ok?'Turn updated.':'Turn not changed. Check the Sheets connection and try again.')}finally{turnBusy=false;draw()}};
 $('sync').onclick=()=>scan(true);$('clear').onclick=async()=>{if(source==='sheets'){say('The Google Sheets feed is refreshed from the workbook.');return}s.seen={};await chrome.storage.local.remove('board');if(session)await chrome.storage.local.set({schedSession:{...session,supply:{}}});write();draw();say('Observations cleared. Current visible category may be read again.')};
 for(const m of Object.keys(s.goals)){const label=tag('label',m+' target $ '),i=document.createElement('input');i.type='number';i.min=0;i.max=50000;i.dataset.month=m;label.append(i);$('goals').append(label)}
 $('prefs').onclick=()=>{const inputs=[...$('goals').querySelectorAll('input')];if(inputs.some(i=>!i.value||!i.checkValidity()))return say('Enter a valid target for each month.');act(()=>{for(const i of inputs)s.goals[i.dataset.month]=+i.value;s.rule=$('rule').value;s.holidayRuleOverride=true;s.soccer=$('soccer').value});say('Preferences saved.')};
 $('protect').textContent=p.protection;$('importer').onchange=async e=>{try{const f=e.target.files[0];if(!f)return;const html=await f.text(),m=html.match(/<script id="data" type="application\/json">([^<]+)<\/script>/);const source=JSON.parse(m[1]).initial;const rank={};for(const k of kinds)rank[k]=[...new Set(source[k].filter(x=>x.on&&Object.hasOwn(p.slots[k],x.d)).map(x=>x.d))];act(()=>s.rank=rank);say('Edited rank order imported.')}catch{say('Not a supported exported rank board.')}};
 draw();scan(true);
 setInterval(()=>{if(source!=='sheets')scan()},3500);
 setInterval(()=>{if(source==='sheets')scan()},sheetPollTickMs);
 document.addEventListener('visibilitychange',()=>{if(source==='sheets'&&!document.hidden)scan()})}
start().catch(e=>{say(e.message);$('live').textContent='Plan could not load'});
