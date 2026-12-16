import {sheetConfig,csvUrl,parseTab,sheetFailure,sheetShiftTarget,sheetCheckDelay,sheetRetryAt,sheetEditorTarget,sheetTurnBoard} from './sheet-feed.js';
import {holidayRuleFor,names,kinds} from './engine.js';
import {revisedDesk} from './rank-update.js';
import {readDraftTab} from './reconnect.js';
import {mergeSupply} from './remaining.js';

import {getFileToken,googleSheetClient,verifiedApply} from './turn-write.js';

import {guideStorageKey,guideTarget,orderedGuide,guidePosition} from './manual-guide.js';

let sheetJob=null;
async function refreshSheet(p,force,boundary){
 if(sheetJob){if(!boundary)return sheetJob;await sheetJob;return refreshSheet(p,force,boundary)}
 sheetJob=(async()=>{
 const {sheetFeed,sourceMode,desk}=await chrome.storage.local.get(['sheetFeed','sourceMode','desk']);
 if(sourceMode!=='sheets')return false;
 const now=Date.now();
 const valid=()=>!boundary||(boundary.round===(desk?.round||1)&&(boundary.action==='finish'?sheetFeed?.activeTurn===boundary.round:
 !sheetFeed?.activeTurn&&(boundary.action==='next'?sheetFeed?.finishedTurn===boundary.round:sheetFeed?.finishedTurn!==boundary.round)));
 if(!valid())return false;
 if((!boundary||sheetFeed?.problem)&&sheetCheckDelay(sheetFeed,force,now))return !sheetFeed?.problem;
 let retryAt=0;
 try{
 const c=sheetConfig(p);
 const parts=await Promise.allSettled(['day','neuro','us'].map(async k=>{
 const r=await fetch(csvUrl(c,k),{cache:'no-store',credentials:'omit',redirect:'error',signal:AbortSignal.timeout(8000)});
 if(r.status===429||r.status===503)retryAt=Math.max(retryAt,sheetRetryAt(r.headers.get('retry-after')));
 if(!r.ok||!/^text\/csv\b/i.test(r.headers.get('content-type')||''))throw Error('CSV unavailable for '+k);
 return parseTab(await r.text(),k,c,p.ownerName);
 }));
 if(parts.some(part=>part.status==='rejected'))throw Error('Incomplete Sheets response');
 const next=Object.assign({},...parts.map(part=>part.value)),previous=sheetFeed?.board||{};
 const same=Object.keys(next).length===Object.keys(previous).length&&Object.entries(next).every(([id,shift])=>previous[id]?.status===shift.status&&previous[id]?.pay===shift.pay&&previous[id]?.row===shift.row&&previous[id]?.empty===shift.empty&&previous[id]?.assignee===shift.assignee);
 const priorTurn=sheetFeed?.activeTurn||null,board=same?previous:sheetTurnBoard(next,previous,priorTurn,now);
 const advancing=boundary?.action==='next';
 const activeTurn=boundary?(boundary.action==='finish'?null:boundary.round+Number(advancing)):priorTurn;
 const finishedTurn=boundary?(boundary.action==='finish'?boundary.round:null):sheetFeed?.finishedTurn||null;
 const completedAt=Date.now();
 const latest=boundary?await chrome.storage.local.get(['desk','sourceMode']):{};
 if(boundary&&(latest.sourceMode!=='sheets'||(latest.desk?.round||1)!==boundary.round))return false;
 const advance=advancing?{desk:{rank:p.rank,goals:p.goals,soccer:p.soccer,seen:{},mark:{},...latest.desk,round:activeTurn}}:{};
 await chrome.storage.local.set({...advance,sheetFeed:{board,activeTurn,finishedTurn,observedAt:completedAt,checkedAt:completedAt,attemptedAt:now,changeAt:same&&!boundary?sheetFeed?.changeAt:completedAt}});
 return true;
 }catch{
 await chrome.storage.local.set({sheetFeed:sheetFailure(sheetFeed,Date.now(),retryAt)});return false;
 }
 })().finally(()=>{sheetJob=null});
 return sheetJob;
}
chrome.sidePanel.setPanelBehavior({openPanelOnActionClick:true}).catch(console.error);
const plan=fetch(chrome.runtime.getURL('local-plan.json')).then(r=>r.json());
let serial=Promise.resolve();
async function handle(m){
 const p=await plan;
 if(m.type==='prepare-preferences'){
 const {desk,schedUpgrade}=await chrome.storage.local.get(['desk','schedUpgrade']),updated=revisedDesk(p,desk);
 const changes=updated?{desk:updated}:{};
 if(schedUpgrade!==p.room&&p.preferredSource==='schedultary')Object.assign(changes,{sourceMode:'schedultary',schedUpgrade:p.room});
 if(Object.keys(changes).length)await chrome.storage.local.set(changes);return true;
 }
 if(m.type==='sheet-turn')return ['start','finish','next'].includes(m.action)&&Number.isSafeInteger(m.round)&&m.round>0&&refreshSheet(p,true,m);
 if(m.type==='check-claim-auth'||m.type==='apply-turn')return claimAction(p,m);
 if(m.type==='guide-start'||m.type==='guide-move')return guideAction(p,m);
 if(m.type==='sheet-jump')return sheetJump(p,m);
 if(m.type==='sched-jump'){
 const result=await schedJump(p,m);
 if(result?.ok&&result.report){
 const saved=await handle({type:'observed',report:result.report});
 return {ok:saved,message:saved?(m.action==='check'?'Visible board checked.':'Read all three lists. No rankings changed.'):'Could not verify the room.'};
 }
 return result;
 }
 if(m.type==='config')return {room:p.room,draftName:p.draftName,ownerName:p.ownerName,year:Object.keys(p.goals)[0].slice(0,4)};
 const r=m.report;if(r?.room!==p.room||!r.facts)return false;
 const {board={},schedSession:old={}}=await chrome.storage.local.get(['board','schedSession']);let changed=false;
 const session={...old,...r.session,lists:{...old.lists,...r.lists},confirmed:r.confirmed??old.confirmed};
 session.supply=mergeSupply(old.supply,r);
 if(session.published){
 for(const k of ['round','rounds','turn','turns','slot','auto'])delete session[k];
 const open=new Set(r.publishedOpen||[]);
 for(const [id,f] of Object.entries(board)){
 if(f.status==='open'&&!open.has(id)){delete board[id];changed=true}
 }
 }
 if(r.session?.view==='live'&&!r.session.round){delete session.round;delete session.turn;delete session.mine}
 if(r.session?.view!=='live')session.mine=!!r.session?.mine;
 // Old calendar scans treated some preference controls as unavailable.
 // A newly validated list retires only those legacy, anonymous observations.
 // It does not prove an opening or supersede live feed / named owners.
 for(const kind of kinds)for(const date of r.lists?.[kind]||[]){
 const id=kind+'|'+date,prior=board[id];
 const emptyPaused=session.paused&&session.emptyFeed&&session.confirmed===0;
 if(prior?.status==='unavailable'&&(prior.source==='calendar'||emptyPaused)&&!prior.verified&&!r.facts[id]){
 delete board[id];changed=true;
 }
 }
 for(const [id,f] of Object.entries(r.facts)){
 if(!/^(us|day|neuro)\|\d{4}-\d\d-\d\d$/.test(id)||!['mine','taken','open','unavailable'].includes(f.status))continue;
 let prev=board[id];
 // An unnamed Taken badge is compatible with a previously identified owner.
 if(f.status==='unavailable'&&f.source==='calendar'&&['mine','taken'].includes(prev?.status))continue;
 const round=f.round||(prev?.status===f.status?prev.round:null)||
 (f.status==='mine'&&r.session?.round===1?1:null);
 if(prev?.verified&&prev.status===f.status&&prev.source===f.source&&prev.round===round)continue;
 board[id]={status:f.status,source:f.source,round,verified:true,at:Date.now()};changed=true;
 }
 if(r.session?.savedIds){
 const saved=new Set(r.session.savedIds);
 for(const [id,f] of Object.entries(board)){
 if(f.status==='mine'&&!saved.has(id)){delete board[id];changed=true}
 }
 }
 const updates=changed?{board}:{};
 if(JSON.stringify(session)!==JSON.stringify(old))updates.schedSession=session;
 if(Object.keys(updates).length)await chrome.storage.local.set(updates);return true;
}
async function claimAction(p,m){
 try{
 const {sourceMode,desk,turnClaims={}}=await chrome.storage.local.get(['sourceMode','desk','turnClaims']);
 if(sourceMode!=='sheets')throw Error('Switch to Google Sheets mode first.');
 const c=sheetConfig(p);
 const client=await googleSheetClient(p,await getFileToken(false));
 if(m.type==='check-claim-auth'){await client.read();return {ok:true}}
 const round=desk?.round??1;
 if(!Number.isSafeInteger(round)||round<1||m.round!==round)throw Error('Your local turn changed. Review again.');
 const tag=c.id+'|'+round;
 if(turnClaims[tag])throw Error('An apply was already sent for this local turn. Check the sheet. Advance only when it is your next turn.');
 const result=await verifiedApply(p,holidayRuleFor(desk),m.picks,client,async(phase,selected)=>{
 await chrome.storage.local.set({turnClaims:{...turnClaims,[tag]:{phase,ids:selected.map(x=>x.id),at:Date.now()}}});
 });
 if(result.ok)await refreshSheet(p,true);
 return result;
 }catch(e){return {ok:false,message:e.message||'Could not prepare the Google Sheets write.'}}
}
async function openWorkbookCell(config,kind,cell){
 const gid=String(config.tabs[kind]),workbook=config.id;
 const msg={type:'sheet-nav-go',workbook,gid,cell,tab:config.tabNames?.[kind]};
 const send=(id,message)=>chrome.tabs.sendMessage(id,message,{frameId:0}).catch(()=>false);
 const [local,all]=await Promise.all([chrome.tabs.query({currentWindow:true}),chrome.tabs.query({})]);
 const ids=[...new Set([...local.filter(t=>t.active),...local,...all].map(t=>t.id).filter(Number.isInteger))];
 const matches=await Promise.all(ids.map(id=>send(id,{type:'sheet-nav-find',workbook})));
 const i=matches.findIndex(url=>typeof url==='string');
 let id;
 if(i>=0){
 id=ids[i];
 const tab=await chrome.tabs.update(id,{active:true});
 if(!local.some(t=>t.id===id))await chrome.windows.update(tab.windowId,{focused:true});
 if(await send(id,msg))return;
 // If Sheets doesn't accept the in-page navigation, both URL fields must target the same worksheet.
 await chrome.tabs.update(id,{url:sheetEditorTarget(workbook,gid,cell,matches[i]),active:true});
 }else{
 id=(await chrome.tabs.create({url:sheetEditorTarget(workbook,gid,cell),active:true})).id;
 }
 const until=Date.now()+8000;
 while(Date.now()<until){
 if(await send(id,{...msg,type:'sheet-nav-confirm'}))return;
 await new Promise(resolve=>setTimeout(resolve,180));
 }
 throw Error('Could not confirm '+names[kind]+' '+cell+' in Sheets. Verify the worksheet and cell before pasting.');
}
async function sheetJump(p,m){
 try{
 const {sourceMode,sheetFeed}=await chrome.storage.local.get(['sourceMode','sheetFeed']);
 if(sourceMode!=='sheets')throw Error('Switch to Google Sheets mode first.');
 const config=sheetConfig(p),target=sheetShiftTarget(config,m.kind,m.date,sheetFeed?.board?.[m.kind+'|'+m.date]);
 if(!target)throw Error('This shift no longer has a confirmed row in the Sheets feed.');
 if(sheetFeed.problem)throw Error('The latest Sheets read failed. Use Check now before jumping to a cell.');
 await openWorkbookCell(config,m.kind,target.cell);
 return {ok:true};
 }catch(e){return {ok:false,message:e.message||'Could not open the spreadsheet cell.'};}
}
async function schedJump(p,m){
 try{
 const {sourceMode}=await chrome.storage.local.get('sourceMode'),year=Object.keys(p.goals)[0].slice(0,4);
 if(sourceMode==='sheets'||!['lists','live','check'].includes(m.action)&&(!kinds.includes(m.kind)||!/^\d{4}-\d\d-\d\d$/.test(m.date)||m.date.slice(0,4)!==year))throw Error('Select a shift in Schedultary mode.');
 const config={room:p.room,draftName:p.draftName,year,ownerName:p.ownerName};
 const [local,all]=await Promise.all([chrome.tabs.query({currentWindow:true}),chrome.tabs.query({})]);
 const tabs=[...new Map([...local.filter(t=>t.active),...local,...all].map(t=>[t.id,t])).values()];
 const send=(t,args)=>chrome.tabs.sendMessage(t.id,{config,...args},{frameId:0}).catch(()=>null);
 const matches=await Promise.all(tabs.map(t=>send(t,{type:'sched-find'})));
 let tab=tabs[matches.indexOf(true)];
 if(!tab&&m.action==='check'){
 const active=local.find(t=>t.active);
 if(active&&/^https:\/\/schedultary\.com\/drafts(?:[/?#]|$)/.test(active.url||'')){
 const report=await readDraftTab(active,config);
 if(report?.room===p.room)return {ok:true,report};
 }
 }
 if(!tab)throw Error('Open the matching Schedultary draft tab, then try again.');
 if(m.action==='check'){
 const report=await send(tab,{type:'scan'});
 return report?.room===p.room?{ok:true,report}:{ok:false,message:'Could not read this draft.'};
 }
 // Refresh must never pull focus away from a pick or another window.
 if(m.action!=='lists'){
 await chrome.tabs.update(tab.id,{active:true});
 if(!local.some(t=>t.id===tab.id))await chrome.windows.update(tab.windowId,{focused:true});
 }
 const result=await send(tab,{type:'sched-show',action:m.action,date:m.date,kind:m.kind});
 return result||{ok:false,message:'Refresh the Schedultary tab and try again.'};
 }catch(e){return {ok:false,message:e.message||'Could not open Schedultary.'}}
}
async function guideAction(p,m){
 try{
 const {sourceMode,manualPickGuide:old,sheetFeed}=await chrome.storage.local.get(['sourceMode',guideStorageKey,'sheetFeed']);
 if(sourceMode!=='sheets')throw Error('Switch to Google Sheets mode first.');
 if(!sheetFeed?.board||sheetFeed.problem)throw Error('The latest Sheets read is unavailable. Use Check now and try again.');
 const config=sheetConfig(p),start=m.type==='guide-start';
 if(!start&&old?.sheetId!==config.id)throw Error('Start a guide from Review my picks first.');
 const picks=start?orderedGuide(p,m.picks):old.picks;
 const index=guidePosition(picks,sheetFeed?.board,{index:m.index,previous:start?null:old,action:m.action});
 if(index<picks.length){
 const target=guideTarget(p,picks[index]);
 await openWorkbookCell(config,picks[index].kind,target.cell);
 }
 await chrome.storage.local.set({[guideStorageKey]:{sheetId:config.id,picks,index}});
 return {ok:true,done:index===picks.length};
 }catch(e){return {ok:false,message:e.message||'Could not open the spreadsheet cell.'};}
}
chrome.runtime.onMessage.addListener((m,s,reply)=>{if(!['config','observed','refresh-sheet','sheet-turn','prepare-preferences','apply-turn','check-claim-auth','guide-start','guide-move','sheet-jump','sched-jump'].includes(m?.type))return;
 if(m.type==='prepare-preferences'&&!['desk.html','calendar.html','turn.html'].some(page=>s.url===chrome.runtime.getURL(page)))return;
 if(m.type==='sheet-turn'&&!['desk.html','calendar.html'].some(page=>s.url===chrome.runtime.getURL(page)))return;
 if(m.type==='sched-jump'&&!['desk.html','calendar.html'].some(page=>s.url===chrome.runtime.getURL(page)))return;
 if(m.type==='sheet-jump'&&![chrome.runtime.getURL('calendar.html'),chrome.runtime.getURL('desk.html')].includes(s.url))return;
 if(['apply-turn','check-claim-auth','guide-start'].includes(m.type)&&s.url!==chrome.runtime.getURL('turn.html'))return;
 if(m.type==='guide-move'&&!['desk.html','calendar.html','turn.html'].some(page=>s.url===chrome.runtime.getURL(page)))return;
 if(m.type==='refresh-sheet'){
 if(!s.url?.startsWith(chrome.runtime.getURL('')))return;
 // Views share one in-flight read and do not queue behind each other's polling ticks.
 plan.then(p=>refreshSheet(p,m.force===true)).then(reply,()=>reply(false));return true;
 }
 if(m.type==='observed'&&!s.tab&&!s.url?.startsWith(chrome.runtime.getURL('')))return;
 const run=serial.then(()=>handle(m));serial=run.catch(()=>{});run.then(reply,()=>reply(null));return true});
