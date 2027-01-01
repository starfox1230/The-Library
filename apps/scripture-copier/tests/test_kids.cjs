// Serve apps/scripture-copier at CFM_BASE and run with Playwright on NODE_PATH.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {chromium} = require('playwright');
const base = process.env.CFM_BASE || 'http://127.0.0.1:8879/';
const edge = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';

(async () => {
  const browser = await chromium.launch({executablePath: fs.existsSync(edge) ? edge : undefined});
  try {
    const page = await browser.newPage({viewport:{width:844, height:390}, isMobile:true, hasTouch:true});
    page.setDefaultTimeout(5000);
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await page.clock.setFixedTime(new Date(2026,11,31,12));
    await page.addInitScript(() => {
      window.pad = {mapping:'standard', buttons:Array.from({length:16}, () => ({pressed:false}))};
      Object.defineProperty(navigator, 'getGamepads', {value:() => [window.pad]});
    });
    await page.goto(base + 'cfm-2027.html');
    await page.waitForSelector('#kids-open');
    const original = await page.inputValue('#content-text');
    const words = original.split('\n').slice(2).map(line => line.replace(/^\d+\. /, '')).join(' ').trim().split(/\s+/);
    const active = page.locator('#kids-page [aria-current]');
    const index = async () => Number(await active.getAttribute('data-index'));
    await page.tap('#toggle-btn');
    await page.tap('#kids-open');
    assert.equal(await active.innerText(), words[0]);
    assert.equal(await page.locator('.kids-reader progress').evaluate(p => p.max), words.length);
    await page.touchscreen.tap(3, 200);
    assert.equal(await index(), 0);
    await page.touchscreen.tap(840, 200);
    assert.equal(await index(), 1);
    await page.touchscreen.tap(200, 200);
    assert.equal(await index(), 0);
    await page.keyboard.press('ArrowRight');
    await page.keyboard.press('Space');
    await page.keyboard.press('ArrowLeft');
    assert.equal(await index(), 1);
    await page.evaluate(() => window.pad.buttons[15].pressed = true);
    await page.waitForSelector('[aria-current][data-index="2"]');
    await page.waitForTimeout(120);
    assert.equal(await index(), 2);
    await page.evaluate(() => window.pad.buttons[15].pressed = false);
    // Hold a non-adjacent word and check the highlight before lifting the finger.
    const touch = await page.context().newCDPSession(page);
    const hold = async i => {
      const box = await page.locator(`#kids-page [data-index="${i}"]`).boundingBox();
      const point = {x:box.x + box.width / 2, y:box.y + box.height / 2};
      await touch.send('Input.dispatchTouchEvent', {type:'touchStart', touchPoints:[point]});
    };
    await page.keyboard.press('ArrowRight');
    await hold(1);
    try {
      assert.equal(await index(), 3);
      await page.waitForSelector('[aria-current][data-index="1"]', {timeout:1500});
    } finally {
      await touch.send('Input.dispatchTouchEvent', {type:'touchEnd', touchPoints:[]});
    }
    assert.equal(await index(), 1);
    await hold(3);
    await touch.send('Input.dispatchTouchEvent', {type:'touchCancel', touchPoints:[]});
    await page.waitForTimeout(550);
    assert.equal(await index(), 1);
    await page.touchscreen.tap(3, 200);
    assert.equal(await index(), 0);
    await page.locator('#kids-page [data-index="3"]').hover();
    await page.mouse.down();
    await page.waitForSelector('[aria-current][data-index="3"]', {timeout:1500});
    await page.mouse.up();
    assert.equal(await index(), 3);
    await page.tap('#kids-full');
    await page.waitForFunction(() => document.fullscreenElement);
    await page.tap('#kids-close');
    await page.waitForFunction(() => !document.fullscreenElement);
    await page.tap('#kids-open');
    assert.equal(await index(), 3);

    for (const [width, height] of [[390,844], [667,285], [1920,1080]]) {
      await page.setViewportSize({width,height});
      await page.tap('#kids-larger');
      assert.equal(await index(), 3);
      await page.selectOption('#kids-jump', '0');
      const read = await page.evaluate(() => {
        const stage = document.getElementById('kids-stage');
        const bounds = stage.getBoundingClientRect();
        const text = [];
        const total = document.querySelector('.kids-reader progress').max;
        for (let i = 0; i < total; i++) {
          const word = stage.querySelector('[aria-current]');
          const rect = word.getBoundingClientRect();
          if (+word.dataset.index !== i || rect.left < bounds.left - 1 || rect.right > bounds.right + 1 ||
              rect.top < bounds.top - 1 || rect.bottom > bounds.bottom + 1) {
            throw new Error('Missing or clipped word ' + i + ' at ' + innerWidth + 'px');
          }
          text.push(word.textContent);
          stage.dispatchEvent(new KeyboardEvent('keydown', {key:'ArrowRight',bubbles:true,cancelable:true}));
        }
        return text;
      });
      assert.deepEqual(read, words);
      assert.equal(await page.innerText('#kids-page'), 'Well done!');
      await page.tap('#kids-back');
      assert.equal(await index(), words.length - 1);
      await page.tap('#kids-next');
      await page.tap('#kids-next');
      await page.keyboard.press('ArrowRight');
      await page.keyboard.press('ArrowRight');
      await page.keyboard.press('ArrowRight');
    }
    await page.keyboard.press('Escape');
    await page.tap('#mode-week');
    assert(await page.isHidden('#kids-open'));
    await page.tap('#mode-manual');
    assert(await page.isHidden('#kids-open'));
    await page.tap('#mode-day');
    await page.tap('#dropdown-btn');
    await page.tap('#preferences-btn');
    await page.tap('[data-version="NRSVUE"]');
    await page.tap('#kids-open');
    assert.equal(await index(), 0);
    await page.selectOption('#kids-jump', {label:'Luke 1:22'});
    assert.equal(await active.innerText(), 'When');
    await page.tap('#kids-close');
    await page.tap('#next-btn');
    await page.tap('#kids-open');
    assert.equal(await page.innerText('.kids-reference span'), 'Luke 1:36');
    await page.goto(base + 'cfm-2026.html?archive=1');
    await page.locator('#date-input').fill('2026-01-02');
    await page.waitForSelector('#kids-open', {state:'hidden'});
    await page.locator('#date-input').fill('2026-01-05');
    await page.tap('#kids-open');
    assert.equal(await page.innerText('.kids-reference span'), 'Moses 1:1');
    assert.deepEqual(errors, []);
    console.log('Passed kids’ reading controls, full passage, sizing, resume, version and archive checks.');
  } finally { await browser.close(); }
})().catch(e => { console.error(e); process.exitCode = 1; });
