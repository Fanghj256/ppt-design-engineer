/* Browser half of export_pptx.py. Only run on trusted local decks. */
const { chromium } = require("playwright-core");
const { pathToFileURL, fileURLToPath } = require("node:url");
const { join } = require("node:path");
const { writeFileSync, readFileSync } = require("node:fs");

function measure(selector) {
  const slide = document.querySelector("deck-stage > section[data-deck-active]");
  const stage = slide.getBoundingClientRect();
  if (stage.x || stage.y || stage.width !== 1920 || stage.height !== 1080)
    throw Error("Expected a full 1920x1080 stage");

  const native = [], hidden = [], fallback = [], mask = [];
  const candidates = [...slide.querySelectorAll(selector ? "[data-pptx]," + selector : "[data-pptx]")];
  const selected = new Set(candidates);
  const visible = el => el.checkVisibility({ opacityProperty: true, visibilityProperty: true });
  const all = [...slide.querySelectorAll("*")];
  const label = el => el.id || el.localName + "@" + all.indexOf(el);
  const rect = ({ x, y, width, height }) => ({ x: x - stage.x, y: y - stage.y, width, height });
  const bounds = el => rect(el.getBoundingClientRect());
  class Unsupported extends Error {}
  function requireStyle(test, reason) {
    if (!test) throw new Unsupported(reason);
  }
  function color(value) {
    const match = /^rgb\((\d+), (\d+), (\d+)\)$/.exec(value);
    requireStyle(match, "expected opaque RGB, got " + value);
    return match.slice(1).map(Number);
  }
  function simple(el) {
    for (const pseudo of ["::before", "::after"]) {
      const content = getComputedStyle(el, pseudo).content;
      requireStyle(["none", "normal", '""'].includes(content), "generated content");
    }
    for (let node = el; node && node !== slide.parentElement; node = node.parentElement) {
      const s = getComputedStyle(node);
      requireStyle(s.transform === "none" && s.rotate === "none" && s.scale === "none" &&
        s.filter === "none" && s.clipPath === "none" && s.maskImage === "none" &&
        s.opacity === "1" && s.mixBlendMode === "normal" && s.zoom === "1",
        "transform, clipping, blending or transparency");
    }
  }

  function textStyle(el) {
    const s = getComputedStyle(el);
    requireStyle(s.writingMode === "horizontal-tb" && s.direction === "ltr" &&
      s.textTransform === "none" && s.textShadow === "none" && s.textDecorationLine === "none" &&
      !parseFloat(s.webkitTextStrokeWidth), "unsupported text effect or direction");
    return { node: all.indexOf(el), family: s.fontFamily, size: parseFloat(s.fontSize),
      bold: +s.fontWeight >= 600,
      italic: s.fontStyle === "italic", spacing: parseFloat(s.letterSpacing) || 0,
      color: color(s.webkitTextFillColor) };
  }
  function runs(el) {
    requireStyle([...el.querySelectorAll("*")].every(e => e.matches("span,br,b,strong,i,em")),
      "only plain text, inline spans and br are supported");
    const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    const lines = [];
    while (walker.nextNode()) {
      const node = walker.currentNode, parent = node.parentElement;
      if (!node.data.trim() || !visible(parent)) continue;
      simple(parent);
      const range = document.createRange();
      range.selectNodeContents(node);
      const boxes = [...range.getClientRects()].filter(b => b.width > 0);
      requireStyle(boxes.length === 1, "automatic wrapping or fragmented text, use explicit br");
      const s = getComputedStyle(parent);
      const text = s.whiteSpace === "normal" || s.whiteSpace === "nowrap"
        ? node.data.replace(/[ \t\r\n]+/g, " ").trim() : node.data;
      lines.push({ ...rect(boxes[0]), text, ...textStyle(parent) });
    }
    if (!lines.length) throw Error("Empty text: " + label(el));
    return lines;
  }
  function table(el) {
    const rows = [...el.rows];
    if (!rows.length || !rows[0].cells.length) throw Error("Empty table: " + label(el));
    requireStyle(!el.caption && getComputedStyle(el).borderCollapse === "collapse", "use border-collapse:collapse without caption");
    for (const node of [el, ...el.querySelectorAll("tr,thead,tbody,tfoot,colgroup,col")]) {
      const s = getComputedStyle(node);
      requireStyle(s.backgroundImage === "none" && s.backgroundColor === "rgba(0, 0, 0, 0)",
        "apply table backgrounds directly to cells");
    }
    return rows.map(row => {
      requireStyle(row.cells.length === rows[0].cells.length, "irregular table");
      return [...row.cells].map(cell => {
        simple(cell);
        const s = getComputedStyle(cell);
        requireStyle(visible(cell) && cell.colSpan === 1 && cell.rowSpan === 1 &&
          !cell.children.length && s.verticalAlign === "middle" && s.backgroundImage === "none",
          "expected plain, visible, unmerged, middle-aligned cells");
        const lines = cell.textContent.trim() ? runs(cell) : [];
        requireStyle(lines.length <= 1, "fragmented cell text");
        const edges = ["Left", "Right", "Top", "Bottom"].map(side => {
          const width = parseFloat(s["border" + side + "Width"]);
          if (!width) return null;
          requireStyle(s["border" + side + "Style"] === "solid", "only solid borders");
          return { width, color: color(s["border" + side + "Color"]) };
        });
        return { ...bounds(cell), ...textStyle(cell), text: lines[0]?.text || "",
          align: s.textAlign, left: parseFloat(s.paddingLeft), right: parseFloat(s.paddingRight),
          fill: s.backgroundColor === "rgba(0, 0, 0, 0)" ? null : color(s.backgroundColor), edges };
      });
    });
  }

  for (const el of candidates) {
    const name = label(el), kind = el.getAttribute("data-pptx") ?? "text";
    for (let p = el.parentElement; p !== slide; p = p.parentElement)
      if (selected.has(p)) throw Error("Nested marks: " + name);
    if (!["text", "table", "image", "static"].includes(kind) ||
        (kind === "table" && !el.matches("table")) || (kind === "image" && !el.matches("img")))
      throw Error("Invalid data-pptx: " + name + " / " + kind);
    if (!visible(el)) {
      if ([...el.querySelectorAll("*")].some(visible)) throw Error("Partly hidden: " + name);
      hidden.push(name);
      continue;
    }
    const box = bounds(el);
    if (kind === "static") {
      fallback.push({ name, ...box, reason: "explicit static" });
      continue;
    }
    try {
      simple(el);
      const obj = { kind, name, ...box };
      if (kind === "text") obj.lines = runs(el);
      if (kind === "table") obj.rows = table(el);
      if (kind === "image") {
        const s = getComputedStyle(el);
        requireStyle(s.backgroundImage === "none" && s.backgroundColor === "rgba(0, 0, 0, 0)" &&
          s.imageRendering === "auto" && s.objectFit === "fill" && s.borderRadius === "0px" && s.boxShadow === "none" &&
          ["Left", "Right", "Top", "Bottom"].every(side =>
            !parseFloat(s["padding" + side]) && !parseFloat(s["border" + side + "Width"])),
          "expected uncropped, undecorated image");
        requireStyle(/^(file:|data:image\/(png|jpeg);base64,)/i.test(el.currentSrc), "expected local PNG or JPEG");
        obj.src = el.currentSrc;
        obj.alt = el.alt;
      }
      for (const r of obj.lines || [obj]) {
        if (r.x < -1 || r.y < -1 || r.width <= 0 || r.height <= 0 ||
            r.x + r.width > 1921 || r.y + r.height > 1081)
          throw Error("Outside stage or empty: " + name);
      }
      native.push(obj);
      mask.push({ el, kind });
    } catch (err) {
      if (!(err instanceof Unsupported)) throw err;
      fallback.push({ name, ...box, reason: err.message, requested: kind });
    }
  }
  if ([...slide.childNodes].some(n => n.nodeType === 3 && n.data.trim()))
    fallback.push({ name: slide.id, ...bounds(slide), reason: "unmarked section text" });
  for (const el of all) {
    if (!visible(el) || el.closest("svg") && !el.matches("svg")) continue;
    let marked = false;
    for (let p = el; p !== slide; p = p.parentElement) if (selected.has(p)) marked = true;
    if (!marked && (el.matches("svg,canvas,img,video,table,iframe") ||
        [...el.childNodes].some(n => n.nodeType === 3 && n.data.trim())))
      fallback.push({ name: label(el), ...bounds(el), reason: "unmarked " + el.localName });
    else if (!marked && getComputedStyle(el).backgroundImage !== "none")
      fallback.push({ name: label(el), ...bounds(el), reason: "CSS background" });
  }
  // Save actual nodes, so we never mask a different selection on a later DOM.
  window.__pptxMask = mask;
  return { native, hidden, fallback };
}

