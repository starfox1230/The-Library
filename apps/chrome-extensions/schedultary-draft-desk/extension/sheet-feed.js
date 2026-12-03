// Google Sheets read-only feed. Keep the workbook ID and name tokens in the local plan.
const monthNames='jan feb mar apr may jun jul aug sep oct nov dec'.split(' ');
const weekdayNames='sun mon tue wed thu fri sat'.split(' ');
const canon=v=>String(v??'').normalize('NFKC').replace(/\s+/gu,' ').trim().toLowerCase();
export const sheetCheckIntervalMs=5000;
export const sheetPollTickMs=1000;

export function sheetCheckDelay(feed,force=false,now=Date.now()){
 if(!feed?.checkedAt)return 0;
 if(feed.problem){
 const wait=Math.min(60000,sheetCheckIntervalMs*2**Math.min(feed.failures||1,4));
 return Math.max(0,feed.checkedAt+wait-now,(feed.retryAt||0)-now);
 }
 return Math.max(0,(force?feed.checkedAt:(feed.attemptedAt??feed.checkedAt))+(force?1800:sheetCheckIntervalMs)-now);
}

export function sheetRetryAt(header,now=Date.now()){
 if(!header)return 0;
 const retry=/^\d+$/.test(header)?now+1000*Number(header):Date.parse(header);
 return Number.isFinite(retry)&&retry>now?retry:0;
}

