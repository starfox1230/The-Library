export const kinds=['day','neuro','us'], names={day:'US Day',neuro:'Neuro Evening',us:'US PM'};
export const key=(k,d)=>k+'|'+d;
export function monthly(p,s){const v={};for(const [id,entry] of Object.entries(s.mark)){if(entry.status!=='mine')continue;const [k,d]=id.split('|');v[d.slice(0,7)]=(v[d.slice(0,7)]||0)+(p.slots[k]?.[d]||0)}return v}
export function recommend(p,s,k,now=Date.now()){
 const sum=monthly(p,s), mine=Object.keys(s.mark).filter(id=>s.mark[id].status==='mine'),turn=mine.filter(id=>s.mark[id].round===s.round);
 if(turn.filter(id=>id.startsWith(k+'|')).length>=2)return [];
 const h=d=>p.holidays.includes(d),holidays=turn.map(id=>id.split('|')[1]).filter(h),rr=s.rank[k],earliest=Object.keys(s.goals).sort().find(m=>(sum[m]||0)<s.goals[m]*.7);
 return rr.map((d,i)=>{const id=key(k,d),mon=d.slice(0,7),w=new Date(d+'T12:00Z').getUTCDay(),gap=s.goals[mon]-(sum[mon]||0),obs=s.seen[id],r=[];
 if(!p.slots[k][d]||s.mark[id]||obs?.v==='unavailable'||turn.some(other=>other===id)||mine.some(x=>x.endsWith('|'+d)&&k!=='day'&&!x.startsWith('day|')))return null;
 const double=mine.some(x=>x.endsWith('|'+d));if(double&&!h(d))return null;
 if(h(d)&&holidays.length&&(s.rule==='shift'||s.rule==='date'&&!holidays.includes(d)||s.rule==='day'&&k==='day'&&turn.some(x=>x.startsWith('day|')&&h(x.split('|')[1]))))return null;
 let score=35-i*1.6;function add(n,t){score+=n;r.push(t)}
 if(h(d)){add(k==='day'?350:180,'holiday premium');if(d===p.firstHoliday)add(k==='day'?40:2,'preferred holiday');if(k==='us'&&double)add(-28,'long holiday double')}
 if(mon===earliest)add(32,'earliest month below 70%');if(gap<=0)add(-110,'monthly goal met');else add(30*Math.min(1,gap/Math.max(1,s.goals[mon])), 'month still short');
 if(w===5&&k==='neuro')add(15,'short Friday evening');if(w===4&&+d.slice(-2)<=14)add(8,'early Thursday');if(w===4&&+d.slice(-2)>14)add(-15,'late Thursday');
 if((w===1||w===2)&&s.soccer&&d>=s.soccer&&!p.block.includes(d))add(-15,'possible practice');if(p.rare.includes(d))add(14,'limited window');
 if(!p.block.includes(d)){let dist=Math.min(...mine.map(x=>Math.abs(Date.parse(x.split('|')[1])-Date.parse(d))/86400000));if(dist===1)add(-18,'adjacent to confirmed shift');else if(dist===2)add(-5,'two days from a pick')}else r.push('planned workweek');
 const pool=rr.filter(t=>t.slice(0,7)===mon);
 const taken=pool.filter(t=>s.mark[key(k,t)]?.status==='taken'||s.seen[key(k,t)]?.v==='unavailable').length;
 if(gap>0&&taken&&taken/pool.length>=.35)add(12,'remaining ranked dates thinning');
 return {id,k,d,score,reason:r.join(' · '),fresh:!!obs&&now-obs.at<15000};
 }).filter(Boolean).sort((a,b)=>b.score-a.score);
}
