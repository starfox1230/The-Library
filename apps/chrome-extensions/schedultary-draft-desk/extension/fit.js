import {key,kinds,names,ownership,sameDayConflict,holidayLimitBlocks,dateBlock} from './engine.js';

function familyWindows(p,s,d){
 const w=new Date(d+'T12:00Z').getUTCDay();
 return {practice:(w===1||w===2)&&!!s.soccer&&d>=s.soccer&&!p.block.includes(d),
 laterThu:w===4&&+d.slice(-2)>14};
}
export function dayNotes(p,s,d){
 const {practice,laterThu}=familyWindows(p,s,d);
 return [p.dateNotes?.[d],practice&&{label:'Possible soccer practice',shortLabel:'Soccer?'},
 laterThu&&{label:'Possible book club',shortLabel:'Book club?'}].filter(n=>n?.label);
}
export function chipLabel(k,v){
 return names[k]+(v.conflict?' blocked':['Yours','Taken','Unavailable','Next turn'].includes(v.label)?' · '+v.label:'');
}

// Personal fit is separate from live availability and month urgency.
export function calendarSlot(p,s,k,d,marks=ownership(s)){
 const id=key(k,d),entry=marks[id],observed=s.board?.[id],f=observed?.status||s.seen?.[id]?.v;
 const rank=s.rank[k].indexOf(d)+1,note=p.dateNotes?.[d],pay=observed?.pay??p.slots[k]?.[d];
 const w=new Date(d+'T12:00Z').getUTCDay(),holiday=p.holidays.includes(d);
 const evidence=f==='open'?'Last seen open':f==='unavailable'?'Observed unavailable':f==='taken'?'Observed taken':f==='mine'?'Observed yours':'Availability unverified';
 const make=(tone,label,detail)=>({tone,label,detail,evidence,note:note?.label,rank,pay});
 // A restriction describes the date, not the existence of a slot. In Sheets mode
 // only a real paid schedule row can produce a shift badge or link.
 const exists=s.sheetMode?observed?.pay>0&&['open','mine','taken'].includes(f):pay>0||observed?.source==='calendar'&&pay!==0||f==='mine'||f==='taken';
 if(!exists)return make('absent','','');
 const blockedDay=dateBlock(p,d);
 if(entry?.status==='mine')return make(blockedDay?'blocked':'mine','Yours','Already assigned to you.'+(blockedDay?' This date is marked '+blockedDay+'.':''));
 if(entry?.status==='taken'||f==='taken')return make('blocked','Taken','Another resident holds this shift.');
 if(blockedDay)return make('blocked','Blocked','This date is marked '+blockedDay+'. Open the shift to review it.');
 if(f==='unavailable')return make('blocked','Unavailable','Schedultary marked this shift unavailable; the owner is not identified.');
 const other=kinds.find(o=>marks[key(o,d)]?.status==='mine'&&sameDayConflict(p,d,k,o));
 if(other)return {...make('blocked','Blocked','You already hold '+names[other]+' that day.'),conflict:true};
 const turn=Object.entries(marks).filter(([,v])=>v.status==='mine'&&v.round===s.round).map(([id])=>id);
 const held=turn.map(id=>{const [kind,date]=id.split('|');return {kind,date}});
 if(turn.filter(x=>x.startsWith(k+'|')).length>=2||holidayLimitBlocks(p,s.rule,held,{kind:k,date:d}))return make('wait','Next turn','Your current round limit applies. This is not a permanent conflict.');
 if(note?.preferOff)return make('caution',note.shortLabel||'Prefer off','Prefer to keep this date free; it is not a hard block.');
 const {practice,laterThu}=familyWindows(p,s,d),outside=p.block.some(x=>x.slice(0,7)===d.slice(0,7))&&!p.block.includes(d);
 if(rank)return make('ideal','#'+rank+' pick','On your '+names[k]+' rank list.');
 if(practice||laterThu||outside||w===6)return make('caution',practice?'Soccer?':laterThu?'Book club?':outside?'Vacation?':'Saturday','Eligible backup with a family-time tradeoff.');
 if(w===5&&k==='neuro')return make('good','Good fit','Friday Neuro fits your preferences but is not on your local rank list.');
 if(w===4&&+d.slice(-2)<=14)return make('good','Good fit','Early Thursday fits your preferences but is not on your local rank list.');
 if((w===1||w===2)&&s.soccer&&d<s.soccer)return make('good','Good fit','Monday or Tuesday before your soccer season starts.');
 if(p.block.includes(d))return make('good','Good fit','Inside your planned workweek but not on your local rank list.');
 return make('backup','Backup','Eligible, but not on your current rank list.');
}
