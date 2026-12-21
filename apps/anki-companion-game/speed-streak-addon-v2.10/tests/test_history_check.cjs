// Exercise the actual isolated comparison page and the same sidebar used in review.
const {chromium}=require('playwright');
const fs=require('node:fs'), path=require('node:path'), assert=require('node:assert/strict');
const read=f=>fs.readFileSync(path.join(__dirname,'../web',f),'utf8');
// Downloaded AnkiWeb build 2.05-user-requests.12. Guard against accidental
// changes to this baseline, including edits shared with the working renderer.
const sha256=file=>require('node:crypto').createHash('sha256').update(read(file).replaceAll('\r\n','\n')).digest('hex');
assert.equal(sha256('ankiweb_205.js'),'9555c816a3efb3f4c988f13b144ee87c1a5797700ac97eac81d2260275ee6808');
assert.equal(sha256('ankiweb_205.css'),'2af1468ca2bcd54450644741472abb9247fb6b04d3cf7a538ea5b54f8b36cb6e');
const html=read('history_check.html').replace('/*__OVERLAY_CSS__*/',()=>read('overlay.css')).replace('/*__OVERLAY_JS__*/',()=>read('overlay.js'))
 .replace('/*__PUBLISHED_CSS__*/',()=>read('ankiweb_205.css'))
 .replace('/*__PUBLISHED_JS__*/',()=>read('ankiweb_205.js'));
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
   await p.click('#original');
   await capture(mode+'published');
   assert.equal(await pieces(),0);
   const original=p.frameLocator('#published');
   assert.equal(await original.locator('#speed-streak-sidebar').getAttribute('data-theme'),'midnight');
   assert.equal(await original.locator(mode==='crystal'?'#acgCrystalStreak':'#acgStreak').textContent(),'1500');
   await p.click('#full');
   await p.click('#theme');
   await capture(mode+'light');
   await p.click('#original');
   assert.equal(await p.locator('#theme').isDisabled(),true);
   assert.equal(await original.locator('#speed-streak-sidebar').getAttribute('data-theme'),'midnight');
   await p.click('#full');
   assert.equal(await p.locator('#speed-streak-sidebar').getAttribute('data-theme'),'light');
   await p.click('#theme');
   await p.click('#next');
   assert.equal(await pieces(),1501);
   await p.click('#play');
   await p.waitForFunction(()=>Number(document.querySelector('#cards').value)>1501);
   await p.click('#original');
   const number=await original.locator(mode==='crystal'?'#acgCrystalStreak':'#acgStreak').textContent();
   assert.ok(+number>1501);
   await p.click('#full');
   assert.equal(await pieces(),+number);
   for(const test of [0,9,49,50,100,101,500,501,1499,1600]){
     await p.locator('#cards').evaluate((el,n)=>{el.value=n;el.dispatchEvent(new Event('input'))},test);
     await p.waitForFunction(n=>document.querySelector('#count').value===String(n),test);
     assert.equal(await p.locator(mode==='crystal'?'#acgCrystalStreak':'#acgStreak').textContent(),String(test));
   }
   await p.fill('#count','712');
   await p.press('#count','Enter');
   await p.click('#original');
   assert.equal(await original.locator(mode==='crystal'?'#acgCrystalStreak':'#acgStreak').textContent(),'712');
   await p.click('#full');
   assert.equal(await pieces(),712);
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
