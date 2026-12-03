import {key,kinds,names,sameDayConflict,dateBlock,orderedRank} from './engine.js';
import {roundPlan} from './round-plan.js';
import {canPair} from './pair.js';
export {canPair};
export const fileScope='https://www.googleapis.com/auth/drive.file';
export const apiOrigin='https://sheets.googleapis.com/*';
export const maxCount=n=>Math.max(0,Math.min(2,Number.isInteger(n)?n:0));

export function fromBoard(id,v){
 const [kind,date]=id.split('|');
 return {id,kind,date,pay:v.pay,row:v.row};
}
export function proposedTurn(p,s,board,limits,saved={}){
 const caps=Object.fromEntries(kinds.map(k=>[k,maxCount(limits[k])]));
 const groups=roundPlan(p,{...s,board,sheetMode:true,mark:{},seen:{}},saved,1,caps).rounds[0].groups;
 const picked=[],counts={};
 for(let i=0;i<2;i++)for(const k of kinds){
 const x=groups[k].filter(y=>['suggested','pinned'].includes(y.mode))[i];if(!x||i>=caps[k])continue;
 picked.push({...fromBoard(x.id,board[x.id]),name:names[k],rank:x.rank||orderedRank(p,s,k).indexOf(x.date)+1});
 counts[k]=(counts[k]||0)+1;
 }
 return {picked,counts};
}

export function checkTurn(p,rule,board,choices){
 if(!Array.isArray(choices)||!choices.length||choices.length>6)throw Error('Review up to six picks first.');
 const mine=Object.entries(board).filter(([,v])=>v.status==='mine').map(([id,v])=>fromBoard(id,v));
 const picked=[],counts={};
 for(const x of choices){
 if(!x||!kinds.includes(x.kind)||!/^\d{4}-\d\d-\d\d$/.test(x.date))throw Error('Invalid shift in review.');
 const id=key(x.kind,x.date),v=board[id],label=names[x.kind]+' '+x.date;
 if(dateBlock(p,x.date))throw Error(label+' is blocked in your plan. Nothing was written.');
 if(!p.slots[x.kind]?.[x.date]||v?.status!=='open'||!v.empty||v.row!==x.row||v.pay!==x.pay)throw Error(label+' changed or is no longer blank. Review again; nothing was written.');
 if(v.validation&&!(v.validation.condition?.type==='ONE_OF_LIST'&&v.validation.condition.values?.some(a=>a.userEnteredValue===p.googleSheet.claimName)))throw Error(label+' has a validation rule that cannot be safely verified. Use the cell link.');
 if(!canPair(p,rule,picked,x)||mine.some(a=>a.date===x.date&&(a.kind===x.kind||sameDayConflict(p,x.date,a.kind,x.kind)))||(counts[x.kind]||0)>=2)throw Error(label+' no longer fits the turn rules. Review again; nothing was written.');
 picked.push({...fromBoard(id,v),name:names[x.kind]});counts[x.kind]=(counts[x.kind]||0)+1;
 }
 return picked;
}
