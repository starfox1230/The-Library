// Read the selected room. Only user-requested navigation switches view tabs. Never submit a shift.
const clean=v=>String(v||'').replace(/\s+/g,' ').trim();
const months='jan feb mar apr may jun jul aug sep oct nov dec'.split(' ');
function slotId(text,year){
 const types=[...text.matchAll(/\b(US PM|Neuro Evening|Neuro PM|N PM|US Weekend|US Day|US AM)\b/gi)].map(m=>/^n/i.test(m[1])?'neuro':/^us pm/i.test(m[1])?'us':'day');
 const dates=[...text.matchAll(/\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+(\d{1,2})(?:,\s*(20\d{2}))?\b/gi)].map(m=>(m[3]||year)+'-'+String(months.indexOf(m[1].toLowerCase())+1).padStart(2,'0')+'-'+m[2].padStart(2,'0'));
 return new Set(types).size===1&&new Set(dates).size===1?types[0]+'|'+dates[0]:null;
}
function parseSlot(label,year){const id=slotId(label,year),m=label.match(/,\s*(Open|Taken|Can['’]t|Yours|Your pick|Assigned|Drafted|Picked)\b/i);return id&&m?[id,/^open$/i.test(m[1])?'open':'unavailable']:null}
function who(text,owner,feed=false){
 const words=v=>' '+clean(v).toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim()+' ';
 const me=owner&&words(text).includes(words(owner));
 if(/\b(yours|your (?:confirmed )?pick|assigned to you|picked by you|you (?:picked|drafted|selected))\b/i.test(text)||me&&(feed||/\b(?:taken by|assigned to|picked by|drafted by|picked|drafted|taken)\b/i.test(text)))return 'mine';
 if(/\b(?:taken by|assigned to|picked by|drafted by)\s+\p{L}/iu.test(text)||feed&&/\b(picked|drafted|selected)\b/i.test(text))return 'taken';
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
 const info={view:clock||schedVisible(document.getElementById('draft-feed'))?'live':schedVisible(document.getElementById(config.room))?'preferences':'other',
 paused:/\bdraft (?:is )?paused\b/i.test(body)};
 if(auto)info.auto=auto.checked;
 const feed=document.getElementById('draft-feed');
 if(schedVisible(feed))info.emptyFeed=/\bNo picks yet\b/i.test(clean(feed.parentElement.innerText));
 if(slot)info.slot=+slot[1];
 if(clock&&round){
 const name=clean(clock.innerText);
 Object.assign(info,{round:+round[1],rounds:+round[2],turn:+round[3],turns:+round[4],
 mine:!info.paused&&(/^(?:you|your turn)$/i.test(name)||name.toLowerCase()===config.ownerName?.toLowerCase())});
 }
 return info;
}
const tabType=n=>slotType(clean(n.innerText));
function slotType(text){return /^US PM\b/i.test(text)?'us':/^US (?:Weekend|Day|AM)\b/i.test(text)?'day':/^(?:Neuro (?:Evening|PM)|N PM)\b/i.test(text)?'neuro':null}
const typeTabs=()=>[...document.querySelectorAll('[role=tablist][aria-label="Shift Type" i] [role=tab]')].filter(schedVisible);
const section=title=>[...document.querySelectorAll('nav[aria-label="Draft Sections" i] button')].find(n=>schedVisible(n)&&clean(n.innerText)===title);
function scan(config={}){
 const room=matchingDraft(config);if(!room)return {info:'No matching draft in view.'};
 const year=config.year||(/round-r4-six-month-20261121$/.test(room)?'2027':null);
 if(!year)return {info:'Draft year not configured.'};
 const seen={},facts={},visible=schedVisible,info=roomInfo(config),ranked=[];
 const put=(id,status,source,text)=>{facts[id]={status,source,round:Number(text.match(/\bround\s*#?\s*(\d+)\b/i)?.[1])||null}};
 const feed=document.getElementById('draft-feed');
 if(feed){const root=/^H[1-6]$/.test(feed.tagName)?feed.parentElement:feed;
 const nodes=[...root.querySelectorAll('li,tr,article,div,p')].reverse(),used=new Set();
 for(const n of nodes){if(!visible(n)||[...n.children].some(c=>used.has(c))){if([...n.children].some(c=>used.has(c)))used.add(n);continue}
 const tx=clean(n.innerText);if(tx.length>420||/\b(preference|ranking|auto.?draft my list|next turn)\b/i.test(tx))continue;
 const id=slotId(tx,year),st=who(tx,config.ownerName,true)||(n.matches('li,tr,article')?(/\byou\b/i.test(tx)?'mine':'unavailable'):null);if(!id||!st)continue;used.add(n);
 if(!facts[id]||facts[id].status==='unavailable'&&facts[id].source==='pick feed')put(id,st,'pick feed',tx);else if(st!=='unavailable'&&facts[id].status!==st)facts[id]={status:'unavailable',source:'mixed pick history',round:null};
 }}
 // Confirmed personal list, never the preference/ranking editor. A count alone has no dates.
 for(const h of document.querySelectorAll('h2,h3,h4,summary,legend,[role=heading]')){
 if(!visible(h)||! /^(?:my saved picks|my confirmed picks|your confirmed picks|confirmed picks)(?:\s*\(\d+\))?$/i.test(clean(h.innerText)))continue;
 const root=h.parentElement;if(!root||root===document.body||root.querySelector('header,main,select')||/rank your preferred shifts/i.test(root.innerText))continue;
 for(const n of root.querySelectorAll('li,tr,article,p,div')){
 const tx=clean(n.innerText);if(!visible(n)||tx.length>220||/prefer|rank|backup|available|open shift/i.test(tx))continue;
 const id=slotId(tx,year);if(id)put(id,'mine','confirmed personal list',tx);
 }}
 for(const n of document.querySelectorAll('button,[role=checkbox],input[type=checkbox],[role=button]')){
 if(!visible(n))continue;const label=clean(n.getAttribute('aria-label')||Array.from(n.labels||[]).map(l=>l.innerText).join(' ')||n.title||'');
 const rank=label.match(/,\s*number\s+(\d+)\s+on your list\b/i);
 if(rank){const id=slotId(label,year);if(id)ranked.push({id,rank:+rank[1]});continue}
 const pair=parseSlot(label,year);if(!pair)continue;const [id,availability]=pair;seen[id]=availability;
 const tx=clean([label,n.title,n.innerText,...(n.getAttribute('aria-describedby')||'').split(/\s+/).filter(Boolean).map(x=>document.getElementById(x)?.innerText)].join(' '));
 const st=who(tx,config.ownerName);if(!facts[id]||facts[id].status==='unavailable'||st==='mine')put(id,st||availability,'calendar',tx);
 }
 const lists={};
 for(const tab of typeTabs()){
 const kind=tabType(tab),count=clean(tab.innerText).match(/(\d+)\s*on list/i);
 if(!kind||!count)continue;
 const rows=ranked.filter(x=>x.id.startsWith(kind+'|')).sort((a,b)=>a.rank-b.rank);
 if(rows.length===+count[1]&&rows.every((x,i)=>x.rank===i+1)&&new Set(rows.map(x=>x.id)).size===rows.length)
 lists[kind]=rows.map(x=>x.id.split('|')[1]);
 }
 const confirmed=clean(document.body.innerText).match(/Confirmed Picks\s*(\d+)\s*Shifts?\b/i);
 return {room,seen,facts,lists,session:info,confirmed:confirmed?Number(confirmed[1]):null,info:Object.keys(facts).length+' dated shift labels / picks'};
}
const schedVisible=n=>!!n?.getClientRects().length&&!n.closest('[hidden],[aria-hidden="true"]');
const waitFor=async get=>{
 for(let i=0;i<18;i++){const n=get();if(n)return n;await new Promise(resolve=>setTimeout(resolve,45))}
 return null;
};
async function readLists(config){
 const start=roomInfo(config),prior=typeTabs().find(t=>t.getAttribute('aria-selected')==='true');
 if(start.view==='live'&&!start.paused)return {ok:false,message:'Stay on Live Draft during a turn. To reread lists, first open Preferred Shifts yourself.'};
 const valid=()=>matchingDraft(config)&&(start.view!=='live'||roomInfo(config).paused);
 const reply={ok:false,message:'Could not read all lists. Open Preferred Shifts → Choose Shifts and try again.'};
 try{
 if(!valid()||/Saving your list/i.test(document.body.innerText))return reply;
 if(start.view==='live')section('Preferred Shifts')?.click();
 if(!await waitFor(()=>typeTabs().length===3))return reply;
 const report=scan(config);if(!report.room)return reply;
 for(const kind of ['us','neuro','day']){
 if(!valid())return reply;
 const tab=typeTabs().find(t=>tabType(t)===kind);
 if(!tab)return reply;
 if(tab.getAttribute('aria-selected')!=='true')tab.click();
 const next=await waitFor(()=>{
 const r=scan(config);return r.lists?.[kind]&&([...Object.keys(r.facts),...r.lists[kind].map(d=>kind+'|'+d)].some(id=>id.startsWith(kind+'|')))&&r;
 });
 if(!next)return reply;
 Object.assign(report.facts,next.facts);Object.assign(report.lists,next.lists);
 }
 if(!valid())return reply;
 if(start.view==='live')report.session={...report.session,...start};
 return {ok:true,report};
 }finally{
 if(matchingDraft(config)){
 if(start.view==='live')section('Live Draft')?.click();
 else if(prior)typeTabs().find(t=>tabType(t)===tabType(prior)&&t.getAttribute('aria-selected')!=='true')?.click();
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
 let config,last='',timer;const report=async()=>{if(!config)return;const r=scan(config),sig=JSON.stringify(r);if(sig!==last){await chrome.runtime.sendMessage({type:'observed',report:r});last=sig}};
 chrome.runtime.onMessage.addListener((m,s,reply)=>{
 if(m?.type==='scan')reply(scan(m.config||config||{}));
 if(m?.type==='sched-find')reply(!!matchingDraft(m.config||config||{}));
 if(m?.type==='sched-show'){showDatedShift(m.config||config||{},m).then(reply,()=>reply({ok:false,message:'Could not locate the shift.'}));return true}
 });
 chrome.runtime.sendMessage({type:'config'}).then(c=>{config=c;if(!c)return;const queue=()=>{if(!timer)timer=setTimeout(()=>{timer=null;report().catch(()=>{})},160)};
 new MutationObserver(queue).observe(document.body,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:['aria-label','title','hidden','aria-hidden','aria-describedby','class']});
 document.addEventListener('visibilitychange',queue);document.addEventListener('change',queue);queue()}).catch(()=>{});
}
if(typeof module!=='undefined')module.exports={parseSlot,slotId,who};
