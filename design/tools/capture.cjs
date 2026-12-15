// Needs Playwright (npm i playwright) and Chrome.
// Captures the realm's own Markdown area from gnoweb at 2x, for the README and
// gallery images. Starts at the page's first heading, so gnoweb's header and
// notice bar stay out. Usage: node design/tools/capture.cjs <url> <out.png> [height] [width] [viewport width] [css selector to start at, inside the page]
const { chromium } = require("playwright");
(async () => {
  const [url, out, h = "1000", w = "960", vw, from] = process.argv.slice(2);
  const b = await chromium.launch({ channel: "chrome" });
  const p = await b.newPage({ viewport: { width: vw ? Number(vw) : Number(w) + 480, height: 1400 }, deviceScaleFactor: 2 });
  await p.goto(url, { waitUntil: "networkidle" });
  await p.evaluate(() => document.fonts.ready);
  const title = await p.locator("h1").first().textContent();
  if (/Error|Not Found/i.test(title)) { console.error("gnoweb served an error page: " + title.trim()); process.exit(1); }
  const main = await p.locator("#main-content").boundingBox();
  const h1 = await p.locator(from ? "#main-content " + from : "#main-content h1").first().boundingBox();
  const top = h1 ? h1.y - (from ? 6 : 20) : main.y;
  await p.screenshot({ path: out, clip: { x: main.x - 28, y: top, width: Math.min(main.width, Number(w)) + 56, height: Number(h) } });
  await b.close();
  console.log("saved " + out);
})();
