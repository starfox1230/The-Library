/* Original Afterglow sounds, synthesized offline at 48 kHz. No audio samples or network. */
(function(root,factory){
  const api=factory();
  if(typeof module==='object'&&module.exports)module.exports=api;else root.AfterglowCues=api;
})(typeof globalThis!=='undefined'?globalThis:this,()=>{
  'use strict';
  const RATE=48000, TAU=2*Math.PI;
  const clamp=(x,min,max)=>Math.min(max,Math.max(min,x));
  const fade=x=>{x=clamp(x,0,1);return x*x*(3-2*x);};
  function click(out, at, level, brightness){
    const offset=Math.round(at*RATE);
    const pitch=700+350*brightness;
    let seed=0xe0f17a29, low=0, high=0;
    for(let i=0;i<.069*RATE&&offset+i<out.length;i++){
      const t=i/RATE;
      seed=(Math.imul(seed,1664525)+1013904223)>>>0;
      const noise=seed/2147483648-1;
      low+=.18*(noise-low);high+=.69*(noise-high);
      // A short band-limited contact tick, plus a damped case resonance for body.
      const contact=(high-low)*.52*Math.exp(-t*260);
      const body=(.48*Math.sin(TAU*pitch*t)+.21*Math.sin(TAU*(pitch*2.44)*t))*Math.exp(-t*100);
      const weight=.36*Math.sin(TAU*(240+80*brightness)*t)*Math.exp(-t*78);
      out[offset+i]+=level*(contact+body+weight)*fade(t/.00065)*fade((.069-t)/.01);
    }
  }
  function render(kind,pattern){
    if(kind==='pause'||kind==='resume'){
      const out=new Float32Array(Math.ceil(.07*RATE));
      click(out,0,kind==='pause'?.42:.46,kind==='pause'?.22:.83);
      return out;
    }
    const holding=kind==='hold', late=kind==='saved';
    const events=(pattern?.events??[]).slice(0,80);
    const length=holding?1:Math.min(3.2,Math.max(.07,...events.map(e=>(e.at+(e.duration||(e.preset==='success'?160:85)))/1000)));
    const out=new Float32Array(Math.ceil(length*RATE));
    for(const event of events){
      const start=clamp(event.at/1000,0,length), weight=clamp(event.intensity??.6,0,1);
      const sharp=clamp(event.sharpness??.5,0,1);
      if(!event.duration){
        click(out,start,(holding?.12:late?.28:.47)*weight,late?sharp*.44:sharp);
        if(event.preset==='success'&&start+.095<length)click(out,start+.085,.36*weight,.78);
        continue;
      }
      const span=event.duration/1000, first=Math.round(start*RATE);
      for(let i=first;i<Math.min(out.length,first+Math.round(span*RATE));i++){
        const dt=(i-first)/RATE,t=i/RATE;
        const env=fade(dt/Math.min(.009,span/3))*fade((span-dt)/Math.min(.012,span/3));
        const note=(holding?112:late?177:220), rise=holding?36:late?22:127;
        const phase=TAU*(note*t+rise*t*t/(2*length));
        const tone=.69*Math.sin(phase)+.20*Math.sin(phase*2)+.10*sharp*Math.sin(phase*4);
        out[i]+=env*weight*tone*(holding?.085:late?.105:.17);
      }
    }
    const tail=Math.min(out.length,Math.round(.008*RATE));
    for(let i=0;i<tail;i++)out[out.length-1-i]*=fade(i/tail);
    // Bound every cue even with overlapping custom patterns and a boost slider.
    let peak=0;for(const sample of out)peak=Math.max(peak,Math.abs(sample));
    if(peak>.44)for(let i=0;i<out.length;i++)out[i]*=.44/peak;
    return out;
  }
  return {RATE,render};
});
