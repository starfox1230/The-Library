import {kinds,names} from './engine.js';
import {sheetConfig} from './sheet-feed.js';

export const guideStorageKey='manualPickGuide';
const formatDate=iso=>new Date(iso+'T12:00Z').toLocaleDateString('en-US',{weekday:'short',month:'short',day:'numeric',timeZone:'UTC'});

export function guideTarget(plan,pick){
 const config=sheetConfig(plan),{kind,date,row}=pick||{};
 if(!kinds.includes(kind)||!/^\d{4}-\d\d-\d\d$/.test(date)||date<config.start||date>config.end||!plan.slots[kind]?.[date]||!Number.isInteger(row)||row<2||row>420)throw Error('That pick is not a valid draft cell.');
 const cell='D'+row,tab=config.tabNames?.[kind]||names[kind];
 return {cell,tab,url:'https://docs.google.com/spreadsheets/d/'+config.id+'/edit#gid='+config.tabs[kind]+'&range='+cell};
}

export function orderedGuide(plan,picks){
 if(!Array.isArray(picks)||!picks.length||picks.length>6)throw Error('Select up to six reviewed picks.');
 const ids=new Set();return picks.map(p=>{
 guideTarget(plan,p);const id=p.kind+'|'+p.date;if(ids.has(id))throw Error('A pick was repeated.');ids.add(id);
 return {kind:p.kind,date:p.date,row:p.row};
 });
}

export function nextGuideIndex(q,action){
 if(!q?.picks?.length||!Number.isInteger(q.index)||q.index<0||q.index>q.picks.length)throw Error('Review your picks and start a guide first.');
 if(action==='next')return Math.min(q.index+1,q.picks.length);
 if(action==='back')return Math.max(q.index-1,0);
 if(action==='reopen')return q.index;
 throw Error('Invalid guide action.');
}

export function bindGuide(root,plan){
 if(!root||!plan.googleSheet)return;
 const info=root.querySelector('.guide-info'),note=root.querySelector('.guide-note'),actions=root.querySelector('.guide-actions');
 let queue,mode,busy=false;
 const btn=(text,action)=>{const b=document.createElement('button');b.textContent=text;b.type='button';b.onclick=action;actions.append(b);return b;};
 function render(){
 root.hidden=mode!=='sheets'||queue?.sheetId!==plan.googleSheet.id;
 if(root.hidden)return;
 actions.replaceChildren();
 const item=queue.picks[queue.index],count=queue.picks.length;
 if(item){const {tab,cell}=guideTarget(plan,item);info.textContent=(queue.index+1)+' / '+count+' · '+formatDate(item.date)+' · '+names[item.kind]+' · '+tab+'!'+cell;}
 else info.textContent='End of list · check your edits in the workbook.';
 const move=action=>async()=>{if(busy)return;busy=true;note.textContent='';render();try{const r=await chrome.runtime.sendMessage({type:'guide-move',action});if(!r?.ok)throw Error(r?.message||'Could not open that cell.');}catch(e){note.textContent=e.message;}finally{busy=false;render();}};
 if(queue.index>0)btn('Previous pick',move('back')).disabled=busy;
 if(item){
 btn('Reopen cell',move('reopen')).disabled=busy;
 const next=btn(queue.index+1<count?'Next pick →':'Finish guide',move('next'));next.className='mine';next.disabled=busy;
 btn('Copy '+(plan.googleSheet.claimName||'assignee'),()=>navigator.clipboard.writeText(plan.googleSheet.claimName||plan.ownerName).then(()=>note.textContent='Name copied.',()=>note.textContent='Type '+(plan.googleSheet.claimName||plan.ownerName)+' into the cell.'));
 }}
 chrome.storage.local.get([guideStorageKey,'sourceMode']).then(v=>{queue=v[guideStorageKey];mode=v.sourceMode;render();});
 chrome.storage.onChanged.addListener((c,a)=>{if(a!=='local'||!c[guideStorageKey]&&!c.sourceMode)return;if(c[guideStorageKey])queue=c[guideStorageKey].newValue;if(c.sourceMode)mode=c.sourceMode.newValue;render();});
}
