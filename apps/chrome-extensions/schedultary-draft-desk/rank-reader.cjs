// Isolated DOM tests. No live site or signed-in Chrome profile.
const {chromium}=require(process.env.PLAYWRIGHT_CORE||'playwright-core');
const assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.DRAFT_DESK_CHROMIUM});
 try{
 const page=await browser.newPage();
 await page.setContent('<select><option>Example</option></select><div id="phase">Draft Paused</div><div id="content"></div>');
 await page.addScriptTag({path:require('node:path').join(__dirname,'extension/reader.js')});
 const config={room:'plan-round-example',draftName:'Example',year:'2027',ownerName:'Test User'};
 const read=()=>page.evaluate(c=>scan(c),config);
 const refresh=()=>page.evaluate(c=>readLists(c),config);
 await page.evaluate(()=>{
 window.clicks=[];
 document.addEventListener('click',e=>clicks.push(e.target.innerText));
 const types=['US PM','Neuro Evening','US Weekend'],sizes=[41,83,12];
 function draw(i){
 const dates=Array.from({length:sizes[i]},(_,j)=>types[i]+', '+new Date(Date.UTC(2027,0,j+1)).toLocaleDateString('en-US',{month:'short',day:'numeric',timeZone:'UTC'}));
 document.querySelector('#board').innerHTML=dates.map((d,j)=>'<button aria-label="'+d+', '+(j===0?'Yours':j===1?'Taken':'number '+(j+1)+' on your list')+'."></button>').join('')+
 '<ol>'+dates.map((d,j)=>'<li>#'+(j+1)+'<button aria-label="Move '+d+' Up">↑</button><button aria-label="Move '+d+' Down">↓</button></li>').join('')+'</ol>';
 }
 window.picker=()=>{
 document.querySelector('#content').innerHTML='<h2>Choose Your Preferred Shifts</h2>136 Shifts Ranked<label><input checked type="checkbox">Autodraft My List</label>'+
 types.map((k,i)=>'<button aria-pressed="'+(i===0)+'">'+k+' '+sizes[i]+' on List</button>').join('')+'<div id="board"></div>';
 const tabs=document.querySelectorAll('[aria-pressed]');
 tabs.forEach((b,i)=>b.onclick=()=>{tabs.forEach(t=>t.setAttribute('aria-pressed',String(t===b)));draw(i)});
 draw(0);
 };
 picker();
 });
 const saved=await refresh();
 assert.equal(saved.ok,true,saved.message);
 const {lists,facts}=saved.report;
 assert.deepEqual([lists.us.length,lists.neuro.length,lists.day.length],[41,83,12]);
 assert.equal(facts['day|2027-01-01'].status,'mine');
 assert.equal(facts['neuro|2027-01-02'].status,'unavailable');
 assert.equal(facts['us|2027-01-03'],undefined);
 assert.equal(saved.report.session.auto,true);
 await page.evaluate(()=>document.querySelector('li').remove());
 assert.deepEqual((await read()).lists,{});
 await page.evaluate(()=>{
 document.querySelector('#content').innerHTML='<h2>Rank Your Preferred Shifts</h2><button>US PM (2)</button>US PM Ranking 2 Ranked <span id="state">Saved</span><button>Save Ranking</button><ol>'+
 ['Tue Jan 26','Mon Jan 25'].map((d,i)=>'<li><span>'+(i+1)+'</span><b>US PM, '+d+'</b><div>5 PM to 9 PM · $500 · Full</div><button>Up</button><button>Down</button><button>Remove</button></li>').join('')+'</ol>';
 });
 assert.deepEqual((await read()).lists.us,['2027-01-26','2027-01-25']);
 await page.evaluate(()=>document.querySelector('#state').textContent='Unsaved Changes');
 assert.deepEqual((await read()).lists,{});
 await page.evaluate(()=>{
 picker();clicks.length=0;
 document.querySelectorAll('[aria-pressed]')[1].addEventListener('click',()=>document.querySelector('#phase').innerText='Your Turn: Open Live Draft');
 });
 assert.equal((await refresh()).ok,false);
 assert.deepEqual(await page.evaluate(()=>clicks),['Neuro Evening 83 on List']);
 assert.equal((await read()).session.mine,true);
 assert.equal((await refresh()).ok,false);
 assert.equal(await page.evaluate(()=>clicks.length),1);
 assert.equal(await page.isChecked('[type=checkbox]'),true);
 await page.setContent('<select><option>Example</option></select><details><summary>My Saved Picks (2)</summary><ul><li>US PM, Fri Jun 18</li></ul></details><div><h3 id="draft-feed">Picks</h3><ul><li>Turn 25<span>Test User took </span><span>US Weekend, Sat Jun 19</span></li><li>Turn 25Another User took US PM, Sat Jun 19</li></ul></div>');
 const june=await read();
 assert.equal(june.facts['day|2027-06-19'].status,'mine');
 assert.equal(june.facts['us|2027-06-18'].status,'mine');
 assert.equal(june.facts['us|2027-06-19'].status,'taken');
 assert.equal(await page.locator('details').getAttribute('open'),null);
 await page.evaluate(()=>document.body.insertAdjacentHTML('beforeend','<div>Confirmed Picks 2 Shifts Before Tax $1,750</div>'));
 assert.equal((await read()).session.savedIds,null,'partial list must not retire previous picks');
 await page.evaluate(()=>document.querySelector('details ul').insertAdjacentHTML('beforeend','<li>US Weekend, Sat Jun 19</li>'));
 const complete=await read();
 assert.deepEqual(complete.session.savedIds,['day|2027-06-19','us|2027-06-18']);
 assert.equal(complete.session.gross,1750);
 await page.evaluate(()=>document.querySelector('details').open=true);
 assert.deepEqual((await read()).session.savedIds,complete.session.savedIds);
 await page.evaluate(()=>document.querySelector('details li').textContent='US Weekend, Sat Jun 19');
 assert.equal((await read()).session.savedIds,null,'duplicate dates are not a complete list');
 console.log('June weekend pick, other owner and collapsed saved picks passed.');
 console.log('136 ranks, ownership, missing rows, saved order, unsaved edits and turn interrupt passed.');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
