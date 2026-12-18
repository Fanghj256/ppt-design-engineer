// Uses an isolated browser with networking off.
const { chromium } = require('playwright-core');
const assert = require('node:assert/strict');
const { join } = require('node:path');
const { pathToFileURL } = require('node:url');

async function test() {
  const browser = await chromium.launch({ channel: process.argv[2] || 'chrome' });
  try {
    const page = await browser.newPage({
      offline: true, reducedMotion: 'no-preference', viewport: { width: 1024, height: 768 }
    });
    const errors = [];
    page.on('pageerror', error => errors.push(String(error)));
    page.on('requestfailed', request => errors.push(request.url()));
    const check = async (id, step) => {
      const state = await page.evaluate(() => {
        const slides = document.querySelectorAll('[data-deck-active]');
        const { width, height } = slides[0].getBoundingClientRect();
        return [slides.length, slides[0].id, Number(slides[0].dataset.step),
          Math.round(width), Math.round(height), document.getAnimations().length];
      });
      assert.deepEqual(state, [1, id, step, 1024, 576, 0]);
    };
    await page.goto(pathToFileURL(join(__dirname, 'fixtures/stage/index.html')).href);
    const title = page.locator('#opening h1');
    assert.ok(await title.evaluate(el => el.getAnimations().some(
      animation => animation.animationName === 'title-pulse' && animation.playState === 'running'
    )));
    await page.emulateMedia({ reducedMotion: 'reduce' });
    await check('opening', 0);
    await page.keyboard.press('PageDown');
    await check('experiment', 0);
    await page.mouse.click(850, 400);
    await check('experiment', 1);
    await page.reload();
    await check('experiment', 1);
    await page.keyboard.press('Space');
    await check('experiment', 2);
    await page.keyboard.press('ArrowRight');
    await check('closing', 0);
    await page.mouse.click(140, 400);
    await check('experiment', 2);
    await page.keyboard.press('PageUp');
    await check('experiment', 1);
    await page.evaluate(() => {
      const button = document.createElement('button');
      button.textContent = 'Show answer';
      document.querySelector('[data-deck-active]').appendChild(button);
      button.style.cssText = 'position:absolute;left:50px;top:50px;z-index:99';
    });
    await page.getByRole('button').click();
    await page.keyboard.press('Space');
    await check('experiment', 1);
    await page.evaluate(() => document.activeElement.blur());
    await page.keyboard.press('Home');
    await check('opening', 0);
    assert.deepEqual(errors, []);
    console.log(browser.version(), 'offline navigation, resume, reduced motion and controls passed');
    if (await page.evaluate(() => document.fullscreenEnabled)) {
      await page.keyboard.press('f');
      await page.waitForFunction(() => !!document.fullscreenElement, null, { timeout: 3000 });
      await page.keyboard.press('f');
      await page.waitForFunction(() => !document.fullscreenElement, null, { timeout: 3000 });
      console.log('Fullscreen API passed');
    }
  } finally {
    await browser.close();
  }
}
test().catch(error => { console.error(error); process.exitCode = 1; });
