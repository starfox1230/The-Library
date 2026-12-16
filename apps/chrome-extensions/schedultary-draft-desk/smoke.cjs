// Run against a provisioned unpacked folder in an isolated, disposable browser profile.
const {chromium}=require(process.env.PLAYWRIGHT_CORE || 'playwright-core'),assert=require('node:assert/strict');
(async()=>{const folder=process.argv[2];if(!folder)throw Error('Pass unpacked folder');const ctx=await chromium.launchPersistentContext('',{channel:'chromium',executablePath:process.env.DRAFT_DESK_CHROMIUM,headless:true,args:['--disable-extensions-except='+folder,'--load-extension='+folder]});
try{const sw=ctx.serviceWorkers()[0]||await ctx.waitForEvent('serviceworker');const id=new URL(sw.url()).host;
const page=await ctx.newPage();await page.goto('chrome-extension://'+id+'/desk.html');await page.locator('article').first().waitFor();
await page.locator('#best .manual summary').first().click();const mine=page.getByRole('button',{name:'Mine',exact:true}).first();await mine.click();assert.match(await page.locator('#best article').first().innerText(),/1\/2/);await page.locator('#undo').click();assert.match(await page.locator('#best article').first().innerText(),/0\/2/);
const card=page.locator('#best article .row').first(),title=await card.locator('b').innerText();await card.locator('.manual summary').click();await card.getByText('Taken',{exact:true}).click();assert.notEqual(await card.locator('b').innerText(),title);await page.reload();await page.locator('article').first().waitFor();assert.notEqual(await card.locator('b').innerText(),title);await page.locator('#undo').click();assert.equal(await card.locator('b').innerText(),title);
await page.locator('#next').click();assert.match(await page.locator('#round').innerText(),/2/);
const mock=await ctx.newPage();await mock.route('https://schedultary.com/drafts',r=>r.fulfill({contentType:'text/html',body:'<h3 id="plan-round-r4-six-month-20261121">Calendar</h3><button role="checkbox" aria-label="US PM, Mon Jan 11, Open.">11</button>'}));await mock.goto('https://schedultary.com/drafts');let msg=()=>sw.evaluate(async()=>{const [t]=await chrome.tabs.query({active:true,currentWindow:true});return chrome.tabs.sendMessage(t.id,{type:'scan'})});assert.equal((await msg()).seen['us|2027-01-11'],'open');await mock.locator('button').evaluate(n=>n.setAttribute('aria-label','US PM, Mon Jan 11, Taken.'));assert.equal((await msg()).seen['us|2027-01-11'],'unavailable');console.log('Extension loaded; local plan, recommendations, Mine, Taken, Undo, persistence, next turn, and changing calendar fixture passed.');

// Observe actual changes in an isolated page, through the real extension worker and panel.
const plan=require('node:fs').readFileSync(folder+'/local-plan.json','utf8'),p=JSON.parse(plan);
const d=p.rank.us[0],k='us|'+d,stamp=new Intl.DateTimeFormat('en-US',{weekday:'short',month:'short',day:'numeric',timeZone:'UTC'}).format(new Date(d+'T12:00Z')).replace(',','');
await mock.evaluate(({draft,owner,stamp})=>{
 document.body.replaceChildren();const select=document.createElement('select');select.add(new Option(draft));document.body.append(select);
 const feed=document.createElement('section');feed.id='draft-feed';document.body.append(feed);
 const entry=document.createElement('li');entry.textContent=owner+' picked US PM, '+stamp+' · Round 2';feed.append(entry);
},{draft:p.draftName,owner:p.ownerName,stamp});
const stored=status=>page.waitForFunction(async({k,status})=>(await chrome.storage.local.get('board')).board?.[k]?.status===status,{k,status},{timeout:9000});
await stored('mine');await page.waitForFunction(()=>document.querySelector('#best').innerText.includes('US PM · 1/2'));
 const ledger=page.locator('#draft-ledger');await ledger.locator('summary').click();
 assert.match(await ledger.locator('#ledger-total').innerText(),/^1 shift · US PM 1/);
 assert.match(await ledger.locator('.ledger-month .row').innerText(),/Yours.*Round 2/);
 assert.equal(await page.locator('#rule').inputValue(),'day');
await mock.locator('li').evaluate((n,stamp)=>n.textContent='Example Resident picked US PM, '+stamp+' · Round 2',stamp);
await stored('taken');await page.waitForFunction(()=>document.querySelector('#best').innerText.includes('US PM · 0/2'));
assert.equal(await page.locator('#supply .supply').count(),Object.keys(p.goals).length);
await mock.evaluate(({stamp})=>{document.querySelector('li').remove();const b=document.createElement('button');b.setAttribute('aria-label','US PM, '+stamp+', Open.');document.body.append(b)},{stamp});
await stored('open');await mock.close();console.log('Passed: MV3 load, manual undo, calendar updates, live-room ownership, pay/turn ledger updates, reopening and month display.');
const cal=await ctx.newPage();await cal.goto('chrome-extension://'+id+'/calendar.html');await cal.locator('.day').first().waitFor();
const calendarInDesk=page.frameLocator('iframe[title="Shift fit calendar"]');
await calendarInDesk.locator('.day').first().waitFor();
assert.equal(await cal.locator('[data-date="2027-01-08"] [data-kind="neuro"]').innerText(),'N PM');
assert.equal(await cal.locator('#month').inputValue(),'all');
assert.equal(await cal.locator('#type').inputValue(),'all');
assert.equal(await calendarInDesk.locator('#month').inputValue(),'all');
assert.equal(await calendarInDesk.locator('#type').inputValue(),'all');
assert.deepEqual(await calendarInDesk.locator('#type option').allTextContents(),['All shift types','US AM','N PM','US PM']);
assert.deepEqual(await cal.locator('#type option').allTextContents(),['All shift types','US AM','N PM','US PM']);
assert.equal(await calendarInDesk.locator('.calendar-month').count(),Object.keys(p.goals).length);
const goalSuffix=(d,k)=>p.shiftGoals?.[d.slice(0,7)]?.[k]!=null?'/'+p.shiftGoals[d.slice(0,7)][k]:'';
const noShifts=cal.locator('[data-date="2027-01-01"]');assert.equal(await noShifts.locator('[data-kind]').count(),0);
assert.equal(await noShifts.locator('.day-select').getAttribute('aria-label'),'January 1');
await noShifts.click();assert.equal(await cal.locator('#detail p').count(),0);
for(const [date,note] of Object.entries(p.dateNotes||{}).filter(([,note])=>note.shortLabel&&!note.preferOff)){
 const fullDay=cal.locator('[data-date="'+date+'"]'),compactNote=calendarInDesk.locator('[data-date="'+date+'"] .note');
 assert.equal(await compactNote.innerText(),note.shortLabel);
 assert.equal(await compactNote.getAttribute('title'),note.label);
 assert.equal(await fullDay.locator('.note').innerText(),note.label);
 await fullDay.locator('.day-select').click();
 assert((await cal.locator('#detail').innerText()).includes(note.label));
}
for(const [d,reason] of [['2027-01-03','Sunday'],['2027-02-12','Recovery'],['2027-05-01','On call'],['2027-05-02','On call']]){
 const protectedDay=cal.locator('[data-date="'+d+'"]');
 assert.equal(await protectedDay.locator('.day-block-label').innerText(),reason);
 assert.equal(await protectedDay.locator('[data-kind]').count(),0,'A protected date does not invent shifts');
 assert.equal(await protectedDay.evaluate(el=>getComputedStyle(el).backgroundColor),'rgb(16, 19, 22)');
}
assert.equal(await cal.locator('[data-date="2027-02-13"] .day-block-label').count(),0,'The day after the last overnight ends is not blocked');
const calDate=p.rank.neuro.find(d=>p.slots.us[d]),calKey='us|'+calDate;
await cal.locator('#month').selectOption(calDate.slice(0,7));await cal.locator('#type').selectOption('neuro');
const cell=cal.locator('[data-date="'+calDate+'"]');await cell.locator('.day-select').click();assert.match(await cal.locator('#detail').innerText(),/N PM/);
assert.equal(await cell.evaluate(n=>n.classList.contains('day-owned')),false,'Clicking a date does not mark it owned');
await sw.evaluate(async(k)=>{const {board={}}=await chrome.storage.local.get('board');board[k]={status:'mine',at:Date.now()};await chrome.storage.local.set({board})},calKey);
const marker=cell.locator('.conflict-marker');await marker.waitFor();assert.equal(await marker.innerText(),'N PM blocked');
assert.match(await cal.locator('#detail').innerText(),/You already hold US PM that day/);
assert.equal(await marker.evaluate(n=>getComputedStyle(n).backgroundColor),'rgb(16, 19, 22)');
const monthSummary=cal.locator('.calendar-month .month-totals');
assert.equal(await monthSummary.locator('.month-pay').innerText(),'$'+p.slots.us[calDate].toLocaleString('en-US'));
assert.equal(await monthSummary.locator('.month-count').innerText(),'US PM 1'+goalSuffix(calDate,'us'));
assert.equal(await monthSummary.locator('.month-pay').evaluate(n=>getComputedStyle(n).color),'rgb(23, 101, 61)');
assert.match(await cell.locator('.day-select').getAttribute('aria-label'),/N PM Blocked/);
assert.equal(await cell.evaluate(n=>getComputedStyle(n).backgroundColor),'rgb(185, 217, 255)');
assert.equal(await cell.locator('.mine').innerText(),'Yours · US PM');
await cal.locator('#type').selectOption('all');
assert.equal(await cell.locator('.mine').innerText(),'US PM · Yours');
assert.equal(await cell.evaluate(n=>n.classList.contains('day-owned')),true);
await cal.locator('#type').selectOption('neuro');
await cal.setViewportSize({width:335,height:600});assert(await cal.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
await cal.locator('#month').selectOption('all');
const monthKeys=Object.keys(p.goals).sort(), monthPanels=cal.locator('#calendar .calendar-month');
assert.deepEqual(await monthPanels.evaluateAll(nodes=>nodes.map(n=>n.dataset.month)),monthKeys);
assert(await cal.locator('#prev').isDisabled());assert(await cal.locator('#next').isDisabled());
assert(await cal.evaluate(()=>document.documentElement.scrollWidth<=innerWidth&&document.documentElement.scrollHeight>innerHeight));
const laterDate=p.rank.neuro.find(d=>d.startsWith(monthKeys.at(-1))), laterCell=cal.locator('[data-date="'+laterDate+'"]');
await laterCell.locator('.day-select').click();
assert(await laterCell.evaluate(n=>n.closest('.calendar-month').contains(document.getElementById('detail'))));
await sw.evaluate(async(d)=>{const {board={}}=await chrome.storage.local.get('board');board['neuro|'+d]={status:'mine',at:Date.now()};await chrome.storage.local.set({board})},laterDate);
await laterCell.locator('.mine').waitFor();
assert.equal(await monthPanels.last().locator('.month-count').innerText(),'N PM 1'+goalSuffix(laterDate,'neuro'));
assert.equal(await cal.locator('#month').inputValue(),'all');assert.equal(await laterCell.locator('.day-select').getAttribute('aria-pressed'),'true');
assert(await cal.evaluate(()=>window.scrollY>0));
await cal.locator('#month').selectOption(calDate.slice(0,7));assert.equal(await monthPanels.count(),1);
assert.equal(await marker.innerText(),'N PM blocked');
console.log('Full-size calendar, category filter, navigation, detail, live PM conflict and narrow layout passed.');
const panel=cal.locator('#round-planner'),roundButton=cal.locator('#plan-toggle');
await cal.locator('#month').selectOption('all');
assert.equal(await cal.locator('[data-date="2027-01-04"] .note').count(),0);
assert.equal(await cal.locator('[data-date="2027-03-02"] .note').innerText(),'Possible soccer practice');
assert.equal(await cal.locator('[data-date="2027-01-21"] .note').innerText(),'Possible book club');
await cal.locator('#month').selectOption(calDate.slice(0,7));
await roundButton.click();assert(await panel.isVisible());
assert.match(await panel.locator('#turn-counts').innerText(),/N PM 0\/2 · 2 left/);
assert(await panel.locator('#turn-track').isHidden());
assert.equal(await cal.locator('#plan-rounds .plan-round').count(),3);
assert.equal(await cal.locator('#plan-rounds .plan-round[open]').count(),1);
await panel.locator('#plan-ranked summary').click();
await panel.locator('#plan-type').selectOption('neuro');
assert.equal(await panel.locator('#plan-rank-list li').count(),new Set([...p.rank.neuro,...(p.turnBackups.neuro||[])]).size);
await panel.locator('#plan-ranked summary').click();
await panel.locator('#plan-next').click();
await cal.waitForFunction(()=>document.getElementById('plan-round-count').textContent==='Local round 3');
await panel.locator('#plan-earlier').click();
await cal.waitForFunction(()=>document.getElementById('plan-round-count').textContent==='Local round 2');
const future=panel.locator('.plan-round').nth(1);
await future.locator(':scope > summary').click();
const suggestion=future.locator('.plan-pick[data-state="suggested"]').first();
await suggestion.waitFor();
const why=suggestion.locator('.pick-why');
assert(!(await why.locator('small').isVisible()));
await why.locator('summary').click();assert.match(await why.locator('small').innerText(),/still wanted/);
await why.locator('summary').click();
const chosenId=await suggestion.getAttribute('data-pick-id'),[pinKind,pinDate]=chosenId.split('|');
await suggestion.locator('.plan-date').click();
await cal.getByRole('button',{name:'Add '+({day:'US AM',neuro:'N PM',us:'US PM'})[pinKind]+' to round',exact:true}).click();
await panel.locator('#plan-pin-round').selectOption('3');
assert(await panel.locator('#plan-pin-save').isEnabled());
await panel.locator('#plan-pin-save').click();
const pinned=panel.locator('[data-state="pinned"][data-pick-id="'+chosenId+'"]');
await pinned.waitFor();
const beforePlannerTest=await sw.evaluate(async id=>{const {board}=await chrome.storage.local.get('board');await chrome.storage.local.set({board:{...board,[id]:{status:'taken',at:Date.now()}}});return board},chosenId);
await panel.locator('[data-state="pinnedBlocked"][data-pick-id="'+chosenId+'"]').waitFor();assert.equal(await pinned.count(),0);
await sw.evaluate(board=>chrome.storage.local.set({board}),beforePlannerTest);
await panel.locator('#plan-close').click();assert(await panel.isHidden());
await cal.setViewportSize({width:1100,height:660});
await roundButton.click();assert(await panel.evaluate(el=>getComputedStyle(el).position==='sticky'));
await panel.locator('#plan-close').click();
await cal.setViewportSize({width:335,height:600});
// Schedultary's actual navigation controls are view-only; a supplied test pick would be observable.
const schedJumpTab=await ctx.newPage();
const schedLabel='Neuro Evening, '+new Intl.DateTimeFormat('en-US',{weekday:'short',month:'short',day:'numeric',timeZone:'UTC'}).format(new Date(p.rank.neuro[0]+'T12:00Z')).replace(',','')+', number 1 on your list.';
await schedJumpTab.route('https://schedultary.com/drafts',route=>route.fulfill({contentType:'text/html',body:`<select><option>${p.draftName}</option></select><nav aria-label="Draft Sections"><button aria-pressed="false" onclick="this.setAttribute('aria-pressed','true');document.getElementById('pref').hidden=false">Preferred Shifts</button></nav><section id="pref" hidden><h3 id="${p.room}">Calendar</h3><div role="tablist" aria-label="Shift Type"><button role="tab" aria-selected="false" onclick="this.setAttribute('aria-selected','true');document.getElementById('dated').hidden=false">Neuro Evening</button></div><button id="dated" hidden aria-label="${schedLabel}" onclick="document.body.dataset.madePick='yes'">Date</button></section>`}));
await schedJumpTab.goto('https://schedultary.com/drafts');
const navResult=await cal.evaluate(date=>chrome.runtime.sendMessage({type:'sched-jump',kind:'neuro',date}),p.rank.neuro[0]);assert.ok(navResult?.ok,navResult?.message);
assert(await schedJumpTab.locator('#dated').evaluate(el=>el.hasAttribute('data-draft-desk-focused')&&document.activeElement===el));
assert.equal(await schedJumpTab.locator('body').getAttribute('data-made-pick'),null);
await schedJumpTab.close();
console.log('Round panel, backup ranks, pin persistence, taken-pin warning and non-submitting Schedultary jump passed.');
// Drive the real buttons/worker with synthetic CSV; no edits or requests to the real workbook.
await sw.evaluate(p=>{
 self.fixtureFetch=self.fetch;self.fixtureOwners={};
 self.fetch=(url,...args)=>{
 if(!String(url).includes('/gviz/tq?'))return self.fixtureFetch(url,...args);
 const gid=new URL(url).searchParams.get('gid'),rows=['Weekday,Month,Day,Moonlighter,Pay'];
 for(let i=0;i<130;i++){const d=new Date(Date.UTC(2027,0,1+i)),u=d.toUTCString();rows.push([u.slice(0,3),u.slice(8,11),d.getUTCDate(),self.fixtureOwners[gid+'|'+i]||'',500].join(','))}
 return Promise.resolve(new Response(rows.join('\n'),{headers:{'content-type':'text/csv'}}));
 };
 self.fixtureOwners[p.googleSheet.tabs.us+'|1']=p.ownerName;
},p);
await cal.locator('#source').selectOption('sheets');await roundButton.click();
await panel.getByRole('button',{name:'Start my turn',exact:true}).click();
await cal.waitForFunction(()=>document.getElementById('turn-phase').textContent==='Your turn is in progress');
assert(await panel.locator('#plan-next').isDisabled());
assert.match(await panel.locator('#turn-counts').innerText(),/US PM 0\/2/);
await sw.evaluate(p=>{self.fixtureOwners[p.googleSheet.tabs.neuro+'|4']=p.ownerName},p);
await panel.getByRole('button',{name:'Finish my turn',exact:true}).click();
await cal.waitForFunction(()=>document.getElementById('turn-phase').textContent==='Turn finished');
assert.match(await panel.locator('#turn-counts').innerText(),/N PM 1\/2 · 1 left/);
assert(await panel.locator('#plan-next').isHidden());
await panel.getByRole('button',{name:'Start my next turn',exact:true}).click();
await cal.waitForFunction(()=>document.getElementById('plan-round-count').textContent==='Local round 2');
assert.equal(await panel.locator('#turn-phase').innerText(),'Your turn is in progress');
assert.match(await panel.locator('#turn-counts').innerText(),/N PM 0\/2 · 2 left/);
await panel.getByRole('button',{name:'Finish my turn',exact:true}).click();
await cal.waitForFunction(()=>document.getElementById('turn-phase').textContent==='Turn finished');
await panel.locator('#plan-close').click();
await cal.locator('#source').selectOption('schedultary');
await sw.evaluate(async()=>{self.fetch=self.fixtureFetch;await chrome.storage.local.remove('sheetFeed')});
console.log('Sheets turn baseline, manual pick count, finish and next-round reset passed in Chrome.');
const room=await ctx.newPage();
await cal.bringToFront();
await room.route('https://schedultary.com/drafts',r=>r.fulfill({contentType:'text/html',body:`
 <select><option>${p.draftName}</option></select>
 <div id="status">Draft Paused</div><p>Confirmed Picks 0 Shifts</p>
 <nav aria-label="Draft Sections"><button onclick="pref.hidden=false;live.hidden=true">Preferred Shifts</button><button onclick="pref.hidden=true;live.hidden=false">Live Draft</button></nav>
 <section id="live"><h2 id="draft-clock">Other</h2><div id="round">Round 1 of 12 · Turn 2 of 10</div>
 Your draft slot: 5<div><h3 id="draft-feed">Picks</h3><ul>No picks yet.</ul></div></section>
 <section id="pref" hidden><h2 id="${p.room}">Choose Your Preferred Shifts</h2>
 <label><input type="checkbox" checked>Autodraft My List</label>
 <div role="tablist" aria-label="Shift Type">${['US PM','Neuro Evening','US Weekend'].map((k,i)=>`<button role="tab" onclick="dated.setAttribute('aria-label','${k}, Tue Jan 5, number 1 on your list.')">${k} 1 on List</button>`).join('')}</div>
 <button id="dated" onclick="document.body.dataset.picked='1'">5</button></section>`}));
await room.goto('https://schedultary.com/drafts');
const strip=cal.locator('.sched-strip');
await strip.getByText(/Paused · R1\/12 · Turn 2\/10 · Slot 5/).waitFor({timeout:8000}).catch(async e=>{
 console.log(await strip.innerText(),await sw.evaluate(async()=>(await chrome.storage.local.get('schedSession')).schedSession?.view));
 throw e;
});
await sw.evaluate(async()=>{
 const {board={}}=await chrome.storage.local.get('board');
 board['us|2027-01-05']={status:'unavailable',source:'pick feed',at:1};
 board['day|2027-01-05']={status:'unavailable',source:'calendar',at:2,verified:true};
 await chrome.storage.local.set({board});
});
await strip.getByText('Read all lists').click();
await strip.getByText('Site rankings · 3 last read').waitFor({timeout:5000});
assert.match(await strip.innerText(),/Autodraft ON/);
assert(await room.locator('#live').isVisible());
assert.equal(await room.locator('body').getAttribute('data-picked'),null);
assert.equal((await sw.evaluate(async()=> (await chrome.storage.local.get('board')).board?.['us|2027-01-05']?.status)),undefined);
assert.equal(await sw.evaluate(async()=> (await chrome.storage.local.get('board')).board['day|2027-01-05'].status),'unavailable');
await room.evaluate(()=>{
 document.querySelector('#status').textContent='Live';
 document.querySelector('#round').textContent='Round 3 of 12 · Turn 5 of 10';
 document.querySelector('#draft-clock').textContent='You';
 document.querySelector('ul').innerHTML='<li>You picked Neuro Evening, Tue Jan 5 · Round 3</li>';
 document.querySelector('p').textContent='Confirmed Picks 1 Shift';
});
await strip.getByText(/Your turn · R3/).waitFor({timeout:5000});
await roundButton.click();
assert.match(await panel.locator('#turn-counts').innerText(),/N PM 1\/2/);
assert(await panel.locator('#plan-next').isHidden());
assert(await strip.getByText('Read all lists').isHidden());
const missing=await cal.evaluate(()=>chrome.runtime.sendMessage({type:'sched-jump',kind:'us',date:'2027-01-05'}));
assert.equal(missing.ok,false);assert(await room.locator('#live').isVisible());
await room.evaluate(()=>document.querySelector('#live').insertAdjacentHTML('beforeend','<button id="find" aria-label="US PM, Tue Jan 5, Open." onclick="document.body.dataset.picked=1">5</button>'));
const found=await cal.evaluate(()=>chrome.runtime.sendMessage({type:'sched-jump',kind:'us',date:'2027-01-05'}));
assert.equal(found.ok,true);assert(await room.locator('#find[data-draft-desk-focused]').count());
assert.equal(await room.locator('body').getAttribute('data-picked'),null);
 // Simulate the full preference calendar and a later feed-only pick.
 await room.bringToFront();
 await room.evaluate(()=>{document.querySelector('#live').hidden=true;document.querySelector('#pref').hidden=false;
 document.querySelector('#dated').setAttribute('aria-label','US PM, Tue Jan 5, Open.');
 document.querySelector('#pref').insertAdjacentHTML('beforeend','<button aria-label="US PM, Wed Jan 6, number 1 on your list."></button><button aria-label="US Weekend, Sun Jan 3, Open."></button><button aria-label="Neuro Evening, Thu Jan 7, Taken."></button>')});
 const remainingTitle='#remaining summary strong';
 for(const view of [cal,page])await view.locator(remainingTitle).filter({hasText:'3 open · 1 fit · 1 ranked'}).waitFor({timeout:6000}).catch(async e=>{
 console.log(await view.locator('#remaining summary').innerText(),await view.locator('#remaining ul').textContent(),
 await sw.evaluate(async()=>{const {schedSession,board}=await chrome.storage.local.get(['schedSession','board']);return [schedSession.supply,board['neuro|2027-01-05'],board['us|2027-01-06']]}));
 throw e;
 });
 await cal.locator('#remaining summary').click();
 await cal.locator('#remaining button').filter({hasText:'All open'}).click();
 assert.match(await cal.locator('#remaining ul').innerText(),/Sunday/);
 await room.evaluate(()=>{document.querySelector('#live').hidden=false;document.querySelector('#pref').hidden=true;
 document.querySelector('ul').innerHTML='<li>Turn 7Another User took US PM, Wed Jan 6</li>'});
 await cal.locator(remainingTitle).filter({hasText:'2 open · 0 fit · 0 ranked'}).waitFor({timeout:6000});
 assert.equal(await cal.locator('#remaining li').count(),2);
 assert.equal(await room.locator('body').getAttribute('data-picked'),null);
 console.log('Pinned remaining counts, live claim removal, calendar and sidebar passed.');
 await room.bringToFront();
 await room.evaluate(()=>{
 document.querySelector('#live').hidden=true;
 document.querySelector('#status').textContent='Draft Complete · Published';
 document.body.insertAdjacentHTML('beforeend','<div id="results">Still Open (2) US PM, Wed Jan 6, US Weekend, Sun Jan 3. They go first come once results are out.</div>');
 });
 await cal.locator(remainingTitle).filter({hasText:'2 open · 1 fit'}).waitFor({timeout:6000});
 const [review]=await Promise.all([ctx.waitForEvent('page'),cal.locator('#remaining a').click()]);
 await review.locator('.cell b.fit').waitFor({timeout:6000});
 assert.equal(await review.locator('#months section').count(),6);
 await review.locator('nav .fit').click();
 assert.equal(await review.locator('button.cell').count(),1);
 await review.locator('button.cell').click();
 assert.match(await review.locator('dialog').innerText(),/US PM/);
 await review.keyboard.press('Escape');
 await room.bringToFront();
 await room.evaluate(()=>document.querySelector('#results').textContent='Still Open (0).');
 await review.locator('#metrics .fit strong').filter({hasText:'0 fits'}).waitFor({timeout:6000});
 assert.equal(await review.locator('button.cell').count(),0);
 await review.close();
 console.log('Published calendar, Sunday exclusion, detail dialog and live sellout passed.');
await room.close();
console.log('Paused list read, Autodraft, return to live, clock, feed and no-submit targeting passed.');
if(process.env.DRAFT_DESK_LIVE_SHEETS==='1'){
 await cal.locator('#source').selectOption('sheets');
 await cal.waitForFunction(()=>/checked|read failed/.test(document.querySelector('#sync-state').textContent),null,{timeout:24000});
 assert.match(await page.locator('#source-help').textContent(),/Checks about every 5 seconds/);
 const assertSticky=async view=>{
 const bar=view.locator('#sheet-status'),check=bar.getByRole('button',{name:'Check now'});
 await view.setViewportSize({width:335,height:600});
 await view.evaluate(()=>window.scrollTo(0,1000));
 await view.waitForFunction(()=>scrollY>100&&Math.abs(document.getElementById('sheet-status').getBoundingClientRect().top)<1);
 assert(await check.isVisible());
 assert.match(await bar.locator('#sync-state').innerText(),/^Last checked:/);
 assert(await bar.evaluate(el=>el.getBoundingClientRect().right<=innerWidth));
 await check.click();
 await check.waitFor();
 assert(await check.isEnabled());
 };
 await assertSticky(page);
 await page.evaluate(()=>window.scrollTo(0,0));
 await cal.locator('#month').selectOption('all');
 await assertSticky(cal);
 await cal.evaluate(()=>window.scrollTo(0,0));
 assert(await calendarInDesk.locator('#sheet-status').isHidden(),'The calendar iframe does not duplicate the sticky sidebar control');
 const {sheetFeed:f,board:other}=await sw.evaluate(()=>chrome.storage.local.get(['sheetFeed','board']));
 assert.ok(!f.problem,'Google Sheets read failed in Chrome');assert.ok(Object.keys(f.board).length>350);
 await cal.locator('#month').selectOption('2027-02');
 for(const d of ['2027-02-05','2027-02-12','2027-02-19','2027-02-26']){
 assert(await cal.locator('[data-date="'+d+'"]').evaluate(el=>el.classList.contains('day-blocked')));
 if(!f.board['day|'+d]||f.board['day|'+d].status==='unavailable')assert.equal(await cal.locator('[data-date="'+d+'"] [data-kind="day"]').count(),0);
 }
 await page.waitForFunction(()=>document.getElementById('ledger-help').textContent.startsWith('From the latest Sheets read.'));
 assert.equal(await ledger.locator('.ledger-month .row').count(),Object.values(f.board).filter(v=>v.status==='mine').length);
 await page.locator('#ledger-owner').selectOption('all');
 assert.equal(await ledger.locator('.ledger-month .row').count(),Object.values(f.board).filter(v=>v.status==='mine'||v.status==='taken').length);
 await page.locator('#ledger-kind').selectOption('us');
 assert.equal(await ledger.locator('.ledger-month .row').count(),Object.entries(f.board).filter(([id,v])=>id.startsWith('us|')&&(v.status==='mine'||v.status==='taken')).length);
 await page.locator('#ledger-kind').selectOption('all');
 await page.locator('#ledger-owner').selectOption('mine');
 assert.equal(other[calKey]?.status,'mine');assert.match(await cal.locator('#sync-state').innerText(),/^Last checked:/);
 const turn=await ctx.newPage();await turn.goto('chrome-extension://'+id+'/turn.html');
 await turn.locator('#picks .row').first().waitFor();
 assert.ok(await turn.locator('#picks .row').count()<=6);assert(await turn.locator('#apply').isDisabled());
 const firstRow=turn.locator('#picks .row').first();
 const pickTitle=await firstRow.getByRole('link').innerText();
 assert.match(pickTitle,/^(US AM|N PM|US PM) · [A-Z][a-z]{2}, [A-Z][a-z]{2} \d{1,2}$/);
 for(const name of ['US AM','N PM','US PM'])assert.equal(await turn.getByRole('spinbutton',{name,exact:true}).count(),1);
 assert.match(await firstRow.innerText(),/\$[\d,]+ · rank \d+$/);
 assert.doesNotMatch(await firstRow.innerText(),/!D\d+/);
 const include=firstRow.getByRole('checkbox',{name:'Include '+pickTitle});
 await include.uncheck();assert(!(await include.isChecked()));await include.check();
 assert.match(await turn.locator('#picks a').first().getAttribute('href'),/#gid=\d+&range=D\d+$/);
 const first=await turn.locator('#picks a').nth(0).getAttribute('href'),second=await turn.locator('#picks a').nth(1).getAttribute('href');
 const workbookOrigin='https://docs.google.com/spreadsheets/d/'+p.googleSheet.id+'/edit';
 const tabs=Object.entries(p.googleSheet.tabs).map(([kind,gid])=>({gid,tab:p.googleSheet.tabNames[kind]}));
 const accountUrl=workbookOrigin+'?authuser=1&gid=0',inWorkbook=url=>workbookOrigin+'?authuser=1&gid='+new URL(url).searchParams.get('gid')+new URL(url).hash;
 await ctx.route(workbookOrigin+'*',route=>route.fulfill({contentType:'text/html',body:`<title>Manual guide test</title><input id="t-name-box" readonly><div class="grid-container"><div class="native-scrollbar-x" style="overflow:auto;width:120px"><div style="width:500px;height:10px"></div></div></div><script>
 const tabs=${JSON.stringify(tabs)},grid=document.querySelector('.grid-container'),bar=grid.firstElementChild,nameBox=document.getElementById('t-name-box');
 function select(){
 // Reproduce the observed Sheets bug: a hash-only jump changes the cell, not the selected worksheet.
 const gid=new URL(location.href).searchParams.get('gid'),cell=new URLSearchParams(location.hash.slice(1)).get('range');
 grid.id=gid+'-grid-container';nameBox.value=cell||'A1';bar.scrollLeft=120;
 for(const tab of document.querySelectorAll('.docs-sheet-tab'))tab.classList.toggle('docs-sheet-active-tab',tab.dataset.gid===gid);
 }
 for(const item of tabs){
 const tab=document.createElement('div'),label=document.createElement('span');tab.className='docs-sheet-tab';tab.dataset.gid=item.gid;
 label.className='docs-sheet-tab-name';label.textContent=item.tab;tab.append(label);document.body.append(tab);
 tab.onclick=()=>{if(document.body.dataset.ignoreSwitch)return;const url=new URL(location.href);url.searchParams.set('gid',item.gid);url.hash='gid='+item.gid;history.replaceState(null,'',url);select()};
 }
 select();addEventListener('hashchange',select);
 </script>`}));
 const verifyJump=async(book,url)=>{
 const dest=new URL(url),gid=dest.searchParams.get('gid'),cell=new URLSearchParams(dest.hash.slice(1)).get('range');
 await book.waitForURL(inWorkbook(url));
 await book.waitForFunction(({gid,cell})=>document.querySelector('.grid-container')?.id===gid+'-grid-container'&&document.getElementById('t-name-box')?.value===cell,{gid,cell});
 assert.equal(await book.locator('.docs-sheet-active-tab .docs-sheet-tab-name').innerText(),tabs.find(t=>t.gid===Number(gid)).tab);
 };
 const workbook=await ctx.newPage();await workbook.goto(accountUrl);
 await workbook.evaluate(()=>document.body.dataset.sameDocument='yes');
 const probe=await ctx.newPage();await probe.setContent('<textarea id="clip-probe"></textarea>');
 const pasteName=async()=>{
 await probe.bringToFront();
 const field=probe.locator('#clip-probe');await field.fill('');await field.press('Control+v');
 assert(await field.inputValue()===(p.googleSheet.claimName||p.ownerName),'The cell jump copied the configured assignee');
 await field.fill('clipboard smoke sentinel');await field.selectText();await field.press('Control+c');
 };
 await turn.bringToFront();
 const tabsAtStart=ctx.pages().length;
 await turn.getByRole('button',{name:'Open first pick →'}).click();
 await verifyJump(workbook,first);
 await workbook.waitForFunction(()=>document.querySelector('.native-scrollbar-x').scrollLeft===0);
 assert.equal(await workbook.locator('body').getAttribute('data-same-document'),'yes');
 assert.equal(await workbook.locator('#t-name-box').inputValue(),new URLSearchParams(new URL(first).hash.slice(1)).get('range'));
 assert.equal(ctx.pages().length,tabsAtStart,'An already open editor is reused without a new tab');
 await pasteName();
 const guide=page.locator('#manual-guide');await guide.waitFor({state:'visible'});
 await page.bringToFront();
 await guide.getByRole('button',{name:'Next pick →'}).click();await workbook.waitForURL(inWorkbook(second));
 await pasteName();
 await page.waitForFunction(()=>document.querySelector('#manual-guide .guide-info').textContent.startsWith('2 / '));
 await page.bringToFront();
 await guide.getByRole('button',{name:'Previous pick'}).click();await workbook.waitForURL(inWorkbook(first));
 await page.setViewportSize({width:335,height:740});
 const tabsBefore=ctx.pages().length;
 await page.getByRole('button',{name:'Review my picks',exact:true}).click();
 const frame=page.frameLocator('#turn-frame');
 const inlineLinks=frame.locator('#picks a');
 await inlineLinks.nth(1).waitFor();
 assert.match(await inlineLinks.first().innerText(),/ · [A-Z][a-z]{2}, [A-Z][a-z]{2} \d{1,2}$/);
 assert.equal(await page.getByRole('button',{name:'Hide pick review'}).getAttribute('aria-expanded'),'true');
 assert.equal(await frame.locator('#write-setup').isVisible(),false);
 assert(await frame.locator('main').evaluate(el=>el.scrollWidth<=innerWidth));
 assert.equal(ctx.pages().length,tabsBefore,'Review opens inside the sidebar');
 assert.equal(await frame.getByRole('button',{name:/Copy assignee/}).count(),0);
 assert.equal(await guide.getByRole('button',{name:/^Copy/}).count(),0);
 const inlineFirst=await inlineLinks.nth(0).getAttribute('href'),inlineSecond=await inlineLinks.nth(1).getAttribute('href');
 const frag=new URLSearchParams(new URL(inlineFirst).hash.slice(1)),filled=Object.entries(f.board).find(([id,value])=>p.googleSheet.tabs[id.split('|')[0]]===Number(frag.get('gid'))&&value.row===Number(frag.get('range').slice(1)))?.[0];
 assert(filled,'Can identify the first proposed cell from its tab and row');
 const saved=await sw.evaluate(async key=>{
 const {sheetFeed}=await chrome.storage.local.get('sheetFeed');
 const board={...sheetFeed.board,[key]:{...sheetFeed.board[key],status:'mine',empty:false}};
 const until=Date.now()+30000;
 await chrome.storage.local.set({sheetFeed:{...sheetFeed,board,attemptedAt:until,checkedAt:until,changeAt:Date.now()}});
 return sheetFeed;
 },filled);
 // Simulate entering the name in an earlier pick; leave the sidebar's review open.
 await inlineLinks.nth(1).click();await workbook.waitForURL(inWorkbook(inlineSecond));
 await pasteName();
 await page.bringToFront();
 await page.waitForFunction(()=>document.querySelector('#manual-guide .guide-info').textContent.startsWith('2 / '));
 await guide.getByRole('button',{name:'Previous pick'}).click();await workbook.waitForURL(inWorkbook(inlineFirst));
 await page.waitForFunction(()=>document.querySelector('#manual-guide .guide-info').textContent.startsWith('1 / '));
 await guide.getByRole('button',{name:'Next pick →'}).click();await workbook.waitForURL(inWorkbook(inlineSecond));
 await sw.evaluate(sheetFeed=>chrome.storage.local.set({sheetFeed}),saved);
 assert.equal(ctx.pages().length,tabsBefore,'Direct link and guide moves reuse the same workbook tab');
 await page.getByRole('button',{name:'Hide pick review'}).click();
 assert(await page.locator('#turn-frame').isHidden());
 assert(await guide.isVisible(),'Guided navigation stays available after closing review');
 const reviewTabCount=ctx.pages().length;
 await cal.getByRole('button',{name:'Review my picks',exact:true}).click();
 const fullReview=cal.frameLocator('#turn-frame');
 await fullReview.locator('#picks a').first().waitFor();
 const fullStart=await fullReview.locator('#picks a').first().getAttribute('href');
 await fullReview.getByRole('button',{name:'Open first pick →'}).click();
 await verifyJump(workbook,fullStart);
 const calGuide=cal.locator('#manual-guide');
 await cal.waitForFunction(()=>document.querySelector('#manual-guide .guide-info').textContent.startsWith('1 / '));
 const fullNext=await fullReview.locator('#picks a').nth(1).getAttribute('href');
 await calGuide.getByRole('button',{name:'Next pick →'}).click();
 await verifyJump(workbook,fullNext);
 await cal.getByRole('button',{name:'Hide pick review'}).click();
 assert(await cal.locator('#turn-frame').isHidden());
 assert.equal(ctx.pages().length,reviewTabCount,'Full-size calendar review never opens another tab');
 await calendarInDesk.getByRole('button',{name:'Review my picks',exact:true}).click();
 await page.locator('#turn-frame').waitFor({state:'visible'});
 assert.equal(ctx.pages().length,reviewTabCount,'Embedded calendar review opens in the sidebar');
 await page.getByRole('button',{name:'Hide pick review'}).click();
 await workbook.close();
 // With no remembered guide tab, the active workbook is the browser tab beside the sidebar.
 const activeBook=await ctx.newPage();await activeBook.goto(accountUrl);
 await page.getByRole('button',{name:'Review my picks',exact:true}).click();
 await frame.getByRole('button',{name:'Refresh my picks'}).click();
 await inlineLinks.first().waitFor();
 const activeTarget=await inlineLinks.first().getAttribute('href'),activeCount=ctx.pages().length;
 await activeBook.bringToFront();
 await frame.getByRole('button',{name:'Open first pick →'}).evaluate(button=>button.click());
 await activeBook.waitForURL(inWorkbook(activeTarget));
 assert.equal(ctx.pages().length,activeCount,'Starting in the sidebar reuses the active workbook');
 // Verified shifts on the same calendar date jump to distinct cells without changing the guide.
 const pair=Object.keys(f.board).find(key=>{
 const [kind,date]=key.split('|'),entries=['us','neuro'].map(k=>f.board[k+'|'+date]);
 return kind==='us'&&entries.every(e=>e?.pay>0&&e.status!=='unavailable');
 });
 assert(pair,'The workbook has a day with both evening shifts');
 const jumpDate=pair.split('|')[1],jumpCell=cal.locator('[data-date="'+jumpDate+'"]');
 await cal.locator('#month').selectOption(jumpDate.slice(0,7));
 await cal.locator('#type').selectOption('all');
 await jumpCell.locator('.day-select').click();
 const detail=await cal.locator('#detail').innerText();
 assert.match(detail,/US PM/);
 const queueBefore=await sw.evaluate(()=>chrome.storage.local.get('manualPickGuide'));
 for(const kind of ['us','neuro']){
 const gid=p.googleSheet.tabs[kind],link=jumpCell.locator('.shift-link[data-kind="'+kind+'"]'),expected=workbookOrigin+'?gid='+gid+'#gid='+gid+'&range=D'+f.board[kind+'|'+jumpDate].row;
 await cal.bringToFront();
 assert.equal(await link.getAttribute('href'),expected);
 await link.hover();assert.equal(await link.evaluate(n=>getComputedStyle(n).outlineStyle),'solid');
 if(kind==='neuro')await link.press('Enter');else await link.click();
 await verifyJump(activeBook,expected);
 await pasteName();
 assert.equal(await cal.locator('#detail').innerText(),detail,'Opening a shift leaves the date details in place');
 }
 assert.deepEqual(await sw.evaluate(()=>chrome.storage.local.get('manualPickGuide')),queueBefore);
 const destinations={};
 await cal.locator('#month').selectOption('2027-05');
 const callDay=cal.locator('[data-date="2027-05-01"]'),realBlocked=callDay.locator('a.blocked.shift-link').first();
 assert.equal(await callDay.locator('.day-block-label').innerText(),'On call');
 const blockedLink=await realBlocked.getAttribute('href');
 await realBlocked.click();await verifyJump(activeBook,blockedLink);
 for(const [kind,gid] of Object.entries(p.googleSheet.tabs)){
 const pick=Object.entries(f.board).find(([key,v])=>key.startsWith(kind+'|')&&v.pay>0&&v.status!=='unavailable');
 destinations[kind]={date:pick[0].split('|')[1],url:workbookOrigin+'?gid='+gid+'#gid='+gid+'&range=D'+pick[1].row};
 }
 // Exercise all six directed cross-tab jumps and a repeated cell. Simulate a refused tab click once.
 const go=async kind=>{
 const {date,url}=destinations[kind];
 const result=await cal.evaluate(args=>chrome.runtime.sendMessage(args),{type:'sheet-jump',kind,date});
 assert.ok(result?.ok,result?.message);
 await verifyJump(activeBook,url);
 };
 for(const kind of ['day','us','neuro','day','neuro','us','day','day'])await go(kind);
 await activeBook.evaluate(()=>{document.body.dataset.ignoreSwitch='yes'});
 await go('neuro');
 assert.equal(await activeBook.locator('body').getAttribute('data-ignore-switch'),null,'Fallback navigates the same tab with the correct query gid');
 const compact=page.frameLocator('iframe[title="Shift fit calendar"]');
 await compact.locator('#month').selectOption(jumpDate.slice(0,7));
 await compact.locator('#type').selectOption('all');
 const compactShift=compact.locator('[data-date="'+jumpDate+'"] .shift-link[data-kind="us"]');
 const compactTarget=await compactShift.getAttribute('href');
 await page.bringToFront();
 await compactShift.click();await activeBook.waitForURL(inWorkbook(compactTarget));
 await pasteName();
 await page.locator('#ledger-owner').selectOption('all');
 const ledgerLink=ledger.locator('.ledger-month .row a').first();
 const ledgerTarget=await ledgerLink.getAttribute('href');
 await page.bringToFront();
 await ledgerLink.click();await activeBook.waitForURL(inWorkbook(ledgerTarget));
 await pasteName();
 assert.equal(ctx.pages().length,activeCount,'Both calendar views reuse the workbook tab');
 await activeBook.close();
 await probe.close();
 console.log('Sidebar review and calendar cell navigation passed: automatic clipboard copy, hover, keyboard, exact ranges, tab reuse, and unchanged queue.');
 await turn.close();await cal.bringToFront();
 const initialStatus=await cal.locator('#sync-state').innerText();await cal.waitForFunction(first=>document.querySelector('#sync-state').textContent!==first,initialStatus,{timeout:25000});assert.match(await cal.locator('#sync-state').innerText(),/^Last checked:/);
 await cal.locator('#source').selectOption('schedultary');
 await cal.locator('#month').selectOption(calDate.slice(0,7));await cal.locator('#type').selectOption('neuro');
 await marker.waitFor();assert.equal(await marker.innerText(),'N PM blocked');
 assert.equal(await cal.locator('.shift-link[href*="docs.google.com"]').count(),0);
 assert(await cal.locator('.shift-link[href="https://schedultary.com/drafts"]').count()>0);
 assert(await cal.locator('#sheet-status').isHidden(),'Check now only appears in Sheets mode');
 console.log('Real workbook read in Chrome through the read-only feed, automatic recheck and separate mode verified.');
}
}finally{await ctx.close()}})().catch(e=>{console.error(e);process.exitCode=1});
