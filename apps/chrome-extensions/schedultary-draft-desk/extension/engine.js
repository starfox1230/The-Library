export const kinds=['day','neuro','us'], names={day:'US AM',neuro:'N PM',us:'US PM'};
export const key=(k,d)=>k+'|'+d;
export const orderedRank=(plan,state,kind)=>[...new Set([...(state.rank?.[kind]||plan.rank[kind]),...(plan.turnBackups?.[kind]||[])])];
export function dateBlock(p,date){
 return p.exclusions?.find(x=>date>=x.start&&date<=x.end)?.label||
 (new Date(date+'T12:00Z').getUTCDay()===0?'Sunday':null);
}
export const defaultHolidayRule='day';
export const holidayRuleLabel={day:'One holiday daytime shift · no separate night limit',date:'One distinct holiday date',shift:'One holiday shift total'};
export function holidayRuleFor(state){
 // Pre-policy saves used a speculative default. Only new, explicit overrides take precedence.
 return state?.holidayRuleOverride&&Object.hasOwn(holidayRuleLabel,state.rule)?state.rule:defaultHolidayRule;
}
export function holidayLimitBlocks(p,rule,held,{kind,date}){
 return p.holidays.includes(date)&&held.some(a=>p.holidays.includes(a.date)&&(
 rule==='shift'||rule==='date'&&a.date!==date||(rule??defaultHolidayRule)==='day'&&a.kind==='day'&&kind==='day'));
}
// US Day + US PM can be worked together. Two evenings cannot.
// Keep the existing holiday exception for US Day + Neuro.
export function sameDayConflict(p,d,a,b){
 if(a===b)return false;
 if(a!=='day'&&b!=='day')return true;
 return (a==='neuro'||b==='neuro')&&!p.holidays.includes(d);
}
export function ownership(s){
 const marks={...s.mark};for(const [id,f] of Object.entries(s.board||{})){
 if(marks[id]&&(marks[id].at>=f.at||f.status==='unavailable'||(!marks[id].at&&f.status==='open')))continue;
 if(f.status==='mine'||f.status==='taken')marks[id]=f;else delete marks[id];
 }return marks;
}
export function pressure(p,s){
 const out={},marks=ownership(s),sum=monthly(p,s),mine=new Set(Object.keys(marks).filter(id=>marks[id].status==='mine'));
 for(const [m,goal] of Object.entries(s.goals)){
 const dates={},all=new Set(),lost=new Set(),open=new Set();
 for(const k of kinds)for(const [d,pay] of Object.entries(p.slots[k])){
 if(!d.startsWith(m)||dateBlock(p,d))continue;
 const id=key(k,d),isRank=s.rank[k].includes(d),f=s.board?.[id]?.status||s.seen?.[id]?.v;
 if(marks[id]||['unavailable','taken'].includes(f)){if(isRank&&!mine.has(id))lost.add(d);continue}
 if(kinds.some(other=>mine.has(key(other,d))&&sameDayConflict(p,d,k,other)))continue;
 all.add(d);if(!isRank)continue;
 const v=dates[d]??={day:0,us:0,neuro:0};v[k]=s.board?.[id]?.pay??pay;
 if(f==='open')open.add(d);
 }
 const days=Object.keys(dates).sort(),potential=days.reduce((n,d)=>{
 const {day,us,neuro}=dates[d];
 return n+Math.max(day+us,neuro+(sameDayConflict(p,d,'day','neuro')?0:day));
 },0);
 const gap=Math.max(0,goal-(sum[m]||0)),backups=[...all].filter(x=>!dates[x]).length;
 const blockMonth=p.block.some(d=>d.startsWith(m));
 const easier=[...all].filter(d=>{if(dates[d]||p.dateNotes?.[d]?.preferOff)return false;const w=new Date(d+'T12:00Z').getUTCDay();return (!blockMonth||p.block.includes(d))&&w>0&&w<6&&!(w===4&&+d.slice(-2)>14)&&!((w===1||w===2)&&s.soccer&&d>=s.soccer&&!p.block.includes(d))}).length;
 const short=Math.max(0,gap-potential),cushion=potential-gap;
 const urgency=!gap?0:Math.min(95,(short?42:cushion<500?32:cushion<1000?19:4)+Math.max(0,20-2*easier)+Math.max(0,10-backups)+Math.max(0,22-2*days.length)+Math.min(14,lost.size*4));
 out[m]={days,goal,gap,potential,short,cushion,backups,easier,open:open.size,unverified:days.filter(d=>!open.has(d)).length,lost:[...lost].filter(d=>!dates[d]&&!kinds.some(k=>mine.has(key(k,d)))).length,urgency,
 level:!gap?'Covered':short?'Needs backups':cushion<500?'No spare pick':cushion<1000?'Thin':'Room to spare'};
 }return out;
}
export function monthlyAssignments(p,s,marks=ownership(s)){
 const totals={};
 for(const [id,entry] of Object.entries(marks)){
 if(entry.status!=='mine')continue;
 const [k,d]=id.split('|');if(!kinds.includes(k)||!d)continue;
 const month=totals[d.slice(0,7)]??={pay:0,counts:{}};
 month.pay+=entry.pay??p.slots[k]?.[d]??0;
 month.counts[k]=(month.counts[k]||0)+1;
 }
 return totals;
}
export function monthly(p,s){return Object.fromEntries(Object.entries(monthlyAssignments(p,s)).map(([m,v])=>[m,v.pay]))}
export function recommend(p,s,k,now=Date.now()){
 const risk=pressure(p,s),marks=ownership(s),sum=monthly(p,s), mine=Object.keys(marks).filter(id=>marks[id].status==='mine'),turn=mine.filter(id=>marks[id].round===s.round);
 if(turn.filter(id=>id.startsWith(k+'|')).length>=2)return [];
 const h=d=>p.holidays.includes(d),held=turn.map(id=>{const [kind,date]=id.split('|');return {kind,date}}),rr=s.rank[k],earliest=Object.keys(s.goals).sort().find(m=>(sum[m]||0)<s.goals[m]*.7);
 const alternates=Object.keys(p.slots[k]).filter(d=>!rr.includes(d)&&risk[d.slice(0,7)]?.short>0);
 return [...rr,...alternates].map((d,i)=>{const id=key(k,d),mon=d.slice(0,7),w=new Date(d+'T12:00Z').getUTCDay(),gap=s.goals[mon]-(sum[mon]||0),obs=s.board?.[id]?{v:s.board[id].status,at:s.board[id].at}:s.seen[id],r=[];
 if(!p.slots[k][d]||dateBlock(p,d)||marks[id]||obs?.v==='unavailable'||s.sheetMode&&obs?.v!=='open'||kinds.some(other=>marks[key(other,d)]?.status==='mine'&&sameDayConflict(p,d,k,other)))return null;
 const double=mine.some(x=>x.endsWith('|'+d));
 if(holidayLimitBlocks(p,s.rule,held,{kind:k,date:d}))return null;
 let score=35-Math.min(i,30)*1.6; if(i>=rr.length){score-=95;r.push('unranked backup · preferred pay falls short')}function add(n,t){score+=n;r.push(t)}
 if(p.dateNotes?.[d]?.preferOff)add(-45,p.dateNotes[d].label+' · prefer off');
 if(h(d)){add(k==='day'?350:180,'holiday premium');if(d===p.firstHoliday)add(k==='day'?40:2,'preferred holiday');if(k==='us'&&double)add(-28,'long holiday double')}
 if(gap>0)add(risk[mon].urgency,'month: '+risk[mon].level.toLowerCase()+' · '+risk[mon].days.length+' preferred dates left');
 if(mon===earliest)add(18,'earliest month below 70%');if(gap<=0)add(-110,'monthly goal met');else add(30*Math.min(1,gap/Math.max(1,s.goals[mon])), 'month still short');
 if(w===5&&k==='neuro')add(15,'short Friday evening');if(w===4&&+d.slice(-2)<=14)add(8,'early Thursday');if(w===4&&+d.slice(-2)>14)add(-15,'late Thursday');
 if((w===1||w===2)&&s.soccer&&d>=s.soccer&&!p.block.includes(d))add(-15,'possible practice');if(p.rare.includes(d))add(14,'limited window');
 if(!p.block.includes(d)){let dist=Math.min(...mine.map(x=>Math.abs(Date.parse(x.split('|')[1])-Date.parse(d))/86400000));if(dist===1)add(-18,'adjacent to confirmed shift');else if(dist===2)add(-5,'two days from a pick')}else r.push('planned workweek');
 const pool=rr.filter(t=>t.slice(0,7)===mon);
 const taken=pool.filter(t=>marks[key(k,t)]?.status==='taken'||s.seen[key(k,t)]?.v==='unavailable').length;
 if(gap>0&&taken&&taken/pool.length>=.35)add(12,'remaining ranked dates thinning');
 return {id,k,d,score,reason:r.join(' · '),fresh:!!obs&&now-obs.at<15000};
 }).filter(Boolean).sort((a,b)=>b.score-a.score);
}
