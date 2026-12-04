const {test}=require('node:test');
const assert=require('node:assert/strict');
const E=require('./engine.js');
const A=require('./alerts.js');
test('legacy backups adopt quiet alert defaults and preserve reward snapshots',()=>{
 const s=E.fresh();E.start(s,100000);delete s.settings.alerts;for(const key of ['minute','warning','alarm'])delete s.settings.hapticEvents[key];
 const restored=E.validate(s);assert.deepEqual(restored.settings.alerts,E.alertDefaults());assert.deepEqual(restored.active,s.active);
 restored.settings.alerts.audioSeconds=0;assert.throws(()=>E.validate(restored),/timer alerts/);
});
test('only fresh running boundaries announce; no backlog on resume, reload or sleep',()=>{
 const before={id:'a',running:true,spent:59900,left:60100,at:1000};
 const after={id:'a',running:true,spent:60100,left:59900};
 assert.deepEqual(A.crossing(before,after,1250),{minute:true,remaining:true,deadline:false});
 assert.deepEqual(A.crossing(before,after,4000),{});
 assert.deepEqual(A.crossing({...before,running:false},after,1250),{});
 assert.deepEqual(A.crossing(null,after,1250),{});
 assert.deepEqual(A.crossing(before,{...after,id:'b'},1250),{});
});
test('deadline rings once and each alarm stops at its independent duration',async()=>{
 let now=100000,plays=0,stops=0;const deadlines=[];
 class AudioContext {
  state='running';currentTime=4;destination={};
  decodeAudioData(){return Promise.resolve({});}
  createGain(){return {gain:{},connect(){},disconnect(){}};}
  createBufferSource(){return {connect(){},disconnect(){},start(){plays++;},stop(at){if(at===undefined)stops++;else deadlines.push(at);}};}
 }
 const s=E.fresh();s.types[0].targetMs=1000;E.start(s,now);
 Object.assign(s.settings.alerts,{audioAlarm:true,vibrationAlarm:true,audioSeconds:5,vibrationSeconds:30});
 let pulses=0;const h={createPlayer:()=>({play:()=>{pulses++;return {mode:'hd'};},stop(){}}),get:()=>({}),duration:()=>500};
 const a=A.create({haptics:h,navigator:{},getState:()=>s,elapsed:E.elapsed,clock:()=>now,env:{AudioContext,fetch:async()=>({ok:true,arrayBuffer:async()=>new ArrayBuffer(0)})}});
 a.tick();now+=1000;a.tick();await new Promise(setImmediate);
 assert.equal(plays,1);assert.deepEqual(deadlines,[9]);assert.equal(pulses,1);
 now+=5000;a.tick();assert.ok(stops);const atFive=pulses;
 now+=2000;a.tick();assert.ok(pulses>atFive);
 now=131000;a.tick();const end=pulses;now+=2000;a.tick();assert.equal(pulses,end);assert.equal(plays,1);
});
test('pause and completion cancel active alerts without saving a case',()=>{
 let now=100000,stops=0;const s=E.fresh();s.types[0].targetMs=1000;E.start(s,now);s.settings.alerts.vibrationAlarm=true;
 const a=A.create({haptics:{createPlayer:()=>({play:()=>({}),stop(){stops++;}}),get:()=>({}),duration:()=>500},navigator:{},getState:()=>s,elapsed:E.elapsed,clock:()=>now,env:{}});
 a.tick();now+=1000;a.tick();E.pause(s,now);a.tick();assert.ok(stops);assert.equal(s.records.length,0);
});
test('original faint minute feedback upgrades once and later custom choices survive',()=>{
 const s=E.fresh();delete s.settings.minuteHapticVersion;
 s.settings.hapticEvents.minute={enabled:false,pattern:'soft-click',strength:40,engine:'auto'};
 const restored=E.validate(s);assert.equal(restored.settings.hapticEvents.minute.pattern,'pocket-pulse');assert.equal(restored.settings.hapticEvents.minute.strength,100);assert.equal(restored.settings.hapticEvents.minute.enabled,false);
 restored.settings.hapticEvents.minute.pattern='soft-click';restored.settings.hapticEvents.minute.strength=40;
 assert.equal(E.validate(restored).settings.hapticEvents.minute.pattern,'soft-click');
 s.settings.hapticEvents.minute.pattern='heartbeat';assert.equal(E.validate(s).settings.hapticEvents.minute.pattern,'heartbeat');
});
test('minute preview uses configured pocket pattern even with automatic reminder off, without audio or ledger changes',()=>{
 const H=require('./haptics.js');const s=E.fresh(),before=JSON.stringify(s),calls=[];
 const a=A.create({haptics:H,navigator:{vibrate:p=>calls.push(p)},getState:()=>s,elapsed:E.elapsed,env:{}});
 assert.match(a.testHaptic(),/Pocket pulse/);
 assert.deepEqual(calls.at(-1),[220,160,220,160,280]);assert.equal(JSON.stringify(s),before);
 s.settings.hapticEvents.minute.pattern='heartbeat';a.testHaptic();assert.deepEqual(calls.at(-1),H.vibrationFor(H.get('heartbeat')));
});
test('minute preview explains disabled feedback and unsupported browsers',()=>{
 const H=require('./haptics.js'),s=E.fresh();const a=A.create({haptics:H,navigator:{},getState:()=>s,elapsed:E.elapsed,env:{}});
 assert.match(a.testHaptic(),/Safari cannot vibrate/);s.settings.haptics=false;assert.match(a.testHaptic(),/master Haptics/);
 s.settings.haptics=true;s.settings.hapticEvents.minute.enabled=false;assert.match(a.testHaptic(),/feedback is off/);
});
test('holding keeps the original one-second haptic playing between alert ticks',()=>{
 const H=require('./haptics.js');let now=100000;const s=E.fresh(),calls=[];
 const nav={vibrate:value=>{calls.push(value);return true;}};
 const alerts=A.create({haptics:H,navigator:nav,getState:()=>s,elapsed:E.elapsed,clock:()=>now,env:{}});
 const actionPlayer=H.createPlayer(nav);
 E.start(s,now);alerts.tick();
 now+=100;E.beginHold(s,now);alerts.tick();
 const config=s.settings.hapticEvents.hold;
 assert.equal(config.pattern,'hold-rise');assert.equal(config.strength,80);
 const pattern=H.fit(H.get(config.pattern),1000);
 actionPlayer.play(pattern,{...config,engine:'standard'});
 const count=calls.length;
 for(let i=0;i<3;i++){now+=250;alerts.tick();}
 assert.equal(calls.length,count,'alert polling must not interrupt the held button vibration');
 assert.deepEqual(calls.at(-1),H.vibrationFor(pattern));
 actionPlayer.stop();E.cancelHold(s,now);alerts.tick();
 now+=100;E.pause(s,now);alerts.tick();const pausedCount=calls.length;
 now+=250;alerts.tick();assert.equal(calls.length,pausedCount,'pause also stops alerts only on transition');
});
function overtimeFixture(options={}) {
 let now=100000,pulses=0;const spoken=[],s=E.fresh();s.types[0].targetMs=90000;
 Object.assign(s.settings.alerts,{continueOvertime:true,minuteHaptic:true,spokenMinutes:true,speakUnits:true,speakOver:true},options);E.start(s,now);
 const a=A.create({haptics:{createPlayer:()=>({play:()=>{pulses++;return {mode:'hd'};},stop(){}}),get:()=>({}),duration:()=>500},navigator:{},getState:()=>s,elapsed:E.elapsed,clock:()=>now,env:{SpeechSynthesisUtterance:function(text){this.text=text;},speechSynthesis:{speak:u=>spoken.push(u.text),cancel(){}}}});
 a.tick();return {s,a,spoken,pulses:()=>pulses,advance(seconds){for(let i=0;i<seconds;i++){now+=1000;a.tick();}},tick:()=>a.tick(),now:()=>now};
}
test('overtime counts whole minutes after the target and does not auto-save or pay',()=>{
 const f=overtimeFixture();f.advance(149);assert.deepEqual(f.spoken,['1 minute']);assert.equal(f.pulses(),1);
 f.advance(1);assert.equal(f.spoken.at(-1),'1 minute over');assert.equal(f.pulses(),2);
 f.tick();assert.equal(f.pulses(),2);f.advance(60);assert.equal(f.spoken.at(-1),'2 minutes over');assert.equal(f.pulses(),3);
 assert.equal(f.s.records.length,0);assert.ok(f.s.active);
});
test('overtime is opt-in and respects existing sound and vibration switches',()=>{
 const off=overtimeFixture({continueOvertime:false});off.advance(210);assert.deepEqual(off.spoken,['1 minute']);assert.equal(off.pulses(),1);
 const quiet=overtimeFixture({minuteHaptic:false,spokenMinutes:false});quiet.advance(210);assert.deepEqual(quiet.spoken,[]);assert.equal(quiet.pulses(),0);
 const numbers=overtimeFixture({minuteHaptic:false,speakUnits:false,speakOver:false});numbers.advance(150);assert.equal(numbers.spoken.at(-1),'1');assert.equal(numbers.pulses(),0);
});
test('pause, hold and save stop overtime; resume uses active time without a backlog',()=>{
 const f=overtimeFixture();f.advance(149);E.pause(f.s,f.now());f.tick();f.advance(180);assert.equal(f.pulses(),1);
 E.resume(f.s,f.now());f.tick();E.beginHold(f.s,f.now());f.tick();f.advance(30);assert.equal(f.pulses(),1);
 E.cancelHold(f.s,f.now());f.tick();f.advance(1);assert.equal(f.spoken.at(-1),'1 minute over');assert.equal(f.pulses(),2);
 E.finish(f.s,f.now());f.tick();f.advance(120);assert.equal(f.pulses(),2);assert.equal(f.s.records.length,1);assert.equal(E.total(f.s.records),0);
});
test('older preferences migrate overtime off and preserve an opted-in backup',()=>{
 const s=E.fresh();delete s.settings.alerts.continueOvertime;
 const restored=E.validate(s);assert.equal(restored.settings.alerts.continueOvertime,false);
 restored.settings.alerts.continueOvertime=true;assert.equal(E.validate(restored).settings.alerts.continueOvertime,true);
 restored.settings.alerts.continueOvertime='true';assert.throws(()=>E.validate(restored),/timer alerts/);
});
test('over suffix is independent of units and applies only to overtime speech',()=>{
 for(const [speakUnits,speakOver,expected] of [[false,false,'1'],[false,true,'1 over'],[true,false,'1 minute'],[true,true,'1 minute over']]){
  const f=overtimeFixture({speakUnits,speakOver});f.advance(150);
  assert.equal(f.spoken[0],speakUnits?'1 minute':'1','countdown never says over');
  assert.equal(f.spoken.at(-1),expected);
  f.advance(60);assert.equal(f.spoken.at(-1),`2${speakUnits?' minutes':''}${speakOver?' over':''}`);
 }
});
test('over suffix migration preserves old formats and explicit opt-outs survive backups',()=>{
 for(const units of [false,true]){
  const s=E.fresh();s.settings.alerts.speakUnits=units;delete s.settings.alerts.speakOver;
  assert.equal(E.validate(s).settings.alerts.speakOver,units);
 }
 const s=E.fresh();s.settings.alerts.speakUnits=true;s.settings.alerts.speakOver=false;
 assert.equal(E.validate(s).settings.alerts.speakOver,false);
 s.settings.alerts.speakOver=true;assert.equal(E.validate(s).settings.alerts.speakOver,true);
 s.settings.alerts.speakOver='yes';assert.throws(()=>E.validate(s),/timer alerts/);
});
