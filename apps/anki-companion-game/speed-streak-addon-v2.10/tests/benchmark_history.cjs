// Run with Node + Playwright + Edge from the add-on folder.
// Times in ms: median, p95, maximum. Includes a synchronous readout check.
// Synthetic one-answer-per-animation-frame stress run, not an Anki FPS test.
const {chromium}=require("playwright"),path=require('path');
(async()=>{const browser=await chromium.launch({channel:'msedge',headless:true});try{
 for(const mode of ['fusion','classic','crystal'])for(const version of ['current','full']){
 const web=path.resolve('web');
 const page=await browser.newPage({viewport:{width:316,height:760}});
 page.on('pageerror',e=>console.log(e.message));
 await page.setContent('<style>html,body{margin:0;height:100vh;background:#101423}</style><body></body>');
 await page.evaluate(()=>{window.pycmd=()=>{}});
 await page.addStyleTag({path:path.join(web,'overlay.css')});await page.addScriptTag({path:path.join(web,'overlay.js')});
 const result=await page.evaluate(async({mode,version})=>{
 const all=Array.from({length:1600},(_,i)=>['green','green','blue','yellow','red','green','green'][i%7]);
 const send=n=>SpeedStreak.receiveState({enabled:true,visualsEnabled:true,displayMode:'inline',visualMode:mode==='crystal'?'crystal_reactor':'sphere',sphereMode:mode,renderMode:'webgl',fullHistory:version==='full',streak:n,satelliteColors:all.slice(0,n),crystalColorMode:'answer',orbitAnimationEnabled:true,phase:'question',eventNonce:n,lastEventType:n===1500?'sync':'good',lastSatelliteColor:all[n-1],scoreboardLayout:'off',audioEnabled:false,hapticsEnabled:false});
 send(1500);
 await new Promise(resolve=>setTimeout(resolve,800));
 const times=[],frames=[];let last=performance.now();
 for(let i=1501;i<=1600;i++){
 await new Promise(resolve=>requestAnimationFrame(resolve));
 let start=performance.now();frames.push(start-last);last=start;
 send(i);
 const node=document.querySelector(mode==='crystal'?'#acgCrystalStreak':'#acgStreak');
 if(node.innerText!==String(i))throw Error('missing streak '+i);
 if(version==='full' && [...document.querySelectorAll('.acg-history-layer')].reduce((s,e)=>s+Number(e.dataset.pieces),0)!==i)throw Error('missing rating '+i);
 times.push(performance.now()-start);
 }
 const stats=a=>{a.sort((a,b)=>a-b);return [a[49],a[94],a[99]].map(n=>n.toFixed(1))};
 return {update:stats(times),frame:stats(frames)}
 },{mode,version});
 console.log(mode,version,JSON.stringify(result));await page.close();
 }
}finally{await browser.close()}})()
