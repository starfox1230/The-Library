// Read the selected room. Only user-requested navigation switches view tabs. Never submit a shift.
const clean=v=>String(v||'').replace(/\s+/g,' ').trim();
const months='jan feb mar apr may jun jul aug sep oct nov dec'.split(' ');
function slotId(text,year){
 const types=[...text.matchAll(/\b(US PM|Neuro Evening|Neuro PM|N PM|US Weekend|US Day|US AM)\b/gi)].map(m=>/^n/i.test(m[1])?'neuro':/^us pm/i.test(m[1])?'us':'day');
 const dates=[...text.matchAll(/\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+(\d{1,2})(?:,\s*(20\d{2}))?\b/gi)].map(m=>(m[3]||year)+'-'+String(months.indexOf(m[1].toLowerCase())+1).padStart(2,'0')+'-'+m[2].padStart(2,'0'));
 return new Set(types).size===1&&new Set(dates).size===1?types[0]+'|'+dates[0]:null;
}
// Results replace the draft grids with one counted, comma-separated list.
// Reject incomplete renders rather than treating missing entries as claimed.
function resultOpen(body,year){
 const header=body.match(/\bStill Open\s*\(\s*(\d+)\s*\)\s*:?\s*/i);
 if(!header)return null;
 const list=body.slice(header.index+header[0].length).split('.')[0].trim();
 if(+header[1]===0)return /^(US |Neuro )/i.test(list)?null:[];
 const ids=list.split(/,\s*(?=(?:US PM|Neuro Evening|US Weekend),)/i).map(label=>{
 const m=label.match(/^(US PM|Neuro Evening|US Weekend),\s*(Mon|Tue|Wed|Thu|Fri|Sat|Sun)\s+[a-z]{3}\s+\d{1,2}$/i);
 const id=m&&slotId(label,year),date=new Date(id?.split('|')[1]+'T12:00Z');
 if(!id||!Number.isFinite(+date)||!id.endsWith(date.toISOString().slice(0,10))||date.toUTCString().slice(0,3)!==m[2])return null;
 return id;
 });
 return !ids.includes(null)&&ids.length===+header[1]&&new Set(ids).size===ids.length?ids:null;
}
function parseSlot(label,year){
 const m=label.match(/,\s*(Open|Taken|Can['’]t|Yours|Your pick|Assigned|Drafted|Picked)\b/i);
 // An overlap explanation may mention a second type/date after the status.
 const id=m&&slotId(label.slice(0,m.index),year);
 return id?[id,/^open$/i.test(m[1])?'open':'unavailable']:null;
}
function who(text,owner,feed=false){
 const words=v=>' '+clean(v).toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim()+' ';
 const me=owner&&words(text.replace(/^Turn\s*\d+\s*/i,'')).includes(words(owner));
 if(/\b(yours|your (?:confirmed )?pick|assigned to you|picked by you|you (?:picked|drafted|selected))\b/i.test(text)||me&&(feed||/\b(?:taken by|assigned to|picked by|drafted by|picked|drafted|taken)\b/i.test(text)))return 'mine';
 if(/\b(?:taken by|assigned to|picked by|drafted by)\s+\p{L}/iu.test(text)||feed&&/\b(picked|drafted|selected|took)\b/i.test(text))return 'taken';
 return null;
}
function matchingDraft(config){
 const heading=document.querySelector('[id^="plan-round-"]')?.id,chosen=[...document.querySelectorAll('select')].some(n=>n.selectedOptions[0]?.textContent.trim()===config.draftName);
 return heading?(heading===config.room?heading:null):chosen?config.room:null;
}
function roomInfo(config){
 const body=clean(document.body.innerText),heading=document.getElementById('draft-clock'),clock=schedVisible(heading)?heading:null;
 const round=body.match(/\bRound\s*(\d+)\s*of\s*(\d+)[^\d]{0,10}?\bTurn\s*(\d+)\s*of\s*(\d+)/i);
 const slot=body.match(/Your draft slot:\s*(\d+)/i);
 const auto=[...document.querySelectorAll('input[type=checkbox]')].find(n=>schedVisible(n)&&[...(n.labels||[])].some(l=>/Autodraft My List/i.test(l.innerText)));
 const info={view:clock||schedVisible(document.getElementById('draft-feed'))?'live':schedVisible(document.getElementById(config.room))||/Rank Your Preferred Shifts/i.test(body)?'preferences':'other',
 paused:/\bdraft (?:is )?paused\b/i.test(body)};
 const explicitTurn=/\b(?:your turn:\s*open live draft|it['’]s your turn|you are on the clock)\b/i.test(body);
 if(auto)info.auto=auto.checked;
 const feed=document.getElementById('draft-feed');
 if(schedVisible(feed))info.emptyFeed=/\bNo picks yet\b/i.test(clean(feed.parentElement.innerText));
 if(slot)info.slot=+slot[1];
 if(clock&&round){
 const name=clean(clock.innerText);
 Object.assign(info,{round:+round[1],rounds:+round[2],turn:+round[3],turns:+round[4],
 mine:!info.paused&&(/^(?:you|your turn)$/i.test(name)||name.toLowerCase()===config.ownerName?.toLowerCase())});
 }
 if(explicitTurn&&!info.paused)info.mine=true;
 return info;
}
const tabType=n=>slotType(clean(n.innerText).replace(/\d.*$/,''));
function slotType(text){return /^US PM\b/i.test(text)?'us':/^US (?:Weekend|Day|AM)\b/i.test(text)?'day':/^(?:Neuro (?:Evening|PM)|N PM)\b/i.test(text)?'neuro':null}
const typeTabs=()=>[...document.querySelectorAll('[role=tab],button')].filter(n=>schedVisible(n)&&
 (n.matches('[role=tablist][aria-label="Shift Type" i] [role=tab]')||
 /^(?:US PM|US Weekend|Neuro Evening)\s*\d+\s+on list$/i.test(clean(n.innerText))));
const selectedTab=n=>n.getAttribute('aria-selected')==='true'||n.getAttribute('aria-pressed')==='true';
const section=title=>[...document.querySelectorAll('nav[aria-label="Draft Sections" i] button')].find(n=>schedVisible(n)&&clean(n.innerText)===title);
const editing=()=>/unsaved changes|saving your list|saving ranking|discard changes|save your ranking before switching/i.test(document.body.innerText);
const categories=['us','neuro','day'];
function savedOrders(year,ranked){
 // Picked and full dates lose their calendar rank labels. The ordered list
 // still has one Move … Up/Down pair for every date, including those dates.
 const lists={},counts={},moves=new Set(),review=[];
 for(const n of document.querySelectorAll('button,[role=tab],[role=button]')){
 if(!schedVisible(n))continue;
 const text=clean(n.innerText),kind=tabType(n);
 const count=text.match(/^(?:US PM|US Weekend|Neuro Evening)\s*(?:\((\d+)\)|(\d+)\s+on list)$/i);
 if(kind&&count)counts[kind]=Number(count[1]??count[2]);
 const label=clean(n.getAttribute('aria-label')||n.title);
 if(!/^move .+ (up|down)$/i.test(label))continue;
 const id=slotId(label,year);
 if(id)moves.add(id);
 }
 const body=clean(document.body.innerText);
 const header=body.match(/\b(US PM|Neuro Evening|US Weekend) Ranking\s+(\d+)\s+Ranked\b/i);
 if(header)counts[slotType(header[1])]=Number(header[2]);
 const side=body.match(/\bMy (US PM|Neuro Evening|US Weekend) List\s+(\d+)\s+ranked\b/i);
 if(side)counts[slotType(side[1])]=Number(side[2]);
 if(editing())return {lists,counts:{}};
 // The review editor uses plain Up/Down buttons and a numbered row.
 if(/Save Ranking/i.test(body)){
 for(const row of document.querySelectorAll('li,[role=listitem]')){
 if(!schedVisible(row))continue;
 const text=clean(row.innerText),m=text.match(/^#?\s*(\d+)\s*(US PM|Neuro Evening|US Weekend),\s*((?:Mon|Tue|Wed|Thu|Fri|Sat|Sun)\s+[A-Z][a-z]{2}\s+\d{1,2})(?=\b|\d{1,2}(?::\d\d)?\s*[AP]M)/i);
 if(!m||!Array.from(row.querySelectorAll('button')).some(n=>clean(n.innerText)==='Remove'))continue;
 const id=slotId(m[2]+', '+m[3],year);
 if(id)review.push({id,rank:+m[1]});
 }
 }
 for(const kind of categories){
 const count=counts[kind];if(count===undefined)continue;
 const matches=x=>x.id.startsWith(kind+'|');
 const ordered=[...moves].filter(id=>id.startsWith(kind+'|')).map((id,i)=>({id,rank:i+1}));
 const labels=ranked.filter(matches);
 for(const rows of [review.filter(matches),ordered,labels.slice().sort((a,b)=>a.rank-b.rank)]){
 if(rows.length!==count||!rows.every((x,i)=>x.rank===i+1)||new Set(rows.map(x=>x.id)).size!==count)continue;
 if(labels.some(x=>rows[x.rank-1]?.id!==x.id))continue;
 lists[kind]=rows.map(x=>x.id.split('|')[1]);break;
 }
 }
 return {lists,counts};
}
function scan(config={}){
 const room=matchingDraft(config);if(!room)return {info:'No matching draft in view.'};
 const year=config.year||(/round-r4-six-month-20261121$/.test(room)?'2027':null);
 if(!year)return {info:'Draft year not configured.'};
 const seen={},facts={},visible=schedVisible,info=roomInfo(config),ranked=[],personal=[],inventory={};
 // Only dated calendar controls establish supply, never list rows or plan dates.
 const record=(id,label,n,rank)=>{
 const k=id.split('|')[0],group=inventory[k]??={};
 const disabled=n.matches(':disabled,[aria-disabled=true]');
 const flag=/\bNight Float\b/i.test(label)?'Check nights':/\bJeopardy\b/i.test(label)?'Jeopardy':null;
 group[id]=rank===null||disabled?null:{rank,flag};
 };
 const put=(id,status,source,text)=>{facts[id]={status,source,round:Number(text.match(/\bround\s*#?\s*(\d+)\b/i)?.[1])||null}};
 const feed=document.getElementById('draft-feed');
 if(feed){const root=/^H[1-6]$/.test(feed.tagName)?feed.parentElement:feed;
 // Read the entire pick, not a date-only child without its owner.
 const nodes=[...root.querySelectorAll('li,tr,article,div,p')].filter(n=>!n.parentElement.closest('li,tr,article')).reverse(),used=new Set();
 for(const n of nodes){if(!visible(n)||[...n.children].some(c=>used.has(c))){if([...n.children].some(c=>used.has(c)))used.add(n);continue}
 const tx=clean(n.innerText).replace(/^Turn\s*\d+\s*/i,'');if(tx.length>420||/\b(preference|ranking|auto.?draft my list|next turn)\b/i.test(tx))continue;
 const id=slotId(tx,year),st=who(tx,config.ownerName,true)||(n.matches('li,tr,article')?(/\byou\b/i.test(tx)?'mine':'unavailable'):null);if(!id||!st)continue;used.add(n);
 if(!facts[id]||facts[id].status==='unavailable'&&facts[id].source==='pick feed')put(id,st,'pick feed',tx);else if(st!=='unavailable'&&facts[id].status!==st)facts[id]={status:'unavailable',source:'mixed pick history',round:null};
 }}
 // Confirmed personal list, never the preference/ranking editor. A count alone has no dates.
 for(const h of document.querySelectorAll('h2,h3,h4,summary,legend,[role=heading]')){
 if(!visible(h)||! /^(?:my saved picks|my confirmed picks|your confirmed picks|confirmed picks)(?:\s*\(\d+\))?$/i.test(clean(h.innerText)))continue;
 const root=h.parentElement;if(!root||root===document.body||root.querySelector('header,main,select')||/rank your preferred shifts/i.test(root.innerText))continue;
 const closed=root.matches('details:not([open])')&&h.matches('summary');
 const expected=clean(h.innerText).match(/\(\s*(\d+)\s*\)$/);
 const ids=new Set();
 for(const n of root.querySelectorAll(closed?'li':'li,tr,article,p,div')){
 const tx=clean(closed?n.textContent:n.innerText);if((!closed&&!visible(n))||n.closest('[hidden],[aria-hidden=true]')||tx.length>220||/prefer|rank|backup|available|open shift/i.test(tx))continue;
 const id=slotId(tx,year);if(id){ids.add(id);put(id,'mine','confirmed personal list',tx)}
 }
 if(expected&&ids.size===Number(expected[1]))personal.push([...ids].sort());
 }
 for(const n of document.querySelectorAll('button,[role=checkbox],input[type=checkbox],[role=button]')){
 if(!visible(n))continue;const label=clean(n.getAttribute('aria-label')||Array.from(n.labels||[]).map(l=>l.innerText).join(' ')||n.title||'');
 const rank=label.match(/,\s*number\s+(\d+)\s+on your list\b/i);
 if(rank){const id=slotId(label,year);if(id){ranked.push({id,rank:+rank[1]});record(id,label,n,+rank[1])}continue}
 const pair=parseSlot(label,year);if(!pair)continue;const [id,availability]=pair;seen[id]=availability;
 record(id,label,n,availability==='open'?0:null);
 const tx=clean([label,n.title,n.innerText,...(n.getAttribute('aria-describedby')||'').split(/\s+/).filter(Boolean).map(x=>document.getElementById(x)?.innerText)].join(' '));
 const st=who(tx,config.ownerName);if(!facts[id]||facts[id].status==='unavailable'||st==='mine')put(id,st||availability,'calendar',tx);
 }
 const {lists,counts}=info.view==='live'?{lists:{},counts:{}}:savedOrders(year,ranked);
 const total=clean(document.body.innerText).match(/\b(\d+)\s+Shifts? Ranked\b/i);
 if(total&&!editing())info.rankedTotal=Number(total[1]);
 else if(Object.keys(counts).length===3)info.rankedTotal=Object.values(counts).reduce((a,b)=>a+b,0);
 if(Object.keys(counts).length)info.listCounts=counts;
 const confirmed=clean(document.body.innerText).match(/Confirmed Picks\s*(\d+)\s*Shifts?\b/i);
 // Only a complete, independently counted list supersedes older observations.
 info.savedIds=confirmed&&personal.length===1&&personal[0].length===Number(confirmed[1])?personal[0]:null;
 const gross=clean(document.body.innerText).match(/Before Tax\s*\$\s*([\d,]+(?:\.\d{1,2})?)/i);
 info.gross=gross?Number(gross[1].replaceAll(',','')):null;
 const body=clean(document.body.innerText);
 info.published=/\bDraft Complete\s*·?\s*Published\b/i.test(body);
 let publishedOpen=null;
 if(info.published){
 Object.assign(info,{view:'results',mine:false,paused:false});
 publishedOpen=resultOpen(body,year);
 if(publishedOpen?.some(id=>facts[id]?.status==='mine'))publishedOpen=null;
 for(const id of publishedOpen||[])put(id,'open','published results','');
 }
 return {room,seen,facts,lists,inventory,publishedOpen,session:info,confirmed:confirmed?Number(confirmed[1]):null,info:Object.keys(facts).length+' dated shift labels / picks'};
}
const schedVisible=n=>!!n?.getClientRects().length&&!n.closest('[hidden],[aria-hidden="true"]');
const waitFor=async get=>{
 for(let i=0;i<18;i++){const n=get();if(n)return n;await new Promise(resolve=>setTimeout(resolve,45))}
 return null;
};
async function readLists(config){
 const start=roomInfo(config),prior=typeTabs().find(selectedTab);
 const stopped={ok:false,message:'List navigation stopped. During the draft, open a saved list yourself to update it.'};
 const valid=()=>matchingDraft(config)&&roomInfo(config).paused&&!editing();
 if(!valid())return stopped;
 const reply={ok:false,message:'Incomplete rankings. Open Preferred Shifts → Choose Shifts and view each category. Last complete lists retained.'};
 try{
 if(start.view==='live')section('Preferred Shifts')?.click();
 const picker=await waitFor(()=>!valid()||typeTabs().length===3||
 [...document.querySelectorAll('button')].find(n=>schedVisible(n)&&/^(?:1\.?\s*)?Choose Shifts$/i.test(clean(n.innerText))));
 if(!valid())return stopped;
 if(picker?.click)picker.click();
 if(!await waitFor(()=>!valid()||typeTabs().length===3))return reply;
 if(!valid())return stopped;
 const report=scan(config);if(!report.room)return reply;
 for(const kind of categories){
 if(!valid())return stopped;
 const tab=typeTabs().find(t=>tabType(t)===kind);
 if(!tab)return reply;
 if(!selectedTab(tab))tab.click();
 const next=await waitFor(()=>{
 if(!valid())return stopped;
 const r=scan(config);return r.lists?.[kind]&&r;
 });
 if(!valid()||next===stopped)return stopped;
 if(!next)return reply;
 Object.assign(report.facts,next.facts);Object.assign(report.inventory,next.inventory);report.lists[kind]=next.lists[kind];
 }
 if(!valid())return stopped;
 if(report.session.rankedTotal!=null&&Object.values(report.lists).flat().length!==report.session.rankedTotal)return reply;
 if(start.view==='live')report.session={...report.session,...start};
 return {ok:true,report};
 }finally{
 if(valid()){
 if(start.view==='live')section('Live Draft')?.click();
 else if(prior)typeTabs().find(t=>tabType(t)===tabType(prior)&&!selectedTab(t))?.click();
 }
 }
}
async function showDatedShift(config,{kind,date,action}){
 if(!matchingDraft(config))return {ok:false,message:'Open the matching Schedultary draft first.'};
 if(action==='lists')return readLists(config);
 if(action==='live'){
 if(roomInfo(config).view!=='live')section('Live Draft')?.click();
 return await waitFor(()=>matchingDraft(config)&&roomInfo(config).view==='live')?{ok:true}:{ok:false,message:'Choose Live Draft in Schedultary.'};
 }
 const type={day:/^US (?:Weekend|Day|AM)/i,neuro:/^(?:Neuro (?:Evening|PM)|N PM)/i,us:/^US PM/i}[kind];
 if(!type||!/^[0-9]{4}-\d\d-\d\d$/.test(date)||date.slice(0,4)!==config.year)return {ok:false,message:'That shift is outside the draft.'};
 const dateControl=()=>{
 const hits=[...document.querySelectorAll('button,[role=checkbox],[role=button],input[type=checkbox]')].filter(n=>{
 if(!schedVisible(n))return false;
 const label=clean(n.getAttribute('aria-label')||n.title||[...(n.labels||[])].map(l=>l.innerText).join(' ')||n.innerText);
 return !/^(?:remove|move|delete|cancel|undo)\b/i.test(label)&&slotId(label,config.year)===kind+'|'+date;
 });
 return hits.length===1?hits[0]:null;
 };
 document.querySelector('[data-draft-desk-focused]')?.removeAttribute('data-draft-desk-focused');
 let target=dateControl();
 if(!target){
 const live=roomInfo(config).view==='live',preferences=section('Preferred Shifts');
 // These controls only switch views. Never click a date or a draft/claim button.
 if(!live&&preferences&&preferences.getAttribute('aria-pressed')!=='true')preferences.click();
 const typeTab=await waitFor(()=>matchingDraft(config)&&typeTabs().find(n=>tabType(n)===kind));
 if(typeTab&&typeTab.getAttribute('aria-selected')!=='true')typeTab.click();
 target=await waitFor(dateControl);
 if(!target&&live)return {ok:false,message:'No exact live control visible. Stay on Live Draft and check '+kind+' '+date+' manually.'};
 }
 if(!target||!matchingDraft(config))return {ok:false,message:'Could not locate that dated shift on Schedultary’s visible board.'};
 target.scrollIntoView({block:'center',inline:'nearest'});target.focus({preventScroll:true});
 document.querySelector('[data-draft-desk-focused]')?.removeAttribute('data-draft-desk-focused');
 target.setAttribute('data-draft-desk-focused','');
 return {ok:true,message:roomInfo(config).view==='preferences'?'Preference highlighted only. Use Live Draft to pick.':'Shift highlighted. Verify it in Schedultary; no pick made.'};
}
if(typeof chrome!=='undefined'&&chrome.runtime?.onMessage){
 let config,last='',timer;const report=async()=>{
 if(!config)return;
 const r=scan(config);
 // An inactive preferences tab can lag the live board by several picks.
 if(document.hidden&&['preferences','results'].includes(r.session?.view)){last='';return}
 const sig=JSON.stringify(r);
 if(sig!==last){await chrome.runtime.sendMessage({type:'observed',report:r});last=sig}
 };
 chrome.runtime.onMessage.addListener((m,s,reply)=>{
 if(m?.type==='scan')reply(scan(m.config||config||{}));
 if(m?.type==='sched-find')reply(!!matchingDraft(m.config||config||{}));
 if(m?.type==='sched-show'){showDatedShift(m.config||config||{},m).then(reply,()=>reply({ok:false,message:'Could not locate the shift.'}));return true}
 });
 chrome.runtime.sendMessage({type:'config'}).then(c=>{config=c;if(!c)return;const queue=()=>{if(!timer)timer=setTimeout(()=>{timer=null;report().catch(()=>{})},160)};
 new MutationObserver(queue).observe(document.body,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:['aria-label','title','hidden','open','aria-hidden','aria-describedby','aria-selected','aria-pressed','disabled','aria-disabled','class']});
 document.addEventListener('visibilitychange',queue);document.addEventListener('change',queue);queue()}).catch(()=>{});
}
if(typeof module!=='undefined')module.exports={parseSlot,slotId,who};
