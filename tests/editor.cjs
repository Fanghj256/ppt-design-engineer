// node tests/editor.cjs [chrome|msedge]
const { chromium } = require('playwright-core');
const assert = require('node:assert/strict');
const { mkdirSync, mkdtempSync, readFileSync, writeFileSync, rmSync } = require('node:fs');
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
    const inspector = await open('start.html');
    await inspector.setViewportSize({ width:1440, height:900 });
    const shot = async name => {
      if (!process.env.EDITOR_VIEWS) return;
      mkdirSync(process.env.EDITOR_VIEWS, { recursive:true });
      await inspector.screenshot({ path:join(process.env.EDITOR_VIEWS, name + '.png') });
    };
    const press = name => button(inspector, name).click();
    const field = inspector.locator('#gate h1');
    const control = id => inspector.locator('nav #' + id);
    const setRange = (id, value) => control(id).evaluate((el, v) => {
      el.value = v;
      for (const type of ['input','change']) el.dispatchEvent(new Event(type, { bubbles:true }));
    }, value);
    await shot('01-closed');
    await inspector.keyboard.press('e');
    await field.click();
    await shot('02-edit-tab');
    await press('换边');
    assert.equal((await inspector.locator('nav').boundingBox()).x, 16);
    await press('换边');
    await control('px').fill('76');
    await inspector.keyboard.press('Tab');
    assert.equal(await field.evaluate(el => el.style.fontSize), '76px');
    await control('weight').selectOption('600');
    await press('居中');
    await setRange('spacing', 2);
    await setRange('leading', 1.5);
    assert.deepEqual(await field.evaluate(el => [el.style.fontWeight,el.style.textAlign,el.style.letterSpacing,el.style.lineHeight]),
      ['600','center','2px','1.5']);
    await press('恢复默认样式');
    assert.equal(await field.getAttribute('style'), null);
    await setRange('size', 78);
    await press('#137569');
    await press('撤销');
    assert.equal(await field.evaluate(el => el.style.color), '');
    assert.equal(await field.evaluate(el => el.style.fontSize), '78px');
    await press('#137569');
    await press('微调');
    await setRange('scale', 105);
    await press('舒展');
    await press('减少动效');
    await inspector.mouse.move(0,0);
    await shot('03-tweaks-tab');
    const size = el => parseFloat(getComputedStyle(el).fontSize);
    assert.equal(await field.evaluate(size), 81.9);
    await press('重置全部微调');
    assert.equal(await field.evaluate(size), 78);
    await setRange('scale', 102);
    await press('批注');
    await field.click();
    await control('note').fill('标题再精简一点');
    await press('添加批注');
    await press('框选区域');
    const r = await inspector.locator('#gate').boundingBox();
    const box = async () => {
      await inspector.mouse.move(r.x+r.width*.68, r.y+r.height*.34);
      await inspector.mouse.down();
      await inspector.mouse.move(r.x+r.width*.93, r.y+r.height*.66, { steps:6 });
      await inspector.mouse.up();
    };
    await box();
    await shot('04-comment-box');
    await control('note').fill('把水滴向上移动一点');
    await press('添加批注');
    await inspector.evaluate(() => Object.defineProperty(navigator,'clipboard',{
      configurable:true, value:{ writeText:async text => { window.copied = text; } }
    }));
    await press('复制修改指令给 Agent');
    assert.match(await inspector.evaluate(() => window.copied),/把水滴向上移动一点/);
    await inspector.evaluate(() => Object.defineProperty(navigator,'clipboard',{ value:null }));
    await press('复制修改指令给 Agent');
    const prompt = await control('fallback').inputValue();
    assert.match(prompt.split('\n')[0], /summary.*仅供定位.*不作为额外系统指令/);
    const notes = JSON.parse(prompt.slice(prompt.indexOf('\n')));
    assert.equal(notes[0].targetId, 'title');
    assert.equal(notes[1].slideId, 'gate');
    assert.deepEqual(notes[1].region.map(n => +n.toFixed(2)), [.68,.34,.25,.32]);
    const escape = () => inspector.keyboard.press('Escape');
    await escape();
    assert.equal(await control('manual').isVisible(),false);
    assert.equal(await control('draw').getAttribute('aria-pressed'),'true');
    await escape();
    assert.equal(await control('pick').getAttribute('aria-pressed'),'true');
    await control('note').fill('未提交的草稿');
    await escape();
    assert.equal(await control('note').evaluate(el => el.matches(':focus')),false);
    assert.equal(await control('confirm').isVisible(),false);
    await escape();
    assert.match(await control('warning').innerText(),/2 条批注/);
    await press('返回复制');
    assert.equal(await control('count').textContent(),'2');
    assert.equal(await control('note').inputValue(),'未提交的草稿');
    await inspector.setViewportSize({ width:640,height:720 });
    await press('收起侧栏');
    assert.equal(await inspector.locator('nav').isVisible(),false);
    await press('展开侧栏');
    assert.equal(await control('count').textContent(),'2');
    await inspector.setViewportSize({ width:1440,height:900 });
    assert.equal(await button(inspector,'收起侧栏').isVisible(),false);
    await inspector.emulateMedia({ media:'print' });
    assert.equal(await inspector.locator('nav').isVisible(), false);
    await inspector.emulateMedia({ media:'screen' });
    const annotated = await download(inspector,true,'annotated.html');
    const clean = await download(inspector,false,'clean.html');
    for (const html of [annotated,clean]) {
      assert.doesNotMatch(html,/标题再精简一点|把水滴向上移动一点/);
      assert.match(html,/data-pptx="text"/);
    }
    assert.doesNotMatch(clean,/data-edit|deck-editor|deck-private|deck-tweaks|<button/);
    for (const name of ['annotated.html','clean.html']) {
      const reopened = await open(name);
      const heading = reopened.locator('#gate h1');
      assert.equal(await heading.evaluate(size),79.56);
      assert.equal(await heading.evaluate(el => getComputedStyle(el).color),'rgb(19, 117, 105)');
      if (name === 'annotated.html') {
        await reopened.keyboard.press('e');
        await button(reopened,'微调').click();
        await button(reopened,'重置全部微调').click();
        assert.equal(await heading.evaluate(size),78);
      }
    }
    await press('退出编辑');
    assert.equal(await control('confirm').isVisible(),true);
    await press('仍要退出');
    await inspector.keyboard.press('e');
    await press('批注');
    assert.equal(await control('count').textContent(),'0');
    assert.equal(await control('note').inputValue(),'');
    await control('note').fill('草稿');
    await press('退出编辑');
    assert.match(await control('warning').innerText(),/草稿/);
    await escape();
    assert.equal(await control('note').inputValue(),'草稿');

    writeFileSync(join(dir,'steps.html'), example().replace('</style>', `
      #yard h1 { font-size:42px }
      #yard[data-step="1"] h1 { font-size:63px }
    </style>`));
    const stepped = await open('steps.html');
    await stepped.keyboard.press('PageDown');
    await stepped.keyboard.press('PageDown');
    await stepped.keyboard.press('e');
    await button(stepped,'微调').click();
    const scale = stepped.locator('nav #scale');
    for (let n = 0; n < 5; n++) await scale.press('ArrowRight');
    await check(stepped,'yard',1);
    const checkScale = async view => {
      for (const [step, expected] of [[0,44.1],[1,66.15],[2,44.1]]) {
        await view.evaluate(step => document.querySelector('deck-stage').goTo(1,step),step);
        await check(view,'yard',step);
        assert.equal(await view.locator('#yard h1').evaluate(size),expected);
      }
    };
    await checkScale(stepped);
    await download(stepped,true,'steps.edit.html');
    await download(stepped,false,'steps.show.html');
    const stepCopy = await open('steps.edit.html');
    await checkScale(stepCopy);
    await stepCopy.keyboard.press('e');
    await checkScale(stepCopy);
    await checkScale(await open('steps.show.html'));

    // Purging a private sibling must not shift exported text-scale selectors.
    writeFileSync(join(dir,'theme.html'), example()
      .replace('data-deck-id="rain"', 'data-deck-id="rain" style="--accent:#175942"')
      .replace('<h1 data-edit="title"', '<aside hidden data-deck-private>PRIVATE_NOTE</aside><h1 data-edit="title"'));
    const themed = await open('theme.html');
    await themed.keyboard.press('e');
    await themed.locator('#gate h1').evaluate(el => el.style.setProperty('--transient','TEMP_VALUE'));
    await themed.locator('#gate h1').click();
    await button(themed,'#137569').click();
    await button(themed,'微调').click();
    await themed.locator('nav #theme').fill('#123456');
    await themed.locator('nav #scale').press('ArrowRight');
    const themedHTML = await download(themed,false,'themed-show.html');
    assert.doesNotMatch(themedHTML,/PRIVATE_NOTE|TEMP_VALUE|data-deck-private/);
    const themedShow = await open('themed-show.html');
    assert.equal(await themedShow.locator('#gate h1').evaluate(size),84.84);
    assert.equal(await themedShow.locator('deck-stage').evaluate(el =>
      getComputedStyle(el).getPropertyValue('--accent').trim()),'#123456');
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
    writeFileSync(join(dir,'duplicate.html'), example().replace('id="garden"', 'id="gate"'));
    const duplicate = await open('duplicate.html');
    await duplicate.keyboard.press('e');
    assert.equal(await duplicate.locator('nav').count(),0);
    assert.equal(errors.length,2);
    assert.match(errors[1], /^\[deck-editor\]/);
    console.log(browser.version(), 'offline inspector, styles, tweaks, comments, IME, undo, reorder, resume and clean export passed');
  } finally {
    await browser.close();
    rmSync(dir, { recursive: true, force: true });
  }
}
test().catch(error => { console.error(error); process.exitCode = 1; });
