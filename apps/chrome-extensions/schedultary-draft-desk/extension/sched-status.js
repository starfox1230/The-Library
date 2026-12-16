import {dateBlock,kinds,key,names,ownership,sameDayConflict,monthly} from './engine.js';
import {bindRemaining} from './remaining-ui.js';

// Eligibility is not a pay table. A confirmed exception still earns the
// ordinary (or holiday) rate when that class has one unambiguous plan rate.
function exceptionRate(p,k,date){
 const holiday=d=>!!p.holidays?.includes(d);
 const rates=new Set(Object.entries(p.slots[k]||{}).filter(([d])=>holiday(d)===holiday(date)).map(([,pay])=>pay));
 const [rate]=rates;
 return rates.size===1&&Number.isFinite(rate)&&rate>0?rate:undefined;
}

export function schedState(p,s,session,assigned={}){
 const round=session?.round||s.schedRound||1;
 const board={...s.board},seen={...s.seen},mark={...s.mark};
 const saved=session?.savedIds&&new Set(session.savedIds);
 if(saved){
 // Leave local corrections intact in storage, but never double-count them.
 for(const [id,entry] of Object.entries(mark))if(entry.status==='mine'||saved.has(id))delete mark[id];
 }
 for(const [id,entry] of Object.entries(board)){
 if(entry.status!=='mine')continue;
 if(saved&&!saved.has(id)){delete board[id];continue}
 const [k,date]=id.split('|');
 if(entry.pay==null&&p.slots[k]?.[date]==null)board[id]={...entry,pay:exceptionRate(p,k,date)};
 }
 for(const k of kinds)for(const date of session?.lists?.[k]||[])delete seen[key(k,date)];
 for(const [id,r] of Object.entries(assigned)){
 if(board[id]?.status==='mine'&&!board[id].round)board[id]={...board[id],round:r};
 }
 const rank=Object.fromEntries(kinds.map(k=>[k,(session?.lists?.[k]??s.rank[k]).filter(d=>!dateBlock(p,d)&&p.slots[k][d])]));
 return {...s,rank,round,board,session,seen,mark};
}
export function siteChoices(p,s,k){
 const mine=ownership(s);
 return (s.session?.lists?.[k]||[]).map((date,i)=>{
 const id=key(k,date),status=mine[id]?.status||s.board[id]?.status;
 const conflict=kinds.some(other=>mine[key(other,date)]?.status==='mine'&&sameDayConflict(p,date,k,other));
 const issue=dateBlock(p,date)||(!p.slots[k]?.[date]?'Outside plan':conflict?'Conflict':null);
 const label={mine:'Yours',taken:'Taken',unavailable:'Unavailable'}[status]||issue;
 return {date,rank:i+1,label,warning:!!issue&&label===issue};
 });
}
export function phase(a){
 if(!a)return 'Waiting for draft';
 if(a.published)return 'Published';
 return a.paused?'Paused':a.mine?'Your turn':a.view==='preferences'?'Preferences':a.view==='live'?'Live Draft':'Check draft';
}
export async function schedCommand(action,kind,date){
 const r=await chrome.runtime.sendMessage({type:'sched-jump',action,kind,date});
 if(!r?.ok)throw Error(r?.message||'Refresh your Schedultary tab.');
 return action==='check'?'Visible board checked.':r.message||'';
}
const el=(tag,t='')=>{const n=document.createElement(tag);n.textContent=t;return n};
export function bindSched(host){
 const remaining=window.parent===window?bindRemaining():null;
 const root=el('div'),bar=el('div'),line=el('strong'),alert=el('small'),note=el('small'),lists=el('details'),summary=el('summary'),body=el('div');
 root.className='sched-strip';bar.className='sched-bar';note.role='status';alert.className='sched-alert';
 const button=(label,action,k,d)=>{
 const b=el('button',label);b.type='button';b.onclick=async()=>{
 b.disabled=true;note.textContent='Checking…';
 try{note.textContent=await schedCommand(action,k,d)}catch(e){note.textContent=e.message}finally{b.disabled=false}
 };return b;
 };
 const read=button('Read all lists','lists');
 bar.append(line,button('Live Draft','live'),read,button('Check now','check'));
 lists.append(summary,body);root.append(bar,alert,lists,note);host.after(root);
 return (p,s,visible)=>{
 remaining?.(p,s,visible);
 root.hidden=!visible;if(!visible)return;
 const a=s.session,marks=ownership(s),mine=Object.values(marks).filter(x=>x.status==='mine').length;
 const auto=a?.auto===undefined?'Autodraft ?':a.auto?'Autodraft ON':'Autodraft OFF';
 line.textContent=[phase(a),a?.round&&'R'+a.round+'/'+a.rounds,a?.turn&&'Turn '+a.turn+'/'+a.turns,a?.slot&&'Slot '+a.slot,auto].filter(Boolean).join(' · ');
 root.dataset.mine=String(a?.mine===true);
 read.hidden=!a?.paused;
 const warnings=[];
 if(a?.confirmed!=null&&a.confirmed!==mine)warnings.push('Site: '+a.confirmed+' confirmed; '+mine+' identified here. Expand My Saved Picks.');
 if(a?.gross!=null&&a.confirmed===mine){
 const estimate=Object.values(monthly(p,s,marks)).reduce((a,b)=>a+b,0);
 if(Math.abs(estimate-a.gross)>.005)warnings.push('Pay mismatch: Schedultary $'+a.gross.toLocaleString()+' vs. local $'+estimate.toLocaleString()+'. Check saved picks and rates.');
 }
 lists.hidden=!!a?.published;
 if(a?.published){
 line.textContent='Published · '+mine+' assigned';
 alert.textContent=warnings.join(' ');
 return;
 }
 const order=['us','neuro','day'],count=order.filter(k=>a?.lists?.[k]).length;
 const choices=order.map(k=>siteChoices(p,s,k));
 const stale=order.filter(k=>a?.listCounts?.[k]!=null&&a.listCounts[k]!==a.lists?.[k]?.length);
 const mismatch=a?.rankedTotal!=null&&a.rankedTotal!==choices.flat().length;
 if(stale.length||mismatch)warnings.push('Last read differs from site'+(stale.length?' ('+stale.map(k=>names[k]).join(', ')+')':'')+'. '+(a.paused?'Read all lists.':'View saved lists between turns.'));
 const flagged=choices.flat().filter(x=>x.warning).length;
 if(a?.auto&&choices[2].filter(x=>!x.label).slice(0,2).filter(x=>p.holidays.includes(x.date)).length===2)
 warnings.push('Both top US AM dates are holidays. Check the one-day rule before Autodraft.');
 if(flagged)warnings.push(flagged+' saved choice(s) conflict with your plan. Check site lists.');
 alert.textContent=warnings.join(' ');
 summary.textContent='Site rankings · '+(count===3?choices.flat().length+' last read':count+'/3 lists read');
 const previous=body.scrollTop;
 body.replaceChildren(el('small','Top remaining ranks, not guaranteed picks. Only Schedultary’s saved lists drive Autodraft. Local pins and suggestions do not change them.'));
 for(const [i,k] of order.entries()){
 const rows=choices[i],date=d=>new Date(d+'T12:00Z').toLocaleDateString('en-US',{month:'short',day:'numeric',timeZone:'UTC'});
 const first=rows.filter(x=>!x.label).slice(0,2).map(x=>date(x.date)).join(' · ');
 const group=el('details'),old=lists.dataset[k];group.open=old==='open';
 group.ontoggle=()=>{if(group.isConnected)lists.dataset[k]=group.open?'open':''};
 group.append(el('summary',names[k]+' ('+rows.length+') · '+(first||(!a?.lists?.[k]?'Not read':'Check site'))));
 for(const x of rows){
 const b=button('#'+x.rank+' '+date(x.date)+(x.label?' · '+x.label:''),'show',k,x.date);
 if(x.warning)b.className='sched-alert';group.append(b);
 }
 body.append(group);
 }
 body.scrollTop=previous;
 };
}
