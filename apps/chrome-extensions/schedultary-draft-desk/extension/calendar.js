import {key,kinds,names,ownership,monthlyAssignments,holidayRuleFor,dateBlock} from './engine.js';
import {calendarSlot} from './fit.js';
import {sheetConfig,sheetState,sheetShiftTarget,sheetPollTickMs} from './sheet-feed.js';
import {bindSheetStatus} from './sheet-status.js';
import {bindPickReview} from './pick-review.js';
import {bindGuide} from './manual-guide.js';
import {bindCellLink,copyAssignee} from './cell-clipboard.js';
const $=id=>document.getElementById(id), el=(t,v,c)=>{const n=document.createElement(t);n.textContent=v;if(c)n.className=c;return n};
const dt=d=>new Date(d+'T12:00Z'),fmt=(d,options)=>dt(d).toLocaleDateString('en-US',{...options,timeZone:'UTC'});
const monthName=m=>fmt(m+'-01',{month:'long',year:'numeric'});
const payFormat=new Intl.NumberFormat('en-US',{style:'currency',currency:'USD',minimumFractionDigits:0,maximumFractionDigits:2});
let p,s,month,type,pick,months,config,source='schedultary',feed;const embedded=window.parent!==window;
const sheetsStatus=bindSheetStatus($('sheet-status'));
const pickReview=embedded?null:bindPickReview({container:$('turn-link'),toggle:$('review-toggle'),frame:$('turn-frame')});
function shiftChip(kind,date,label,tone,stateLabel,detail,board){
 const target=source==='sheets'?sheetShiftTarget(config,kind,date,board?.[key(kind,date)]):null;
 const chip=el(target?'a':'span',label,tone+(target?' shift-link':''));
 chip.dataset.kind=kind;chip.title=detail;
 if(target){
 chip.href=target.url;chip.target='_blank';chip.rel='noopener';
 chip.title='Open '+target.cell+' in Google Sheets · '+detail;
 chip.setAttribute('aria-label','Open '+names[kind]+' for '+fmt(date,{month:'long',day:'numeric'})+' in Google Sheets · '+stateLabel);
 const name=config.claimName||p.ownerName;
 bindCellLink(chip,name,async()=>{
 $('jump-status').textContent='';
 const copied=await copyAssignee(name);
 try{
 const r=await chrome.runtime.sendMessage({type:'sheet-jump',kind,date});
 if(!r?.ok)throw Error(r?.message||'Could not open the spreadsheet cell.');
 $('jump-status').textContent=copied?'Copied '+name+' to the clipboard.':'Cell opened, but the clipboard was unavailable.';
 }catch(e){$('jump-status').textContent=e.message;}
 });
 }
 return chip;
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
 const note=p.dateNotes?.[d];if(note)day.append(el('span',embedded?'Birthday':note.label,'note'));
 const summary=[];for(const k of chosen){const v=fits[k];if(v.tone==='absent')continue;const label=block&&v.label==='Blocked'?names[k]:(chosen.length>1||block?names[k]+' · ':'')+v.label;
 const chip=shiftChip(k,d,v.conflict?names[k]+' blocked':label,v.tone+(v.conflict?' conflict-marker':v.evidence==='Availability unverified'&&['ideal','good','backup','caution'].includes(v.tone)?' unknown':''),v.label,names[k]+': '+v.detail+' '+v.evidence,state.board);
 day.append(chip);summary.push(names[k]+' '+v.label)}
 const descriptions=[block,...hiddenOwned.map(k=>names[k]+' Yours'),...summary].filter(Boolean);if(note)descriptions.push(note.label);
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
 if(p.dateNotes?.[pick])detail.append(el('p',p.dateNotes[pick].label));
 for(const k of chosen){const v=calendarSlot(p,state,k,pick,marks);if(v.tone==='absent')continue;const line=el('p','');line.append(el('i',names[k]+' · '+v.label));line.append(document.createTextNode(' '+v.detail));if(!v.conflict)line.append(document.createTextNode(' '+v.evidence+(v.pay!=null?' · $'+v.pay.toLocaleString():'')));detail.append(line)}
 }
}
function draw(){
 const prefs={...s,rule:holidayRuleFor(s)},state=source==='sheets'?sheetState(prefs,feed):prefs,marks=ownership(state),chosen=type==='all'?kinds:[type],all=month==='all';
 $('source').value=source;status();$('prev').disabled=all||month===months[0];$('next').disabled=all||month===months.at(-1);$('month').value=month;$('type').value=type;
 const detail=$('detail'),y=window.scrollY,active=document.activeElement,focused=active?.closest('.day')?.dataset.date,focusedKind=active?.dataset.kind;
 const totals=monthlyAssignments(p,state,marks);
 $('calendar').replaceChildren(...(all?months:[month]).map(m=>monthGrid(m,state,marks,chosen,totals[m])));
 drawDetail(detail,state,marks,chosen);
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
async function start(){p=await (await fetch(chrome.runtime.getURL('local-plan.json'))).json();const saved=await chrome.storage.local.get(['desk','board','sourceMode','sheetFeed']);const defaults={rank:p.rank,goals:p.goals,mark:{},seen:{},round:1,soccer:p.soccer};
 if(embedded){
 $('review-toggle').removeAttribute('aria-controls');$('review-toggle').removeAttribute('aria-expanded');
 $('review-toggle').onclick=()=>window.parent.postMessage({kind:'show-pick-review'},location.origin);
 }else bindGuide($('manual-guide'),p);
 try{config=sheetConfig(p)}catch{} // An unconfigured workbook must not affect Schedultary mode.
 source=saved.sourceMode||'schedultary';feed=saved.sheetFeed;
 s={...defaults,...saved.desk,board:saved.board||{}};months=Object.keys(s.goals).sort();month='all';type='all';
 $('month').add(new Option('All months','all'));for(const m of months)$('month').add(new Option(monthName(m),m));
 for(const k of kinds)$('type').add(new Option(names[k],k));
 const move=m=>{month=m;pick=null;draw();window.scrollTo(0,0)};$('prev').onclick=()=>move(months[months.indexOf(month)-1]);$('next').onclick=()=>move(months[months.indexOf(month)+1]);$('month').onchange=e=>move(e.target.value);$('type').onchange=e=>{type=e.target.value;draw()};
 $('source').onchange=e=>chrome.storage.local.set({sourceMode:e.target.value});
 chrome.storage.onChanged.addListener((c,a)=>{if(a!=='local')return;if(c.desk||c.board)s={...s,...(c.desk?.newValue||{}),board:c.board?c.board.newValue||{}:s.board};const prev=feed;if(c.sheetFeed)feed=c.sheetFeed.newValue;if(c.sourceMode){source=c.sourceMode.newValue||'schedultary';$('jump-status').textContent='';poll(true)}if(c.desk||c.sourceMode||c.board&&source!=='sheets'||c.sheetFeed&&source==='sheets'&&feed?.changeAt!==prev?.changeAt)draw();else if(c.sheetFeed)status()});
 draw();if(!embedded){poll();setInterval(()=>poll(),sheetPollTickMs);document.addEventListener('visibilitychange',()=>poll())}
}
start().catch(()=>{$('detail').textContent='Could not load your local draft plan.'});
