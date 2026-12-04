/* Hold lifecycle is clock-injected so the deadline and cancellation can be tested. */
(function(root,factory) {
  const api=factory();
  if(typeof module==='object'&&module.exports)module.exports=api;else root.AfterglowGestures=api;
})(typeof globalThis!=='undefined'?globalThis:this,function() {
  function createHold({begin,cancel,complete,progress=()=>{},now=()=>performance.now(),schedule=setTimeout,clear=clearTimeout,frame=requestAnimationFrame,cancelFrame=cancelAnimationFrame}) {
    let active=false,started=0,timer=null,animation=null;
    function reset() {active=false;clear(timer);cancelFrame(animation);timer=animation=null;progress(0,false);}
    function finish() {if(!active)return;reset();complete();}
    function tick() {if(!active)return;progress(Math.min(1,(now()-started)/1000),true);animation=frame(tick);}
    return {
      start() {if(active||!begin())return false;active=true;started=now();progress(0,true);timer=schedule(finish,1000);animation=frame(tick);return true;},
      release() {if(!active)return;if(now()-started>=1000)finish();else{reset();cancel();}},
      cancel() {if(!active)return;reset();cancel();},
      isActive:()=>active
    };
  }
  function bindStartButton({button,canStart,start}) {
    let pendingRelease=null;
    // A non-mouse pointer does not activate audio on its down event.
    const clearRelease=()=>{pendingRelease=null;};
    document.addEventListener('pointerup',event=>{
      if(pendingRelease?.id!==event.pointerId)return;
      const play=pendingRelease.play;clearRelease();play();
    },true);
    document.addEventListener('pointercancel',event=>{if(pendingRelease?.id===event.pointerId)clearRelease();},true);
    window.addEventListener('blur',clearRelease);
    // Start only from a fresh contact on the visible button. A release click
    // retargeted here after Complete disappears must never begin another case.
    document.addEventListener('pointerdown',event=> {
      if(event.isPrimary&&event.button===0&&canStart()&&!button.hidden&&!button.disabled&&button.contains(event.target)) {
        event.preventDefault();clearRelease();
        const play=start(event);
        if(typeof play==='function')pendingRelease={id:event.pointerId,play};
      }
    },true);
    button.addEventListener('click',event=> {
      const nonPointer=event.detail===0&&!event.pointerType;
      if(!canStart()||!nonPointer) {event.preventDefault();event.stopImmediatePropagation();return;}
      start();
    });
  }

  function bind({face,completeButton,main,toggle,openDuration,canInteract,holdEnabled,hold}) {
    let tap=null,pressTimer=null,completePointer=null,completeKey=null;
    const pointers=new Set();
    const clearTap=()=>{clearTimeout(pressTimer);pressTimer=null;tap=null;};
    const cancelAll=()=>{clearTap();pointers.clear();completePointer=null;completeKey=null;hold.cancel();};
    document.addEventListener('pointerdown',event=> {
      pointers.add(event.pointerId);
      if(pointers.size>1)cancelAll();
    },true);
    for(const name of ['pointerup','pointercancel']) document.addEventListener(name,event=>pointers.delete(event.pointerId),true);
    const fundCard = main.querySelector?.('.fund');
    main.addEventListener('pointerdown',event=> {
      // Leave the strip below the fund card free for the phone's home swipe.
      const fundBounds = fundCard?.getBoundingClientRect();
      if (fundBounds?.height > 0 && event.clientY >= fundBounds.bottom) return;
      if(!event.isPrimary||event.button!==0||pointers.size>1||!canInteract()||event.target.closest('button,input,textarea,select,a,summary,label,[contenteditable],dialog'))return;
      event.preventDefault();clearTap();
      const play=toggle(event);
      tap={id:event.pointerId,x:event.clientX,y:event.clientY,at:performance.now(),long:false,play};
      if(face.contains(event.target))pressTimer=setTimeout(()=> {
        if(!tap||!canInteract())return;
        tap.long=true;openDuration();
      },500);
    });
    document.addEventListener('pointermove',event=> {
      if(tap?.id===event.pointerId&&Math.hypot(event.clientX-tap.x,event.clientY-tap.y)>10)clearTap();
      if(completePointer===event.pointerId) {
        const r=completeButton.getBoundingClientRect();
        if(event.clientX<r.left-8||event.clientX>r.right+8||event.clientY<r.top-8||event.clientY>r.bottom+8) {completePointer=null;hold.cancel();}
      }
    });
    document.addEventListener('pointerup',event=> {
      if(completePointer===event.pointerId) {completePointer=null;hold.release();}
      if(tap?.id!==event.pointerId)return;
      const play=tap.long?null:tap.play;
      clearTap();
      if(typeof play==='function')play();
    });
    document.addEventListener('pointercancel',cancelAll);
    completeButton.addEventListener('pointerdown',event=> {
      if(!holdEnabled()||completeKey!==null||!event.isPrimary||event.button!==0||pointers.size>1||!canInteract())return;
      event.preventDefault();clearTap();
      if(hold.start()){completePointer=event.pointerId;completeButton.setPointerCapture(event.pointerId);}
    });
    completeButton.addEventListener('lostpointercapture',()=>{if(completePointer!==null){completePointer=null;hold.cancel();}});
    completeButton.addEventListener('click',event=>{if(holdEnabled()){event.preventDefault();event.stopImmediatePropagation();}},true);
    completeButton.addEventListener('keydown',event=> {
      if(!holdEnabled()||!['Space','Enter'].includes(event.code))return;
      event.preventDefault();if(!event.repeat&&completeKey===null&&canInteract()&&hold.start())completeKey=event.code;
    });
    completeButton.addEventListener('keyup',event=>{if(completeKey===event.code){event.preventDefault();completeKey=null;hold.release();}});
    completeButton.addEventListener('blur',()=>{if(completeKey!==null&&completeKey!=='F4'){completeKey=null;hold.cancel();}});
    // F4 uses the same one-second hold and progress as pressing Complete.
    const isF4 = event => event.code==='F4' || event.key==='F4';
    window.addEventListener('keydown',event=> {
      if(!isF4(event)||event.altKey||event.ctrlKey||event.metaKey||event.shiftKey||event.isComposing||
         !holdEnabled()||completeButton.hidden||!canInteract()||
         event.target?.closest?.('input,textarea,select,[contenteditable],[role="textbox"]'))return;
      event.preventDefault();
      if(event.repeat||completeKey!==null||completePointer!==null)return;
      clearTap();
      if(hold.start())completeKey='F4';
    },true);
    window.addEventListener('keyup',event=> {
      if(!isF4(event)||completeKey!=='F4')return;
      event.preventDefault();
      completeKey=null;
      hold.release();
    },true);
    face.addEventListener('keydown',event=> {
      if(!['Space','Enter'].includes(event.code)||event.repeat||!canInteract())return;
      event.preventDefault();event.stopPropagation();if(event.shiftKey)openDuration();else toggle();
    });
    window.addEventListener('blur',cancelAll);
    document.addEventListener('visibilitychange',()=>{if(document.hidden)cancelAll();});
    return {cancel:cancelAll};
  }
  function bindRestartKey({canRestart, hold}) {
    let held=false;
    const isF12=event=>event.code==='F12'||event.key==='F12';
    function cancel(){held=false;hold.cancel();}
    window.addEventListener('keydown',event=>{
      if(!isF12(event)||event.altKey||event.ctrlKey||event.metaKey||event.shiftKey||event.isComposing)return;
      if(held&&event.repeat){event.preventDefault();event.stopPropagation();return;}
      if(!canRestart()||event.target?.closest?.('input,textarea,select,[contenteditable],[role="textbox"]'))return;
      event.preventDefault();event.stopPropagation();
      if(!held&&!event.repeat&&hold.start())held=true;
    },true);
    window.addEventListener('keyup',event=>{
      if(!isF12(event)||!held)return;
      event.preventDefault();event.stopPropagation();
      held=false;
      if(canRestart())hold.release();else hold.cancel();
    },true);
    window.addEventListener('blur',cancel);
    document.addEventListener('visibilitychange',()=>{if(document.hidden)cancel();});
    return {cancel};
  }
  return {createHold,bindStartButton,bind,bindRestartKey};
});
