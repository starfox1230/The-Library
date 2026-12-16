import {dateBlock,key,kinds,names,ownership,sameDayConflict} from './engine.js';

// Keep separate calendar snapshots: Live Draft usually shows only a rolling
// feed, not the three full grids. Losing sight of a grid is not a sellout.
export function mergeSupply(previous={},report,now=Date.now()){
 if(report.session?.published){
 if(!report.publishedOpen)return {};
 return Object.fromEntries(kinds.map(k=>{
 const ids=report.publishedOpen.filter(id=>id.startsWith(k+'|'));
 const open=Object.fromEntries(ids.map(id=>[id,{rank:0,flag:previous[k]?.open?.[id]?.flag||null}]));
 const prior=previous[k],same=prior?.published&&JSON.stringify(prior.open)===JSON.stringify(open);
 return [k,{published:true,at:same?prior.at:now,size:ids.length,open}];
 }));
 }
 const supply=structuredClone(previous);
 for(const kind of kinds){
 const grid=report.inventory?.[kind];
 if(!grid)continue;
 const size=Object.keys(grid).length,prior=supply[kind];
 const full=report.session?.view==='preferences'&&size>0&&size>=(prior?.size||0);
 const open=full?{}:{...prior?.open};
 for(const [id,item] of Object.entries(grid)){
 if(item)open[id]=item;else delete open[id];
 }
 // Avoid storage writes and redraws on every countdown tick.
 const refreshed=full&&(!prior?.at||now-prior.at>=60000||JSON.stringify(prior.open)!==JSON.stringify(open));
 supply[kind]={size:full?size:prior?.size||0,at:refreshed?now:prior?.at||0,open};
 }
 for(const [id,f] of Object.entries(report.facts||{})){
 if(f.status!=='open')delete supply[id.split('|')[0]]?.open[id];
 }
 return supply;
}

export function remaining(p,s){
 const supply=s.session?.supply||{},marks=ownership(s),rows=[],missing=[];
 for(const k of kinds){
 const grid=supply[k];
 if(!grid?.at)missing.push(names[k]);
 const open={...grid?.open};
 // After an extension upgrade, show only explicit last-seen openings until
 // each category is visited. Never count an unobserved rank as open.
 if(!grid?.at&&!s.session?.published)for(const [id,f] of Object.entries(s.board||{})){
 if(id.startsWith(k+'|')&&f.status==='open'&&f.source==='calendar'&&f.verified)open[id]??={rank:0};
 }
 for(const [id,item] of Object.entries(open)){
 const [kind,d]=id.split('|');
 if(kind!==k||!p.goals[d.slice(0,7)]||marks[id]||s.board?.[id]?.status==='unavailable'&&!item.rank)continue;
 const busy=kinds.some(other=>marks[key(other,d)]?.status==='mine'&&sameDayConflict(p,d,k,other));
 const reason=dateBlock(p,d)||(busy?'Overlap':item.flag)||(!p.slots[k]?.[d]?'Outside plan':null);
 const day=new Date(d+'T12:00Z').getUTCDay();
 const note=p.dateNotes?.[d]?.shortLabel||(kinds.some(other=>marks[key(other,d)]?.status==='mine')?'Double day':
 day===6?'Saturday':(day===1||day===2)&&s.soccer&&d>=s.soccer&&!p.block?.includes(d)?'Soccer?':
 day===4&&+d.slice(-2)>14?'Book club?':'');
 rows.push({id,date:d,kind:k,rank:item.rank,reason,note});
 }
 }
 rows.sort((a,b)=>a.date.localeCompare(b.date)||kinds.indexOf(a.kind)-kinds.indexOf(b.kind));
 return {rows,missing,fit:rows.filter(x=>!x.reason),ranked:rows.filter(x=>x.rank).sort((a,b)=>a.rank-b.rank)};
}
