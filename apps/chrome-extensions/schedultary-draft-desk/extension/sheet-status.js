import {sheetCheckDelay,sheetCheckIntervalMs,sheetLabel} from './sheet-feed.js';

export function bindSheetStatus(bar){
 const label=bar.querySelector('#sync-state'),button=bar.querySelector('.sheet-check'),note=bar.querySelector('.sheet-check-note');
 let current,pending=false;
 button.title='Optional: assignments update automatically about every '+sheetCheckIntervalMs/1000+' seconds.';
 function render(feed,visible){
 current=feed;
 bar.hidden=!visible;
 if(!visible||!feed?.problem)note.textContent='';
 bar.toggleAttribute('data-problem',!!feed?.problem);
 label.textContent=sheetLabel(feed);
 }
 button.onclick=async()=>{
 if(pending||bar.hidden)return;
 const wait=current?.problem?sheetCheckDelay(current,true):0;
 if(wait>0){note.textContent='Retrying automatically in about '+Math.ceil(wait/1000)+'s.';return}
 pending=true;button.disabled=true;button.textContent='Checking…';note.textContent='';
 try{
 const ok=await chrome.runtime.sendMessage({type:'refresh-sheet',force:true});
 const {sheetFeed}=await chrome.storage.local.get('sheetFeed');
 render(sheetFeed,!bar.hidden);
 if(!ok&&!bar.hidden)note.textContent='Could not refresh. Draft Desk will retry automatically.';
 }catch{
 if(!bar.hidden)note.textContent='Could not check. Reopen Draft Desk if this persists.';
 }finally{
 pending=false;button.disabled=false;button.textContent='Check now';
 }
 };
 return {render};
}
