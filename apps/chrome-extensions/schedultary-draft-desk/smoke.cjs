// Run against a provisioned unpacked folder in an isolated, disposable browser profile.
const {chromium}=require(process.env.PLAYWRIGHT_CORE || 'playwright-core'),assert=require('node:assert/strict');
(async()=>{const folder=process.argv[2];if(!folder)throw Error('Pass unpacked folder');const ctx=await chromium.launchPersistentContext('',{channel:'chromium',headless:true,args:['--disable-extensions-except='+folder,'--load-extension='+folder]});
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
await mock.locator('li').evaluate((n,stamp)=>n.textContent='Example Resident picked US PM, '+stamp+' · Round 2',stamp);
await stored('taken');await page.waitForFunction(()=>document.querySelector('#best').innerText.includes('US PM · 0/2'));
assert.equal(await page.locator('#supply .supply').count(),Object.keys(p.goals).length);
await mock.evaluate(({stamp})=>{document.querySelector('li').remove();const b=document.createElement('button');b.setAttribute('aria-label','US PM, '+stamp+', Open.');document.body.append(b)},{stamp});
await stored('open');await mock.close();console.log('Passed: MV3 load, manual undo, calendar updates, live-room ownership, pay/turn ledger updates, reopening and month display.');
const cal=await ctx.newPage();await cal.goto('chrome-extension://'+id+'/calendar.html');await cal.locator('.day').first().waitFor();
assert.equal(await cal.locator('#type').inputValue(),'all');
const noShifts=cal.locator('[data-date="2027-01-01"]');assert.equal(await noShifts.locator('[data-kind]').count(),0);
assert.equal(await noShifts.getAttribute('aria-label'),'January 1');
await noShifts.click();assert.equal(await cal.locator('#detail p').count(),0);
const calDate=p.rank.neuro.find(d=>p.slots.us[d]),calKey='us|'+calDate;
await cal.locator('#month').selectOption(calDate.slice(0,7));await cal.locator('#type').selectOption('neuro');
const cell=cal.locator('[data-date="'+calDate+'"]');await cell.click();assert.match(await cal.locator('#detail').innerText(),/Neuro Evening/);
assert.equal(await cell.evaluate(n=>n.classList.contains('day-owned')),false,'Clicking a date does not mark it owned');
await sw.evaluate(async(k)=>{const {board={}}=await chrome.storage.local.get('board');board[k]={status:'mine',at:Date.now()};await chrome.storage.local.set({board})},calKey);
const marker=cell.locator('.conflict-marker');await marker.waitFor();assert.equal(await marker.innerText(),'Neuro blocked');
assert.match(await cal.locator('#detail').innerText(),/You already hold US PM that day/);
assert.equal(await marker.evaluate(n=>getComputedStyle(n).backgroundColor),'rgb(16, 19, 22)');
assert.match(await cell.getAttribute('aria-label'),/Neuro Evening Blocked/);
assert.equal(await cell.evaluate(n=>getComputedStyle(n).backgroundColor),'rgb(185, 217, 255)');
assert.equal(await cell.locator('.mine').innerText(),'Yours · US PM');
await cal.locator('#type').selectOption('all');
assert.equal(await cell.locator('.mine').innerText(),'US PM · Yours');
assert.equal(await cell.evaluate(n=>n.classList.contains('day-owned')),true);
await cal.locator('#type').selectOption('neuro');
await cal.setViewportSize({width:335,height:600});assert(await cal.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
console.log('Full-size calendar, category filter, navigation, detail, live PM conflict and narrow layout passed.');
if(process.env.DRAFT_DESK_LIVE_SHEETS==='1'){
 await cal.locator('#source').selectOption('sheets');
 await cal.waitForFunction(()=>/checked|read failed/.test(document.querySelector('#sync-state').textContent),null,{timeout:24000});
 const {sheetFeed:f,board:other}=await sw.evaluate(()=>chrome.storage.local.get(['sheetFeed','board']));
 assert.ok(!f.problem,'Google Sheets read failed in Chrome');assert.ok(Object.keys(f.board).length>350);
 assert.equal(other[calKey]?.status,'mine');assert.match(await cal.locator('#sync-state').innerText(),/Google Sheets · checked/);
 const turn=await ctx.newPage();await turn.goto('chrome-extension://'+id+'/turn.html');
 await turn.locator('#picks .row').first().waitFor();
 assert.ok(await turn.locator('#picks .row').count()<=6);assert(await turn.locator('#apply').isDisabled());
 assert.match(await turn.locator('#picks a').first().getAttribute('href'),/#gid=\d+&range=D\d+$/);
 await turn.close();await cal.bringToFront();
 const initialStatus=await cal.locator('#sync-state').innerText();await cal.waitForFunction(first=>document.querySelector('#sync-state').textContent!==first,initialStatus,{timeout:25000});assert.match(await cal.locator('#sync-state').innerText(),/Google Sheets · checked/);
 await cal.locator('#source').selectOption('schedultary');await marker.waitFor();assert.equal(await marker.innerText(),'Neuro blocked');
 console.log('Real workbook read in Chrome through the read-only feed, automatic recheck and separate mode verified.');
}
}finally{await ctx.close()}})().catch(e=>{console.error(e);process.exitCode=1});
