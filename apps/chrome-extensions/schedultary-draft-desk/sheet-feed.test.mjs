import assert from 'node:assert/strict';
import {csv,parseTab,sheetConfig,csvUrl,sheetState,sheetFailure,sheetLabel,sheetShiftTarget} from './extension/sheet-feed.js';
import {monthly} from './extension/engine.js';
const s=sheetConfig({googleSheet:{id:'fixture_sheet_1234567890',tabs:{day:0,us:11,neuro:22},start:'2027-01-04',end:'2027-06-30',ownerAliases:['Jones','Jones, Sterling']}});
assert.match(csvUrl(s,'day'),/^https:\/\/docs\.google\.com\/spreadsheets\/d\/fixture_sheet_/)
assert.deepEqual(csv('"a","comma, quote "" and newline\n"\r\n,,\n'),[['a','comma, quote " and newline\n'],['','','']]);
let rows=[['Shift','','','Moonlighter',''],['Tues','Jun','30','Jones','$500.00']];
const m=new Intl.DateTimeFormat('en-US',{month:'short',timeZone:'UTC'}), w=new Intl.DateTimeFormat('en-US',{weekday:'short',timeZone:'UTC'});
for(let d=new Date(s.start+'T12:00Z');d.toISOString().slice(0,10)<=s.end;d.setUTCDate(d.getUTCDate()+1)){
 const iso=d.toISOString().slice(0,10),i=rows.length;rows.push([w.format(d),m.format(d),d.getUTCDate(),i===2?' jones  ':i===3?'Jones, Sterling':i===4?'Someone Else':i===5?'Open':'',i===6?'$ -':'$500.00']);
}
const ser=rr=>rr.map(r=>r.map(c=>'"'+c+'"').join(',')).join('\r\n'), parse=()=>parseTab(ser(rows),'us',s,'Sterling Jones');
let board=parse();assert.equal(board['us|2027-01-04'].status,'mine');assert.equal(board['us|2027-01-05'].status,'mine');assert.equal(board['us|2027-01-06'].status,'taken');assert.equal(board['us|2027-01-07'].status,'open');assert.equal(board['us|2027-01-08'].status,'unavailable');assert.equal(board['us|2027-06-30'].status,'open');
const state=sheetState({board:{},mark:{'us|2027-01-07':{status:'mine'}},seen:{}},{board});
const target=d=>sheetShiftTarget(s,'us',d,board['us|'+d]);
assert.equal(board['us|2027-01-06'].assignee,'Someone Else');
assert.equal(board['us|2027-01-07'].assignee,undefined);
for(let i=4;i<=7;i++)assert.deepEqual(target('2027-01-0'+i),{cell:'D'+(i-1),url:'https://docs.google.com/spreadsheets/d/'+s.id+'/edit#gid=11&range=D'+(i-1)});
assert.equal(target('2027-01-08'),null);assert.equal(target('2027-01-03'),null);
assert.equal(sheetShiftTarget(s,'day','2027-01-04',{status:'open',row:0,pay:100}),null);
assert.equal(monthly({slots:{us:{}}},state)['2027-01'],1000);
rows[2][3]='';board=parse();assert.equal(board['us|2027-01-04'].status,'open');
assert.throws(()=>parseTab('<html>Sign in</html>','us',s,'Sterling Jones'));
assert.throws(()=>parseTab(ser(rows.slice(0,9)),'us',s,'Sterling Jones'));
console.log('Sheet feeds: CSV escaping, year boundary, names, reclaiming openings, zero-pay exclusions, bad reads, and source separation passed.');
const past={board,observedAt:12,checkedAt:12};const stale=sheetFailure(past,18);assert.strictEqual(stale.board,board);assert.equal(stale.observedAt,12);assert.match(sheetLabel(stale),/showing last good read/);
