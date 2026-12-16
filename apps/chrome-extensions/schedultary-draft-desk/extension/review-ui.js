const $=id=>document.getElementById(id);
const el=(tag,text='',cls='')=>{
 const n=document.createElement(tag);n.textContent=text;n.className=cls;return n;
};
const money=n=>'$'+n.toLocaleString('en-US');
const sum=rows=>rows.reduce((v,x)=>v+(x.pay||0),0);
const fmt=(date,options)=>new Date(date+'T12:00Z').toLocaleDateString('en-US',{...options,timeZone:'UTC'});
const short=d=>fmt(d,{month:'short',day:'numeric',weekday:'short'});
const modeLabel={all:'All',mine:'Assigned',risk:'Resolve',fit:'Open fits'};
let mode='all';

export function renderReview(data){
 const {shifts,options,excluded,goals,warnings}=data;
 const months=Object.keys(goals).sort();
 const conflicts=shifts.filter(x=>x.reason),kept=shifts.filter(x=>!x.reason);
 const events=[...shifts.map(x=>({...x,type:x.reason?'risk':'mine'})),...options.map(x=>({...x,type:'fit'}))];
 const showDate=d=>{
 $('day').textContent=fmt(d,{month:'long',day:'numeric',weekday:'long'});
 $('detail').replaceChildren();
 for(const x of events.filter(e=>e.date===d)){
 const label=x.type==='fit'?'Open · check before volunteering':x.reason?'Assigned · needs resolution':'Assigned to you';
 const row=el('div','',x.type);
 row.append(el('b',x.label+'   ·   '+(x.pay==null?'Unknown rate':money(x.pay))),el('p',label));
 if(x.reason)row.append(el('strong',x.reason+' · excluded from planned pay'));
 if(x.note)row.append(el('p',x.note==='Double day'?'You already have a daytime shift. Both are allowed.':x.note));
 $('detail').append(row);
 }
 document.querySelector('dialog').showModal();
 };
 document.querySelector('dialog').close();
 $('period').textContent='DRAFT DESK   /   '+fmt(months[0]+'-01',{month:'short'})+' – '+fmt(months.at(-1)+'-01',{month:'short',year:'numeric'});
 $('print').onclick=()=>window.print();
 $('status').textContent=(data.snapshot||('Schedultary · '+(data.published?'Published results':'Last observed draft')+' · Updates when Draft Desk reads the board.'))+' '+warnings.join(' ');
 $('status').classList.toggle('warning',!!warnings.length);
 const metric=(value,title,sub,cls)=>{
 const row=el('div','',cls);
 row.append(el('span',title),el('strong',value),el('small',sub));return row;
 };
 $('metrics').replaceChildren(
 metric(shifts.length+' shifts','Assigned',money(sum(shifts))+' gross','mine'),
 metric(conflicts.length+' shifts','To resolve',money(sum(conflicts))+' at risk','risk'),
 metric(money(sum(kept)),'Planned gross',kept.length+' shifts without conflicts','plan'),
 metric(options.length+' fits','Open options',(excluded.length+options.length)+' openings checked','fit'));
 $('resolve').replaceChildren();
 for(const x of conflicts){
 const b=el('button',short(x.date)+'  ·  '+x.label+'  —  '+(x.reason==='Conference'?'General Conference':x.reason)+'  ↗');
 b.onclick=()=>showDate(x.date);
 $('resolve').append(b);
 }
 const filters=Object.entries(modeLabel).map(([key,title])=>{
 const btn=el('button',title,key);
 btn.onclick=()=>{mode=key;draw()};
 return btn;
 });
 $('filters').replaceChildren(...filters,el('small','Amber dot: check plans   ·   Select a shift for details'));
 function draw(){
 filters.forEach(btn=>btn.setAttribute('aria-pressed',String(btn.className===mode)));
 const view=events.filter(x=>mode==='all'||x.type===mode||mode==='mine'&&x.type==='risk');
 const cards=[];
 for(const m of months){
 const days=view.filter(x=>x.date.startsWith(m));
 if(!days.length&&mode!=='all')continue;
 const mine=shifts.filter(x=>x.date.startsWith(m)),net=sum(mine.filter(x=>!x.reason));
 const card=el('section'),head=el('div','','month-head');
 const counts=[...new Set(mine.map(x=>x.label))].map(k=>mine.filter(x=>x.label===k).length+' '+k);
 head.append(el('h2',fmt(m+'-01',{month:'long'})),el('span',counts.join('  ·  ')),el('b',money(net)+' / '+money(goals[m])));
 const grid=el('div','','grid');
 for(const d of ['Sun','Mon','Tue','Wed','Thu','Fri','Sat'])grid.append(el('div',d,'weekday'));
 const first=new Date(m+'-01T12:00Z');
 for(let i=0;i<first.getUTCDay();i++)grid.append(el('div'));
 for(let n=1;n<=31;n++){
 const date=m+'-'+String(n).padStart(2,'0'),dt=new Date(date+'T12:00Z');
 if(dt.getUTCMonth()!==first.getUTCMonth())break;
 const matches=days.filter(x=>x.date===date);
 const block=data.exclusions.find(x=>date>=x.start&&date<=x.end)?.label;
 const cell=el(matches.length?'button':'div','','cell');
 const number=el('span',n,'num');cell.append(number);
 if(matches.length){
 cell.classList.add(matches[0].type);
 cell.onclick=()=>showDate(date);
 const lines=[short(date)];
 for(const x of matches){
 const prefix=x.reason?'! ':x.type==='fit'?'+ ':'';
 cell.append(el('b',prefix+x.label,x.type));
 lines.push([modeLabel[x.type],x.label,x.reason,x.note].filter(Boolean).join(' · '));
 }
 if(matches.some(x=>x.note&&!x.reason))number.append(el('i','','dot'));
 cell.title=lines.join(' / ');cell.setAttribute('aria-label',cell.title);
 }else if(block||dt.getUTCDay()===0){
 cell.classList.add('off');cell.title=block||'Sunday';
 }
 grid.append(cell);
 }
 card.append(head,grid);
 const delta=net-goals[m],lost=sum(mine)-net;
 const info=el('footer');
 info.append(el('span',lost?money(sum(mine))+' assigned − '+money(lost)+' at risk':'Planned gross / goal'),
 el('strong',delta?(delta>0?'+':'−')+money(Math.abs(delta))+' vs goal':'At goal',delta<0?'below':''));
 card.append(info);cards.push(card);
 }
 $('months').replaceChildren(...(cards.length?cards:[el('p','No matching shifts in this view.')]));
 }
 draw();
 const reasons=new Map();
 for(const x of excluded){
 const list=reasons.get(x.reason)||[];list.push(short(x.date)+' '+x.label);reasons.set(x.reason,list);
 }
 $('more').hidden=!excluded.length;
 $('more').querySelector('summary').textContent='Why '+excluded.length+' other openings aren’t shown';
 $('more').querySelector('div').replaceChildren(...Array.from(reasons,([reason,list])=>{
 const row=el('p');row.append(el('b',reason==='Outside plan'?'Eligibility unverified':reason),'  ·  '+list.join(' / '));return row;
 }));
}