// Ask Chromium which font actually drew each run, including CJK fallbacks.
async function resolveFonts(session, objects) {
  const { root } = await session.send("DOM.getDocument");
  const { nodeIds } = await session.send("DOM.querySelectorAll", {
    nodeId: root.nodeId, selector: "deck-stage > section[data-deck-active] *"
  });
  const cache = new Map();
  for (const obj of objects) {
    for (const run of obj.lines || obj.rows?.flat() || []) {
      const nodeId = nodeIds[run.node];
      if (!cache.has(nodeId)) {
        const { fonts } = await session.send("CSS.getPlatformFontsForNode", { nodeId });
        cache.set(nodeId, fonts.sort((a, b) => b.glyphCount - a.glyphCount).map(f => f.familyName));
      }
      run.browserFonts = cache.get(nodeId);
      if (run.text && !run.browserFonts.length) throw Error("Missing font for " + obj.name);
      run.font = run.browserFonts[0] || run.family.split(",")[0].replace(/["']/g, "");
      if (/heavy|black|bold/i.test(run.font)) run.bold = false;
      delete run.node;
    }
  }
}

async function capture(input, dir, channel, mode, selector) {
  const browser = await chromium.launch({ channel });
  try {
    const page = await browser.newPage({ viewport: { width: 1920, height: 1080 },
      offline: true, reducedMotion: "reduce", serviceWorkers: "block" });
    const session = await page.context().newCDPSession(page);
    await session.send("DOM.enable");
    await session.send("CSS.enable");
    const errors = [];
    page.on("pageerror", e => errors.push(e.message));
    page.on("requestfailed", r => errors.push(r.resourceType() + ": " + r.failure()?.errorText));
    await page.route(/^https?:/i, route => route.abort());
    await page.goto(pathToFileURL(input).href);
    await page.waitForSelector("deck-stage > section[data-deck-active]", { timeout: 5000 });
    const slides = await page.evaluate(() => {
      const decks = document.querySelectorAll("deck-stage");
      if (decks.length !== 1) throw Error("Expected one deck-stage");
      const ids = new Set();
      return [...decks[0].querySelectorAll(":scope > section")].map(el => {
        const steps = Number(el.dataset.steps ?? 0);
        if (!el.id || ids.has(el.id) || !Number.isSafeInteger(steps) || steps < 0)
          throw Error("Missing/duplicate id or invalid data-steps: " + el.id);
        ids.add(el.id);
        return { id: el.id, steps };
      });
    });
    const pages = [];
    if (!slides.length) throw Error("No slides");
    for (const [index, { id, steps }] of slides.entries()) {
      for (let step = mode === "steps" ? 0 : steps; step <= steps; step++) {
        const number = pages.length + 1;
        console.error("Slide %d: %s [%d]", number, id, step);
        await page.evaluate(async ({ index, step }) => {
          document.querySelector("deck-stage").goTo(index, step);
          await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
          const active = document.querySelector("section[data-deck-active]");
          await Promise.all([...active.querySelectorAll("img")].map(img => img.decode()));
          await document.fonts.ready;
          if ([...document.fonts].some(font => font.status === "error")) throw Error("Font load failed");
        }, { index, step });
        const result = await page.evaluate(measure, selector);
        await resolveFonts(session, result.native);
        await page.screenshot({ path: join(dir, number + ".png") });
        await page.evaluate(() => {
          for (const item of window.__pptxMask) {
            const { el, kind } = item;
            const nodes = kind === "text" ? [el, ...el.querySelectorAll("*")] : [el];
            item.styles = nodes.map(node => [node, node.getAttribute("style")]);
            for (const node of nodes) {
              if (kind === "text") node.style.setProperty("-webkit-text-fill-color", "transparent", "important");
              else node.style.setProperty("opacity", "0", "important");
            }
          }
        });
        await page.screenshot({ path: join(dir, number + "-base.png") });
        await page.evaluate(({ id, step }) => {
          for (const { styles } of window.__pptxMask)
            for (const [node, css] of styles)
              css === null ? node.removeAttribute("style") : node.setAttribute("style", css);
          const el = document.querySelector("section[data-deck-active]");
          if (el.id !== id || Number(el.dataset.step) !== step) throw Error("Stage changed during capture");
        }, { id, step });
        if (errors.length) throw Error(errors.join("\n"));
        for (const [i, obj] of result.native.entries()) {
          if (obj.kind !== "image") continue;
          const bytes = obj.src.startsWith("file:") ? readFileSync(fileURLToPath(obj.src))
            : Buffer.from(obj.src.split(",")[1], "base64");
          obj.file = number + "-" + i + ".img";
          writeFileSync(join(dir, obj.file), bytes);
          delete obj.src;
        }
        pages.push({ number, id, step, ...result });
      }
    }
    writeFileSync(join(dir, "capture.json"), JSON.stringify({
      browser: channel + " " + browser.version(), playwright: require("playwright-core/package.json").version,
      mode, pages
    }));
  } finally {
    await browser.close();
  }
}

capture(...process.argv.slice(2)).catch(err => { console.error(err); process.exitCode = 1; });
