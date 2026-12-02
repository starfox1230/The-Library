chrome.sidePanel.setPanelBehavior({openPanelOnActionClick:true}).catch(console.error);
const plan=fetch(chrome.runtime.getURL('local-plan.json')).then(r=>r.json());
let serial=Promise.resolve();
async function handle(m){
 const p=await plan;
 if(m.type==='config')return {room:p.room,draftName:p.draftName,ownerName:p.ownerName,year:Object.keys(p.goals)[0].slice(0,4)};
 const r=m.report;if(r?.room!==p.room||!r.facts)return false;
 const {board={}}=await chrome.storage.local.get('board');let changed=false;
 for(const [id,f] of Object.entries(r.facts)){
 if(!/^(us|day|neuro)\|\d{4}-\d\d-\d\d$/.test(id)||!['mine','taken','open','unavailable'].includes(f.status))continue;
 let prev=board[id];
 // An unnamed Taken badge is compatible with a previously identified owner.
 if(f.status==='unavailable'&&f.source==='calendar'&&['mine','taken'].includes(prev?.status))continue;
 const round=f.round||(prev?.status===f.status?prev.round:null);
 if(prev?.status===f.status&&prev?.source===f.source&&prev?.round===round)continue;
 board[id]={status:f.status,source:f.source,round,at:Date.now()};changed=true;
 }
 if(changed)await chrome.storage.local.set({board});return true;
}
chrome.runtime.onMessage.addListener((m,s,reply)=>{if(!['config','observed'].includes(m?.type))return;
 if(m.type==='observed'&&!s.tab&&!s.url?.startsWith(chrome.runtime.getURL('')))return;
 const run=serial.then(()=>handle(m));serial=run.catch(()=>{});run.then(reply,()=>reply(null));return true});
