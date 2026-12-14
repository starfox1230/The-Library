import {kinds,names,key,ownership} from './engine.js';
import {roundPlan,roundStatus,pinPreview} from './round-plan.js';
import {phase} from './sched-status.js';
import {turnAction} from './turn-control.js';

export const roundPanelKey='draftRoundPlans';
const dateText=d=>new Date(d+'T12:00Z').toLocaleDateString('en-US',{weekday:'short',month:'short',day:'numeric',timeZone:'UTC'});
const node=(tag,text,cls)=>{const e=document.createElement(tag);e.textContent=text;if(cls)e.className=cls;return e};
const btn=(text,click,cls)=>{const e=node('button',text,cls);e.type='button';e.onclick=click;return e};
const cash=n=>new Intl.NumberFormat('en-US',{style:'currency',currency:'USD',maximumFractionDigits:0}).format(n);

export function bindRoundPanel({panel,workbench,toggle,showDate,openSource,changeRound}){
 const $=id=>panel.querySelector('#'+id),roundsHost=$('plan-rounds'),status=$('plan-message'),composer=$('plan-composer');
 let input,active=false,filter='day',length=3,rankOpen=false,extraOpen=false,candidate=null,roundForPin=null,lastSuggestions=new Map();
 const opened=new Set(),explanations=new Set();
 let trackingBusy=false;
 $('turn-track').onclick=async()=>{
 if(trackingBusy||input.source!=='sheets')return;
 const round=input.current,{action}=turnAction(input.state,round);trackingBusy=true;render();
 try{
 if(!await chrome.runtime.sendMessage({type:'sheet-turn',action,round}))throw Error('Turn not changed. Check the Sheets connection and local round, then try again.');
 status.textContent=action==='finish'?'Finished. Start your next turn when the snake returns to you.':'Tracking new assignments from this Sheets read.';
 }catch(e){status.textContent=e.message}finally{trackingBusy=false;render()}
 };
 function visible(open){
 active=open;panel.hidden=!open;workbench.classList.toggle('planner-open',open);
 toggle.textContent=open?'Hide round planner':'Round planner';toggle.setAttribute('aria-expanded',String(open));
 if(open&&input)render();
 }
 toggle.onclick=()=>visible(!active);
 $('plan-close').onclick=()=>{visible(false);toggle.focus()};
 $('plan-earlier').onclick=()=>changeRound(-1);
 $('plan-next').onclick=()=>changeRound(1);
 $('plan-more').onclick=()=>{length=Math.min(24,length+1);render()};
 $('plan-type').replaceChildren(...kinds.map(k=>new Option(names[k],k)));
 $('plan-type').onchange=e=>{filter=e.target.value;renderRank()};
 $('plan-ranked').ontoggle=e=>{rankOpen=e.target.open;if(rankOpen&&input)renderRank()};
 $('plan-unplaced').ontoggle=e=>{extraOpen=e.target.open};
 function sourceAction(x){
 return btn(input.source==='sheets'?'Open cell':'Show in Schedultary',async()=>{
 status.textContent='';
 try{const result=await openSource(x.kind,x.date);status.textContent=result||''}
 catch(e){status.textContent=e.message}
 },'plan-link');
 }
 async function save(record){
 try{
 const latest=(await chrome.storage.local.get(roundPanelKey))[roundPanelKey]||{};
 await chrome.storage.local.set({[roundPanelKey]:{...latest,[input.source]:record}});
 }catch{status.textContent='Could not save the local plan.'}
 }
 function line(x,round){
 const row=node('div','','plan-pick');row.dataset.pickId=x.id;row.dataset.state=x.mode;
 const main=node('div','','plan-pick-main'),text=dateText(x.date),stateText=x.mode==='confirmed'?'Confirmed'+(x.attributed?' · local round':''):x.mode==='pinnedBlocked'?'Pinned · '+x.why:x.mode==='pinned'?'Pinned':'Suggested'+(x.status==='Unverified'?' · unverified':'');
 const pay=input.state.board?.[x.id]?.pay??input.plan.slots[x.kind]?.[x.date];
 main.append(btn(text,()=>showDate(x.date,x.kind),'plan-date'),node('small',stateText+(Number.isFinite(pay)?' · '+cash(pay):'')));
 const actions=node('div','','plan-pick-actions');actions.append(sourceAction(x));
 if(x.mode==='suggested'&&x.reason){
 const id=round+'|'+x.id,why=node('details','','pick-why');why.open=explanations.has(id);
 why.append(node('summary','Why this pick?'),node('small',x.reason+' Accounts for confirmed and already-planned picks in this preview.'));
 why.ontoggle=()=>{if(why.isConnected){if(why.open)explanations.add(id);else explanations.delete(id)}};
 actions.append(why);
 }
 if(x.mode.startsWith('pinned'))actions.append(btn('Unpin',()=>{const pins={...(input.saved.pins||{})};delete pins[x.id];save({...input.saved,pins})},'plan-link'));
 if(!round)actions.append(btn('Count in this round',()=>save({...input.saved,assigned:{...(input.saved.assigned||{}),[x.id]:input.current}}),'plan-link'));
 else if(x.mode==='confirmed'&&input.saved.assigned?.[x.id])actions.append(btn('Clear local round',()=>{const assigned={...input.saved.assigned};delete assigned[x.id];save({...input.saved,assigned})},'plan-link'));
 row.append(main,actions);return row;
 }
 function renderRank(){
 const {plan,state}=input,marks=ownership(state),list=$('plan-rank-list');
 list.replaceChildren(...input.result.orders[filter].map((date,i)=>{
 const x={id:key(filter,date),kind:filter,date},item=node('li',''),isBackup=!(state.rank?.[filter]||plan.rank[filter]).includes(date);
 item.append(btn(dateText(date),()=>showDate(date,filter),'plan-date'),node('small',roundStatus(state,x,marks)+(isBackup?' · backup':'')));
 item.value=i+1;return item;
 }));
 $('plan-rank-count').textContent=input.result.orders[filter].length+' ranked and backup choices';
 }
 function renderComposer(){
 composer.hidden=!candidate;if(!candidate)return;
 const {kind,date}=candidate,{plan,state,saved,current,result}=input;
 const select=$('plan-pin-round');
 if(!result.rounds.some(r=>r.number===roundForPin))roundForPin=current;
 select.replaceChildren(...result.rounds.map(r=>new Option('Round '+r.number,r.number)));
 select.value=String(roundForPin);
 $('plan-pin-title').textContent='Pin '+names[kind]+' · '+dateText(date);
 const preview=state.sheetProblem?{error:'The Sheets read failed. Wait for a fresh check before pinning.'}:pinPreview(plan,state,saved,length,roundForPin,kind,date);
 $('plan-pin-impact').textContent=preview.error||(preview.replaced.length?'Replaces '+preview.replaced.map(x=>dateText(x.date)).join(' and ')+' in this category.':'Uses a slot in this category.');
 $('plan-pin-save').disabled=!!preview.error;
 $('plan-pin-save').onclick=()=>{
 const {pin}=pinPreview(plan,state,saved,length,roundForPin,kind,date);
 if(pin){candidate=null;opened.add(roundForPin);save(pin);renderComposer()}
 };
 }
 $('plan-pin-round').onchange=e=>{roundForPin=Number(e.target.value);renderComposer()};
 $('plan-pin-cancel').onclick=()=>{candidate=null;renderComposer()};
 function render(){
 if(!active||!input)return;
 const {plan,state,saved,current,source}=input,result=roundPlan(plan,state,saved,length);input.result=result;
 const clock=state.session?.round;
 $('plan-round-count').textContent=(clock?'Draft round ':'Local round ')+current;
 const sheets=source==='sheets',inTurn=sheets&&state.activeTurn===current,finished=sheets&&state.finishedTurn===current;
 $('plan-earlier').hidden=$('plan-next').hidden=sheets||!!clock;
 $('plan-earlier').disabled=current<=1||inTurn||trackingBusy;$('plan-next').disabled=inTurn||trackingBusy;$('plan-more').disabled=length>=24;
 $('plan-source-note').textContent=sheets?(state.sheetProblem?'Sheets read failed. Counts reflect the last successful read.':'Start before entering your name. Wait for your last pick to appear before finishing.'):'Local suggestions only. Autodraft follows Site rankings. Expand My Saved Picks on the site if a date is missing.';
 $('turn-phase').textContent=inTurn?'Your turn is in progress':finished?'Turn finished':sheets?'Not tracking a turn':clock?phase(state.session)+' · confirmed this round':'Confirmed this round';
 $('turn-phase').parentElement.dataset.active=String(inTurn||!!state.session?.mine);
 $('turn-track').hidden=!sheets;$('turn-track').disabled=trackingBusy;
 $('turn-track').textContent=trackingBusy?'Checking Sheets…':turnAction(state,current).label;
 $('turn-counts').replaceChildren(...kinds.map(k=>{
 const n=result.rounds[0].groups[k].filter(x=>x.mode==='confirmed').length,chip=node('span',names[k]+' '+n+'/2 · '+(n>2?'over limit':n===2?'full':(2-n)+' left'));chip.dataset.full=String(n===2);return chip;
 }));
 const nextSuggestions=new Map(),changes=[];
 for(const r of result.rounds)for(const k of kinds)for(const x of r.groups[k])if(x.mode==='suggested')nextSuggestions.set(x.id,x);
 for(const [id,x] of lastSuggestions)if(!nextSuggestions.has(id)&&['Taken','Unavailable'].includes(roundStatus(state,x)))changes.push(names[x.kind]+' '+dateText(x.date));
 if(changes.length)status.textContent=changes.join(', ')+' no longer available. Suggestions moved to the next eligible choices.';
 lastSuggestions=nextSuggestions;
 roundsHost.replaceChildren(...result.rounds.map(r=>{
 const details=node('details','','plan-round');details.dataset.round=r.number;
 details.open=r.number===current||opened.has(r.number);
 details.ontoggle=()=>{if(details.isConnected&&r.number!==current){if(details.open)opened.add(r.number);else opened.delete(r.number)}};
 details.append(node('summary',r.number===current?'This round · '+r.number:'Round '+r.number+' · plan'));
 for(const k of kinds){
 const group=node('section','','plan-category'),items=r.groups[k];group.dataset.kind=k;
 group.append(node('h3',names[k]),...(items.length?items.map(x=>line(x,r.number)):[node('small','No eligible ranked option.')]));
 details.append(group);
 }
 return details;
 }));
 $('plan-unplaced').hidden=result.extra.length===0;
 $('plan-unplaced').open=extraOpen;
 $('plan-unplaced-count').textContent='Confirmed · round not recorded ('+result.extra.length+')';
 $('plan-unplaced-list').replaceChildren(...result.extra.map(x=>line(x,null)));
 if(rankOpen)renderRank();
 renderComposer();
 }
 return {
 update(plan,state,source,storage){
 if(input&&input.source!==source){candidate=null;lastSuggestions.clear();status.textContent=''}
 input={plan,state,source,saved:storage?.[source]||{},current:state.round||1};render();
 },
 pin(kind,date){
 candidate={kind,date};roundForPin=input.current;
 visible(true);composer.scrollIntoView({block:'nearest'});$('plan-pin-round').focus();
 },
 };
}
