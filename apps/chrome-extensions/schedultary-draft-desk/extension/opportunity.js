import {key,names,sameDayConflict} from './engine.js';
const monthNames='January February March April May June July August September October November December'.split(' ');

// A coverage ratio, not a forecast. A flexible date is worth less as a
// substitute. Two incompatible evenings never count as two days of pay.
export function prioritize(p,s,k,options,held){
 const pool=options.filter(x=>x.kind===k&&x.allowed);
 if(!p.shiftGoals||!pool.length)return pool[0];
 const months=new Map(),block=p.block||[],soccer=s.soccer??p.soccer;
 const pay=x=>s.board?.[key(x.kind,x.date)]?.pay??p.slots[x.kind]?.[x.date]??0;
 function month(d){
 const m=d.slice(0,7);
 if(!months.has(m))months.set(m,{m,count:0,evenings:0,eveningDates:new Map(),earned:0,good:0,flex:0,supply:0,dates:new Map()});
 return months.get(m);
 }
 for(const x of held){const m=month(x.date);m.count+=Number(x.kind===k);m.evenings+=Number(x.kind!=='day');m.earned+=pay(x)}
 for(const x of options){
 const m=month(x.date),w=new Date(x.date+'T12:00Z').getUTCDay(),holiday=p.holidays.includes(x.date);
 x.flex=!holiday&&!!(p.dateNotes?.[x.date]?.preferOff||block.some(d=>d.startsWith(m.m))&&!block.includes(x.date)||
 w===4&&+x.date.slice(-2)>14||soccer&&x.date>=soccer&&[1,2].includes(w)&&!block.includes(x.date)||
 w===6&&!(s.rank?.[x.kind]||p.rank[x.kind]).includes(x.date));
 const weight=(x.flex?0.3:1)*(x.status==='Unverified'?0.65:1);
 if(x.kind!=='day')m.eveningDates.set(x.date,Math.max(m.eveningDates.get(x.date)||0,weight));
 if(x.kind===k){if(x.flex)m.flex++;else m.good++;m.supply+=weight}
 if(!m.dates.has(x.date))m.dates.set(x.date,{});
 m.dates.get(x.date)[x.kind]=pay(x)*weight;
 }
 for(const m of months.values()){
 m.capacity=0;
 for(const [d,v] of m.dates){const {day=0,us=0,neuro=0}=v;m.capacity+=Math.max(day+us,neuro+(sameDayConflict(p,d,'day','neuro')?0:day))}
 m.gap=Math.max(0,((s.goals||p.goals)?.[m.m]||0)-m.earned-(p.planningBuffer?.[m.m]||0));
 m.need=Math.max(0,(p.shiftGoals[m.m]?.[k]||0)-m.count);
 }
 for(const x of pool){
 const m=month(x.date),holiday=p.holidays.includes(x.date),double=held.some(h=>h.date===x.date&&h.kind!==k);
 const typePressure=Math.min(2,m.need/Math.max(.3,m.supply));
 const payPressure=Math.min(2,m.gap/Math.max(1,m.capacity));
 const goals=p.shiftGoals[m.m]||{},eveningsNeeded=Math.max(0,(goals.us||0)+(goals.neuro||0)-m.evenings);
 const sharedPressure=k==='day'||!m.need?0:Math.min(2,eveningsNeeded/Math.max(.3,[...m.eveningDates.values()].reduce((a,b)=>a+b,0)));
 x.score=(holiday?800:0)+(holiday&&k==='day'&&x.date===p.firstHoliday?420:0)-(holiday&&double?60:0)+(m.need?32:0)+85*typePressure+35*sharedPressure+45*payPressure
 -(x.flex?42:0)-(x.status==='Unverified'?12:0)-9*Math.log2(1+x.rank)-(p.dateNotes?.[x.date]?.preferOff?70:0);
 x.reason=(holiday?'Premium holiday. ':'')+monthNames[Number(m.m.slice(5))-1]+': '+m.good+' good '+names[k]+' date'+(m.good===1?'':'s')+' left for '+m.need+' still wanted'+(m.flex?' ('+m.flex+' fallback'+(m.flex===1?'':'s')+')':'')+'. Planning gap: $'+Math.round(m.gap).toLocaleString('en-US')+'.'+
 (p.planningBuffer?.[m.m]?' Includes an estimated $'+p.planningBuffer[m.m]+' outside-income buffer, not shift pay.':'')+
 (s.sheetMode?'':' Unverified options are discounted.');
 }
 return pool.sort((a,b)=>b.score-a.score||a.rank-b.rank)[0];
}
