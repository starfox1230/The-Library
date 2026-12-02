import {sheetConfig,csvUrl,parseTab,sheetFailure} from './sheet-feed.js';

const cadence=12500;
let sheetJob=null;
async function refreshSheet(p,force){
 if(sheetJob)return sheetJob;
 sheetJob=(async()=>{
 const {sheetFeed,sourceMode}=await chrome.storage.local.get(['sheetFeed','sourceMode']);
 if(sourceMode!=='sheets')return false;
 const last=sheetFeed?.checkedAt||0,now=Date.now();
 if(now-last<(force?1800:cadence))return true;
 try{
 const c=sheetConfig(p);
 const parts=await Promise.all(['day','neuro','us'].map(async k=>{
 const r=await fetch(csvUrl(c,k),{cache:'no-store',credentials:'omit',redirect:'error',signal:AbortSignal.timeout(8000)});
 if(!r.ok||!/^text\/csv\b/i.test(r.headers.get('content-type')||''))throw Error('CSV unavailable for '+k);
 return parseTab(await r.text(),k,c,p.ownerName);
 }));
 const next=Object.assign({},...parts),previous=sheetFeed?.board||{};
 const same=Object.keys(next).length===Object.keys(previous).length&&Object.entries(next).every(([id,shift])=>previous[id]?.status===shift.status&&previous[id]?.pay===shift.pay);
 const board=same?previous:Object.fromEntries(Object.entries(next).map(([id,v])=>[id,{...v,at:previous[id]?.status===v.status&&previous[id]?.pay===v.pay?previous[id].at:now}]));
 await chrome.storage.local.set({sheetFeed:{board,observedAt:Date.now(),checkedAt:Date.now(),changeAt:same?sheetFeed?.changeAt:now}});
 return true;
 }catch{
 await chrome.storage.local.set({sheetFeed:sheetFailure(sheetFeed)});return false;
 }
 })().finally(()=>{sheetJob=null});
 return sheetJob;
}
chrome.sidePanel.setPanelBehavior({openPanelOnActionClick:true}).catch(console.error);
const plan=fetch(chrome.runtime.getURL('local-plan.json')).then(r=>r.json());
let serial=Promise.resolve();
async function handle(m){
 const p=await plan;
 if(m.type==='refresh-sheet')return refreshSheet(p,m.force===true);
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
chrome.runtime.onMessage.addListener((m,s,reply)=>{if(!['config','observed','refresh-sheet'].includes(m?.type))return;
 if(m.type==='refresh-sheet'&&!s.url?.startsWith(chrome.runtime.getURL('')))return;
 if(m.type==='observed'&&!s.tab&&!s.url?.startsWith(chrome.runtime.getURL('')))return;
 const run=serial.then(()=>handle(m));serial=run.catch(()=>{});run.then(reply,()=>reply(null));return true});
