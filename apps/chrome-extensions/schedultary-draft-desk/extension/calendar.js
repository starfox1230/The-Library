import {key,kinds,names,ownership,monthlyAssignments} from './engine.js';
import {calendarSlot} from './fit.js';
import {sheetState,sheetLabel} from './sheet-feed.js';
const $=id=>document.getElementById(id), el=(t,v,c)=>{const n=document.createElement(t);n.textContent=v;if(c)n.className=c;return n};
const dt=d=>new Date(d+'T12:00Z'),fmt=(d,options)=>dt(d).toLocaleDateString('en-US',{...options,timeZone:'UTC'});
const monthName=m=>fmt(m+'-01',{month:'long',year:'numeric'});
const short={day:'USD',neuro:'NPM',us:'USPM'};
const conflictLabel={day:'US Day blocked',neuro:'Neuro blocked',us:'US PM blocked'};
const payFormat=new Intl.NumberFormat('en-US',{style:'currency',currency:'USD',minimumFractionDigits:0,maximumFractionDigits:2});
const countName={neuro:'Neuro PM',us:'US PM',day:'US Day'};
let p,s,month,type,pick,months,source='schedultary',feed;const embedded=window.parent!==window;
function monthGrid(m,state,marks,chosen,total){
 const monthDate=dt(m+'-01'),start=monthDate.getUTCDay(),len=new Date(Date.UTC(monthDate.getUTCFullYear(),monthDate.getUTCMonth()+1,0)).getUTCDate();
 const page=el('section','','calendar-month'),title=el('h2',monthName(m)),grid=el('div','','month-grid'),heading=el('div','','month-heading');
 const summary=el('div','','month-totals'),amount=el('span',payFormat.format(total?.pay??0),'month-pay');
 amount.setAttribute('aria-label','Assigned gross pay: '+amount.textContent);summary.append(amount);
 for(const k of ['neuro','us','day'])if(total?.counts[k])summary.append(el('span',countName[k]+' '+total.counts[k],'month-count'));
 heading.append(title,summary);
 page.dataset.month=m;title.id='heading-'+m;page.setAttribute('aria-labelledby',title.id);
 const nodes='Sun Mon Tue Wed Thu Fri Sat'.split(' ').map(w=>el('div',w,'weekday'));for(let i=0;i<start;i++)nodes.push(el('div',''));
 for(let n=1;n<=len;n++){
 const d=m+'-'+String(n).padStart(2,'0'),btn=el('button','','day');btn.dataset.date=d;btn.setAttribute('aria-pressed',String(d===pick));btn.append(el('b',String(n)));
 const owned=kinds.filter(k=>marks[key(k,d)]?.status==='mine'),hiddenOwned=owned.filter(k=>!chosen.includes(k));
 if(owned.length)btn.classList.add('day-owned');
 if(hiddenOwned.length)btn.append(el('span','Yours · '+hiddenOwned.map(k=>embedded?short[k]:names[k]).join(', '),'mine'));
 const note=p.dateNotes?.[d];if(note)btn.append(el('span',embedded?'Birthday':note.label,'note'));
 const summary=[];for(const k of chosen){const v=calendarSlot(p,state,k,d,marks);if(v.tone==='absent')continue;const label=(chosen.length>1?(embedded?short[k]:names[k])+' · ':'')+v.label;
 const chip=el('span',v.conflict?conflictLabel[k]:label,v.tone+(v.conflict?' conflict-marker':v.evidence==='Availability unverified'&&['ideal','good','backup','caution'].includes(v.tone)?' unknown':''));chip.dataset.kind=k;
 if(v.conflict)chip.setAttribute('aria-hidden','true');else chip.title=names[k]+': '+v.detail+' '+v.evidence;
 btn.append(chip);summary.push(names[k]+' '+v.label)}
 const descriptions=[...hiddenOwned.map(k=>names[k]+' Yours'),...summary];if(note)descriptions.push(note.label);
 btn.setAttribute('aria-label',[fmt(d,{month:'long',day:'numeric'}),...descriptions].join('. '));
 btn.onclick=()=>{if(pick)$('calendar').querySelector('[data-date="'+pick+'"]')?.setAttribute('aria-pressed','false');pick=d;btn.setAttribute('aria-pressed','true');drawDetail($('detail'),state,marks,chosen)};nodes.push(btn)
 }grid.append(...nodes);page.append(heading,grid);return page;
}
function drawDetail(detail,state,marks,chosen){
 const host=month==='all'&&pick?$('calendar').querySelector('[data-month="'+pick.slice(0,7)+'"]'):null;
 if(host){if(detail.parentElement!==host)host.append(detail)}else if(detail.previousElementSibling!==$('calendar'))$('calendar').after(detail);
 detail.hidden=month==='all'&&!pick;
 detail.replaceChildren(el('strong',pick?fmt(pick,{weekday:'long',month:'long',day:'numeric'}):'Select a date for shift details.'));
 if(pick){if(p.dateNotes?.[pick])detail.append(el('p',p.dateNotes[pick].label));for(const k of chosen){const v=calendarSlot(p,state,k,pick,marks);if(v.tone==='absent')continue;const line=el('p','');line.append(el('i',names[k]+' · '+v.label));line.append(document.createTextNode(' '+v.detail));if(!v.conflict)line.append(document.createTextNode(' '+v.evidence+(v.pay!=null?' · $'+v.pay.toLocaleString():'')));detail.append(line)}}
}
function draw(){
 const state=source==='sheets'?sheetState(s,feed):s,marks=ownership(state),chosen=type==='all'?kinds:[type],all=month==='all';
 $('source').value=source;status();$('prev').disabled=all||month===months[0];$('next').disabled=all||month===months.at(-1);$('month').value=month;$('type').value=type;
 const detail=$('detail'),y=window.scrollY,focused=document.activeElement?.dataset.date;
 const totals=monthlyAssignments(p,state,marks);
 $('calendar').replaceChildren(...(all?months:[month]).map(m=>monthGrid(m,state,marks,chosen,totals[m])));
 drawDetail(detail,state,marks,chosen);
 if(focused)$('calendar').querySelector('[data-date="'+focused+'"]')?.focus({preventScroll:true});
 if(all&&window.scrollY!==y)window.scrollTo({top:y,behavior:'instant'});
}
function status(){$('turn-link').hidden=source!=='sheets';$('sync-state').textContent=source==='sheets'?sheetLabel(feed):'Schedultary · last visible draft observations'}
function poll(force=false){if(!embedded&&source==='sheets'&&!document.hidden)chrome.runtime.sendMessage({type:'refresh-sheet',force}).catch(()=>{})}
async function start(){p=await (await fetch(chrome.runtime.getURL('local-plan.json'))).json();const saved=await chrome.storage.local.get(['desk','board','sourceMode','sheetFeed']);const defaults={rank:p.rank,goals:p.goals,mark:{},seen:{},round:1,rule:'date',soccer:p.soccer};
 source=saved.sourceMode||'schedultary';feed=saved.sheetFeed;
 s={...defaults,...saved.desk,board:saved.board||{}};months=Object.keys(s.goals).sort();month=months[0];type=embedded?'neuro':'all';
 $('month').add(new Option('All months','all'));for(const m of months)$('month').add(new Option(monthName(m),m));
 const move=m=>{month=m;pick=null;draw();window.scrollTo(0,0)};$('prev').onclick=()=>move(months[months.indexOf(month)-1]);$('next').onclick=()=>move(months[months.indexOf(month)+1]);$('month').onchange=e=>move(e.target.value);$('type').onchange=e=>{type=e.target.value;draw()};
 $('source').onchange=e=>chrome.storage.local.set({sourceMode:e.target.value});
 chrome.storage.onChanged.addListener((c,a)=>{if(a!=='local')return;if(c.desk||c.board)s={...s,...(c.desk?.newValue||{}),board:c.board?c.board.newValue||{}:s.board};const prev=feed;if(c.sheetFeed)feed=c.sheetFeed.newValue;if(c.sourceMode){source=c.sourceMode.newValue||'schedultary';poll(true)}if(c.desk||c.sourceMode||c.board&&source!=='sheets'||c.sheetFeed&&source==='sheets'&&feed?.changeAt!==prev?.changeAt)draw();else if(c.sheetFeed)status()});
 draw();if(!embedded){poll();setInterval(()=>poll(),4000);document.addEventListener('visibilitychange',()=>poll())}
}
start().catch(()=>{$('detail').textContent='Could not load your local draft plan.'});
