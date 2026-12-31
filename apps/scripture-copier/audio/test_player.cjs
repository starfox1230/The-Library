// Run with NODE_PATH pointing to Playwright and an HTTP range server at the app root.
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const base = process.env.CFM_BASE || 'http://127.0.0.1:8879/';
const edge = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
(async () => {
  const browser = await chromium.launch({executablePath: fs.existsSync(edge) ? edge : undefined});
  try {
    for (const width of [375, 1200]) {
      const page = await browser.newPage({viewport:{width,height:844}, isMobile:width < 500, hasTouch:width < 500});
      const errors = [];
      page.setDefaultTimeout(15000);
      page.on('pageerror', error => errors.push(error.message));
      const catalog = await (await page.request.get(base + 'audio/2027/catalog.json')).json();
      const weeks = Object.keys(catalog).filter(key => /^\d+$/.test(key)).map(Number);
      const latest = catalog[Math.max(...weeks)];
      if (!latest) throw new Error('No recordings available for the playback test');
      const tracks = await (await page.request.get(base + 'audio/2027/' + latest)).json();
      const [first, second] = Object.keys(tracks);
      const [year, month, day] = first.split('-').map(Number);
      await page.clock.setFixedTime(new Date(year, month - 1, day, 12));
      await page.goto(base + 'cfm-2026.html?check=audio');
      await page.waitForURL('**/cfm-2027.html?check=audio');
      await page.goto(base + 'cfm-2026.html?autostart=1&gpt=legacy');
      await page.waitForURL(base + 'cfm-2027.html');
      await page.waitForSelector('#manual-links a');
      assert.equal(await page.locator('#nfc-autostart-overlay').count(), 0);
      const media = page.locator('#audio-player');
      const playing = () => page.waitForFunction(() => {
        const a = document.querySelector('audio');
        return !a.paused && a.readyState >= 2 && a.currentTime > .1;
      });
      const time = () => media.evaluate(a => a.currentTime);
      await page.click('#audio-open');
      await playing();
      assert((await media.evaluate(a => a.src)).includes(first + '-KJV'));
      assert.equal(await page.locator('#play-quiz').innerText(), '✦ Quiz');
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),true);
      if (process.env.CFM_SCREENSHOT_DIR) await page.screenshot({path:process.env.CFM_SCREENSHOT_DIR+'/player-'+width+'.png'});
      await page.keyboard.press('Space');
      assert(await media.evaluate(a => a.paused));
      const initial = await time();
      await page.keyboard.press('ArrowRight');
      assert(Math.abs(await time()-initial-10)<.5);
      await page.keyboard.press('ArrowLeft');
      assert(Math.abs(await time()-initial)<.5);
      await page.selectOption('#audio-speed','2');
      await page.click('#audio-skip');
      const boundary = await time();
      assert(Math.abs(boundary - tracks[first].readingStart) < .5);
      await page.uncheck('#audio-recap');
      await page.click('#audio-back');
      assert(Math.abs(await time()-boundary)<.5);
      await page.click('#audio-play');
      await playing();
      assert.equal(await media.evaluate(a=>a.playbackRate),2);
      await page.click('#kids-open');
      assert(await media.evaluate(a=>a.paused));
      const pausedAt = await time();
      await page.keyboard.press('ArrowRight');
      await page.keyboard.press('Space');
      assert.equal(await page.locator('#kids-page [aria-current]').getAttribute('data-index'), '2');
      assert(await media.evaluate(a=>a.paused));
      assert(Math.abs(await time()-pausedAt)<.1);
      await page.click('#kids-close');
      await page.click('#audio-play');
      await playing();
      await page.click('#audio-family');
      await playing();
      assert.match(await media.evaluate(a=>a.src), /family.mp3/);
      assert(await page.locator('#audio-recap-label').isHidden());
      await page.click('#audio-notes summary');
      assert.equal(await page.textContent('#audio-transcript'), tracks[first].family);
      await page.click('#play-quiz');
      assert(await media.evaluate(a=>a.paused));
      await page.click('.cfm-quiz__close');
      if (second) {
        await page.click('#next-btn');
        assert(await media.evaluate(a=>a.paused && !a.hasAttribute('src')));
        await page.click('#audio-open');
        await playing();
        assert((await media.evaluate(a=>a.src)).includes(second + '-family'));
      }
      await page.reload();
      await page.click('#audio-open');
      await playing();
      assert.equal(await page.inputValue('#audio-speed'), '2');
      assert.match(await media.evaluate(a=>a.src), /family.mp3/);
      await page.click('#audio-reading');
      await playing();
      assert(!(await page.isChecked('#audio-recap')));
      assert(await time() >= boundary-.3);
      await page.click('#dropdown-btn');
      await page.click('#preferences-btn');
      await page.click('[data-version="NRSVUE"]');
      await page.waitForFunction(()=>document.querySelector('audio').src.includes('NRSVUE'));
      await page.click('#audio-play');
      await playing();
      assert(await time() >= boundary-.3);
      await page.click('#mode-week');
      assert(await media.evaluate(a=>a.paused));
      assert(await page.locator('#daily-audio').isHidden());
      if (catalog.expiredThrough) {
        await page.locator('#date-input').fill(catalog.expiredThrough);
        await page.locator('#date-input').dispatchEvent('change');
        await page.getByRole('button', {name:'Audio expired'}).waitFor();
        assert(await page.isDisabled('#audio-open'));
        assert(await page.isVisible('#play-quiz'));
      }
      await page.goto(base+'cfm-2026.html?archive=1');
      await page.waitForSelector('#manual-links a');
      assert.match(await page.title(),/2026/);
      assert.deepEqual(errors,[]);
      console.log('Passed audio controls, preferences, quiz and redirects at',width);
      await page.close();
    }
  } finally { await browser.close(); }
})().catch(e=>{console.error(e); process.exitCode=1});
