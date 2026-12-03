import {kinds,ownership} from './engine.js';

// Read assignments from the active source, not from the personal rank list.
export function ledgerRows(plan,state,{owner='mine',kind='all',month='all'}={}){
 const rows=[];
 for(const [id,entry] of Object.entries(ownership(state))){
 const [k,date]=id.split('|');
 if(!kinds.includes(k)||!/^\d{4}-\d\d-\d\d$/.test(date)||!['mine','taken'].includes(entry.status))continue;
 if(owner!=='all'&&owner!==entry.status||kind!=='all'&&kind!==k||month!=='all'&&month!==date.slice(0,7))continue;
 const pay=entry.pay??plan.slots[k]?.[date];
 rows.push({date,kind:k,status:entry.status,assignee:entry.assignee||null,round:entry.round||null,source:entry.source||'local correction',pay:Number.isFinite(pay)&&pay>0?pay:null});
 }
 return rows.sort((a,b)=>a.date.localeCompare(b.date)||kinds.indexOf(a.kind)-kinds.indexOf(b.kind));
}

export function ledgerTotals(rows){
 const counts={};
 let pay=0,missingPay=0;
 for(const row of rows){
 counts[row.kind]=(counts[row.kind]||0)+1;
 if(row.pay!=null)pay+=row.pay;else missingPay++;
 }
 return {counts,pay,missingPay};
}
