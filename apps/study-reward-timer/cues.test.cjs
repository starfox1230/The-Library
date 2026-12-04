const test=require('node:test'),assert=require('node:assert/strict');
const C=require('./cues'),H=require('./haptics'),E=require('./engine'),A=require('./alerts');
const peak=a=>a.reduce((p,x)=>Math.max(p,Math.abs(x)),0);
const near=(a,start,end)=>peak(a.slice(C.RATE*start,C.RATE*end));
test('distinct short full-resolution clicks and haptic-aligned hold and finish',()=>{
  const pause=C.render('pause'),resume=C.render('resume');
  assert.equal(C.RATE,48000);assert.equal(pause.length,Math.ceil(.07*48000));assert.notDeepEqual(pause,resume);
  for(const click of [pause,resume]) assert.ok(peak(click)>.14&&peak(click)<.44);
  const hold=C.render('hold',H.fit(H.get('hold-rise'),1000));
  assert.equal(hold.length,48000);assert.ok(near(hold,.75,.9)>2*near(hold,.1,.25));
  const pattern=H.get('rise-snap'),win=C.render('complete',pattern),late=C.render('saved',pattern);
  assert.equal(near(win,.55,.61),0);assert.ok(near(win,.62,.64)>.15);
  assert.ok(peak(late)<peak(win));assert.ok(peak(win)*2<=.88);
  const custom=C.render('complete',{events:[{at:280,intensity:.9,sharpness:.95}]});
  assert.equal(near(custom,0,.279),0);assert.ok(near(custom,.28,.32)>.12);
});
test('existing sound preference and levels migrate with new controls',()=>{
  const prior=E.fresh();prior.settings.sound=false;
  for(const k of ['pauseVolume','resumeVolume','holdVolume'])delete prior.settings.alerts[k];
  const migrated=E.validate(prior); assert.equal(migrated.settings.sound,false);
  assert.equal(migrated.settings.alerts.holdVolume,80);
  assert.equal(E.soundGain({...migrated.settings.alerts,masterVolume:50},'holdVolume'),.4);
  assert.equal(E.fresh().settings.sound,true);
});
test('action audio starts same turn, obeys mute, and cancels a hold cleanly',()=>{
  const sources=[],gains=[];
  class Context{
    state='running';currentTime=10;destination={};
    createBuffer(_,n,rate){assert.equal(rate,48000);const samples=new Float32Array(n);return{getChannelData:()=>samples};}
    createBufferSource(){const s={connect(){},disconnect(){},start(){s.started=true;},stop(t){s.stopped=t;}};sources.push(s);return s;}
    createGain(){const g={gain:{setTargetAtTime(v){this.value=v;}},connect(){},disconnect(){}};gains.push(g);return g;}
  }
  const state=E.fresh(),navigator={audioSession:{type:'auto'}};
  const alerts=A.create({haptics:H,cues:C,navigator,getState:()=>state,elapsed:E.elapsed,soundGain:E.soundGain,env:{AudioContext:Context,fetch:()=>Promise.resolve({ok:true,arrayBuffer:()=>new ArrayBuffer(0)})}});
  alerts.playCue('pause');assert.ok(sources.at(-1).started);
  assert.equal(navigator.audioSession.type,'transient');
  alerts.playCue('hold',H.fit(H.get('hold-rise'),1000));assert.equal(gains.at(-1).gain.value,.8);
  alerts.stopCue();assert.equal(sources.at(-1).stopped,10.018);assert.equal(gains.at(-1).gain.value,0);
  state.settings.alerts.masterVolume=0;
  alerts.playCue('resume');assert.equal(sources.length,2);
  state.settings.alerts.masterVolume=100;state.settings.sound=false;
  alerts.playCue('complete',H.get('rise-snap'));assert.equal(sources.length,2);
  alerts.playCue('complete',H.get('rise-snap'),true);assert.equal(sources.length,3);
  sources.at(-1).onended();assert.equal(navigator.audioSession.type,'auto');
});
