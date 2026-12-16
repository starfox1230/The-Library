import {schedState} from './sched-status.js';
import {makeReview} from './review-model.js';
import {renderReview} from './review-ui.js';

async function start(){
 const plan=await (await fetch('local-plan.json')).json();
 const keys=['desk','board','schedSession'];
 let previous;
 async function update(){
 const {desk,board,schedSession}=await chrome.storage.local.get(keys);
 const state=schedState(plan,{rank:plan.rank,soccer:plan.soccer,...desk,board},schedSession);
 const data=makeReview(plan,state),next=JSON.stringify(data);
 if(previous!==next)renderReview(data);
 previous=next;
 }
 chrome.storage.onChanged.addListener((changes,area)=>{
 if(area==='local'&&keys.some(k=>changes[k]))update();
 });
 await update();
}
start().catch(()=>document.getElementById('status').textContent='Cannot load your local plan. Open Draft Desk and check the selected draft.');
