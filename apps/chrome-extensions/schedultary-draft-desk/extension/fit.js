import {key,kinds,names,ownership,sameDayConflict} from './engine.js';

// Personal fit is separate from live availability and month urgency.
export function calendarSlot(p,s,k,d,marks=ownership(s)){
 const id=key(k,d),entry=marks[id],f=s.board?.[id]?.status||s.seen?.[id]?.v;
 const rank=s.rank[k].indexOf(d)+1, note=p.dateNotes?.[d], pay=p.slots[k]?.[d]!=null||f==='mine'||f==='taken'||s.sheetMode&&f==='open'?(s.board?.[id]?.pay??p.slots[k]?.[d]):undefined;
 const w=new Date(d+'T12:00Z').getUTCDay(),holiday=p.holidays.includes(d);
 const evidence=f==='open'?'Last seen open':f==='unavailable'?'Observed unavailable':f==='taken'?'Observed taken':f==='mine'?'Observed yours':'Availability unverified';
 const make=(tone,label,detail)=>({tone,label,detail,evidence,note:note?.label,rank,pay});
 if(entry?.status==='mine')return make('mine','Yours','Already assigned to you.');
 if(entry?.status==='taken'||f==='taken')return make('blocked','Taken','Another resident holds this shift.');
 if(k==='neuro'&&holiday&&pay==null&&s.board?.[id]?.pay===0)return make('absent','','');
 if(f==='unavailable')return make('blocked','Unavailable','Schedultary marked this shift unavailable; the owner is not identified.');
 if(pay==null){
 const rule=p.exclusions?.find(x=>d>=x.start&&d<=x.end);
 return rule?make('blocked',rule.label,'Protected in your plan.'):w===0?make('blocked','Sunday','No Sunday moonlighting.'):make('absent','','');
 }
 const other=kinds.find(o=>marks[key(o,d)]?.status==='mine'&&sameDayConflict(p,d,k,o));
 if(other)return {...make('blocked','Blocked','You already hold '+names[other]+' that day.'),conflict:true};
 const turn=Object.entries(marks).filter(([,v])=>v.status==='mine'&&v.round===s.round).map(([id])=>id);
 const held=turn.map(x=>x.split('|')[1]).filter(x=>p.holidays.includes(x));
 if(turn.filter(x=>x.startsWith(k+'|')).length>=2||holiday&&held.length&&(s.rule==='shift'||s.rule==='date'&&!held.includes(d)||s.rule==='day'&&k==='day'&&turn.some(x=>x.startsWith('day|')&&p.holidays.includes(x.split('|')[1]))))return make('wait','Next turn','Your current round limit applies. This is not a permanent conflict.');
 if(note?.preferOff)return make('caution','Birthday','Prefer to keep this date free; it is not a hard block.');
 const practice=(w===1||w===2)&&s.soccer&&d>=s.soccer&&!p.block.includes(d);
 const laterThu=w===4&&+d.slice(-2)>14, outside=p.block.some(x=>x.slice(0,7)===d.slice(0,7))&&!p.block.includes(d);
 if(rank)return make('ideal','#'+rank+' pick','On your '+names[k]+' rank list.'+(practice?' Possible soccer practice.':'')+(laterThu?' Possible book club.':''));
 if(practice||laterThu||outside||w===6)return make('caution',practice?'Soccer?':laterThu?'Book club?':outside?'Vacation?':'Saturday','Eligible backup with a family-time tradeoff.');
 if(w===5&&k==='neuro')return make('good','Good fit','Friday Neuro fits your preferences but is not on your local rank list.');
 if(w===4&&+d.slice(-2)<=14)return make('good','Good fit','Early Thursday fits your preferences but is not on your local rank list.');
 if((w===1||w===2)&&s.soccer&&d<s.soccer)return make('good','Good fit','Monday or Tuesday before your soccer season starts.');
 if(p.block.includes(d))return make('good','Good fit','Inside your planned workweek but not on your local rank list.');
 return make('backup','Backup','Eligible, but not on your current rank list.');
}
