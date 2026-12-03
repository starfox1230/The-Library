// Read rendered evidence from the chosen room. No clicks, page writes, or site requests.
const clean=v=>String(v||'').replace(/\s+/g,' ').trim();
const months='jan feb mar apr may jun jul aug sep oct nov dec'.split(' ');
function slotId(text,year){
 const types=[...text.matchAll(/\b(US PM|Neuro Evening|Neuro PM|US Weekend|US Day)\b/gi)].map(m=>/^neuro/i.test(m[1])?'neuro':/^us pm/i.test(m[1])?'us':'day');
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
function scan(config={}){
 const room=matchingDraft(config);if(!room)return {info:'No matching draft in view.'};
 const year=config.year||(/round-r4-six-month-20261121$/.test(room)?'2027':null);
 if(!year)return {info:'Draft year not configured.'};
 const seen={},facts={},visible=n=>n.getClientRects().length&&!n.closest('[hidden],[aria-hidden="true"]');
 const put=(id,status,source,text)=>{facts[id]={status,source,round:Number(text.match(/\bround\s*#?\s*(\d+)\b/i)?.[1])||null}};
 const feed=document.getElementById('draft-feed');
 if(feed){const root=/^H[1-6]$/.test(feed.tagName)?feed.parentElement:feed;
 const nodes=[...root.querySelectorAll('li,tr,article,div,p')].reverse(),used=new Set();
 for(const n of nodes){if(!visible(n)||[...n.children].some(c=>used.has(c))){if([...n.children].some(c=>used.has(c)))used.add(n);continue}
 const tx=clean(n.innerText);if(tx.length>420||/\b(preference|ranking|auto.?draft my list|next turn)\b/i.test(tx))continue;
 const id=slotId(tx,year),st=who(tx,config.ownerName,true)||(n.matches('li,tr,article')&&(root===feed||root.contains(feed))?'unavailable':null);if(!id||!st)continue;used.add(n);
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
 const pair=parseSlot(label,year);if(!pair)continue;const [id,availability]=pair;seen[id]=availability;
 const tx=clean([label,n.title,n.innerText,...(n.getAttribute('aria-describedby')||'').split(/\s+/).filter(Boolean).map(x=>document.getElementById(x)?.innerText)].join(' '));
 const st=who(tx,config.ownerName);if(st||availability==='open'||!facts[id])put(id,st||availability,'calendar',tx);
 }
 const confirmed=document.body.innerText.match(/Confirmed Picks\s+(\d+) Shifts?\b/i);return {room,seen,facts,confirmed:confirmed?Number(confirmed[1]):null,info:Object.keys(facts).length+' dated shift labels / picks'};
}
const schedVisible=n=>!!n?.getClientRects().length&&!n.closest('[hidden],[aria-hidden="true"]');
const waitFor=async get=>{
 for(let i=0;i<18;i++){const n=get();if(n)return n;await new Promise(resolve=>setTimeout(resolve,45))}
 return null;
};
async function showDatedShift(config,{kind,date}){
 if(!matchingDraft(config))return {ok:false,message:'Open the matching Schedultary draft first.'};
 const type={day:/^US (?:Weekend|Day|AM)/i,neuro:/^(?:Neuro (?:Evening|PM)|N PM)/i,us:/^US PM/i}[kind];
 if(!type||!/^[0-9]{4}-\d\d-\d\d$/.test(date)||date.slice(0,4)!==config.year)return {ok:false,message:'That shift is outside the draft.'};
 const dateControl=()=>[...document.querySelectorAll('button[aria-label],[role=checkbox][aria-label]')].find(n=>{
 const label=n.getAttribute('aria-label');
 return schedVisible(n)&&type.test(label)&&slotId(label,config.year)===kind+'|'+date;
 });
 let target=dateControl();
 if(!target){
 const preferences=[...document.querySelectorAll('nav[aria-label="Draft Sections"] button')].find(n=>n.textContent.trim()==='Preferred Shifts'&&schedVisible(n));
 // These controls only switch views. Never click a date or a draft/claim button.
 if(preferences&&preferences.getAttribute('aria-pressed')!=='true')preferences.click();
 const typeTab=await waitFor(()=>[...document.querySelectorAll('[role=tablist][aria-label="Shift Type"] button[role=tab]')].find(n=>schedVisible(n)&&type.test(n.textContent.trim())));
 if(typeTab&&typeTab.getAttribute('aria-selected')!=='true')typeTab.click();
 target=await waitFor(dateControl);
 }
 if(!target||!matchingDraft(config))return {ok:false,message:'Could not locate that dated shift on Schedultary’s visible board.'};
 target.scrollIntoView({block:'center',inline:'nearest'});target.focus({preventScroll:true});
 document.querySelector('[data-draft-desk-focused]')?.removeAttribute('data-draft-desk-focused');
 target.setAttribute('data-draft-desk-focused','');
 return {ok:true};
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
