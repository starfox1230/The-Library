import {kinds,key,ownership,sameDayConflict,dateBlock,orderedRank} from './engine.js';
import {canPair} from './pair.js';
import {prioritize} from './opportunity.js';

const parse=id=>{const [kind,date]=id.split('|');return {id,kind,date}};
const clashes=(plan,x,y)=>x.date===y.date&&(x.kind===y.kind||sameDayConflict(plan,x.date,x.kind,y.kind));
const validRound=n=>Number.isSafeInteger(n)&&n>0;
const boardFact=(s,x)=>s.board?.[x.id];
export function roundStatus(s,x,marks=ownership(s)){
 if(marks[x.id]?.status==='mine')return 'Confirmed';
 if(marks[x.id]?.status==='taken')return 'Taken';
 const v=boardFact(s,x),status=v?.status||s.seen?.[x.id]?.v;
 if(status==='taken')return 'Taken';
 if(status==='unavailable'||s.sheetMode&&v&&(status!=='open'||!v.empty||!(v.pay>0)))return 'Unavailable';
 return status==='open'&&(!s.sheetMode||v?.pay>0&&Number.isInteger(v.row))?'Open':'Unverified';
}
function eligible(plan,s,x,marks){
 if(dateBlock(plan,x.date))return dateBlock(plan,x.date);
 if(!plan.slots[x.kind]?.[x.date])return 'Outside your eligible plan';
 const status=roundStatus(s,x,marks);
 if(status==='Taken'||status==='Unavailable')return status;
 if(s.sheetMode&&status!=='Open')return 'Not verified open';
 return null;
}

export function roundPlan(plan,s,saved={},length=3,limits=null){
 const current=validRound(s.round)?s.round:1,marks=ownership(s),pins=saved.pins||{},assigned=saved.assigned||{};
 const orders=Object.fromEntries(kinds.map(k=>[k,orderedRank(plan,s,k)]));
 const reserved=Object.entries(pins).filter(([,r])=>validRound(r)&&r>=current).map(([id,round])=>({...parse(id),round}));
 const mine=Object.entries(marks).filter(([,v])=>v.status==='mine').map(([id,v])=>{
 const round=[v.round,assigned[id]].find(validRound);
 return {...parse(id),round,mode:'confirmed',attributed:!v.round&&!!round};
 });
 const extra=mine.filter(v=>!v.round).sort((a,b)=>a.date.localeCompare(b.date));
 const before=[],rounds=[];
 const rowCount=Math.max(length,...reserved.map(x=>x.round-current+1));
 for(let round=current;round<current+Math.min(rowCount,24);round++){
 const groups=Object.fromEntries(kinds.map(k=>[k,[]])),held=mine.filter(v=>v.round===round);
 for(const x of held)groups[x.kind]?.push(x);
 const candidates=reserved.filter(x=>x.round===round&&marks[x.id]?.status!=='mine'),goodPins=[];
 for(const x of candidates){
 if(limits&&groups[x.kind].filter(y=>y.mode!=='confirmed').length>=limits[x.kind])continue;
 const why=eligible(plan,s,x,marks)||
 (mine.some(y=>clashes(plan,x,y))?'Conflicts with a confirmed shift':null)||
 (groups[x.kind].length>=2?'Both slots are filled':null)||
 (!canPair(plan,s.rule,[...held,...goodPins],x)?'Conflicts with another pick or a round rule':null);
 if(!why)goodPins.push(x);
 groups[x.kind].push({...x,mode:why?'pinnedBlocked':'pinned',why});
 }
 const proposed=[];
 for(let pass=0;pass<2;pass++)for(const k of kinds){
 if(groups[k].length>=2||limits&&groups[k].filter(y=>y.mode!=='confirmed').length>=limits[k])continue;
 const occupied=[...mine,...before,...reserved,...proposed],options=[];
 for(const kind of kinds)for(const [index,date] of orders[kind].entries()){
 const item={id:key(kind,date),kind,date,rank:index+1,mode:'suggested'};
 if(eligible(plan,s,item,marks)||occupied.some(y=>clashes(plan,item,y)))continue;
 item.allowed=canPair(plan,s.rule,[...held,...goodPins,...proposed],item);
 item.status=roundStatus(s,item,marks);options.push(item);
 }
 const x=prioritize(plan,s,k,options,[...mine,...before,...goodPins,...proposed]);if(!x)continue;
 groups[k].splice(groups[k].findIndex(y=>y.mode.startsWith('pinned'))<0?groups[k].length:groups[k].findIndex(y=>y.mode.startsWith('pinned')),0,x);
 proposed.push(x);
 }
 before.push(...goodPins,...proposed);rounds.push({number:round,groups});
 }
 return {rounds,extra,orders};
}

export function pinPreview(plan,s,saved,length,round,kind,date){
 if(!kinds.includes(kind)||!validRound(round)||round<(s.round||1)||round>=(s.round||1)+24)return {error:'Choose an upcoming round.'};
 const id=key(kind,date);
 if(ownership(s)[id]?.status==='mine')return {error:'This shift is already confirmed.'};
 if(saved.pins?.[id])return {error:'Already pinned in Round '+saved.pins[id]+'.'};
 const original=roundPlan(plan,s,saved,length).rounds.find(x=>x.number===round)?.groups[kind]||[];
 const pin={...saved,pins:{...(saved.pins||{}),[id]:round}};
 const updated=roundPlan(plan,s,pin,length).rounds.find(x=>x.number===round)?.groups[kind]||[];
 const newPin=updated.find(x=>x.id===id);
 if(!newPin||newPin.mode==='pinnedBlocked')return {error:newPin?.why||'Could not pin this shift.'};
 const replaced=original.filter(x=>x.mode==='suggested'&&!updated.some(y=>x.id===y.id));
 return {pin,replaced};
}
