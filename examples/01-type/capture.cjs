// Capture only this trusted lesson. Its text uses explicit <br> line breaks.
const { chromium } = require("playwright-core");
const { pathToFileURL } = require("node:url");
const { join } = require("node:path");
const { writeFileSync } = require("node:fs");

const measure = () => {
  const slide = document.querySelector('section[data-deck-active]');
  const runs = [];
  const walker = document.createTreeWalker(slide, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const node = walker.currentNode, el = node.parentElement;
    if (!node.data.trim() || el.closest('svg')) continue;
    const range = document.createRange();
    range.selectNodeContents(node);
    const rects = range.getClientRects();
    if (!rects.length) continue;
    if (rects.length !== 1) throw Error('Check line breaks: ' + node.data);
    const {x,y,width,height} = rects[0], style = getComputedStyle(el);
    const serif = style.fontFamily.includes('Source Han Serif');
    runs.push({x,y,width,height,serif,text:node.data,
      size: parseFloat(style.fontSize), spacing: parseFloat(style.letterSpacing)||0,
      color: style.color.match(/\d+/g).map(Number), bold: +style.fontWeight >= 600});
  }
  return runs;
};

async function capture(out, channel) {
  const browser = await chromium.launch({ channel });
  try {
    const page = await browser.newPage({
      viewport: { width: 1920, height: 1080 }, reducedMotion: "reduce", offline: true
    });
    await page.goto(pathToFileURL(join(__dirname, "index.html")).href);
    await page.waitForSelector("section[data-deck-active]");
    // Leave SVG artwork and its lettering intact. Text is added natively in Python.
    await page.addStyleTag({ content: `
      .capture :is(h1,h2,p,.proof span,.kicker) { visibility:hidden }
      .capture .kicker::before { visibility:visible }
    ` });
    const pages = [];
    for (const state of [[0,0], [1,0], [1,1], [1,2], [2,0]]) {
      await page.evaluate(([i,s]) => document.querySelector("deck-stage").goTo(i,s), state);
      await page.evaluate(() => document.fonts.ready);
      const runs = await page.evaluate(measure);
      if (!runs.length) throw Error("Missing text at " + state);
      await page.evaluate(() => document.body.classList.add("capture"));
      await page.screenshot({ path: join(out, pages.length + ".png") });
      await page.evaluate(() => document.body.classList.remove("capture"));
      pages.push(runs);
    }
    writeFileSync(join(out, "text.json"), JSON.stringify(pages));
  } finally {
    await browser.close();
  }
}

capture(process.argv[2], process.argv[3]).catch(e => { console.error(e); process.exitCode = 1; });
