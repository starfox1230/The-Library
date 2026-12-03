import assert from 'node:assert/strict';
import {roundPlan,pinPreview} from './extension/round-plan.js';

const dates=['2027-01-04','2027-01-05','2027-01-06','2027-01-07','2027-01-08',
 '2027-01-11','2027-01-12','2027-01-13','2027-01-14','2027-01-15'];
const [a,b,c,d,e,f,g,h,j,k]=dates;
const board=Object.fromEntries(dates.map((date,i)=>['us|'+date,{status:'open',empty:true,pay:500,row:i+2}]));
const plan={slots:{day:{},neuro:{},us:Object.fromEntries(dates.map(date=>[date,500]))},
 rank:{day:[],neuro:[],us:[a,b,c,d,e,f]},turnBackups:{us:[f,g,h,j,k]},holidays:[]};
const state={rank:plan.rank,round:1,rule:'day',sheetMode:true,board};
const us=(result,r=0)=>result.rounds[r].groups.us;
assert.deepEqual(us(roundPlan(plan,state)).map(x=>x.date),[a,b]);
assert.deepEqual(us(roundPlan(plan,state),1).map(x=>x.date),[c,d]);
assert.equal(roundPlan(plan,state).orders.us.length,10);
const request=pinPreview(plan,state,{},3,1,'us',e);
assert.deepEqual(request.replaced.map(x=>x.date),[b]);
assert.deepEqual(us(roundPlan(plan,state,request.pin)).map(x=>[x.date,x.mode]),[[a,'suggested'],[e,'pinned']]);
const taken={...state,board:{...board,['us|'+a]:{status:'taken'},['us|'+e]:{status:'taken'}}};
assert.deepEqual(us(roundPlan(plan,taken,request.pin)).map(x=>[x.date,x.mode]),[[b,'suggested'],[e,'pinnedBlocked']]);
const mine={...state,board:{...board,['us|'+a]:{status:'mine'},['us|'+b]:{status:'mine',round:1}}};
assert.equal(roundPlan(plan,mine).extra[0].date,a);
const placed=roundPlan(plan,mine,{assigned:{['us|'+a]:1}});
assert.deepEqual(us(placed).map(x=>x.mode),['confirmed','confirmed']);
assert.deepEqual(us(placed,1).map(x=>x.date),[c,d]);
const closed={...state,board:{}};
assert.equal(us(roundPlan(plan,closed)).length,0);
assert.equal(us(roundPlan(plan,{...closed,sheetMode:false}))[0].status,'Unverified');
const blocked={...plan,exclusions:[{start:a,end:b,label:'On call'}]};
assert.deepEqual(us(roundPlan(blocked,state)).map(x=>x.date),[c,d]);
assert.equal(pinPreview(blocked,state,{},3,1,'us',a).error,'On call');

const holidayPlan={...plan,holidays:[a,b],slots:{...plan.slots,day:{[a]:1000,[b]:1000},neuro:{[c]:500}},
 rank:{...plan.rank,day:[a,b],neuro:[c]}};
const holidays={...state,rank:holidayPlan.rank,board:{...board,['day|'+a]:{status:'open',empty:true,pay:1000,row:18},['day|'+b]:{status:'open',empty:true,pay:1000,row:19},['neuro|'+c]:{status:'open',empty:true,pay:500,row:20}}};
const first=roundPlan(holidayPlan,holidays).rounds[0].groups;
assert.equal(first.day.length,1);
assert.equal(first.neuro[0].date,c);
assert(!first.us.some(x=>x.date===c));
