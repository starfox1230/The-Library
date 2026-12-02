import {key,kinds,names,sameDayConflict} from './engine.js';
export const fileScope='https://www.googleapis.com/auth/drive.file';
export const apiOrigin='https://sheets.googleapis.com/*';
export const maxCount=n=>Math.max(0,Math.min(2,Number.isInteger(n)?n:0));

export function canPair(p,rule,held,x){
 const duplicate=held.some(a=>a.kind===x.kind&&a.date===x.date);
 if(duplicate||held.some(a=>a.date===x.date&&sameDayConflict(p,x.date,a.kind,x.kind)))return false;
 if(!p.holidays.includes(x.date))return true;
 return !held.some(a=>p.holidays.includes(a.date)&&(rule==='shift'||rule==='date'&&a.date!==x.date||rule==='day'&&a.kind==='day'&&x.kind==='day'));
}
export function fromBoard(id,v){
 const [kind,date]=id.split('|');
 return {id,kind,date,pay:v.pay,row:v.row};
}
export function proposedTurn(p,s,board,limits){
 const mine=Object.entries(board).filter(([,v])=>v.status==='mine').map(([id,v])=>fromBoard(id,v));
 const picked=[],counts={};const max=k=>maxCount(limits[k]);
 for(let depth=0;depth<2;depth++)for(const kind of kinds){
 if(depth>=max(kind))continue;
 const order=[...new Set([...(s.rank?.[kind]||p.rank[kind]),...(p.turnBackups?.[kind]||[])])];
 for(const date of order){
 const id=key(kind,date),v=board[id];if(v?.status!=='open'||!v.empty||!p.slots[kind]?.[date]||!Number.isInteger(v.row))continue;
 const x={...fromBoard(id,v),name:names[kind],rank:order.indexOf(date)+1};
 if(!canPair(p,s.rule,picked,x)||mine.some(a=>a.date===date&&(a.kind===kind||sameDayConflict(p,date,a.kind,kind))))continue;
 picked.push(x);counts[kind]=(counts[kind]||0)+1;break;
 }}
 return {picked,counts};
}

export function checkTurn(p,rule,board,choices){
 if(!Array.isArray(choices)||!choices.length||choices.length>6)throw Error('Review up to six picks first.');
 const mine=Object.entries(board).filter(([,v])=>v.status==='mine').map(([id,v])=>fromBoard(id,v));
 const picked=[],counts={};
 for(const x of choices){
 if(!x||!kinds.includes(x.kind)||!/^\d{4}-\d\d-\d\d$/.test(x.date))throw Error('Invalid shift in review.');
 const id=key(x.kind,x.date),v=board[id],label=names[x.kind]+' '+x.date;
 if(!p.slots[x.kind]?.[x.date]||v?.status!=='open'||!v.empty||v.row!==x.row||v.pay!==x.pay)throw Error(label+' changed or is no longer blank. Review again; nothing was written.');
 if(v.validation&&!(v.validation.condition?.type==='ONE_OF_LIST'&&v.validation.condition.values?.some(a=>a.userEnteredValue===p.googleSheet.claimName)))throw Error(label+' has a validation rule that cannot be safely verified. Use the cell link.');
 if(!canPair(p,rule,picked,x)||mine.some(a=>a.date===x.date&&(a.kind===x.kind||sameDayConflict(p,x.date,a.kind,x.kind)))||(counts[x.kind]||0)>=2)throw Error(label+' no longer fits the turn rules. Review again; nothing was written.');
 picked.push({...fromBoard(id,v),name:names[x.kind]});counts[x.kind]=(counts[x.kind]||0)+1;
 }
 return picked;
}
