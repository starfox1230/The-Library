// Run with Node, Playwright and Edge. Saves the live reviewer surfaces without image editing.
const {chromium} = require('playwright');
const {pathToFileURL} = require('node:url');
const assert = require('node:assert/strict');
const path = require('node:path');
const fs = require('node:fs');
const folder = path.join(__dirname,'light-210');
fs.mkdirSync(folder,{recursive:true});
const modes = [
  ['prism_gate','Pulse Rings','acgPrismStreak'],
  ['sphere','Satellite Orbit','acgStreak'],
  ['singularity','Singularity','acgSingularityStreak'],
  ['crystal_reactor','Crystal Reactor','acgCrystalStreak'],
  ['lightweight_rows','Brick Layout','acgRowsStreakValue'],
  ['number_only','Number Only','acgStreak']
];
const filename = key => path.join(folder,key+'.png');
const errors = [];
async function mount(browser) {
  const page=await browser.newPage({viewport:{width:316,height:760},deviceScaleFactor:1});
  page.on('pageerror', err=>errors.push(String(err)));
  await page.goto(pathToFileURL(path.join(__dirname,'prism_gate_harness.html')).href);
  await page.addStyleTag({content:'.demo{display:none} body,html{background:#edf2f5} #speed-streak-sidebar{inset:10px!important;width:auto!important}'});
  return page;
}
async function send(page,mode,n=31,patch={}) {
  await page.evaluate(({mode,n,patch})=>updateDemoState({
    visualMode:mode,appearanceMode:'light',displayMode:'inline',phase:'question',
    phaseStartEpochMs:Date.now()-4200,phaseLimitMs:12000,phaseBaseLimitMs:12000,
    timerDisplayRemainingMs:7800,timerDisplayNowEpochMs:Date.now(),showSidePanelTimer:true,
    streak:n,satelliteColors:Array.from({length:n},(_,i)=>['green','blue','yellow','green','red','blue'][i%6]),
    lastEventType:'sync',eventNonce:demoState.eventNonce+1,...patch
  }),{mode,n,patch});
}
async function gallery(browser,items,name,width,columns){
  const page=await browser.newPage({viewport:{width:columns*(width+20)+20,height:80}});
  await page.setContent('<style>body{margin:0;padding:16px 20px 20px;background:#edf2f5;color:#17344f;font:600 17px Segoe UI,sans-serif;display:grid;grid-template-columns:repeat('+columns+',1fr);gap:20px}figure{margin:0;text-align:center}img{display:block;width:100%;margin-top:7px;border-radius:14px}</style>'+items.map(([key,label])=>'<figure>'+label+'<img src="data:image/png;base64,'+fs.readFileSync(filename(key)).toString('base64')+'"></figure>').join(''));
  await page.evaluate(()=>Promise.all([...document.images].map(i=>i.decode())));
  await page.screenshot({path:filename(name),fullPage:true});
}
async function checkHourglass(browser){
  const page=await mount(browser);
  await page.evaluate(()=>{Date.now=()=>1750000000000});
  const frames=[];
  for(const elapsed of [0,25,50,75,100]){
    await send(page,'sphere',31,{labQuiet:true,phaseStartEpochMs:1750000000000-120*elapsed,
        timerDisplayRemainingMs:120*(100-elapsed),paused:false});
    const result=await page.locator('.acg-trial-hourglass').evaluate(glass=>{
      const stream=glass.querySelector('.sand-stream');
      const top=glass.querySelector('.sand-top'),bottom=glass.querySelector('.sand-bottom');
      const outline=glass.querySelector('clipPath path');
      const tip=stream.getPointAtLength(stream.getTotalLength()).y;
      const point=new DOMPoint(50,tip-.02);
      const above=bottom.isPointInFill(point);
      point.y=tip+.02;
      const below=bottom.isPointInFill(point);
      let used=0,left=0;
      for(let y=15.25;y<121;y+=.5){
        point.y=y;
        for(let x=19.25;x<81;x+=.5){
          point.x=x;
          if(!outline.isPointInFill(point))continue;
          if(top.isPointInFill(point))left++;
          if(bottom.isPointInFill(point))used++;
        }
      }
      return {tip,above,below,used,left,visible:getComputedStyle(stream).opacity!=='0',svg:glass.outerHTML};
    });
    assert.ok(!result.above && result.below,'stream ends at the mound');
    assert.equal(result.visible,elapsed<100);
    assert.ok(Math.abs(result.used/(result.used+result.left)-elapsed/100)<.04,'visible area tracks elapsed time');
    frames.push(result);
  }
  const rises=frames.slice(1).map((f,i)=>frames[i].tip-f.tip);
  assert.ok(rises[0]<rises[2] && rises[2]<rises[3]);
  await send(page,'sphere',31,{labQuiet:true,paused:true,timerDisplayRemainingMs:6000,pausedRemainingMs:6000});
  assert.equal(await page.locator('.sand-stream').evaluate(n=>getComputedStyle(n).opacity),'0');
  await page.close();
  const strip=await browser.newPage({viewport:{width:740,height:216},deviceScaleFactor:1.5});
  await strip.setContent('<style>body{margin:0;height:100vh;display:flex;align-items:center;background:#f8fbff;color:#324f68;font:600 15px Segoe UI,sans-serif}figure{flex:1;margin:0;text-align:center}svg{display:block;width:100px;margin:0 auto 10px}.sand-stopped .sand-stream{opacity:0}</style>'+
    frames.map((f,i)=>'<figure class="'+(f.visible?'':'sand-stopped')+'">'+f.svg.replaceAll('acgGold','gold'+i).replaceAll('acgGlass','glass'+i).replaceAll('acgBulbs','bulbs'+i)+(12-3*i)+'s left</figure>').join(''));
  await strip.screenshot({path:filename('hourglass-progress')});
  await strip.close();
  console.log('Hourglass stream, pause and fill area passed',rises);
}
(async()=>{
  const browser=await chromium.launch({channel:'msedge',headless:true});
  try{
    const page=await mount(browser);
    for(const [key,label,id] of modes){
      await send(page,key);
      await page.waitForTimeout(820);
      const counter=page.locator('#'+id);
      await page.screenshot({path:filename(key)});
      assert.equal(await counter.textContent(),'31',label);
      assert.ok(await counter.isVisible(),label);
      if(key==='number_only'){
        for(const theme of ['midnight','light']){
          await send(page,key,1600,{appearanceMode:theme});
          await page.waitForTimeout(550);
          const delta=await counter.evaluate(el=>{
            const a=el.getBoundingClientRect(), b=el.closest('.acg-stage').getBoundingClientRect();
            return Math.max(Math.abs(a.x+a.width/2-b.x-b.width/2),Math.abs(a.y+a.height/2-b.y-b.height/2));
          });
          console.log('Center offset',theme,delta);
          assert.ok(delta<2);
        }
      }
    }
    await gallery(browser,modes,'all-six',316,3);
    await send(page,'sphere',31,{labQuiet:true});
    await page.waitForTimeout(650);
    await page.screenshot({path:filename('hourglass')});
    await checkHourglass(browser);
    await send(page,'prism_gate',31,{labQuiet:false,paused:true,pausedRemainingMs:7800});
    await page.waitForTimeout(700);
    await page.screenshot({path:filename('pause')});
    await page.locator('#acgVisualSelectorToggle').hover({timeout:2500});
    await page.waitForTimeout(520);
    await page.screenshot({path:filename('selector')});
    await gallery(browser,[['hourglass','Hourglass'],['pause','Pause'],['selector','Visual options']],'controls',316,3);
    await page.close();
    const timers=await browser.newPage({viewport:{width:520,height:160}});
    timers.on('pageerror',err=>errors.push(String(err)));
    await timers.setContent('<body style="background:#edf2f5;margin:0"></body>');
    for(const suffix of ['css','js']){
      const file={path:path.join(__dirname,'../web/card_timer.'+suffix)};
      if(suffix==='css')await timers.addStyleTag(file);else await timers.addScriptTag(file);
    }
    await timers.clock.install({time:new Date('2026-12-01T13:00:00Z')});
    await timers.clock.pauseAt(new Date('2026-12-01T13:00:01Z'));
    const scenarios=[
      ['pace','Session Pace · ahead',{paceMs:6000,paceElapsedMs:4200},'+13.8s'],
      ['late','Session Pace · over budget',{paceMs:1000,paceElapsedMs:16200},'−3.2s'],
      ['bank','Shared Time Bank',{bankMs:120000,phaseLimitMs:120000,timerDisplayRemainingMs:112000},'1:52'],
      ['paused','Paused',{paceMs:6000,paceElapsedMs:4200,paused:true,pausedRemainingMs:7800},'+13.8s'],
      ['low','Last five seconds',{bankMs:5000,phaseLimitMs:5000,timerDisplayRemainingMs:5000},'0:05'],
      ['ended','Time exhausted',{bankMs:0,bankExpired:true,bankFinal:24,bankRecorded:true,phaseLimitMs:0},'0:00']
    ];
    for(const [key,label,patch,expected] of scenarios){
      await timers.evaluate(({patch,key})=>SpeedStreakCardTimer.receiveState({
        enabled:true,visualsEnabled:true,appearanceMode:'light',showCardTimer:true,
        phase:'question',phaseStartEpochMs:Date.now(),phaseLimitMs:12000,phaseBaseLimitMs:12000,
        timerDisplayRemainingMs:7800,timerDisplayNowEpochMs:Date.now(),labTouch:true,
        flagPalette:{2:'#e58225',4:'#306bc1'},currentCardFlag:key==='bank'?2:4,
        timeDrainFlag:2,reviewLaterFlag:4,paused:false,...patch}),{key,patch});
      await timers.waitForTimeout(350);
      assert.equal(await timers.locator('#sstAmount').textContent(),expected);
      const box=await timers.locator('#sstBalance').evaluate(n=>{
        const css=getComputedStyle(n);
        return css.backgroundColor==='rgba(0, 0, 0, 0)' && css.boxShadow==='none' && css.borderWidth==='0px';
      });
      assert.equal(box,patch.bankMs==null,key);
      await timers.screenshot({path:filename(key)});
    }
    await gallery(browser,scenarios,'timers',520,2);
    const bricks=await mount(browser);
    const colors = [['blue','One color · blue','#397fc1'],['plum','One color · plum','#913a87'],
                    ['restored','Rating colors restored',null]];
    let prior;
    for(const [key,label,color] of colors){
      await send(bricks,'lightweight_rows',31,{paused:false,singleColor:color,
        ...(color?{satelliteColors:Array(31).fill('blue')}:{})});
      await bricks.waitForTimeout(550);
      const fills = await bricks.locator('.acg-rows-cell.filled').evaluateAll(
        nodes=>[...new Set(nodes.map(el=>getComputedStyle(el).background))]);
      assert.equal(fills.length,color?1:4,label);
      assert.notDeepEqual(fills,prior);
      prior=fills;
      await bricks.screenshot({path:filename(key)});
    }
    await gallery(browser,colors,'colors',316,3);
    assert.deepEqual(errors,[]);
  }finally{await browser.close()}
  const fallback=await chromium.launch({channel:'msedge',headless:true,args:['--disable-webgl']});
  try{
    const page=await mount(fallback);
    for(const n of [7,31,1600,0]){
      await send(page,'singularity',n);
      assert.equal(await page.locator('#acgSingularityStreak').textContent(),String(n));
      assert.ok(await page.locator('.graphics-fallback').isVisible());
    }
    assert.deepEqual(errors,[]);
    console.log('No-WebGL counts and Light captures passed');
  }finally{await fallback.close()}
})().catch(error=>{console.error(error);process.exitCode=1});