export function csv(text){
 const rows=[];let row=[],cell='',quoted=false;
 for(let i=0;i<text.length;i++){
 const c=text[i];
 if(c==='"'){if(quoted&&text[i+1]==='"'){cell+='"';i++}else quoted=!quoted;continue}
 if(quoted){cell+=c;continue}
 if(c===','){row.push(cell);cell='';continue}
 if(c==='\r'||c==='\n'){if(c==='\r'&&text[i+1]==='\n')i++;row.push(cell);rows.push(row);row=[];cell='';continue}
 cell+=c;
 }if(quoted)throw Error('Incomplete CSV');if(cell||row.length){row.push(cell);rows.push(row)}return rows
}
export function sheetConfig(p){
 const s=p.googleSheet;if(!s||!/^[\w-]{20,100}$/.test(s.id||'')||!['day','neuro','us'].every(k=>Number.isInteger(s.tabs?.[k])&&s.tabs[k]>=0))throw Error('No sheet configured');
 if(!/^\d{4}-\d\d-\d\d$/.test(s.start)||!/^\d{4}-\d\d-\d\d$/.test(s.end)||s.start.slice(0,4)!==s.end.slice(0,4)||s.end<s.start)throw Error('Invalid draft date window');return s;
}
export function csvUrl(s,k){
 return 'https://docs.google.com/spreadsheets/d/'+s.id+'/gviz/tq?'+new URLSearchParams({tqx:'out:csv',gid:String(s.tabs[k]),range:'A1:E420',headers:'0'});
}
export function assigneeCell(config,kind,row){
 const cell='D'+row;
 return {cell,url:sheetEditorTarget(config.id,config.tabs[kind],cell)};
}
export function sheetEditorTarget(workbook,gid,cell,current){
 const fallback=new URL('https://docs.google.com/spreadsheets/d/'+workbook+'/edit');
 let base=fallback;
 if(current){
 const u=new URL(current),id=u.pathname.match(/^\/spreadsheets\/(?:u\/\d+\/)?d\/([\w-]+)(?:\/u\/\d+)?\/edit\/?$/)?.[1];
 if(u.origin===fallback.origin&&id===workbook)base=u;
 }
 base.searchParams.set('gid',gid);base.hash='gid='+gid+'&range='+cell;
 return base.href;
}
export function sheetShiftTarget(config,kind,date,entry){
 if(!config||!['day','neuro','us'].includes(kind)||!/^\d{4}-\d\d-\d\d$/.test(date)||date<config.start||date>config.end)return null;
 if(!entry||!['mine','taken','open'].includes(entry.status)||!(entry.pay>0)||!Number.isInteger(entry.row)||entry.row<2||entry.row>420)return null;
 return assigneeCell(config,kind,entry.row);
}
export function parseTab(text,k,s,ownerName){
 return parseRows(csv(text.replace(/^\uFEFF/,'')),k,s,ownerName);
}
export function parseRows(rows,k,s,ownerName){
 const year=s.start.slice(0,4),out={};
 if(canon(rows[0]?.[3])!=='moonlighter')throw Error('Unexpected assignment column in '+k);
 const owners=new Set([ownerName,...(s.ownerAliases||[])].map(canon).filter(Boolean));let blankPay=0;
 for(const [i,row] of rows.slice(1).entries()){
 const [weekday,month,day,owner,rawPay]=row;
 const m=monthNames.indexOf(canon(month).slice(0,3)),w=weekdayNames.indexOf(canon(weekday).slice(0,3));
 if(m<0||w<0||!/^\d{1,2}$/.test(canon(day)))continue;
 const d=year+'-'+String(m+1).padStart(2,'0')+'-'+canon(day).padStart(2,'0');
 if(d<s.start||d>s.end)continue;
 const date=new Date(d+'T12:00Z');
 // The tab contains the same months from two calendar years only at its June/July edges.
 if(!Number.isFinite(date.getTime())||date.toISOString().slice(0,10)!==d||date.getUTCDay()!==w)continue;
 const who=canon(owner),n=Number(String(rawPay??'').replace(/[$,\s]/g,'')),pay=Number.isFinite(n)&&n>0?n:0;
 const nonshift=!pay||/^(?:holiday|closed|no shift|n\/a|not needed|[-–—]+)$/.test(who)||who.includes('*');
 if(nonshift&&!pay)blankPay++;
 const status=nonshift?'unavailable':owners.has(who)?'mine':who&&!/^(?:open|unassigned|available)$/.test(who)?'taken':'open';
 const id=k+'|'+d;
 if(out[id])throw Error('Duplicate dated row in '+k);
 out[id]={status,pay,source:'Google Sheets',round:null,row:i+2,empty:!who};
 if(status==='mine'||status==='taken')out[id].assignee=String(owner).trim();
 }
 const count=Object.keys(out).length;
 if(count<({day:30,neuro:80,us:120})[k]||blankPay===count)throw Error('Too few valid rows in '+k);
 return out;
}
export function sheetState(s,feed,assigned={}){
 const board={...feed?.board};
 for(const [id,round] of Object.entries(assigned))if(board[id]?.status==='mine'&&!board[id].round&&Number.isSafeInteger(round)&&round>0)board[id]={...board[id],round};
 return {...s,board,mark:{},seen:{},sheetMode:true,activeTurn:feed?.activeTurn||null,finishedTurn:feed?.finishedTurn||null};
}

// The workbook has no round history. Attribute only observed transitions across
// two complete reads, with an explicit personal turn open between them.
export function sheetTurnBoard(next,previous,activeTurn,now){
 return Object.fromEntries(Object.entries(next).map(([id,v])=>{
 const old=previous[id],same=old?.status===v.status&&old?.pay===v.pay&&old?.assignee===v.assignee;
 const round=v.status!=='mine'?null:old?.status==='mine'?old.round||null:old&&activeTurn?activeTurn:null;
 return [id,{...v,round,at:same?old.at:now}];
 }));
}
export function sheetLabel(feed){
 if(!feed?.checkedAt)return 'Sheets · waiting for first read';
 const time=new Date(feed.checkedAt).toLocaleTimeString([],{hour:'numeric',minute:'2-digit',second:'2-digit'});
 if(feed.problem)return feed.observedAt?'Read failed · showing last good read at '+new Date(feed.observedAt).toLocaleTimeString():'Sheets read failed · no verified availability';
 return 'Last checked: '+time;
}

export function sheetFailure(previous,now=Date.now(),retryAt=0){
 return {...previous,checkedAt:now,problem:true,failures:previous?.problem?(previous.failures||1)+1:1,retryAt};
}
