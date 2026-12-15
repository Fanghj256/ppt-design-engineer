// node tests/editor.cjs [chrome|msedge]
const { chromium } = require('playwright-core');
const assert = require('node:assert/strict');
const { mkdtempSync, readFileSync, writeFileSync, rmSync } = require('node:fs');
const { join } = require('node:path');
const { tmpdir } = require('node:os');
const { pathToFileURL } = require('node:url');
const example = require('./editor-example.cjs');

async function test() {
  const browser = await chromium.launch({ channel: process.argv[2] || 'chrome' });
  const dir = mkdtempSync(join(tmpdir(), 'deck-editor-'));
  const errors = [];
  try {
    const open = async name => {
      const page = await browser.newPage({ offline: true, reducedMotion: 'reduce',
        viewport: { width: 1024, height: 768 } });
      page.setDefaultTimeout(4000);
      page.on('pageerror', e => errors.push(String(e)));
      page.on('console', m => errors.push(m.text()));
      page.on('requestfailed', r => errors.push(r.url()));
      await page.goto(pathToFileURL(join(dir, name)).href);
      return page;
    };
    const check = async (page, id, step, order = 'gate yard garden') => {
      const state = await page.evaluate(() => {
        const deck = document.querySelector('deck-stage');
        const slides = [...deck.querySelectorAll(':scope > section')];
        return [slides.map(el => el.id).join(' '), deck.index, deck.step,
          slides.map(el => el.dataset.deckSlide).join(''),
          slides.filter(el => el.hasAttribute('data-deck-active')).map(el => [el.id, el.dataset.step])];
      });
      assert.deepEqual(state, [order, order.split(' ').indexOf(id), step, '012', [[id, String(step)]]]);
    };
    const button = (page, name) => page.getByRole('button', { name, exact: true });
    const download = async (page, editable, name) => {
      const pending = page.waitForEvent('download');
      await button(page, editable ? '保存可编辑稿' : '导出纯放映稿').click();
      const file = await pending;
      assert.equal(file.suggestedFilename(), editable ? 'rain.edit.html' : 'rain.show.html');
      await file.saveAs(join(dir, name));
      return readFileSync(join(dir, name), 'utf8');
    };

    writeFileSync(join(dir, 'start.html'), example());
    const page = await open('start.html');
    const key = k => page.keyboard.press(k);
    const click = name => button(page, name).click();
    const title = page.locator('#yard h1');
    const initial = await title.textContent();
    await check(page, 'gate', 0);
    assert.equal(await page.locator('[contenteditable],button').count(), 0);
    await key('PageDown');
    await page.mouse.click(800, 400);
    await check(page, 'yard', 1);
    await page.evaluate(() => {
      const input = document.createElement('input');
      document.querySelector('#yard').append(input);
      input.focus();
    });
    await key('e');
    await key('Space');
    assert.equal(await page.locator('input').inputValue(), 'e ');
    assert.equal(await page.locator('button').count(), 0);
    await page.locator('input').evaluate(el => el.remove());
    await key('e');
    assert.equal(await page.locator('#gate p').getAttribute('contenteditable'), null);
    await page.mouse.click(850, 540);
    await key('ArrowRight');
    await key('Home');
    await check(page, 'yard', 1);
    await title.click();
    await key('Control+a');
    const cdp = await page.context().newCDPSession(page);
    await cdp.send('Input.imeSetComposition', { text: 'yu', selectionStart: 2, selectionEnd: 2 });
    await cdp.send('Input.insertText', { text: '雨后再看操场的两条水路' });
    assert.equal(await title.textContent(), '雨后再看操场的两条水路');
    for (const k of ['Space', 'r', 'f', 'e', 'ArrowLeft', 'PageDown', 'End']) await key(k);
    await check(page, 'yard', 1);
    assert.equal(await page.evaluate(() => !!document.fullscreenElement), false);
    await key('Control+z');
    assert.equal(await title.textContent(), initial);
    await title.fill('');
    await key('Escape');
    assert.equal(await title.textContent(), '');
    assert.equal(await page.locator('[contenteditable],button').count(), 0);
    await key('e');
    await click('撤销');
    assert.equal(await title.textContent(), initial);
    await title.click();
    await key('Control+a');
    const text = '雨后，<img src=x onerror=alert(1)> & </script><script>throw 1</script>';
    await page.keyboard.insertText(text);
    await click('本页前移');
    const order = 'yard gate garden';
    await check(page, 'yard', 1, order);
    await click('撤销');
    await check(page, 'yard', 1);
    await click('本页前移');
    await check(page, 'yard', 1, order);
    assert.equal(await page.locator('#yard').getAttribute('data-screen-label'), '01 操场');
    await click('下一步');
    await check(page, 'yard', 2, order);
    await click('退出编辑');
    await key('Space');
    await check(page, 'gate', 0, order);
    await key('PageUp');
    await check(page, 'yard', 2, order);
    await key('e');
    await page.evaluate(() => {
      document.body.dataset.transient = 'RUNTIME_ONLY';
      document.querySelector('#gate p').textContent = 'RUNTIME_ONLY';
      document.querySelector('#gate h1').textContent = 'RUNTIME_ONLY';
    });
    const saved = await download(page, true, 'copy.html');
    assert.match(saved, /讲者提示/);
    assert.doesNotMatch(saved, /RUNTIME_ONLY|<img src=x|跑道旁的两条水路/);
    assert.equal(saved.split('prefers-reduced-motion').length, 2);
    const copy = await open('copy.html');
    await check(copy, 'yard', 0, order);
    assert.equal(await copy.locator('#gate h1').textContent(), '雨停了，水去了哪里？');
    await copy.keyboard.press('PageDown');
    await copy.reload();
    await check(copy, 'yard', 1, order);
    assert.equal(await copy.locator('#yard h1').textContent(), text);
    await copy.keyboard.press('e');
    const drain = copy.locator('[data-edit="drain"]');
    await drain.fill('第一行\n第二行');
    await button(copy, '本页后移').click();
    await check(copy, 'yard', 1);
    await button(copy, '撤销').click();
    await check(copy, 'yard', 1, order);
    const again = await download(copy, true, 'again.html');
    assert.equal(again.split('prefers-reduced-motion').length, 2);
    assert.equal(again.split('<script data-deck-editor').length, 2);
    const pure = await download(copy, false, 'show.html');
    assert.doesNotMatch(pure, /data-edit|deck-editor|deck-private|讲者提示|退出编辑|<button|<img src=x|RUNTIME_ONLY/);
    assert.match(pure, /Copyright \(c\) 2025 Zara Zhang/);
    assert.match(pure, /Copyright \(c\) 2026 Fanghj256/);
    const show = await open('show.html');
    await check(show, 'yard', 0, order);
    assert.equal(await show.locator('script').count(), 1);
    await show.keyboard.press('e');
    assert.equal(await show.locator('button,[contenteditable],img').count(), 0);
    assert.equal(await show.locator('#yard h1').textContent(), text);
    await show.keyboard.press('ArrowRight');
    assert.equal(await show.locator('#yard p').first().textContent(), '第一行\n第二行');
    await show.reload();
    await check(show, 'yard', 1, order);
    await show.keyboard.press('PageDown');
    await show.keyboard.press('Space');
    await check(show, 'gate', 0, order);
    await show.keyboard.press('ArrowLeft');
    await check(show, 'yard', 2, order);
    assert.deepEqual(errors, []);

    // With both progress channels blocked, a slot refresh must not lose the edited page.
    const limited = await open('start.html');
    await limited.evaluate(() => {
      history.replaceState(null, '', location.pathname);
      history.replaceState = () => { throw Error('disabled'); };
      localStorage.clear();
      Storage.prototype.setItem = () => { throw Error('disabled'); };
    });
    await limited.keyboard.press('PageDown');
    await limited.keyboard.press('PageDown');
    await limited.keyboard.press('e');
    await button(limited, '本页后移').click();
    await check(limited, 'yard', 1, 'gate garden yard');
    assert.deepEqual(errors, []);

    // Unsafe marks must disable editing without flattening the original markup.
    writeFileSync(join(dir, 'invalid.html'), example().replace('雨停了', '<em>雨停了</em>'));
    const invalid = await open('invalid.html');
    await invalid.keyboard.press('e');
    assert.equal(await invalid.locator('[contenteditable],button').count(), 0);
    assert.equal(await invalid.locator('#gate em').textContent(), '雨停了');
    await invalid.keyboard.press('PageDown');
    await check(invalid, 'yard', 0);
    assert.equal(errors.length, 1);
    assert.match(errors[0], /^\[deck-editor\]/);
    console.log(browser.version(), 'offline editor, IME, undo, reorder, resume and clean export passed');
  } finally {
    await browser.close();
    rmSync(dir, { recursive: true, force: true });
  }
}
test().catch(error => { console.error(error); process.exitCode = 1; });
