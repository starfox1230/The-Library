import {kinds,names,holidayRuleFor,holidayRuleLabel} from './engine.js';
import {sheetConfig,sheetState} from './sheet-feed.js';
import {bindGuide,guideTarget} from './manual-guide.js';
import {proposedTurn} from './turn-rules.js';
import {apiOrigin,oauthConfigured,getFileToken} from './turn-write.js';
import {bindCellLink,copyAssignee} from './cell-clipboard.js';
const $=id=>document.getElementById(id), say=t=>$('progress').textContent=t, call=(type,args={})=>chrome.runtime.sendMessage({type,...args});
const usd=n=>new Intl.NumberFormat('en-US',{style:'currency',currency:'USD',maximumFractionDigits:0}).format(n);
const date=d=>new Date(d+'T12:00Z').toLocaleDateString('en-US',{weekday:'short',month:'short',day:'numeric',timeZone:'UTC'});
const embedded=window.parent!==window;
let plan,config,assignee,preview=[],reviewRound,authorized=false,busy=false;
const chosen=()=>preview.filter((_,i)=>$('pick-'+i)?.checked);
async function openGuide(picks,index){
 if(busy||!picks.length)return;
 busy=true;const copying=copyAssignee(assignee);controls();
 try{
 const copied=await copying;
 const r=await call('guide-start',{picks,index});
 if(!r?.ok)throw Error(r?.message||'Could not open the pick.');
 say(copied?'Copied '+assignee+'. Verify the cell, paste in Sheets, then use Next pick.':'Clipboard unavailable. Enter '+assignee+' in Sheets yourself.');
 }catch(e){say(e.message)}finally{busy=false;controls()}
}
function controls(){
 $('start-guide').disabled=busy||!chosen().length;$('review').disabled=busy;$('connect').disabled=busy;
 $('apply').disabled=busy||!authorized||!$('my-turn').checked||!chosen().length;
 $('total').textContent=chosen().length+' selected · '+usd(chosen().reduce((v,x)=>v+x.pay,0))+' gross';
}
function authText(t){$('auth-status').textContent=t}
function paint(picks){
 $('picks').replaceChildren();$('result').hidden=false;$('my-turn').checked=false;$('write-status').textContent='';
 for(const [i,x] of picks.entries()){
 const row=document.createElement('div');row.className='row pick-row';
 const box=document.createElement('input'),label=document.createElement('div'),title=x.name+' · '+date(x.date);
 box.type='checkbox';box.checked=true;box.id='pick-'+i;box.setAttribute('aria-label','Include '+title);box.onchange=controls;
 const jump=document.createElement('a'),target=guideTarget(plan,x);jump.textContent=title;jump.href=target.url;jump.target='_blank';jump.rel='noopener';
 bindCellLink(jump,assignee,()=>{const picks=chosen(),index=picks.indexOf(x);return index<0?openGuide([x],0):openGuide(picks,index)});
 label.append(jump,document.createTextNode(' · '+usd(x.pay)+' · rank '+x.rank));
 row.append(box,label);$('picks').append(row);
 }if(!picks.length)$('picks').textContent='No matching open choices in your ranked list.';
}
async function review(){
 busy=true;controls();preview=[];$('result').hidden=true;say('Checking Google Sheets…');
 try{
 if(!kinds.every(k=>$(k).value!==''&&$(k).checkValidity()))throw Error('Use 0, 1, or 2 for each shift type.');
 if(!(await call('refresh-sheet',{force:true})))throw Error('The workbook didn’t refresh. No picks proposed.');
 const {desk,sheetFeed,sourceMode,draftRoundPlans}=await chrome.storage.local.get(['desk','sheetFeed','sourceMode','draftRoundPlans']);
 if(sourceMode!=='sheets'||sheetFeed?.problem||!sheetFeed?.board||Date.now()-sheetFeed.observedAt>10000)throw Error('The workbook read is not current. Review again.');
 const s={rank:plan.rank,round:1,...desk,rule:holidayRuleFor(desk)};
 reviewRound=s.round;
 preview=proposedTurn(plan,s,sheetState(s,sheetFeed,draftRoundPlans?.sheets?.assigned).board,Object.fromEntries(kinds.map(k=>[k,+$(k).value])),draftRoundPlans?.sheets).picked;
 $('turn-info').textContent='Local turn '+reviewRound+' · '+holidayRuleLabel[s.rule];
 paint(preview);say('Review is based on the latest Sheets read. Links are available even without write access.');
 }catch(e){say(e.message)}finally{busy=false;controls()}
}
async function apply(){
 if(!authorized||busy||!$('my-turn').checked||!chosen().length)return;
 busy=true;controls();$('write-status').textContent='Checking each cell against the live workbook…';
 try{
 const r=await call('apply-turn',{round:reviewRound,picks:chosen()});
 $('write-status').textContent=r?.ok?'Verified '+r.count+' picks in Google Sheets.':r?.message||'Could not confirm the request. Check the workbook before retrying.';
 if(r?.ok||!r||/will not retry|already sent/.test(r.message||'')){preview=[];$('my-turn').checked=false;}
 }catch{$('write-status').textContent='The result was not confirmed. Check the live cells before retrying.';preview=[];}
 finally{busy=false;controls()}
}
async function start(){
 await chrome.runtime.sendMessage({type:'prepare-preferences'});
 for(const label of document.querySelectorAll('[data-shift-name]'))label.textContent=names[label.dataset.shiftName];
 if(embedded){
 document.body.classList.add('review-embedded');
 $('review').textContent='Refresh my picks';
 $('sheet-link').hidden=true;
 $('guide-help').textContent='The workbook opens beside this sidebar. After editing, use Next pick above.';
 $('write-controls').hidden=$('write-setup').hidden=true;
 new ResizeObserver(()=>window.parent.postMessage({kind:'review-height',height:document.body.getBoundingClientRect().height},location.origin)).observe(document.body);
 }
 plan=await (await fetch(chrome.runtime.getURL('local-plan.json'))).json();config=sheetConfig(plan);
 $('sheet-link').href='https://docs.google.com/spreadsheets/d/'+config.id+'/edit';
 assignee=config.claimName||plan.ownerName;
 $('turn-info').textContent=plan.draftName+' · '+assignee;
 if(!embedded)bindGuide($('manual-guide'),plan);
 $('start-guide').onclick=()=>openGuide(chosen());
 $('review').onclick=review;$('apply').onclick=apply;$('my-turn').onchange=controls;
 $('connect').hidden=!oauthConfigured();
 authText(oauthConfigured()?'Connect Google Sheets to authorize writes to the chosen workbook.':'Write access not connected. The review and exact cell links are ready to use.');
 $('connect').onclick=async()=>{
  try{
  if(!await chrome.permissions.request({permissions:['identity'],origins:[apiOrigin]}))return authText('Google Sheets access was not granted.');
  busy=true;controls();authText('Checking the file-only grant…');
  await getFileToken(true);const r=await call('check-claim-auth');authorized=!!r?.ok;
  authText(r?.ok?'Authorized for the configured workbook.':r?.message||'Could not verify access.');
  }catch(e){authText(e.message)}finally{busy=false;controls()}
 };
 const {sourceMode}=await chrome.storage.local.get('sourceMode');
 if(sourceMode!=='sheets'){say('Select Google Sheets mode in Draft Desk first.');return}
 await review();
}
start().catch(e=>say(e.message));
