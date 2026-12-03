import assert from 'node:assert/strict';
import {proposedTurn,checkTurn,canPair} from './extension/turn-rules.js';
import {holidayRuleFor} from './extension/engine.js';
import {guidePosition} from './extension/manual-guide.js';
import {parseGrid,writeBatch,verifiedApply,googleSheetClient} from './extension/turn-write.js';

const dates=['2027-01-04','2027-01-05','2027-01-06'],[a,b,c]=dates;
const types=['day','neuro','us'];
const p={ownerName:'Example Jones',holidays:[b,c],rank:{day:[a,b],neuro:[a,c],us:[a,c,b]},
 slots:Object.fromEntries(types.map(k=>[k,Object.fromEntries(dates.map(d=>[d,500]))])),
 googleSheet:{id:'fake_workbook_0123456789',tabs:{day:0,neuro:1,us:2},tabNames:{day:'US',neuro:'Neuro Evening',us:'USPM'},
 start:a,end:'2027-06-30',claimName:'Jones',ownerAliases:['Jones']}};
const s={rank:p.rank,rule:'date'};
const fmt=(d,format)=>new Intl.DateTimeFormat('en',{...format,timeZone:'UTC'}).format(d);
const grid={sheets:types.map(k=>{
 const rowData=[{values:[{},{},{},{formattedValue:'Moonlighter'},{}]}];
 for(let dt=new Date(a+'T12:00Z');dt.toISOString().slice(0,10)<=p.googleSheet.end;dt.setUTCDate(dt.getUTCDate()+1)){
 rowData.push({values:[fmt(dt,{weekday:'short'}),fmt(dt,{month:'short'}),String(dt.getUTCDate()),'','$500'].map(formattedValue=>({formattedValue}))});
 }
 return {properties:{sheetId:p.googleSheet.tabs[k],title:p.googleSheet.tabNames[k]},data:[{rowData}]};
})};
const board=parseGrid(p,grid),{picked}=proposedTurn(p,s,board,{day:2,neuro:2,us:2});
assert.deepEqual(picked.map(x=>x.id),['day|'+a,'neuro|'+c,'us|'+a]);
assert.deepEqual(checkTurn(p,'date',board,picked).map(x=>x.id),picked.map(x=>x.id));
assert.equal(canPair(p,'date',[{kind:'day',date:b}],{kind:'us',date:b}),true);
assert.equal(canPair(p,'date',[{kind:'day',date:b}],{kind:'us',date:c}),false);
assert.equal(holidayRuleFor({rule:'date'}),'day');
assert.equal(holidayRuleFor({rule:'shift',holidayRuleOverride:true}),'shift');
assert.equal(canPair(p,'day',[{kind:'day',date:b}],{kind:'day',date:c}),false);
assert.equal(canPair(p,'day',[{kind:'day',date:b}],{kind:'us',date:c}),true);
assert.equal(canPair(p,'day',[{kind:'us',date:b}],{kind:'us',date:c}),true);
assert.equal(canPair(p,'day',[{kind:'us',date:b}],{kind:'day',date:c}),true);
assert.equal(canPair(p,'day',[{kind:'us',date:b}],{kind:'neuro',date:b}),false);
const updated=proposedTurn(p,{rank:{...p.rank,day:[b,c],us:[b,c],neuro:[]},rule:holidayRuleFor(s)},board,{day:2,us:2,neuro:0}).picked;
assert.deepEqual(updated.map(x=>x.id),['day|'+b,'us|'+b,'us|'+c]);
const nights={...p,exclusions:[{start:b,end:b,label:'Nights'}]};
assert(!proposedTurn(nights,s,board,{day:2,us:2,neuro:2}).picked.some(x=>x.date===b));
assert.throws(()=>checkTurn(nights,'day',board,[{...board['day|'+b],kind:'day',date:b}]),/blocked in your plan/);
const partlyFilled={...board,[picked[0].id]:{...board[picked[0].id],status:'mine',empty:false}};
assert.equal(guidePosition(picked,partlyFilled),1);
assert.equal(guidePosition(picked,partlyFilled,{index:1}),1);
assert.throws(()=>guidePosition(picked,partlyFilled,{index:0}),/no longer blank/);
assert.equal(guidePosition(picked,partlyFilled,{previous:{picks:picked,index:1},action:'back'}),0);
const request=writeBatch(p.googleSheet,picked);
assert(request.requests.every(x=>x.updateCells.fields==='userEnteredValue'&&x.updateCells.range.startColumnIndex===3&&x.updateCells.range.endColumnIndex===4&&x.updateCells.rows.length===1));
assert.equal(request.requests[0].updateCells.rows[0].values[0].userEnteredValue.stringValue,'Jones');
for(const [change,message] of [[{status:'taken'},/changed/],[{row:55},/changed/],[{empty:false},/changed/],[{validation:{condition:{type:'ONE_OF_RANGE'}}},/validation/]]) {
 const changed={...board,[picked[0].id]:{...board[picked[0].id],...change}};
 let calls=0;await assert.rejects(verifiedApply(p,'date',picked,{read:async()=>changed,write:async()=>calls++},async()=>{}),message);assert.equal(calls,0);
}
let calls=0,log=[];const client={read:async()=>calls?Object.fromEntries(Object.entries(board).map(([k,v])=>[k,picked.some(x=>x.id===k)?{...v,status:'mine'}:v])):board,write:async()=>calls++};
assert.equal((await verifiedApply(p,'date',picked,client,async phase=>log.push(phase))).ok,true);
assert.deepEqual(log,['sending','verified']);assert.equal(calls,1);
const failed=await verifiedApply(p,'date',picked,{read:async()=>board,write:async()=>{throw Error('Timeout');}},async()=>{});
assert.match(failed.message,/will not retry/);
grid.sheets[0].data[0].rowData[1].values[3].userEnteredValue={formulaValue:'=""'};
assert.equal(parseGrid(p,grid)['day|'+a].empty,false);
const responses=[];const google=await googleSheetClient(p,'fixture-only',async(url,opts)=>{
 responses.push([url,JSON.parse(opts.body)]);return {ok:true,status:200,json:async()=>grid}
});
await google.read();await google.write(picked);
assert(responses[0][0].includes(':getByDataFilter'));assert.equal(responses[0][1].dataFilters.length,3);
assert(responses[1][0].endsWith(':batchUpdate'));assert.equal(responses[1][1].requests.length,3);
console.log('Turn checks passed: order, quotas, holiday scope, day/PM pairing, precise cell mask, stale/occupied/validation refusal, verification and no retry.');
