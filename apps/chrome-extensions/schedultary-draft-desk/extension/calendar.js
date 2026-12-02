import {kinds,names,ownership} from './engine.js';
import {calendarSlot} from './fit.js';
const $=id=>document.getElementById(id), el=(t,v,c)=>{const n=document.createElement(t);n.textContent=v;if(c)n.className=c;return n};
const dt=d=>new Date(d+'T12:00Z'),fmt=(d,options)=>dt(d).toLocaleDateString('en-US',{...options,timeZone:'UTC'});
const short={day:'USD',neuro:'NPM',us:'USPM'};
let p,s,month,type,pick,months;const embedded=window.parent!==window;
function draw(){const marks=ownership(s),chosen=type==='all'?kinds:[type],monthDate=dt(month+'-01'),start=monthDate.getUTCDay(),len=new Date(Date.UTC(monthDate.getUTCFullYear(),monthDate.getUTCMonth()+1,0)).getUTCDate();
 $('prev').disabled=month===months[0];$('next').disabled=month===months.at(-1);$('month').value=month;$('type').value=type;
 const grid=$('calendar'),nodes='Sun Mon Tue Wed Thu Fri Sat'.split(' ').map(w=>el('div',w,'weekday'));for(let i=0;i<start;i++)nodes.push(el('div',''));
 for(let n=1;n<=len;n++){
 const d=month+'-'+String(n).padStart(2,'0'),btn=el('button','','day');btn.dataset.date=d;btn.setAttribute('aria-pressed',String(d===pick));btn.append(el('b',String(n)));
 const note=p.dateNotes?.[d];if(note)btn.append(el('span',embedded?'Birthday':note.label,'note'));
 const summary=[];for(const k of chosen){const v=calendarSlot(p,s,k,d,marks),label=(chosen.length>1?(embedded?short[k]:names[k])+' · ':'')+v.label;
 const chip=el('span',label,v.tone+(v.evidence==='Availability unverified'&&['ideal','good','backup','caution'].includes(v.tone)?' unknown':''));chip.dataset.kind=k;chip.title=names[k]+': '+v.detail+' '+v.evidence;btn.append(chip);summary.push(names[k]+' '+v.label)}
 btn.setAttribute('aria-label',fmt(d,{month:'long',day:'numeric'})+'. '+summary.join('; ')+(note?'. '+note.label:''));
 btn.onclick=()=>{pick=d;draw();grid.querySelector('[data-date="'+d+'"]')?.focus({preventScroll:true})};nodes.push(btn)
 }grid.replaceChildren(...nodes);
 const detail=$('detail');detail.replaceChildren(el('strong',pick?fmt(pick,{weekday:'long',month:'long',day:'numeric'}):'Select a date for shift details.'));
 if(pick){if(p.dateNotes?.[pick])detail.append(el('p',p.dateNotes[pick].label));for(const k of chosen){const v=calendarSlot(p,s,k,pick,marks),line=el('p','');line.append(el('i',names[k]+' · '+v.label+' '),document.createTextNode(v.detail+' '+v.evidence+(v.pay!=null?' · $'+v.pay.toLocaleString():'')));detail.append(line)}}
}
async function start(){p=await (await fetch(chrome.runtime.getURL('local-plan.json'))).json();const saved=await chrome.storage.local.get(['desk','board']);const defaults={rank:p.rank,goals:p.goals,mark:{},seen:{},round:1,rule:'date',soccer:p.soccer};
 s={...defaults,...saved.desk,board:saved.board||{}};months=Object.keys(s.goals).sort();month=months[0];type=embedded?'neuro':'all';
 for(const m of months)$('month').add(new Option(fmt(m+'-01',{month:'long',year:'numeric'}),m));
 const move=m=>{month=m;pick=null;draw()};$('prev').onclick=()=>move(months[months.indexOf(month)-1]);$('next').onclick=()=>move(months[months.indexOf(month)+1]);$('month').onchange=e=>move(e.target.value);$('type').onchange=e=>{type=e.target.value;draw()};
 chrome.storage.onChanged.addListener((c,a)=>{if(a==='local'&&(c.desk||c.board)){s={...s,...(c.desk?.newValue||{}),board:c.board?c.board.newValue||{}:s.board};draw()}});draw()
}
start().catch(()=>{$('detail').textContent='Could not load your local draft plan.'});
