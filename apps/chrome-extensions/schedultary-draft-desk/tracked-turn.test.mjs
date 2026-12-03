import assert from 'node:assert/strict';
import {test} from 'node:test';
import {roundPlan} from './extension/round-plan.js';

test('manual Sheets turn counts only new assignments, even off-list, and survives a failed finish',async()=>{
 const db={sourceMode:'sheets',desk:{round:2}};
 const p={googleSheet:{id:'sample-workbook-id-for-test',tabs:{day:0,neuro:1,us:2},start:'2030-01-01',end:'2030-06-30'},ownerName:'Example',rank:{day:[],us:[],neuro:[]},slots:{day:{},us:{},neuro:{}},holidays:[]};
 const owners={'2|0':'Example'},base='chrome-extension://example/',oldFetch=globalThis.fetch,oldChrome=globalThis.chrome;
 let listener,fail=false;
 globalThis.chrome={sidePanel:{setPanelBehavior:async()=>{}},runtime:{getURL:path=>base+path,onMessage:{addListener:f=>listener=f}},storage:{local:{get:async()=>structuredClone(db),set:async obj=>Object.assign(db,structuredClone(obj))}}};
 globalThis.fetch=async input=>{
 if(input===base+'local-plan.json')return Response.json(p);
 if(fail)return new Response('',{status:503});
 const tab=new URL(input).searchParams.get('gid'),rows=['Weekday,Month,Day,Moonlighter,Pay'];
 for(let i=0;i<130;i++){
 const date=new Date(Date.UTC(2030,0,1+i));
 rows.push([date.toUTCString().slice(0,3),date.toUTCString().slice(8,11),date.getUTCDate(),owners[tab+'|'+i]||'',500].join(','));
 }
 return new Response(rows.join('\n'),{headers:{'content-type':'text/csv'}});
 };
 try{
 await import('./extension/worker.js');
 const send=m=>new Promise(resolve=>listener(m,{url:base+'calendar.html'},resolve));
 const boundary=(action,round=2)=>send({type:'sheet-turn',action,round});
 const tick=()=>{db.sheetFeed.checkedAt-=60000;db.sheetFeed.attemptedAt-=60000;return send({type:'refresh-sheet'})};
 assert.equal(await boundary('start'),true);
 assert.equal(db.sheetFeed.activeTurn,2);
 assert.equal(db.sheetFeed.board['us|2030-01-01'].round,null);
 owners['1|3']='Example';owners['0|3']='Other';
 assert.equal(await tick(),true);
 const s={...db.desk,board:db.sheetFeed.board,rank:p.rank,sheetMode:true};
 assert.deepEqual(roundPlan(p,s).rounds[0].groups.neuro.map(x=>x.date),['2030-01-04']);
 delete owners['1|3'];owners['1|4']='Example';
 assert.equal(await tick(),true);
 assert.equal(db.sheetFeed.board['neuro|2030-01-04'].round,null);
 assert.equal(db.sheetFeed.board['neuro|2030-01-05'].round,2);
 fail=true;assert.equal(await boundary('finish'),false);assert.equal(db.sheetFeed.activeTurn,2);
 fail=false;db.sheetFeed.checkedAt-=120000;owners['2|5']='Example';
 assert.equal(await boundary('finish'),true);
 assert.equal(db.sheetFeed.activeTurn,null);assert.equal(db.sheetFeed.finishedTurn,2);
 assert.equal(db.sheetFeed.board['us|2030-01-06'].round,2);
 owners['1|6']='Example';await tick();assert.equal(db.sheetFeed.board['neuro|2030-01-07'].round,null);
 fail=true;assert.equal(await boundary('next'),false);assert.equal(db.desk.round,2);assert.equal(db.sheetFeed.finishedTurn,2);
 fail=false;db.sheetFeed.checkedAt-=120000;
 assert.equal(await boundary('next'),true);assert.equal(db.desk.round,3);assert.equal(db.sheetFeed.activeTurn,3);
 assert.equal(await boundary('next'),false);assert.equal(db.sheetFeed.board['us|2030-01-06'].round,2);
 }finally{globalThis.fetch=oldFetch;globalThis.chrome=oldChrome}
});
