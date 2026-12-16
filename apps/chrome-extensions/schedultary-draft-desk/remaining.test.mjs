import test from 'node:test';
import assert from 'node:assert/strict';
import {remaining,mergeSupply} from './extension/remaining.js';
import {makeReview} from './extension/review-model.js';
const plan={goals:{'2027-01':1000},holidays:[],slots:{us:{'2027-01-04':500,'2027-01-05':500},day:{},neuro:{}}};
const grid=inventory=>({session:{view:'preferences'},inventory});
const open={rank:0,flag:null},pm='us|2027-01-04',tue='us|2027-01-05';
const summary=(supply,board={})=>remaining(plan,{session:{supply},board});
test('published coverage replaces old grids; blocked assignments remain visible',()=>{
 const prior=mergeSupply({},grid({us:{[pm]:open}}));
 const published=publishedOpen=>mergeSupply(prior,{session:{published:true},publishedOpen});
 const supply=published([tue,'day|2027-01-03']);
 const data=makeReview({...plan,exclusions:[{start:'2027-01-04',end:'2027-01-04',label:'Travel'}]},
 {board:{[pm]:{status:'mine'}},session:{published:true,savedIds:[pm],confirmed:1,gross:500,supply}});
 assert.equal(data.shifts[0].reason,'Travel');
 assert.equal(data.shifts[0].pay,500);
 assert.equal(data.options.length,1);
 assert.equal(data.excluded[0].reason,'Sunday');
 assert.deepEqual(data.warnings,[]);
 assert.equal(summary(published(null)).missing.length,3);
 assert.equal(summary(published([])).missing.length,0);
 assert.equal(summary(published([])).rows.length,0);
});
test('category coverage, tiered counts, and live picks without revisiting the picker',()=>{
 const us=mergeSupply({},grid({us:{[pm]:{rank:9},[tue]:open}}));
 assert.deepEqual(summary(us).missing,['US AM','N PM']);
 const all=mergeSupply(us,grid({day:{'day|2027-01-03':open},neuro:{'neuro|2027-01-05':null}}));
 const a=summary(all);
 assert.equal(a.rows.length,3);
 assert.equal(a.fit.length,2);
 assert.equal(a.ranked.length,1);
 assert.equal(a.rows[0].reason,'Sunday');
 assert.equal(a.missing.length,0);
 const picked=mergeSupply(all,{facts:{[pm]:{status:'taken'},[tue]:{status:'mine'}}});
 assert.equal(summary(picked).rows.length,1);
 assert.equal(summary(picked).ranked.length,0);
 assert.equal(summary(mergeSupply(picked,grid({us:{[pm]:open,[tue]:null}}))).fit.length,1);
 assert.equal(summary(all).rows.length,3);
});
test('pending nights, real conflicts, compatible doubles and missing observations',()=>{
 const supply=mergeSupply({},grid({us:{[pm]:{rank:0,flag:'Check nights'},[tue]:open}}));
 assert.equal(summary(supply).fit.length,1);
 assert.equal(summary(supply,{'neuro|2027-01-05':{status:'mine'}}).fit.length,0);
 assert.equal(summary(supply,{'day|2027-01-05':{status:'mine'}}).fit[0].note,'Double day');
 assert.equal(summary({},{}).rows.length,0);
 assert.equal(summary({},{}).missing.length,3);
 assert.equal(summary(supply,{[tue]:{status:'taken'}}).fit.length,0);
});
