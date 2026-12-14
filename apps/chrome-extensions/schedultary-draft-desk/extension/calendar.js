import {key,kinds,names,ownership,monthlyAssignments,holidayRuleFor,dateBlock} from './engine.js';
import {calendarSlot,dayNotes,chipLabel} from './fit.js';
import {sheetConfig,sheetState,sheetShiftTarget,sheetPollTickMs} from './sheet-feed.js';
import {bindSheetStatus} from './sheet-status.js';
import {bindPickReview} from './pick-review.js';
import {bindGuide} from './manual-guide.js';
import {bindCellLink,copyAssignee} from './cell-clipboard.js';
import {bindRoundPanel,roundPanelKey} from './round-panel.js';
const $=id=>document.getElementById(id), el=(t,v,c)=>{const n=document.createElement(t);n.textContent=v;if(c)n.className=c;return n};
const dt=d=>new Date(d+'T12:00Z'),fmt=(d,options)=>dt(d).toLocaleDateString('en-US',{...options,timeZone:'UTC'});
const monthName=m=>fmt(m+'-01',{month:'long',year:'numeric'});
const payFormat=new Intl.NumberFormat('en-US',{style:'currency',currency:'USD',minimumFractionDigits:0,maximumFractionDigits:2});
let p,s,month,type,pick,months,config,source='schedultary',feed,planStorage;const embedded=window.parent!==window;
import {bindSched,schedState} from './sched-status.js';
let session;
const schedStatus=bindSched($('sheet-status'));
const sheetsStatus=bindSheetStatus($('sheet-status'));
const pickReview=embedded?null:bindPickReview({container:$('turn-link'),toggle:$('review-toggle'),frame:$('turn-frame')});
const planner=embedded?null:bindRoundPanel({panel:$('round-planner'),workbench:$('workbench'),toggle:$('plan-toggle'),showDate,openSource,changeRound});
const calendarState=()=>{const prefs={...s,rule:holidayRuleFor(s)};return source==='sheets'?{...sheetState(prefs,feed,planStorage?.sheets?.assigned),sheetProblem:!!feed?.problem}:schedState(p,prefs,session,planStorage?.schedultary?.assigned)};
async function openSource(kind,date){
 const sheets=source==='sheets';
 if(sheets&&!sheetShiftTarget(config,kind,date,feed?.board?.[key(kind,date)]))throw Error('No verified Sheets cell for that shift.');
 const name=sheets&&(config.claimName||p.ownerName),copied=name&&await copyAssignee(name);
 const r=await chrome.runtime.sendMessage({type:sheets?'sheet-jump':'sched-jump',kind,date});
 if(!r?.ok)throw Error(r?.message||'Could not open the shift.');
 return sheets?(copied?'Copied '+name+' to the clipboard.':'Cell opened, but the clipboard was unavailable.'):r.message||'Shift highlighted in Schedultary. No pick made.';
}
function showDate(date,kind){
 if(month!=='all')month=date.slice(0,7);
 if(!months.includes(date.slice(0,7)))return;
 if(kind&&type!=='all'&&type!==kind)type=kind;
 pick=date;draw();
 const target=$('calendar').querySelector('[data-date="'+date+'"] .day-select');
 target?.scrollIntoView({block:'center'});target?.focus({preventScroll:true});
}
async function changeRound(delta){
 const {desk,sheetFeed}=await chrome.storage.local.get(['desk','sheetFeed']);
 if(source==='sheets'&&sheetFeed?.activeTurn){$('plan-message').textContent='Finish the active turn in Google Sheets mode first.';return}
 const {board,...defaults}=s,next=Math.max(1,calendarState().round+delta);
 await chrome.storage.local.set({desk:{...defaults,...desk,schedRound:next}});
}
function shiftChip(kind,date,label,tone,stateLabel,detail,board){
 const target=source==='sheets'?sheetShiftTarget(config,kind,date,board?.[key(kind,date)]):null;
 const sched=source==='schedultary',isLink=target||sched;
 const chip=el(isLink?'a':'span',label,tone+(isLink?' shift-link':''));
 chip.dataset.kind=kind;chip.title=detail;
 if(target){
 chip.href=target.url;chip.target='_blank';chip.rel='noopener';
 chip.title='Open '+target.cell+' in Google Sheets · '+detail;
 chip.setAttribute('aria-label','Open '+names[kind]+' for '+fmt(date,{month:'long',day:'numeric'})+' in Google Sheets · '+stateLabel);
 const name=config.claimName||p.ownerName;
 bindCellLink(chip,name,()=>jump(kind,date));
 }else if(sched){
 chip.href='https://schedultary.com/drafts';chip.target='_blank';chip.rel='noopener';
 chip.setAttribute('aria-label','Show '+names[kind]+' for '+fmt(date,{month:'long',day:'numeric'})+' in Schedultary · '+stateLabel);
 chip.onclick=e=>{if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;e.preventDefault();jump(kind,date)};
 }
 return chip;
}
async function jump(kind,date){
 $('jump-status').textContent='';
 try{$('jump-status').textContent=await openSource(kind,date)}catch(e){$('jump-status').textContent=e.message}
}
function monthGrid(m,state,marks,chosen,total){
 const monthDate=dt(m+'-01'),start=monthDate.getUTCDay(),len=new Date(Date.UTC(monthDate.getUTCFullYear(),monthDate.getUTCMonth()+1,0)).getUTCDate();
 const page=el('section','','calendar-month'),title=el('h2',monthName(m)),grid=el('div','','month-grid'),heading=el('div','','month-heading');
 const summary=el('div','','month-totals'),amount=el('span',payFormat.format(total?.pay??0),'month-pay');
 amount.setAttribute('aria-label','Assigned gross pay: '+amount.textContent);summary.append(amount);
 for(const k of ['neuro','us','day']){
 const count=total?.counts[k],goal=p.shiftGoals?.[m]?.[k];if(!count)continue;
 const hasGoal=Number.isInteger(goal)&&goal>=0;
 const progress=el('span',names[k]+' '+count+(hasGoal?'/'+goal:''),'month-count');
 progress.dataset.kind=k;
 if(hasGoal)progress.title=names[k]+': '+count+' assigned, '+goal+' planned';
 summary.append(progress);
 }
 heading.append(title,summary);
 page.dataset.month=m;title.id='heading-'+m;page.setAttribute('aria-labelledby',title.id);
 const nodes='Sun Mon Tue Wed Thu Fri Sat'.split(' ').map(w=>el('div',w,'weekday'));for(let i=0;i<start;i++)nodes.push(el('div',''));
 for(let n=1;n<=len;n++){
 const d=m+'-'+String(n).padStart(2,'0'),day=el('div','','day'),btn=el('button',String(n),'day-select');
 day.dataset.date=d;btn.type='button';btn.setAttribute('aria-pressed',String(d===pick));day.append(btn);
 const block=dateBlock(p,d);
 if(block){day.classList.add('day-blocked');day.append(el('span',block,'day-block-label'))}
 const fits=Object.fromEntries(kinds.map(k=>[k,calendarSlot(p,state,k,d,marks)]));
 const owned=kinds.filter(k=>fits[k].label==='Yours'),hiddenOwned=owned.filter(k=>!chosen.includes(k));
 if(owned.length&&!block)day.classList.add('day-owned');
 for(const k of hiddenOwned)day.append(shiftChip(k,d,'Yours · '+names[k],fits[k].tone,'Yours',fits[k].detail,state.board));
 const notes=dayNotes(p,state,d);for(const note of notes){
 const badge=el('span',embedded?(note.shortLabel||note.label):note.label,'note');
 badge.title=note.label;day.append(badge);
 }
 const summary=[];for(const k of chosen){const v=fits[k];if(v.tone==='absent')continue;
 const chip=shiftChip(k,d,chipLabel(k,v),v.tone+(v.conflict?' conflict-marker':v.evidence==='Availability unverified'&&['ideal','good','backup','caution'].includes(v.tone)?' unknown':''),v.label,names[k]+': '+v.label+'. '+v.detail+' '+v.evidence,state.board);
 day.append(chip);summary.push(names[k]+' '+v.label)}
 const descriptions=[block,...hiddenOwned.map(k=>names[k]+' Yours'),...summary,...notes.map(n=>n.label)].filter(Boolean);
 btn.setAttribute('aria-label',[fmt(d,{month:'long',day:'numeric'}),...descriptions].join('. '));
 btn.onclick=()=>{if(pick)$('calendar').querySelector('[data-date="'+pick+'"] .day-select')?.setAttribute('aria-pressed','false');pick=d;btn.setAttribute('aria-pressed','true');drawDetail($('detail'),state,marks,chosen)};nodes.push(day)
 }grid.append(...nodes);page.append(heading,grid);return page;
}
function drawDetail(detail,state,marks,chosen){
 const host=month==='all'&&pick?$('calendar').querySelector('[data-month="'+pick.slice(0,7)+'"]'):null;
 if(host){if(detail.parentElement!==host)host.append(detail)}else if(detail.previousElementSibling!==$('calendar'))$('calendar').after(detail);
 detail.hidden=month==='all'&&!pick;
 detail.replaceChildren(el('strong',pick?fmt(pick,{weekday:'long',month:'long',day:'numeric'}):'Select a date for shift details.'));
 if(pick){
 const block=dateBlock(p,pick);if(block)detail.append(el('p',block+' · no moonlighting recommended.','date-restriction'));
 for(const note of dayNotes(p,state,pick))detail.append(el('p',note.label));
 for(const k of chosen){const v=calendarSlot(p,state,k,pick,marks);if(v.tone==='absent')continue;const line=el('p','');line.append(el('i',names[k]+' · '+(v.tone==='caution'?'Tradeoff':v.label)));line.append(document.createTextNode(' '+v.detail));if(!v.conflict)line.append(document.createTextNode(' '+v.evidence+(v.pay!=null?' · $'+v.pay.toLocaleString():'')));
 if(planner&&!block&&v.tone!=='blocked'&&v.label!=='Yours'&&p.slots[k]?.[pick]){
 const button=el('button','Add to round…','plan-add');button.type='button';button.setAttribute('aria-label','Add '+names[k]+' to round');button.onclick=()=>planner.pin(k,pick);line.append(button);
 }
 detail.append(line)}
 }
}
function draw(){
 const state=calendarState(),marks=ownership(state),chosen=type==='all'?kinds:[type],all=month==='all';
 $('source').value=source;status();schedStatus(p,state,!embedded&&source==='schedultary');$('prev').disabled=all||month===months[0];$('next').disabled=all||month===months.at(-1);$('month').value=month;$('type').value=type;
 const detail=$('detail'),y=window.scrollY,active=document.activeElement,focused=active?.closest('.day')?.dataset.date,focusedKind=active?.dataset.kind;
 const totals=monthlyAssignments(p,state,marks);
 $('calendar').replaceChildren(...(all?months:[month]).map(m=>monthGrid(m,state,marks,chosen,totals[m])));
 drawDetail(detail,state,marks,chosen);
 planner?.update(p,state,source,planStorage);
 if(focused){
 const day=$('calendar').querySelector('[data-date="'+focused+'"]');
 (day?.querySelector('.shift-link[data-kind="'+focusedKind+'"]')||day?.querySelector('.day-select'))?.focus({preventScroll:true});
 }
 if(all&&window.scrollY!==y)window.scrollTo({top:y,behavior:'instant'});
}
function status(){
 if(pickReview)pickReview.render(source==='sheets');else $('turn-link').hidden=source!=='sheets';
 $('shift-help').hidden=source!=='sheets';sheetsStatus.render(feed,!embedded&&source==='sheets');
}
function poll(force=false){if(!embedded&&source==='sheets'&&!document.hidden)chrome.runtime.sendMessage({type:'refresh-sheet',force}).catch(()=>{})}
async function start(){p=await (await fetch(chrome.runtime.getURL('local-plan.json'))).json();await chrome.runtime.sendMessage({type:'prepare-preferences'});const saved=await chrome.storage.local.get(['desk','board','sourceMode','sheetFeed','schedSession',roundPanelKey]);const defaults={rank:p.rank,rankRevision:p.rankRevision,goals:p.goals,mark:{},seen:{},round:1,soccer:p.soccer};
 if(embedded){
 $('review-toggle').removeAttribute('aria-controls');$('review-toggle').removeAttribute('aria-expanded');
 $('review-toggle').onclick=()=>window.parent.postMessage({kind:'show-pick-review'},location.origin);
 }else{bindGuide($('manual-guide'),p);$('plan-toggle').hidden=false}
 try{config=sheetConfig(p)}catch{} // An unconfigured workbook must not affect Schedultary mode.
 session=saved.schedSession;source=saved.sourceMode||'schedultary';feed=saved.sheetFeed;planStorage=saved[roundPanelKey];
 s={...defaults,...saved.desk,board:saved.board||{}};months=Object.keys(s.goals).sort();month='all';type='all';
 $('month').add(new Option('All months','all'));for(const m of months)$('month').add(new Option(monthName(m),m));
 for(const k of kinds)$('type').add(new Option(names[k],k));
 const move=m=>{month=m;pick=null;draw();window.scrollTo(0,0)};$('prev').onclick=()=>move(months[months.indexOf(month)-1]);$('next').onclick=()=>move(months[months.indexOf(month)+1]);$('month').onchange=e=>move(e.target.value);$('type').onchange=e=>{type=e.target.value;draw()};
 $('source').onchange=e=>chrome.storage.local.set({sourceMode:e.target.value});
 chrome.storage.onChanged.addListener((c,a)=>{if(a!=='local')return;
 if(c.schedSession)session=c.schedSession.newValue;
 if(c.desk||c.board)s={...s,...(c.desk?.newValue||{}),board:c.board?c.board.newValue||{}:s.board};
 if(c[roundPanelKey])planStorage=c[roundPanelKey].newValue;
 const prev=feed;if(c.sheetFeed)feed=c.sheetFeed.newValue;
 if(c.sourceMode){source=c.sourceMode.newValue||'schedultary';$('jump-status').textContent='';poll(true)}
 if(c.desk||c.sourceMode||(c.board||c.schedSession)&&source!=='sheets'||c.sheetFeed&&source==='sheets'&&feed?.changeAt!==prev?.changeAt)draw();
 else if(c[roundPanelKey])draw();
 else if(c.sheetFeed){status();if(source==='sheets'&&!!prev?.problem!==!!feed?.problem)planner?.update(p,calendarState(),source,planStorage)}
 });
 draw();if(!embedded){poll();setInterval(()=>poll(),sheetPollTickMs);document.addEventListener('visibilitychange',()=>poll())}
}
start().catch(()=>{$('detail').textContent='Could not load your local draft plan.'});
