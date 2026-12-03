import {kinds,names} from './engine.js';
import {assigneeCell,sheetConfig} from './sheet-feed.js';
import {copyAssignee} from './cell-clipboard.js';

export const guideStorageKey='manualPickGuide';
const formatDate=iso=>new Date(iso+'T12:00Z').toLocaleDateString('en-US',{weekday:'short',month:'short',day:'numeric',timeZone:'UTC'});

export function guideTarget(plan,pick){
 const config=sheetConfig(plan),{kind,date,row}=pick||{};
 if(!kinds.includes(kind)||!/^\d{4}-\d\d-\d\d$/.test(date)||date<config.start||date>config.end||!plan.slots[kind]?.[date]||!Number.isInteger(row)||row<2||row>420)throw Error('That pick is not a valid draft cell.');
 return {...assigneeCell(config,kind,row),tab:config.tabNames?.[kind]||names[kind]};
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
export function guidePosition(picks,board,{index,previous,action}={}){
 const row=x=>board?.[x.kind+'|'+x.date];
 const isShift=x=>x&&row(x)?.row===x.row&&row(x).pay>0&&['open','mine','taken'].includes(row(x).status);
 const isBlank=x=>isShift(x)&&row(x).status==='open'&&row(x).empty;
 const next=previous?nextGuideIndex(previous,action):index??0;
 if(!Number.isInteger(next)||next<0||next>picks.length||!previous&&next===picks.length)throw Error('Select a reviewed pick.');
 if(previous&&action==='next'||!previous&&index==null){
 let i=next;while(i<picks.length&&!isBlank(picks[i]))i++;
 if(!previous&&i===picks.length)throw Error('None of these picks is still blank.');
 return i;
 }
 if(!isShift(picks[next]))throw Error('This shift moved or is no longer available. Review the picks again for its current cell.');
 if(!previous&&!isBlank(picks[next]))throw Error('This cell is no longer blank. The other pick links still work.');
 return next;
}

export function bindGuide(root,plan){
 if(!root||!plan.googleSheet)return;
 const info=root.querySelector('.guide-info'),note=root.querySelector('.guide-note'),actions=root.querySelector('.guide-actions'),name=plan.googleSheet.claimName||plan.ownerName;
 let queue,mode,busy=false;
 const btn=(text,action)=>{const b=document.createElement('button');b.textContent=text;b.type='button';b.onclick=action;actions.append(b);return b;};
 function render(){
 root.hidden=mode!=='sheets'||queue?.sheetId!==plan.googleSheet.id;
 if(root.hidden)return;
 actions.replaceChildren();
 const item=queue.picks[queue.index],count=queue.picks.length;
 if(item){const {tab,cell}=guideTarget(plan,item);info.textContent=(queue.index+1)+' / '+count+' · '+formatDate(item.date)+' · '+names[item.kind]+' · '+tab+'!'+cell;}
 else info.textContent='End of list · check your edits in the workbook.';
 const move=action=>async()=>{
 if(busy)return;
 busy=true;note.textContent='';
 try{
 const opensCell=nextGuideIndex(queue,action)<queue.picks.length;
 const copying=opensCell?copyAssignee(name):null;
 render();
 const copied=await copying;
 const r=await chrome.runtime.sendMessage({type:'guide-move',action});
 if(!r?.ok)throw Error(r?.message||'Could not open that cell.');
 if(r.done)note.textContent='No more blank cells in this list.';
 else if(opensCell)note.textContent=copied?'Copied '+name+' to the clipboard.':'Clipboard unavailable. Enter '+name+' yourself.';
 }catch(e){note.textContent=e.message;}finally{busy=false;render();}
 };
 if(queue.index>0)btn('Previous pick',move('back')).disabled=busy;
 if(item){
 btn('Reopen cell',move('reopen')).disabled=busy;
 const next=btn(queue.index+1<count?'Next pick →':'Finish guide',move('next'));next.className='mine';next.disabled=busy;
 }}
 chrome.storage.local.get([guideStorageKey,'sourceMode']).then(v=>{queue=v[guideStorageKey];mode=v.sourceMode;render();});
 chrome.storage.onChanged.addListener((c,a)=>{if(a!=='local'||!c[guideStorageKey]&&!c.sourceMode)return;if(c[guideStorageKey])queue=c[guideStorageKey].newValue;if(c.sourceMode)mode=c.sourceMode.newValue;render();});
}
