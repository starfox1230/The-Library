/* Optional foreground alerts. No timer or reward mutations. */
(function(root,factory){
  const api=factory();
  if(typeof module==='object'&&module.exports)module.exports=api;else root.AfterglowAlerts=api;
})(typeof globalThis!=='undefined'?globalThis:this,()=>{
  'use strict';
  // Skip stale boundaries after sleep instead of replaying a queue of reminders.
  function crossing(previous,current,now) {
    if(!previous||previous.id!==current.id||!previous.running||!current.running||now-previous.at>2000||current.spent<previous.spent)return {};
    const overtimeMinutes=Math.floor(-current.left/60000);
    return {...(overtimeMinutes>0&&overtimeMinutes>Math.max(0,Math.floor(-previous.left/60000))?{overtimeMinutes}:{}),minute:Math.floor(current.spent/60000)>Math.floor(previous.spent/60000),
      remaining:Math.ceil(current.left/60000)<Math.ceil(previous.left/60000)&&current.left>0,
      deadline:previous.left>0&&current.left<=0};
  }
  function create({haptics,cues,navigator,getState,elapsed,status=()=>{},onAlarm=()=>{},clock=Date.now,env=globalThis,soundGain=(a,k)=>(a.masterVolume??100)*(a[k]??(k==='bellVolume'?130:100))/10000}) {
    const player=haptics.createPlayer(navigator);
    const AudioContext=env.AudioContext||env.webkitAudioContext;
    let audioContext=null,bufferPromise=null,chimeSource=null,bellGain=null,chimeGeneration=0,restoreAudioSession=null;
    let actionSource=null,actionGain=null,actionKey=null,actionGeneration=0;
    const cueBuffers=new Map();
    let startBytes=null,startBuffer=null,startSource=null,startGain=null,startGeneration=0;
    let previous=null,alarmId=null,audioUntil=0,vibrationUntil=0,nextBeat=0,nextWave=0,preview=false,mutedId=null,utterance=null,speechUntil=0,voiceAlarm=false;
    function context(){
      if(!AudioContext||typeof env.fetch!=='function')throw new Error('Web Audio unavailable');
      return audioContext??=new AudioContext();
    }
    function loadBuffer(ctx){
      if(!bufferPromise){
        bufferPromise=env.fetch('alarm.wav').then(response=>{
          if(!response.ok)throw new Error('Alarm sound unavailable');
          return response.arrayBuffer();
        }).then(bytes=>ctx.decodeAudioData(bytes)).catch(error=>{bufferPromise=null;throw error;});
      }
      return bufferPromise;
    }
    function useTransientAudio(){
      try{
        const session=navigator?.audioSession;
        if(!session||session.type==='transient')return;
        const prior=session.type;
        session.type='transient';
        restoreAudioSession=()=>{try{if(session.type==='transient')session.type=prior;}catch{}};
      }catch{}  // Web Audio can still mix when the browser lacks Audio Session.
    }
    function releaseSession(){
      if(audioUntil||chimeSource||startSource||actionSource)return;
      restoreAudioSession?.();restoreAudioSession=null;
    }
    function stopCue(){
      ++actionGeneration;
      const source=actionSource,gain=actionGain;
      actionSource=null;actionGain=null;actionKey=null;
      if(source){
        source.onended=null;
        try{
          // A short fade stops a cancelled hold without making its own click.
          gain.gain.setTargetAtTime(0,audioContext.currentTime,.003);
          source.onended=()=>{source.disconnect();gain.disconnect();};
          source.stop(audioContext.currentTime+.018);
        }catch{source.disconnect();gain?.disconnect();}
      }
      releaseSession();
    }
    function playCue(kind,pattern,preview=false){
      const key={pause:'pauseVolume',resume:'resumeVolume',hold:'holdVolume',complete:'successVolume',saved:'successVolume'}[kind];
      const active=getState(), gain=()=>soundGain(getState().settings.alerts,key);
      if(!cues||!key||!gain()||(key==='successVolume'&&!preview&&!active.settings.sound))return;
      stopCue();
      const generation=actionGeneration, requested=clock();
      const failed=()=>{if(generation===actionGeneration)stopCue();};
      try{
        useTransientAudio();
        const ctx=context();
        const start=()=>{
          if(generation!==actionGeneration)return;
          if(ctx.state!=='running'||clock()-requested>180||!gain()){failed();return;}
          const cacheKey=kind==='pause'||kind==='resume'?kind:kind+JSON.stringify(pattern?.events??[]);
          let buffer=cueBuffers.get(cacheKey);
          if(!buffer){
            const samples=cues.render(kind,pattern);
            buffer=ctx.createBuffer(1,samples.length,cues.RATE);
            buffer.getChannelData(0).set(samples);
            if(cueBuffers.size>=16)cueBuffers.delete(cueBuffers.keys().next().value);
            cueBuffers.set(cacheKey,buffer);
          }
          const source=actionSource=ctx.createBufferSource();
          actionGain=ctx.createGain();actionKey=key;actionGain.gain.value=gain();
          source.buffer=buffer;source.connect(actionGain);actionGain.connect(ctx.destination);
          source.onended=()=>{
            if(generation!==actionGeneration)return;
            source.disconnect();actionGain.disconnect();actionSource=null;actionGain=null;actionKey=null;
            releaseSession();
          };
          source.start();
        };
        if(ctx.state==='running')start();else ctx.resume().then(start).catch(failed);
      }catch{failed();}
    }
    function releaseChime(){
      ++chimeGeneration;audioUntil=0;
      const source=chimeSource;chimeSource=null;
      if(source){source.onended=null;try{source.stop();}catch{}source.disconnect();}
      bellGain?.disconnect();bellGain=null;
      releaseSession();
    }
    function stopStart(){
      ++startGeneration;
      const source=startSource;startSource=null;
      if(source){source.onended=null;try{source.stop();}catch{}source.disconnect();}
      startGain?.disconnect();startGain=null;
      releaseSession();
    }
    function cacheStartBytes(){
      if(!startBytes&&typeof env.fetch==='function'){
        startBytes=env.fetch('start-808.wav?v=29').then(response=>{
          if(!response.ok)throw new Error('Start sound unavailable');
          return response.arrayBuffer();
        }).catch(error=>{startBytes=null;throw error;});
      }
      return startBytes;
    }
    function playStart(){
      if(getState().settings.startSound===false||audioUntil||!soundGain(getState().settings.alerts,'startVolume'))return;
      stopStart();
      const generation=++startGeneration, requested=clock(), activeId=getState().active?.id;
      useTransientAudio();
      const failed=()=>{if(generation===startGeneration)stopStart();};
      try{
        const ctx=context();
        const ready=ctx.state==='running'?Promise.resolve():ctx.resume();
        startBuffer??=cacheStartBytes().then(bytes=>ctx.decodeAudioData(bytes.slice(0)))
          .catch(error=>{startBuffer=null;throw error;});
        Promise.all([ready,startBuffer]).then(([,buffer])=>{
          if(generation!==startGeneration)return;
          if(ctx.state!=='running'||clock()-requested>1100||getState().active?.id!==activeId){stopStart();return;}
          const source=startSource=ctx.createBufferSource();
          const gain=startGain=ctx.createGain();
          gain.gain.value=soundGain(getState().settings.alerts,'startVolume');
          source.buffer=buffer;source.connect(gain);gain.connect(ctx.destination);
          source.onended=()=>{if(generation===startGeneration)stopStart();};
          source.start();
        }).catch(failed);
      }catch{failed();}
    }
    if(getState().settings.startSound!==false)cacheStartBytes()?.catch(()=>{});
    function stop(){
      if(alarmId)mutedId=alarmId;
      alarmId=null;vibrationUntil=0;preview=false;
      onAlarm(false);player.stop();stopStart();releaseChime();
      cancelSpeech();
    }
    function unlock(){
      // Warm Web Audio from the user gesture, without playing any media.
      const options=getState().settings.alerts;
      if(!options.audioAlarm||options.audioAlarmVoice)return;
      try{
        const ctx=context();
        if(ctx.state!=='running')ctx.resume().catch(()=>{});
        loadBuffer(ctx).catch(()=>{});
      }catch{}
    }
    function startChime(){
      const generation=++chimeGeneration;
      // Ask for notification-style mixing, never a music player or exclusive session.
      useTransientAudio();
      const failed=()=>{
        if(generation!==chimeGeneration)return;
        releaseChime();
        status('The mixed audio chime could not play. Try Test time-up alarms; vibration still works if enabled.');
      };
      try{
        const ctx=context();
        const ready=ctx.state==='running'?Promise.resolve():ctx.resume();
        Promise.all([ready,loadBuffer(ctx)]).then(([,buffer])=>{
          if(generation!==chimeGeneration)return;
          const remaining=audioUntil-clock();
          if(remaining<=0){releaseChime();return;}
          if(ctx.state!=='running'){failed();return;}
          const source=chimeSource=ctx.createBufferSource();
          source.buffer=buffer;source.loop=true;
          bellGain=ctx.createGain();
          bellGain.gain.value=soundGain(getState().settings.alerts,'bellVolume');
          source.connect(bellGain);bellGain.connect(ctx.destination);
          source.onended=()=>{if(generation===chimeGeneration)releaseChime();};
          source.start();
          source.stop(ctx.currentTime+remaining/1000);
        }).catch(failed);
      }catch{failed();}
    }
    function play(event){
      const s=getState(),config=s.settings.hapticEvents[event];
      if(!s.settings.haptics||!config.enabled)return;
      const result=player.play(haptics.get(config.pattern,s.customHaptics),config);
      if(result.mode==='none')status('Haptics are unavailable in this browser.');
      return result;
    }
    function testHaptic(){
      stop();
      const s=getState(),config=s.settings.hapticEvents.minute;
      let message;
      if(!s.settings.haptics)message='Turn on the master Haptics switch above to test.';
      else if(!config.enabled)message='Minute feedback is off. Tap Customize and enable feedback for this action.';
      else {
        const result=play('minute'),pattern=haptics.get(config.pattern,s.customHaptics);
        if(result.mode==='none')message='Haptics unavailable here. On iPhone, use Brrrowser; Safari cannot vibrate.';
        else message=`Sent ${pattern.name} · ${result.mode==='hd'?`HD strength ${config.strength}%`:'standard vibration (phone controls strength)'}. Try it in your pocket.${s.settings.alerts.minuteHaptic?'':' Turn on Minute reminder for automatic pulses.'}`;
      }
      status(message);return message;
    }
    function cancelSpeech(){
      const hadSpeech=!!utterance;
      utterance=null;speechUntil=0;voiceAlarm=false;
      if(hadSpeech)env.speechSynthesis?.cancel();
    }
    function speak(text,isAlarm=false){
      if(!env.speechSynthesis||!env.SpeechSynthesisUtterance)return false;
      cancelSpeech();
      const message=new env.SpeechSynthesisUtterance(text);
      message.lang='en-US';message.rate=1;
      message.volume=Math.min(1,soundGain(getState().settings.alerts,'voiceVolume'));
      if(!message.volume)return true;
      utterance=message;voiceAlarm=isAlarm;speechUntil=clock()+5000;
      const finished=()=>{
        if(utterance!==message)return;
        utterance=null;speechUntil=0;voiceAlarm=false;
        if(isAlarm&&!audioUntil&&!vibrationUntil)onAlarm(false);
      };
      message.onend=finished;
      message.onerror=()=>{
        if(utterance!==message)return;
        status('The device could not speak. Try testing the alert again.');
        finished();
      };
      try{env.speechSynthesis.speak(message);}catch{finished();return false;}
      return true;
    }
    function announce(count,test=false,overtime=false){
      const a=getState().settings.alerts;
      if(!a.spokenMinutes){if(test)status('Turn on Announce minutes remaining to preview.');return;}
      if(voiceAlarm)return;
      const text=`${count}${a.speakUnits?(count===1?' minute':' minutes'):''}${overtime&&a.speakOver?' over':''}`;
      if(!speak(text)){status('Spoken announcements are unavailable in this browser.');return;}
      if(test)status('Previewing 2 minutes with your device’s voice.');
    }
    function alarm(test=false){
      stop();const s=getState(),a=s.settings.alerts,now=clock();
      preview=test;alarmId=test?'preview':s.active?.id;
      audioUntil=a.audioAlarm&&!a.audioAlarmVoice?now+a.audioSeconds*1000:0;
      vibrationUntil=a.vibrationAlarm&&s.settings.haptics?now+a.vibrationSeconds*1000:0;
      nextBeat=0;
      if(audioUntil)startChime();
      const wantsVoice=a.audioAlarm&&a.audioAlarmVoice;
      const voiceUnavailable=wantsVoice&&!speak('Time’s up',true);
      if(voiceUnavailable)status('Spoken time-up alerts are unavailable in this browser.');
      else if(test)status(audioUntil||vibrationUntil||voiceAlarm?'Previewing enabled time-up alarms. Tap Stop alerts to end early.':'Enable a time-up alarm to preview it.');
      onAlarm(!!(audioUntil||vibrationUntil||voiceAlarm));
      service(now);
    }
    function service(now){
      if(audioUntil&&now>=audioUntil)releaseChime();
      if(vibrationUntil&&now>=vibrationUntil){player.stop();vibrationUntil=0;}
      if(vibrationUntil&&now>=nextBeat){play('alarm');nextBeat=now+Math.max(1600,haptics.duration(haptics.get(getState().settings.hapticEvents.alarm.pattern,getState().customHaptics))+350);}
      if(speechUntil&&now>=speechUntil)cancelSpeech();
      if(!audioUntil&&!vibrationUntil&&!voiceAlarm){alarmId=null;preview=false;onAlarm(false);}
    }
    function tick(){
      const s=getState(),a=s.active,now=clock();
      const current=a?{id:a.id,running:a.runningSince!==null&&!a.holding,spent:elapsed(a,now),at:now}:null;
      if(current)current.left=a.targetMs-current.spent;
      if(alarmId&&!preview&&(!current||current.id!==alarmId||!current.running))stop();
      if(previous&&(!current||current.id!==previous.id||(previous.running&&!current.running))) {if(!preview)stop();nextWave=0;}
      const events=current?crossing(previous,current,now):{};
      previous=current;
      if(events.deadline&&mutedId!==current.id){alarm();return;}
      service(now);
      if(!current?.running)return;
      if(current.left<=0){
        if(s.settings.alerts.continueOvertime&&events.overtimeMinutes){
          if(s.settings.alerts.minuteHaptic)play('minute');
          announce(events.overtimeMinutes,false,true);
        }
        return;
      }
      if(alarmId)return;
      if(events.minute&&s.settings.alerts.minuteHaptic)play('minute');
      if(events.remaining)announce(Math.ceil(current.left/60000));
      if(s.settings.alerts.warningHaptic&&current.left<=s.settings.alerts.warningMinutes*60000&&now>=nextWave){
        // Let minute reminders finish before another wave.
        if(!events.minute)play('warning');
        nextWave=now+Math.max(3000,haptics.duration(haptics.get(s.settings.hapticEvents.warning.pattern,s.customHaptics))+350);
      }
    }
    function setSoundVolumes(alerts){
      if(actionGain)actionGain.gain.setTargetAtTime(soundGain(alerts,actionKey),audioContext.currentTime,.02);
      if(bellGain)bellGain.gain.setTargetAtTime(soundGain(alerts,'bellVolume'),audioContext.currentTime,.02);
    }
    return {tick,stop,unlock,announce,alarm,testHaptic,playStart,stopStart,playCue,stopCue,setSoundVolumes,setBellVolume:setSoundVolumes,startAudioReady:()=>audioContext?.state==='running'};
  }
  return {create,crossing};
});
