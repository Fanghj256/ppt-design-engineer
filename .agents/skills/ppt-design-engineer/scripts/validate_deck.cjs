// MIT. Run only on trusted local HTML. NODE_PATH must resolve playwright-core.
const { pathToFileURL } = require("node:url");
const { join } = require("node:path");

async function launch() {
  const { chromium } = require("playwright-core");
  const preferred = process.env.PPTX_EXPORT_CHANNEL;
  const failures = [];
  for (const channel of preferred ? [preferred] : ["chrome", "msedge"]) {
    try {
      return await chromium.launch({ channel, headless: true });
    } catch (error) {
      failures.push(error.message);
    }
  }
  throw Error(failures.join("\n"));
}

// Executed inside the page. Measure text fragments as well as element boxes:
// a negative indent or a translated inline span need not increase scrollWidth.
async function inspect({ index, step }) {
  const stage = document.querySelector("deck-stage");
  stage.goTo(index, step);
  const slide = stage.querySelectorAll(":scope > section")[index];
  if (stage.index !== index || stage.step !== step) throw Error("Navigation failed");
  const images = [...slide.querySelectorAll("img")];
  await Promise.all(images.map(img => {
    img.loading = "eager";
    return img.decode().catch(() => {});
  }));
  await document.fonts.ready;
  await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));

  const errors = [], warnings = [];
  if (!step && !slide.dataset.layout?.trim())
    warnings.push("Missing data-layout");
  if (!step && document.querySelector("[data-deck-editor]") &&
      (!slide.id.trim() || [...stage.querySelectorAll(":scope > section")]
        .some(other => other !== slide && other.id === slide.id)))
    warnings.push("Editor requires a unique slide id");
  for (const img of images)
    if (!img.complete || !img.naturalWidth) errors.push("Broken image " + img.src);
  const visible = el => el.checkVisibility({ opacityProperty: true, visibilityProperty: true });
  if (!visible(slide)) errors.push("Active slide is invisible");
  const footer = slide.querySelector(".slide-footer");
  const safe = footer && visible(footer) && footer.getBoundingClientRect();
  for (const el of [slide, ...slide.querySelectorAll("*")]) {
    const svgText = el.matches("svg text, svg tspan");
    if (!visible(el) || (el.matches("svg *") && !svgText)) continue;
    const label = el.id || el.getAttribute("class") || el.localName;
    const box = el.getBoundingClientRect();
    if (el.clientWidth && el.clientHeight &&
        (el.scrollWidth > el.clientWidth + 3 || el.scrollHeight > el.clientHeight + 3))
      errors.push("Overflow " + label + " (" + el.scrollWidth + "×" + el.scrollHeight +
                  " in " + el.clientWidth + "×" + el.clientHeight + ")");
    const rects = [];
    for (const node of el.childNodes) {
      if (node.nodeType !== Node.TEXT_NODE || !node.textContent.trim() || el.matches("svg")) continue;
      const range = document.createRange();
      range.selectNodeContents(node);
      rects.push(...range.getClientRects());
    }
    const decorative = svgText && el.closest('[aria-hidden="true"]') && !/[\p{L}\p{N}]/u.test(el.textContent);
    if (!decorative && rects.length && parseFloat(getComputedStyle(el).fontSize) < 14)
      errors.push("Tiny text " + label);
    const media = el.matches("img,svg,video,canvas,iframe");
    const style = getComputedStyle(el);
    const paintedLeaf = !el.childElementCount && (style.backgroundColor !== "rgba(0, 0, 0, 0)" ||
      style.backgroundImage !== "none" || ["Top","Right","Bottom","Left"].some(side =>
        parseFloat(style["border" + side + "Width"]) > 0));
    if (media || svgText || paintedLeaf) rects.push(box);
    // A wide text container can leave the stage even when its glyphs fit.
    // Its unused space does not, however, obscure a footer.
    const bounds = rects.length ? [...rects, box] : rects;
    if (bounds.some(r => r.left < -2 || r.top < -2 || r.right > 1922 || r.bottom > 1082))
      errors.push("Outside stage " + label);
    if (safe && !footer.contains(el) &&
        rects.some(r => r.width && r.height && r.left < safe.right &&
          r.right > safe.left && r.bottom > safe.top && r.top < safe.bottom))
      errors.push("Footer collision " + label);
  }
  return { errors, warnings, steps: stage.steps };
}

async function validate(browser, file, captures) {
  const page = await browser.newPage({
    viewport: { width: 1920, height: 1080 }, reducedMotion: "reduce"
  });
  const report = { slides: 0, states: 0, errors: [], warnings: [] };
  page.on("pageerror", error => report.errors.push("Page error: " + error.message));
  page.on("console", msg => {
    if (msg.type() === "error") report.errors.push("Console: " + msg.text());
  });
  try {
    await page.goto(pathToFileURL(file).href);
    await page.addStyleTag({ content: "*,*::before,*::after{animation:none!important;transition:none!important}" });
    report.slides = await page.locator("deck-stage > section").count();
    if (!report.slides) throw Error("No deck-stage slides found");
    for (let index = 0; index < report.slides; index++) {
      let steps = 0;
      for (let step = 0; step <= steps; step++) {
        const result = await page.evaluate(inspect, { index, step });
        steps = result.steps;
        report.states++;
        for (const key of ["errors", "warnings"])
          for (const issue of result[key]) report[key].push("Slide " + (index+1) + " step " + step + ": " + issue);
        if (captures) await page.screenshot({ path: join(captures, index + "-" + step + ".png") });
      }
    }
  } catch (error) {
    report.errors.push(error.message);
  } finally {
    await page.close();
  }
  return report;
}

async function main(args) {
  const files = args.filter(arg => arg !== "--json");
  let browser, report;
  try {
    if (files.length !== 1) throw Error("Usage: node validate_deck.cjs [--json] deck.html");
    browser = await launch();
    report = await validate(browser, files[0]);
  } catch (error) {
    report = { slides: 0, states: 0, errors: [error.message], warnings: [] };
  } finally {
    if (browser) await browser.close();
  }
  const failed = report.errors.length > 0;
  if (args.includes("--json")) console.log(JSON.stringify(report));
  else {
    console.log(failed ? "FAIL" : "PASS", report.states, "states,", report.errors.length, "errors");
    for (const warning of report.warnings) console.log("WARN", warning);
    for (const error of report.errors) console.log("ERROR", error);
  }
  process.exitCode = failed ? 1 : 0;
}

module.exports = { launch, validate };
if (require.main === module) main(process.argv.slice(2));
