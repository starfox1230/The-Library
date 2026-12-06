/* Run with Playwright on NODE_PATH. Pass an output directory to keep visual previews. */
const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const path = require("node:path");
const fs = require("node:fs");
const { pathToFileURL } = require("node:url");

(async () => {
  const browser = await chromium.launch({ channel: "msedge", headless: true });
  try {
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

