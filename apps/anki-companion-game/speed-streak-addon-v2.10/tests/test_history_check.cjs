// Exercise the actual isolated comparison page and the same sidebar used in review.
const {chromium}=require('playwright');
const fs=require('node:fs'), path=require('node:path'), assert=require('node:assert/strict');
const read=f=>fs.readFileSync(path.join(__dirname,'../web',f),'utf8');
const html=read('history_check.html').replace('/*__OVERLAY_CSS__*/',()=>read('overlay.css')).replace('/*__OVERLAY_JS__*/',()=>read('overlay.js'));
assert.ok(encodeURIComponent(html).length<2000000);
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true});
 try{
 const p=await browser.newPage({viewport:{width:468,height:670}});
 const errors=[];
 p.on('pageerror',e=>{errors.push(e.message);console.error(e)});
 p.setDefaultTimeout(3500);
 await p.setContent(html);
 await p.waitForTimeout(500);
 const pieces=()=>p.locator('.acg-history-layer').evaluateAll(ns=>ns.reduce((n,x)=>n+Number(x.dataset.pieces),0));
 const capture=async key=>{
   await p.waitForTimeout(700);
   if(process.argv[2])await p.screenshot({path:path.join(process.argv[2],key+'.png')});
 };
 for(const mode of ['fusion','classic','crystal']){
   await p.selectOption('#mode',mode);
   await p.click('#reset');
   await p.click('#full');
   await capture(mode+'full');
   assert.equal(await pieces(),1500);
   await p.click('#limited');
   await capture(mode+'limited');
   assert.equal(await pieces(),0);
   assert.equal(await p.locator(mode==='crystal'?'#acgCrystalStreak':'#acgStreak').textContent(),'1500');
   await p.click('#full');
   await p.click('#next');
   assert.equal(await pieces(),1501);
   await p.click('#theme');
   await capture(mode+'light');
   await p.click('#theme');
   await p.click('#play');
   await p.waitForTimeout(450);
   await p.click('#limited');
   const number=await p.locator(mode==='crystal'?'#acgCrystalStreak':'#acgStreak').textContent();
   assert.ok(+number>1501);
   await p.click('#full');
   assert.equal(await pieces(),+number);
   console.log('Comparison passed:',mode);
 }
 await p.evaluate(()=>{
   window.sendHistory=(mode,n,full=true,patch={})=>SpeedStreak.receiveState({
     enabled:true,visualsEnabled:true,fullHistory:full,displayMode:'inline',
     visualMode:mode==='crystal'?'crystal_reactor':'sphere',sphereMode:mode,
     crystalColorMode:'answer',eventNonce:1,phase:'idle',streak:n,hapticsEnabled:false,
     satelliteColors:Array.from({length:n},(_,i)=>['green','red','yellow','blue'][i%4]),...patch});
 });
 for(const mode of ['fusion','classic','crystal']){
   const limit=mode==='classic'?100:500;
   for(const n of [limit,limit+1,1499,1500,1501,1599,1600,1601,1600,5000,0]){
     await p.evaluate(([m,n])=>sendHistory(m,n),[mode,n]);
     assert.equal(await pieces(),n>limit?n:0);
   }
   const result=await p.evaluate(m=>{
     sendHistory(m,1501);
     const base=document.querySelector('.acg-history-layer.past');
     const old=base.toDataURL();
     const live=()=>document.querySelector('.acg-history-layer.live').toDataURL();
     const first=live();
     let clears=0;
     const ctx=base.getContext('2d'),clear=ctx.clearRect.bind(ctx);
     ctx.clearRect=(...args)=>{clears++;clear(...args)};
     sendHistory(m,1502);
     const appended=first!==live() && clears===0 && old===base.toDataURL();
     sendHistory(m,1502,true,{customColors:{green:'#fe00ef'}});
     const repainted=old!==base.toDataURL();
     sendHistory(m,1502,true,{paused:true});
     const paused=getComputedStyle(base).animationPlayState;
     sendHistory(m,1502,false);
     return {appended,repainted,paused};
   },mode);
   assert.deepEqual(result,{appended:true,repainted:true,paused:'paused'});
 }
 assert.deepEqual(errors,[]);
 console.log('History including undo, palette invalidation, paused motion and live-only repaint passed.');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
