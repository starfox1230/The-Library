import {names} from './engine.js';
import {remaining} from './remaining.js';

const el=(tag,text='')=>{const n=document.createElement(tag);n.textContent=text;return n};
const order=['us','neuro','day'];
const date=new Intl.DateTimeFormat('en-US',{weekday:'short',month:'short',day:'numeric',timeZone:'UTC'});
const time=new Intl.DateTimeFormat('en-US',{hour:'numeric',minute:'2-digit'});

export function bindRemaining(){
 const root=el('details'),summary=el('summary'),headline=el('strong'),counts=el('span'),filters=el('div'),list=el('ul'),help=el('small');
 root.id='remaining';root.hidden=true;
 const link=el('a','Review calendar ↗');
 link.href='review.html';link.target='_blank';link.rel='noopener';
 link.onclick=e=>e.stopPropagation();
 summary.append(link,headline,counts);root.append(summary,filters,list,help);
 document.body.prepend(root);
 let mode='fit',data,last='';
 const labels={fit:'Plan fit',ranked:'Ranked',rows:'All open'};
 const buttons=Object.keys(labels).map(k=>{
 const b=el('button');b.type='button';b.onclick=()=>{mode=k;list.scrollTop=0;render()};
 filters.append(b);return [k,b];
 });
 function render(){
 for(const [k,b] of buttons){
 b.textContent=labels[k]+' '+data[k].length;
 b.setAttribute('aria-pressed',String(mode===k));
 }
 const scroll=list.scrollTop;
 const items=data[mode].map(x=>{
 const row=el('li'),info=el('span',[x.rank?'#'+x.rank:'',x.reason||x.note].filter(Boolean).join(' · '));
 row.append(el('b',names[x.kind]),el('time',date.format(new Date(x.date+'T12:00Z'))),info);
 if(x.reason)row.className='excluded';
 return row;
 });
 list.replaceChildren(...(items.length?items:[el('li',mode==='ranked'?'No open ranked shifts seen.':mode==='fit'?'No plan fits seen.':'No openings seen.')]));
 list.scrollTop=scroll;
 }
 return (p,s,visible)=>{
 root.hidden=!visible;
 if(!visible)return;
 const next=remaining(p,s),supply=s.session?.supply;
 const stamp=order.map(k=>supply?.[k]?.at||0);
 const published=s.session?.published;
 const sig=JSON.stringify([next.rows,next.missing,stamp,published]);
 if(sig===last)return;
 last=sig;data=next;
 const partial=next.missing.length>0;
 buttons[1][1].hidden=!!published;
 if(published&&mode==='ranked')mode='fit';
 headline.textContent=(partial?'Partial · ':'')+next.rows.length+' open · '+next.fit.length+' fit · '+next.ranked.length+' ranked';
 counts.textContent=order.map(k=>names[k]+' '+(next.missing.includes(names[k])&&!next.rows.some(x=>x.kind===k)?'—':next.rows.filter(x=>x.kind===k).length)).join('   ·   ');
 help.textContent=(partial?'Visit Preferred Shifts → '+next.missing.join(', ')+' to refresh coverage. ':
 'Grids last seen: '+order.map((k,i)=>names[k]+' '+time.format(stamp[i])).join(' · ')+'. ')+
 'Visible picks remove shifts automatically. Revisit each grid for reopenings. Fit excludes plan blocks and pending nights; check soft conflicts.';
 if(published){
 headline.textContent=partial?'Check published results':next.rows.length+' open · '+next.fit.length+' fit';
 help.textContent=partial?'Open the published results to verify Still Open.':'From the last published Still Open list. Confirm availability before volunteering.';
 }
 render();
 };
}
