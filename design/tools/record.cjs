// Needs Playwright (npm i playwright) and Chrome.
// Records the core loop on the live page for the README GIF: the page loads
// and the chain computes the table, scroll to the 6 that differ, open one
// habit and read the code that ran. Usage: node design/tools/record.cjs <url> <outdir>
const { chromium } = require("playwright");
(async () => {
  const [url, dir] = process.argv.slice(2);
  const b = await chromium.launch({ channel: "chrome" });
  const ctx = await b.newContext({ viewport: { width: 1280, height: 760 }, recordVideo: { dir, size: { width: 1280, height: 760 } } });
  const p = await ctx.newPage();
  const glide = async (to, ms) => p.evaluate(async ([to, ms]) => {
    const from = scrollY, t0 = performance.now();
    await new Promise((r) => { const f = (t) => { const k = Math.min(1, (t - t0) / ms); scrollTo(0, from + (to - from) * (0.5 - Math.cos(Math.PI * k) / 2)); k < 1 ? requestAnimationFrame(f) : r(); }; requestAnimationFrame(f); });
  }, [to, ms]);
  await p.goto(url, { waitUntil: "networkidle" });
  await p.waitForTimeout(2200);
  const y = await p.evaluate(() => document.querySelector("#main-content h2").getBoundingClientRect().top + scrollY - 90);
  await glide(y, 1400);
  await p.waitForTimeout(2600);
  const link = p.locator("#main-content table a").first();
  await link.hover();
  await p.waitForTimeout(500);
  await link.click();
  await p.waitForLoadState("networkidle");
  await p.waitForTimeout(2200);
  await glide(260, 1200);
  await p.waitForTimeout(2600);
  await ctx.close();
  await b.close();
})();
