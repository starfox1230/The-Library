// Read only labeled, visible shift controls. Never infer availability from a missing node.
function parseSlot(label,year){
 const m=label.match(/^(US PM|Neuro Evening|US Weekend|US Day),\s*(?:Sun|Mon|Tue|Wed|Thu|Fri|Sat)\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+(\d{1,2}),\s*(Open|Taken|Can['’]t)(?=[. ,]|$)/i);
 if(!m)return null;const month="jan feb mar apr may jun jul aug sep oct nov dec".split(" ").indexOf(m[2].toLowerCase())+1;
 return [({"us pm":"us","neuro evening":"neuro","us weekend":"day","us day":"day"})[m[1].toLowerCase()]+"|"+year+"-"+String(month).padStart(2,"0")+"-"+m[3].padStart(2,"0"),m[4].toLowerCase()==="open"?"open":"unavailable"];
}
function scan(){
 const room=document.querySelector('[id^="plan-round-"]')?.id;
 if(!room)return {info:"No preference calendar in view. Track live picks manually."};
 const seen={};
 for(const n of document.querySelectorAll('button, [role=checkbox], input[type=checkbox], [role=button]')){
 if(!n.getClientRects().length)continue;
 const ctx=n.closest('[aria-label*="20"]')?.getAttribute('aria-label')||'';
 const year=ctx.match(/\b(20\d{2})\b/)?.[1]||document.querySelector('h3[id*="month"]')?.innerText?.match(/20\d{2}/)?.[0];
 const y=year||(/round-r4-six-month-20261121$/.test(room)?'2027':null);
 if(!y)continue;
 const label=n.getAttribute('aria-label')||Array.from(n.labels||[]).map(l=>l.textContent).join(' ')||n.getAttribute('title')||'';
 const slot=parseSlot(label.trim(),y);if(slot)seen[slot[0]]=slot[1];
 }return {room,seen,info:Object.keys(seen).length+" labeled shifts read from the visible category"};
}
if(typeof chrome!=="undefined"&&chrome.runtime?.onMessage)chrome.runtime.onMessage.addListener((m,s,reply)=>{if(m?.type==="scan")reply(scan())});
if(typeof module!=="undefined")module.exports={parseSlot};
