// Run with Playwright on NODE_PATH. Pass an extracted web directory to measure an older build.
const { chromium } = require("playwright");
const path = require("node:path");
const assert = require("node:assert/strict");

(async () => {
  const browser = await chromium.launch({ channel: "msedge", headless: true });
  try {
    const page = await browser.newPage({ viewport: { width: 320, height: 760 } });
    const web = process.argv[2] || path.join(__dirname, "../web");
    const errors = [];
    page.on("pageerror", error => errors.push(String(error)));
    await page.setContent("<body></body>");
    await page.evaluate(() => { window.pycmd = () => {}; });
    await page.addStyleTag({ path: path.join(web, "overlay.css") });
    await page.addScriptTag({ path: path.join(web, "overlay.js") });
    const update = async (streak, sphereMode, renderMode, visualMode = "sphere") => page.evaluate(args => {
      const { streak, sphereMode, renderMode, visualMode } = args;
      const satelliteColors = Array.from({ length: streak }, (_, i) => ["green","red","blue","yellow"][Math.floor(i / 50) % 4]);
      window.SpeedStreak.receiveState({
        enabled:true, visualsEnabled:true, displayMode:"compatibility", visualMode, sphereMode, renderMode,
        streak, satelliteColors, orbitAnimationEnabled:true, phase:"question", eventNonce:1,
        scoreboardLayout:"off", audioEnabled:false, hapticsEnabled:false,
      });
      const scene = document.querySelector("#acgScene");
      const rings = [...document.querySelectorAll(".acg-milestone-ring")];
      const readout = document.querySelector("#acgStreak");
      return {
        count: readout.textContent, history: satelliteColors.length,
        layers: document.querySelectorAll("#acgRings *, #acgSatellites *").length,
        rings: rings.length, size: scene.style.getPropertyValue("--scene-size"),
        newest: rings.at(-1)?.style.getPropertyValue("--milestone-gradient"),
      };
    }, { streak, sphereMode, renderMode, visualMode });
    for (const mode of ["fusion", "classic"]) {
      for (const renderer of ["webgl", "low_resource"]) {
        let last;
        for (const n of [999, 1000, 1599, 1600, 1601, 1599, 5000]) {
          const result = await update(n, mode, renderer);
          assert.equal(result.count, String(n));
          assert.equal(result.history, n);
          if (n === 1600) console.log(mode, renderer, result.layers, "elements", result.size);
          if (!process.argv[2]) {
            // Ten completed Fusion rings and five live rows occupy at most 904 CSS pixels.
            assert.ok(parseFloat(result.size) <= 904, JSON.stringify(result));
            assert.ok(result.layers < 350);
            if (mode === "fusion") {
              assert.equal(result.rings, 10);
              if (n === 1600) assert.notEqual(last.newest, result.newest);
              if (n === 1601) assert.equal(last.newest, result.newest);
            }
          }
          last = result;
        }
      }
    }
    await update(1600, "fusion", "webgl");
    const number = await update(1600, "fusion", "ultra_low_resource", "number_only");
    assert.equal(number.layers, 0);
    assert.equal(number.count, "1600");
    assert.equal(await page.locator("#acgStreak").isVisible(), true);
    if (!process.argv[2]) {
      assert.equal(await page.locator(".acg-core-wrap").evaluate(el => getComputedStyle(el).transform), "none");
      await update(1600, "fusion", "webgl", "crystal_reactor");
      assert.equal(await page.locator("#acgCrystalStreak").textContent(), "1600");
    }
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
