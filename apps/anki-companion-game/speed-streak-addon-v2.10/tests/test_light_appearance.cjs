/* Run with Playwright on NODE_PATH. Pass an output directory to keep visual previews. */
const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const path = require("node:path");
const fs = require("node:fs");
const { pathToFileURL } = require("node:url");

(async () => {
  const browser = await chromium.launch({ channel: "msedge", headless: true });
  try {
    // The native handle follows the production CSS, without the demo's inset override.
    const pane = await browser.newPage({ viewport: { width: 358, height: 780 } });
    await pane.setContent('<style>body{margin:0;height:100vh;position:relative}</style><body></body>');
    await pane.evaluate(() => { window.pycmd = () => {}; });
    await pane.addStyleTag({ path: path.join(__dirname, "../web/overlay.css") });
    await pane.addScriptTag({ path: path.join(__dirname, "../web/overlay.js") });
    for (const theme of ["light", "midnight", "cardmatch"]) {
      await pane.evaluate(appearanceMode => window.SpeedStreak.receiveState({
        enabled:true, visualsEnabled:true, appearanceMode, displayMode:"inline",
        visualMode:"number_only", streak:12, phase:"question", eventNonce:1,
      }), theme);
      const box = await pane.locator("#speed-streak-sidebar").boundingBox();
      const tab = await pane.locator("#acgCollapseTab").boundingBox();
      assert.equal(box.x, 12);
      assert.equal(358 - box.x - box.width, 12);
      assert.ok(tab.y >= 780 - 134 && tab.y + tab.height <= 780 - 87);
    }
    await pane.close();
    const page = await browser.newPage({ viewport: { width: 420, height: 780 } });
    const errors = [];
    page.on("pageerror", error => errors.push(String(error)));
    await page.goto(pathToFileURL(path.join(__dirname, "prism_gate_harness.html")).href);
    const sidebar = page.locator("#speed-streak-sidebar");
    await page.addStyleTag({content: ".demo{display:none} #speed-streak-sidebar{position:fixed;inset:0;width:312px;height:750px}"});
    const output = process.argv[2];
    if (output) fs.mkdirSync(output, {recursive:true});
    for (const [mode, readout] of [
      ["sphere","acgStreak"], ["singularity","acgSingularityStreak"],
      ["crystal_reactor","acgCrystalStreak"], ["prism_gate","acgPrismStreak"],
      ["lightweight_rows","acgRowsStreakValue"], ["number_only","acgStreak"],
    ]) {
      await page.evaluate(mode => updateDemoState({
        lightPreview:true, appearanceMode:"midnight", visualMode:mode,
        phase:"question", phaseStartEpochMs:Date.now(), phaseLimitMs:12000, phaseBaseLimitMs:12000,
        timerDisplayRemainingMs:12000,timerDisplayNowEpochMs:Date.now(),showSidePanelTimer:true,
        streak:31,satelliteColors:Array.from({length:31},(_,i)=>["blue","green","yellow","red"][i%4]),
        lastEventType:"good",eventNonce:demoState.eventNonce+1,
      }), mode);
      await page.waitForTimeout(400);
      assert.equal(await sidebar.getAttribute("data-theme"), "light");
      assert.equal(await page.locator("#"+readout).isVisible(), true, mode);
      if (output) await sidebar.screenshot({path:path.join(output,mode+".png")});
      await page.evaluate(()=>demoEvent("timeout"));
      await page.waitForFunction(id => document.getElementById(id).textContent === "0", readout, {timeout:6000});
    }
    await page.evaluate(()=>updateDemoState({lightPreview:false}));
    assert.equal(await sidebar.getAttribute("data-theme"),"midnight");
    await page.evaluate(()=>updateDemoState({appearanceMode:"light",paused:true}));
    assert.equal(await sidebar.getAttribute("data-theme"),"light");
    assert.deepEqual(errors,[]);
    console.log("All six visuals, timeout, preview restore and saved Light selection passed.");
  } finally {
    await browser.close();
  }
})().catch(error => {console.error(error); process.exitCode=1;});
