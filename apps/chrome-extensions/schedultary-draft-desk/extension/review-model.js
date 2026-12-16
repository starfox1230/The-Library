import {dateBlock,names,sameDayConflict} from './engine.js';
import {ledgerRows,ledgerTotals} from './ledger.js';
import {remaining} from './remaining.js';

export function makeReview(p,s){
 const mine=ledgerRows(p,s),totals=ledgerTotals(mine),a=s.session||{};
 const {rows,fit,missing}=remaining(p,s);
 const warnings=[];
 if(!a.savedIds||a.confirmed!==mine.length)warnings.push('Assignments not fully verified. Check My Saved Picks.');
 if(totals.missingPay||a.gross!=null&&a.gross!==totals.pay)warnings.push('Check rates against Schedultary before using these totals.');
 if(missing.length)warnings.push(a.published?'Open the published results to verify Still Open.':'Partial availability. Check all three Schedultary grids.');
 const notes=d=>{
 const day=new Date(d+'T12:00Z').getUTCDay();
 if(p.dateNotes?.[d])return p.dateNotes[d].label;
 if(day===4&&+d.slice(-2)>14)return 'Possible book club';
 if(s.soccer&&d>=s.soccer&&!p.block?.includes(d)){
 if(day===6)return 'Check family plans';
 if(day===1||day===2)return 'Possible soccer';
 }
 return '';
 };
 const shifts=mine.map(({date,kind,pay})=>{
 const overlap=mine.some(x=>x.date===date&&sameDayConflict(p,date,kind,x.kind));
 const reason=dateBlock(p,date)||(overlap?'Overlapping shifts':'');
 return {date,label:names[kind],pay,reason,note:notes(date)};
 });
 const options=fit.map(({date,kind,note})=>({
 date,label:names[kind],pay:p.slots[kind][date],note:note==='Double day'?'Double day':notes(date)
 }));
 const excluded=rows.filter(x=>x.reason).map(({date,kind,reason})=>({date,label:names[kind],reason}));
 return {goals:s.goals||p.goals,shifts,options,excluded,warnings,exclusions:p.exclusions||[],published:!!a.published};
}
