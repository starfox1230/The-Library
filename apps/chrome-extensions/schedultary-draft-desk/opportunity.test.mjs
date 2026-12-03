import {test} from 'node:test';
import assert from 'node:assert/strict';
import {roundPlan} from './extension/round-plan.js';
import {proposedTurn} from './extension/turn-rules.js';
import {monthly} from './extension/engine.js';
import {revisedDesk} from './extension/rank-update.js';

const months=Array.from({length:6},(_,i)=>'2031-0'+(i+1));
const dates=months.flatMap(m=>Array.from({length:28},(_,i)=>m+'-'+String(i+1).padStart(2,'0')).filter(d=>[1,2,3,5].includes(new Date(d+'T12:00Z').getUTCDay())).slice(0,8));
const rank={day:[],us:[],neuro:dates},p={rank,holidays:[],slots:{day:{},us:{},neuro:Object.fromEntries(dates.map(d=>[d,500]))},
 goals:Object.fromEntries(months.map(m=>[m,1000])),shiftGoals:Object.fromEntries(months.map(m=>[m,{neuro:2}])),planningBuffer:{[months[0]]:800}};
const feed=(thin)=>Object.fromEntries(dates.map((d,i)=>['neuro|'+d,{status:d.startsWith(thin)&&i%8>0?'taken':'open',empty:true,pay:500,row:i+2}]));
test('each of six months can overtake favorites; review and planner agree and no outside income becomes pay',()=>{
 for(const m of months){
 const board=feed(m),state={board,rank,round:5,sheetMode:true,goals:p.goals};
 const groups=roundPlan(p,state,{},1).rounds[0].groups,first=groups.neuro[0];
 assert(first.date.startsWith(m),m);assert.match(first.reason,/1 good N PM date left for 2 still wanted/);
 assert.deepEqual(proposedTurn(p,state,board,{neuro:2,us:2,day:2}).picked.map(x=>x.id),groups.neuro.map(x=>x.id));assert.deepEqual(monthly(p,state),{});
 board[first.id]={status:'mine',pay:500,round:5};assert.equal(monthly(p,state)[m],500);
 }
});
test('pin survives pressure, unavailable and blocked days never become suggestions',()=>{
 const board=feed(months[5]),state={board,rank,round:1,sheetMode:true};
 const saved={pins:{['neuro|'+dates[0]]:1}};
 const blocked={...p,exclusions:[{start:dates.at(-8),end:dates.at(-8),label:'Off'}]};
 const picks=roundPlan(blocked,state,saved,1).rounds[0].groups.neuro;
 assert(picks.some(x=>x.mode==='pinned'&&x.date===dates[0]));
 assert(!picks.some(x=>x.date.startsWith(months[5])));
});
test('upgrade defaults once without undoing hand-edited ordering or restoring parked dates',()=>{
 const before={day:[],us:['a','b','c'],neuro:['a','b']},after={day:[],us:['b','d','a','c'],neuro:['b','a']},plan={rankRevision:'new',rank:after,priorRank:before};
 const desk=revisedDesk(plan,{round:5,rank:{...before,us:['c','a']}});
 assert.deepEqual(desk.rank.us,['c','d','a']);assert.deepEqual(desk.rank.neuro,after.neuro);assert.equal(desk.round,5);assert.equal(revisedDesk(plan,desk),null);
});
