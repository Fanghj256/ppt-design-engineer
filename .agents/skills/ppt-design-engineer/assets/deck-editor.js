// MIT · Copyright (c) 2026 Fanghj256. Inline before deck-stage.js. See references/editor.md.
(() => {
  const script = document.currentScript;
  const deck = document.querySelector('deck-stage');
  if (!deck || !script?.hasAttribute('data-deck-editor')) return;

  // Take the head before the stage adds its runtime styles. Import into an inert
  // document so copying the deck cannot run constructors or load resources.
  const inert = document.implementation.createHTMLDocument();
  const head = inert.importNode(document.head, true);
  const pages = root => [...root.querySelectorAll(':scope > section')];
  const fields = page => [...page.querySelectorAll('[data-edit]')];
  const slides = pages(deck);
  const targets = slides.flatMap(fields);
  const interactive = 'a,button,input,textarea,select,label,summary,dialog,audio,video,iframe,canvas,' +
    '[contenteditable],[tabindex],[role="button"],[role="slider"],[role="link"],[data-deck-interactive]';
  const unique = ids => ids.every(id => id?.trim()) && new Set(ids).size === ids.length;
  const valid = el => el instanceof HTMLElement && el.matches('h1,h2,h3,h4,h5,h6,p,span,li,div,blockquote,figcaption') &&
    !el.closest(interactive + ',[data-deck-private]') &&
    [...el.childNodes].every(node => node.nodeType === Node.TEXT_NODE);

  if (script.src || script.parentNode !== document.body || customElements.get('deck-stage') ||
      document.querySelectorAll('deck-stage').length !== 1 || deck.matches('[data-deck-interactive]') ||
      !deck.dataset.deckId?.trim() || !slides.length || !unique(slides.map(s => s.id)) ||
      slides.some(s => !unique(fields(s).map(el => el.dataset.edit))) || !targets.every(valid)) {
    console.warn('[deck-editor] 请检查内联顺序、稿件与页 ID、页内唯一的纯文本 data-edit 标记。');
    return;
  }

  let source;
  document.addEventListener('DOMContentLoaded', () => {
    source = inert.importNode(document.documentElement, true);
    source.querySelector('head').replaceWith(head);
  }, { once: true });

  const bar = document.createElement('div');
  const panel = bar.attachShadow({ mode: 'open' });
  panel.innerHTML = `
    <style>
      :host { position:absolute; left:50%; bottom:24px; transform:translateX(-50%);
        z-index:2147483647; font:24px/1.4 system-ui,sans-serif; color:white; }
      :host([top]) { top:24px; bottom:auto }
      nav { display:flex; align-items:center; gap:10px; padding:14px 18px;
        border-radius:18px; background:#152336; box-shadow:0 5px 22px #0004; white-space:nowrap }
      button { font:inherit; color:inherit; background:#33465f; padding:8px 16px;
        border:0; border-radius:9px; cursor:pointer }
      button:enabled:hover, button:focus-visible { outline:3px solid #9ce9ff }
      button:disabled { opacity:.45; cursor:default }
      #save { background:#95ead4; color:#102739 }
      output { margin:0 12px; font-variant-numeric:tabular-nums }
      @media print { :host { display:none } }
    </style>
    <nav aria-label="网页编辑">
      <output></output>
      <button id="prev">上一步</button><button id="next">下一步</button>
      <button id="left">本页前移</button><button id="right">本页后移</button>
      <button id="undo">撤销</button>
      <button id="save">保存可编辑稿</button><button id="show">导出纯放映稿</button>
      <button id="dock">换边</button><button id="exit">退出编辑</button>
    </nav>`;
  const style = document.createElement('style');
  style.textContent = `
    @media screen {
      deck-stage [data-edit][contenteditable="plaintext-only"] {
        outline: 3px dashed #0086ac; outline-offset: 6px; cursor:text;
        min-width: 1em; min-height: 1em; user-select:text; -webkit-user-select:text;
      }
      deck-stage [data-edit][contenteditable="plaintext-only"]:focus { outline-style:solid }
      deck-stage [data-edit][contenteditable="plaintext-only"]:empty::before { content:"\\200b" }
    }`;
  const ui = id => panel.getElementById(id);
  const current = () => deck.querySelector(':scope > section[data-deck-active]');
  const history = [];
  const changes = new Map();
  let saved;
  let session;
  let composing = false;

  function refresh() {
    const first = deck.index === 0, last = deck.index === deck.length - 1;
    panel.querySelector('output').textContent =
      `第 ${deck.index + 1}/${deck.length} 页 · 步骤 ${deck.step}/${deck.steps}`;
    ui('prev').disabled = first && !deck.step;
    ui('next').disabled = last && deck.step === deck.steps;
    ui('left').disabled = first;
    ui('right').disabled = last;
    ui('undo').disabled = !history.length && !session;
  }

  function write(el, value) {
    el.textContent = value;
    changes.set(el, value);
    const slide = el.closest('deck-stage > section');
    if (!slide.dataset.label) {
      const title = slide.querySelector('h1,h2,h3,[data-title]')?.textContent.trim().slice(0, 40);
      const number = String(Number(slide.dataset.deckSlide) + 1).padStart(2, '0');
      slide.dataset.screenLabel = number + ' ' + (title || 'Slide');
    }
  }

  // One focus session is one undo operation. Never replace an active IME range.
  function commit() {
    if (!session) return;
    const { el, before } = session;
    // Chromium may insert blocks for pasted lines, or one placeholder BR on delete.
    const empty = el.childNodes.length === 1 && el.firstChild.nodeName === 'BR';
    const value = el.childElementCount && !empty ? el.innerText : el.textContent;
    if (before !== value) {
      history.push(session);
      write(el, value);
    } else if (el.childElementCount) el.textContent = before;
    session = null;
    refresh();
  }

  function start(e) {
    if (targets.includes(e.target)) {
      session = { el: e.target, before: e.target.textContent, id: current().id, step: deck.step };
      refresh();
    }
  }
  const composingStart = () => { composing = true; };
  const composingEnd = () => { composing = false; };
  const stopDrop = e => e.preventDefault();
  const position = id => pages(deck).findIndex(s => s.id === id);
  function swap(id, direction, step) {
    const list = pages(deck);
    const i = position(id);
    const page = list[i], other = list[i + direction];
    if (!other) return;
    deck.insertBefore(page, direction < 0 ? other : other.nextSibling);
    // slotchange rebuilds the stage index first. Restore even without browser storage.
    queueMicrotask(() => deck.goTo(position(id), step));
  }
  function move(direction) {
    const id = current().id, step = deck.step;
    history.push({ id, direction, step });
    swap(id, direction, step);
  }
  function undo() {
    const item = history.pop();
    if (!item) return;
    if (item.el) {
      write(item.el, item.before);
      deck.goTo(position(item.id), item.step);
    } else {
      swap(item.id, -item.direction, item.step);
    }
    refresh();
  }

  function strip(root) {
    root.querySelectorAll('[data-deck-editor],[data-deck-private]').forEach(el => el.remove());
    root.querySelectorAll('[data-edit]').forEach(el => el.removeAttribute('data-edit'));
    root.querySelectorAll('template').forEach(el => strip(el.content));
  }
  function download(editable) {
    // Replay only the order and plain text. No live DOM, history or runtime state.
    const copy = source.cloneNode(true);
    const originals = pages(copy.querySelector('deck-stage'));
    const byId = new Map(originals.map(page => [page.id, page]));
    const slots = originals.map(page => {
      const slot = inert.createTextNode('');
      page.replaceWith(slot);
      return slot;
    });
    pages(deck).forEach((page, i) => {
      const original = byId.get(page.id);
      const values = new Map(fields(page).filter(el => changes.has(el)).map(el => [el.dataset.edit, changes.get(el)]));
      for (const el of fields(original)) {
        if (values.has(el.dataset.edit)) el.textContent = values.get(el.dataset.edit);
      }
      slots[i].replaceWith(original);
    });
    if (!editable) strip(copy);
    const blob = new Blob(['<!doctype html>\n', copy.outerHTML], { type: 'text/html;charset=utf-8' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = deck.dataset.deckId + (editable ? '.edit.html' : '.show.html');
    link.click();
    if (editable) saved = history.at(-1);
    setTimeout(() => URL.revokeObjectURL(link.href), 60000);
  }

  window.addEventListener('beforeunload', e => {
    if (history.at(-1) !== saved || (session && session.before !== session.el.textContent)) {
      e.preventDefault();
      e.returnValue = true;
    }
  });

  const actions = {
    prev: () => deck.prev(), next: () => deck.next(),
    left: () => move(-1), right: () => move(1), undo,
    save: () => download(true), show: () => download(false),
    dock: () => bar.toggleAttribute('top'), exit: () => toggle(false),
  };
  panel.addEventListener('click', e => {
    if (e.target.matches('button') && !composing) {
      commit();
      actions[e.target.id]();
    }
  });

  function toggle(on) {
    if (!on) {
      session?.el.blur();
      commit();
      bar.remove();
      style.remove();
      window.getSelection()?.removeAllRanges();
    }
    const listen = on ? 'addEventListener' : 'removeEventListener';
    deck[listen]('focusin', start);
    deck[listen]('focusout', commit);
    deck[listen]('compositionstart', composingStart);
    deck[listen]('compositionend', composingEnd);
    deck[listen]('drop', stopDrop);
    deck[listen]('stepchange', refresh);
    deck.toggleAttribute('data-deck-interactive', on);
    for (const el of targets) {
      if (on) el.setAttribute('contenteditable', 'plaintext-only');
      else el.removeAttribute('contenteditable');
    }
    if (on) {
      document.head.append(style);
      deck.append(bar);
      refresh();
    }
  }

  document.addEventListener('keydown', e => {
    if (!bar.isConnected) {
      if (source && deck.length && !e.defaultPrevented && !e.repeat && !e.isComposing &&
          !e.ctrlKey && !e.metaKey && !e.altKey && !e.shiftKey && e.key.toLowerCase() === 'e' &&
          !e.composedPath().some(el => el.matches?.(interactive)) && !window.getSelection()?.toString()) {
        e.preventDefault();
        toggle(true);
      }
      return;
    }
    e.stopPropagation(); // The stage listens on window. Leave native text editing intact.
    if (composing || e.isComposing || e.keyCode === 229 || e.defaultPrevented) return;
    if (e.key === 'Escape') {
      e.preventDefault();
      toggle(false);
    } else if ((e.ctrlKey || e.metaKey) && !e.altKey && !e.shiftKey &&
               ['z', 's'].includes(e.key.toLowerCase()) && (session || e.target === bar || e.target === document.body)) {
      e.preventDefault();
      session?.el.blur();
      if (e.key.toLowerCase() === 's') download(true);
      else undo();
    }
  });
})();
