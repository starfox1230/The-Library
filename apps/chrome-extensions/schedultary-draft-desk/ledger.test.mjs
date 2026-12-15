import assert from 'node:assert/strict';
import {ledgerRows,ledgerTotals} from './extension/ledger.js';
import {sheetState} from './extension/sheet-feed.js';
import {schedState} from './extension/sched-status.js';
import {monthly} from './extension/engine.js';

const plan={slots:{day:{},neuro:{'2027-01-14':490},us:{}}};
const board={
 'day|2027-06-12':{status:'mine',pay:1000,source:'Google Sheets'},
 'us|2027-01-14':{status:'taken',pay:500,assignee:'Example Resident',source:'Google Sheets'},
 'neuro|2027-01-14':{status:'mine',round:2,source:'pick feed'},
 'us|2027-02-02':{status:'mine'},
 'us|2027-03-05':{status:'open',pay:500},
 'neuro|2027-01-18':{status:'unavailable',pay:0},
};
const state={board,mark:{}};
const mine=ledgerRows(plan,state);
assert.deepEqual(mine.map(x=>x.date),['2027-01-14','2027-02-02','2027-06-12']);
assert.equal(mine[0].round,2);
assert.deepEqual(ledgerTotals(mine),{counts:{neuro:1,us:1,day:1},pay:1490,missingPay:1});
assert.equal(ledgerRows(plan,state,{owner:'all'}).length,4);
assert.equal(ledgerRows(plan,state,{owner:'taken',month:'2027-01',kind:'us'})[0].assignee,'Example Resident');
assert.deepEqual(ledgerRows(plan,sheetState({...state,mark:{'day|2027-01-01':{status:'mine'}}},{board:{}})),[]);

const sample={slots:{day:{'2027-01-02':1000,'2027-01-18':1500},us:{},neuro:{'2027-01-05':500}},holidays:['2027-01-18']};
const savedIds=['day|2027-01-09','neuro|2027-01-06'];
const local={rank:{day:[],us:[],neuro:[]},mark:{'day|2027-01-23':{status:'mine'}},
 board:Object.fromEntries([...savedIds,'neuro|2027-01-05'].map(id=>[id,{status:'mine'}]))};
const synced=schedState(sample,local,{savedIds,confirmed:2});
assert.deepEqual(monthly(sample,synced),{'2027-01':1500});
assert.equal(ledgerTotals(ledgerRows(sample,synced)).pay,1500);
assert.equal(ledgerRows(sample,synced).length,2);
assert.equal(ledgerRows(sample,schedState(sample,local,{savedIds:null})).length,4);
assert.equal(sample.slots.day['2027-01-09'],undefined,'exception does not expand eligible dates');
sample.slots.day['2027-01-16']=875;
assert.equal(ledgerTotals(ledgerRows(sample,schedState(sample,local,{savedIds}))).missingPay,1);
