/**
 * Adapted from zarazhangrui/frontend-slides, bold-template-pack/deck-stage.js
 * https://github.com/zarazhangrui/frontend-slides/blob/9906a34d640d2111f724544cbc50f7f130569ae1/bold-template-pack/deck-stage.js
 * v0.1: fixed 16:9 canvas, step navigation, stable resume, fullscreen,
 * reduced motion and delegated clicks. Removed overlay, export/print,
 * notes bridge and host-specific validation. See references/html-stage.md.
 *
 * MIT License
 *
 * Copyright (c) 2025 Zara Zhang
 *
 * Permission is hereby granted, free of charge, to any person obtaining a copy
 * of this software and associated documentation files (the "Software"), to deal
 * in the Software without restriction, including without limitation the rights
 * to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
 * copies of the Software, and to permit persons to whom the Software is
 * furnished to do so, subject to the following conditions:
 *
 * The above copyright notice and this permission notice shall be included in all
 * copies or substantial portions of the Software.
 *
 * THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
 * IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
 * FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
 * AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
 * LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
 * OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
 * SOFTWARE.
 */

(() => {
  if (customElements.get('deck-stage')) return;
  const DESIGN_W = 1920;
  const DESIGN_H = 1080;
  const interactive = [
    'a', 'button', 'input', 'textarea', 'select', 'label', 'summary', 'dialog',
    'audio', 'video', 'iframe', 'canvas', '[contenteditable]', '[tabindex]',
    '[role="button"]', '[role="slider"]', '[role="link"]', '[data-deck-interactive]',
  ].join(',');

  function reserved(e) {
    return e.defaultPrevented || e.metaKey || e.ctrlKey || e.altKey ||
      e.composedPath().some(el => el.matches?.(interactive)) ||
      !!window.getSelection()?.toString();
  }

  function steps(slide) {
    const n = Number(slide?.dataset.steps);
    return Number.isSafeInteger(n) && n > 0 ? n : 0;
  }

  const pad2 = (n) => String(n).padStart(2, '0');

  const stylesheet = `
    :host {
      position: fixed;
      inset: 0;
      display: block;
      background: #000;
      color: #111;
      font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Helvetica, Arial, sans-serif;
      overflow: hidden;
    }

    .stage {
      position: absolute;
      inset: 0;
      display: flex;
      align-items: center;
      justify-content: center;
    }

    .canvas {
      position: relative;
      transform-origin: center center;
      flex-shrink: 0;
      background: #fff;
      will-change: transform;
    }

    /* Slides live in light DOM (via <slot>) so authored CSS still applies.
       We absolutely position each slotted child to stack them. */
    ::slotted(section) {
      position: absolute !important;
      inset: 0 !important;
      width: 100% !important;
      height: 100% !important;
      box-sizing: border-box !important;
      overflow: hidden;
    }
    ::slotted(section:not([data-deck-active])) {
      display: none !important;
    }
  `;

  // Slotted descendants are in light DOM, outside the shadow stylesheet.
  const motion = document.createElement('style');
  motion.textContent = `
    @media (prefers-reduced-motion: reduce) {
      deck-stage, deck-stage *, deck-stage *::before, deck-stage *::after {
        animation: none !important;
        transition: none !important;
      }
    }`;
  document.head.appendChild(motion);

  class DeckStage extends HTMLElement {
    constructor() {
      super();
      this._root = this.attachShadow({ mode: 'open' });
      this._index = 0;
      this._slides = [];
      this._step = 0;
      this._onKey = this._onKey.bind(this);
      this._onResize = this._fit.bind(this);
      this._onSlotChange = this._onSlotChange.bind(this);
      this._render();
      // Use one native click path for touch, pen and mouse. Suppress drag release.
      this.addEventListener('pointerdown', e => {
        this._start = { x: e.clientX, y: e.clientY };
        this._drag = !e.isPrimary || reserved(e);
      }, true);
      this.addEventListener('pointermove', e => {
        if (this._start && Math.hypot(e.clientX - this._start.x, e.clientY - this._start.y) > 8) {
          this._drag = true;
        }
      }, true);
      this.addEventListener('click', e => {
        this._start = null;
        if (this._drag || reserved(e) || e.button !== 0 || e.shiftKey) return;
        const rect = this._canvas.getBoundingClientRect();
        const back = e.clientX < rect.left + rect.width / 3;
        this._move(back ? -1 : 1, e.pointerType === 'touch' ? 'tap' : 'click');
      });
    }

    connectedCallback() {
      window.addEventListener('keydown', this._onKey);
      window.addEventListener('resize', this._onResize);
      if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', this._onSlotChange, { once: true });
      } else {
        this._onSlotChange();
      }
    }

    disconnectedCallback() {
      window.removeEventListener('keydown', this._onKey);
      window.removeEventListener('resize', this._onResize);
      document.removeEventListener('DOMContentLoaded', this._onSlotChange);
    }

    _render() {
      const style = document.createElement('style');
      style.textContent = stylesheet;

      const stage = document.createElement('div');
      stage.className = 'stage';

      const canvas = document.createElement('div');
      canvas.className = 'canvas';
      canvas.style.width = DESIGN_W + 'px';
      canvas.style.height = DESIGN_H + 'px';
      const slot = document.createElement('slot');
      slot.addEventListener('slotchange', this._onSlotChange);
      canvas.appendChild(slot);
      stage.appendChild(canvas);

      this._root.append(style, stage);
      this._canvas = canvas;
      this._slot = slot;
    }

    _onSlotChange() {
      if (!this.isConnected || document.readyState === 'loading') return;
      this._fit();
      const slides = this._slot.assignedElements().filter(el => el.tagName === 'SECTION');
      if (slides.length === this.length && slides.every((s, i) => s === this._slides[i])) return;
      this._slides = slides;
      this._slides.forEach((slide, i) => {
        const heading = slide.querySelector('h1, h2, h3, [data-title]');
        const label = slide.dataset.label || heading?.textContent.trim().slice(0, 40) || 'Slide';
        slide.setAttribute('data-screen-label', `${pad2(i + 1)} ${label}`);
        slide.setAttribute('data-deck-slide', String(i));
      });
      const saved = this._restore();
      const index = slides.findIndex(s => s.id && s.id === saved?.slide);
      this._go(Math.max(0, index), index < 0 ? 0 : saved.step, 'init');
    }

    _restore() {
      const hash = new URLSearchParams(location.hash.slice(1));
      if (this.dataset.deckId && hash.get('deck') === this.dataset.deckId) {
        return { slide: hash.get('slide'), step: Number(hash.get('step')) };
      }
      try {
        return JSON.parse(localStorage.getItem('deck-stage:' + this.dataset.deckId));
      } catch { return null; }
    }

    _save(slide) {
      const deck = this.dataset.deckId;
      if (!deck || !slide.id) return;
      const state = { deck, slide: slide.id, step: this.step };
      // Each channel can be unavailable independently, especially under file://.
      try { history.replaceState(history.state, '', '#' + new URLSearchParams(state)); } catch {}
      try { localStorage.setItem('deck-stage:' + deck, JSON.stringify(state)); } catch {}
    }

    _go(i, step = 0, reason = 'api') {
      if (!this.length || !Number.isInteger(i)) return;
      const curr = Math.max(0, Math.min(this.length - 1, i));
      const prev = reason === 'init' ? -1 : this.index;
      const slide = this._slides[curr];
      if (!Number.isSafeInteger(step) || step < 0 || step > steps(slide)) step = 0;
      if (prev === curr && this.step === step) return;
      this._index = curr;
      this._step = step;
      if (prev !== curr) {
        this._slides.forEach((s, i) => {
          s.toggleAttribute('data-deck-active', i === curr);
          if (i !== curr) s.removeAttribute('data-step');
        });
      }
      slide.dataset.step = String(step);
      this._save(slide);
      const detail = {
        index: curr, previousIndex: prev, total: this.length,
        slide, previousSlide: this._slides[prev] || null,
        step, steps: this.steps, reason,
      };
      const emit = name => this.dispatchEvent(new CustomEvent(name, {
        detail, bubbles: true, composed: true,
      }));
      if (prev !== curr) emit('slidechange');
      emit('stepchange');
    }

    _move(direction, reason) {
      const step = this.step + direction;
      if (step >= 0 && step <= this.steps) return this._go(this.index, step, reason);
      const i = this.index + direction;
      if (this._slides[i]) this._go(i, direction < 0 ? steps(this._slides[i]) : 0, reason);
    }

    _fit() {
      const vw = window.innerWidth;
      const vh = window.innerHeight;
      const s = Math.min(vw / DESIGN_W, vh / DESIGN_H);
      this._canvas.style.transform = `scale(${s})`;
    }

    _onKey(e) {
      if (e.isComposing || reserved(e)) return;
      const key = e.key;
      if (['ArrowRight', 'ArrowDown', 'PageDown', ' ', 'Spacebar'].includes(key)) {
        this._move(1, 'keyboard');
      } else if (['ArrowLeft', 'ArrowUp', 'PageUp'].includes(key)) {
        this._move(-1, 'keyboard');
      } else if (key === 'Home' || key === 'r' || key === 'R') {
        this._go(0, 0, 'keyboard');
      } else if (key === 'End') {
        this._go(this.length - 1, steps(this._slides.at(-1)), 'keyboard');
      } else if ((key === 'f' || key === 'F') && document.fullscreenEnabled) {
        if (!e.repeat) this._fullscreen();
      } else return;
      e.preventDefault();
    }

    async _fullscreen() {
      try {
        if (document.fullscreenElement) await document.exitFullscreen();
        else await this.requestFullscreen();
      } catch (error) { console.warn('[deck-stage] Fullscreen unavailable', error); }
    }

    // Public API ------------------------------------------------------------

    /** Current slide index (0-based). */
    get index() { return this._index; }
    /** Total slide count. */
    get length() { return this._slides.length; }
    get step() { return this._step; }
    get steps() { return steps(this._slides[this.index]); }
    goTo(i, step = 0) { this._go(i, step); }
    next() { this._move(1, 'api'); }
    prev() { this._move(-1, 'api'); }
    reset() { this._go(0); }
  }

  customElements.define('deck-stage', DeckStage);
})();
