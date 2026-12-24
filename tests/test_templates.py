"""Offline template contract and optional real-browser checks."""
import copy
from html.parser import HTMLParser
import json
from tools.compose_deck import bundle, validate_registry
from tools.build_gallery import STUDIES, artwork, gallery, showcase, write_deck
import os
import re
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT / "templates"
GALLERY = ROOT / "gallery"
COMPOSE = ROOT / "tools/compose_deck.py"
VALIDATE = ROOT / ".agents/skills/ppt-design-engineer/scripts/validate_deck.cjs"
DATA = json.loads((LIB / "registry.json").read_text(encoding="utf-8"))
LAYOUTS = [f"L{i:02}" for i in range(1, 11)]


def read(path):
    return path.read_text(encoding="utf-8")


def compose(*args):
    return subprocess.check_output([sys.executable, "-X", "utf8", COMPOSE, *args]).decode()


def jpeg_size(data):
    # Walk JPEG segments until the baseline or progressive frame header.
    if not data.startswith(b"\xff\xd8") or not data.endswith(b"\xff\xd9"):
        raise ValueError("Incomplete JPEG")
    pos = 2
    while pos < len(data):
        marker, size = struct.unpack_from(">HH", data, pos)
        if marker in (0xffc0, 0xffc2):
            height, width = struct.unpack_from(">HH", data, pos + 5)
            return width, height
        if marker == 0xffda or size < 2:
            break
        pos += 2 + size
    raise ValueError("Missing JPEG frame header")


class Templates(unittest.TestCase):
    def test_registry(self):
        self.assertEqual(DATA["schemaVersion"], "1.0")
        families = {c["id"] for c in DATA["chassis"]}
        self.assertEqual(len(DATA["chassis"]), 6)
        self.assertEqual(len(families), 6)
        counts = {"swiss-grid": 8, "editorial-magazine": 9, "modern-product": 8,
                  "dark-instrument": 9, "bold-poster": 8, "retro-pixel": 6}
        self.assertEqual(families, set(counts))
        for c in DATA["chassis"]:
            self.assertTrue(all(c[k] for k in ("name", "nameEn", "summary", "bestFor")))
            self.assertEqual(c["layouts"], LAYOUTS)
            self.assertEqual(c["css"], f"chassis/{c['id']}.css")
            self.assertEqual(sum(t["chassis"] == c["id"] for t in DATA["themes"]), counts[c["id"]])
        self.assertEqual([t["code"] for t in DATA["themes"]], [f"{i:02}" for i in range(1, 49)])
        self.assertEqual(len({t["id"] for t in DATA["themes"]}), 48)
        for t in DATA["themes"]:
            self.assertEqual(set(t), {"id", "code", "name", "nameEn", "chassis", "mode", "tags",
                                      "bestFor", "palette", "css", "preview"})
            self.assertIn(t["chassis"], families)
            self.assertIn(t["mode"], ("light", "dark", "mixed"))
            self.assertTrue(all(t[k] for k in ("name", "nameEn", "bestFor")))
            self.assertIsInstance(t["tags"], list)
            self.assertRegex(" ".join(t["tags"]), "[一-鿿]")
            self.assertRegex(" ".join(t["tags"]), "[a-zA-Z]")
            self.assertEqual(t["css"], f"themes/{t['id']}.css")
            self.assertEqual(t["preview"], f"previews/{t['id']}.jpg")
            for key in ("ground", "surface", "ink", "muted", "accent", "accentAlt"):
                self.assertRegex(t["palette"][key], r"^#[0-9a-fA-F]{6}$")

    def test_invalid_registry(self):
        for group, field, value in [
            ("chassis", "css", "../outside.css"), ("themes", "css", "C:/outside.css"),
            ("themes", "preview", "/outside.jpg"), ("themes", "preview", "previews/../x.jpg"),
            ("themes", "id", "../escape"), ("themes", "mode", "unknown"),
            ("themes", "palette", {"ink": "#111111;position:absolute"}),
        ]:
            data = copy.deepcopy(DATA)
            data[group][0][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                validate_registry(data)

    def test_css(self):
        self.assertIn(".slide.is-accent .shot-frame.is-browser::before { background: var(--bg); color: var(--ink); }",
                      read(LIB / "chassis/_base.css"))
        self.assertEqual({p.name for p in (LIB / "themes").glob("*.css")},
                         {f"{t['id']}.css" for t in DATA["themes"]})
        for entry in [*DATA["chassis"], *DATA["themes"], {"css": "chassis/_base.css"}]:
            css = read(LIB / entry["css"])
            self.assertNotRegex(css, r"@import|https?://")
            css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
            rules = re.findall(r"([^{}]+)\{([^{}]+)\}", css)
            self.assertTrue(rules)
            self.assertEqual(re.sub(r"[^{}]+\{[^{}]+\}", "", css).strip(), "")
            for selector, body in rules:
                self.assertTrue(selector.strip())
                for declaration in body.strip().rstrip(";").split(";"):
                    self.assertRegex(declaration.strip(), r"^[\w-]+:\s*\S")
                    self.assertEqual(declaration.count("("), declaration.count(")"))
            if entry["css"].startswith("chassis/"):
                for layout in LAYOUTS:
                    self.assertIn(f'[data-layout="{layout}"]', css)

    @unittest.skipUnless(os.getenv("PPTX_EXPORT_CHANNEL"), "Set PPTX_EXPORT_CHANNEL for Chrome/Edge")
    def test_accent_browser_header_contrast(self):
        script = """
        const { launch } = require(process.argv[1]);
        const styles = JSON.parse(require("node:fs").readFileSync(0, "utf8"));
        (async () => {
          const browser = await launch();
          try {
            const page = await browser.newPage();
            await page.setContent('<style></style><section class="slide is-accent" data-layout="L03">' +
              '<div class="shot-frame is-browser" data-bar="Sample"></div></section>');
            const results = await page.evaluate(styles => {
              const sheet = document.querySelector("style");
              const frame = document.querySelector(".shot-frame");
              return styles.map(css => {
                sheet.textContent = css;
                const header = getComputedStyle(frame, "::before");
                const slide = getComputedStyle(frame.parentElement);
                return [header.color, header.backgroundColor, slide.color, slide.backgroundColor];
              });
            }, styles);
            console.log(JSON.stringify(results));
          } finally { await browser.close(); }
        })();
        """
        styles = [bundle(DATA, theme) for theme in DATA["themes"]]
        colors = json.loads(subprocess.check_output(["node", "-e", script, VALIDATE],
                                                   input=json.dumps(styles).encode()))

        def luminance(rgb):
            self.assertRegex(rgb, r"^rgb\(\d+, \d+, \d+\)$")
            channels = [int(n) / 255 for n in re.findall(r"\d+", rgb)]
            r, g, b = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in channels]
            return .2126*r + .7152*g + .0722*b

        self.assertEqual(len(colors), 48)
        for theme, (fg, bg, ink, ground) in zip(DATA["themes"], colors):
            with self.subTest(theme=theme["id"]):
                self.assertEqual((fg, bg), (ink, ground))
                dark, light = sorted(map(luminance, (fg, bg)))
                self.assertGreaterEqual((light + .05) / (dark + .05), 4.5)

    @unittest.skipUnless(os.getenv("PPTX_EXPORT_CHANNEL"), "Set PPTX_EXPORT_CHANNEL for Chrome/Edge")
    def test_image_frame_contracts(self):
        script = """
        const { launch } = require(process.argv[1]);
        const styles = JSON.parse(require("node:fs").readFileSync(0, "utf8"));
        (async () => {
          const browser = await launch();
          try {
            const page = await browser.newPage();
            await page.setContent(
              '<style></style>' +
              '<section class="slide" data-layout="L03">' +
                '<div class="shot-frame is-photo"></div>' +
                '<div class="shot-frame is-browser" data-bar="Sample">' +
                  '<svg viewBox="0 0 20 10"><rect width="5" height="5" fill="#112233"/><rect x="6" width="5" height="5" fill="#112233"/></svg>' +
                '</div>' +
              '</section>' +
              '<section class="slide" data-layout="L04"><figure class="stage-media">' +
                '<div class="shot-frame is-photo"></div>' +
                '<div class="shot-frame is-browser" data-bar="Stage"></div>' +
              '</figure></section>' +
              '<section class="slide" data-layout="L05"><div class="media-grid cols-3">' +
                '<figure class="media-card"><div class="shot-frame is-photo"></div></figure>' +
                '<figure class="media-card"><div class="shot-frame is-browser" data-bar="Card"></div></figure>' +
                '<figure class="media-card"><div class="shot-frame is-doc"></div></figure>' +
              '</div></section>'
            );
            const results = await page.evaluate(styles => {
              const sheet = document.querySelector("style");
              const photos = [...document.querySelectorAll(".shot-frame.is-photo")];
              const browsers = [...document.querySelectorAll(".shot-frame.is-browser")];
              const secondRect = browsers[0].querySelector("rect:nth-of-type(2)");
              const stage = document.querySelector('[data-layout="L04"] .stage-media');
              const cards = [...document.querySelectorAll('[data-layout="L05"] .media-card')];
              const box = el => {
                const s = getComputedStyle(el);
                return {
                  bg: s.backgroundColor,
                  bgImage: s.backgroundImage,
                  outline: s.outlineStyle,
                  shadow: s.boxShadow,
                  pad: [s.paddingTop, s.paddingRight, s.paddingBottom, s.paddingLeft],
                  border: [s.borderTopWidth, s.borderRightWidth, s.borderBottomWidth, s.borderLeftWidth],
                  borderStyles: [s.borderTopStyle, s.borderRightStyle, s.borderBottomStyle, s.borderLeftStyle],
                };
              };
              return styles.map(css => {
                sheet.textContent = css;
                return {
                  photos: photos.map(box),
                  stage: box(stage),
                  cards: cards.map(box),
                  browsers: browsers.map(box),
                  rectFill: getComputedStyle(secondRect).fill,
                };
              });
            }, styles);
            console.log(JSON.stringify(results));
          } finally { await browser.close(); }
        })();
        """
        styles = [bundle(DATA, theme) for theme in DATA["themes"]]
        results = json.loads(subprocess.check_output(["node", "-e", script, VALIDATE],
                                                     input=json.dumps(styles).encode()))
        self.assertEqual(len(results), 48)
        zero = ["0px", "0px", "0px", "0px"]
        for theme, res in zip(DATA["themes"], results):
            with self.subTest(theme=theme["id"]):
                for photo in res["photos"]:
                    self.assertEqual(photo["pad"], zero)
                    self.assertEqual(photo["border"], zero)
                    self.assertEqual(photo["bg"], "rgba(0, 0, 0, 0)")
                    self.assertEqual(photo["bgImage"], "none")
                    self.assertEqual(photo["outline"], "none")
                    self.assertEqual(photo["shadow"], "none")
                self.assertEqual(res["stage"]["border"], zero)
                self.assertEqual(res["stage"]["bg"], "rgba(0, 0, 0, 0)")
                self.assertEqual(res["stage"]["bgImage"], "none")
                self.assertEqual(res["stage"]["shadow"], "none")
                self.assertEqual(res["stage"]["pad"],
                                 ["16px", "16px", "16px", "16px"] if theme["chassis"] == "modern-product" else zero)
                for card in res["cards"]:
                    self.assertEqual(card["bg"], "rgba(0, 0, 0, 0)")
                    self.assertEqual(card["bgImage"], "none")
                    self.assertEqual(card["shadow"], "none")
                    if theme["chassis"] == "swiss-grid":
                        self.assertEqual(card["border"][1:], ["0px", "0px", "0px"])
                        self.assertEqual(card["pad"][1:], ["0px", "0px", "0px"])
                    else:
                        self.assertEqual(card["border"], zero)
                        self.assertEqual(card["pad"], zero)
                for frame in res["browsers"]:
                    self.assertNotIn("0px", frame["border"])
                    self.assertNotIn("none", frame["borderStyles"])
                self.assertEqual(res["rectFill"], "rgb(17, 34, 51)")

    def test_showcase_escapes_text(self):
        raw, safe = '<b>"A&B"</b>', '&lt;b&gt;&quot;A&amp;B&quot;&lt;/b&gt;'
        for theme in DATA["themes"]:
            study = dict(STUDIES[theme["id"]])
            study["study"] = [raw, raw, raw, raw + "，后", raw, raw, [30, 50, 70], raw, raw + "|" + raw]
            if study.get("comparison"):
                study["comparison"] = [raw] * 4
            with self.subTest(theme=theme["id"]), patch.dict(STUDIES, {theme["id"]: study}):
                html = showcase(theme)
                self.assertNotIn(raw, html)
                self.assertIn(f'<h2>{safe}<br>后</h2>', html)
                self.assertIn(f'data-bar="{safe}　 /　 {safe}"', html)
                self.assertIn(f'aria-label="{safe}"', html)
                self.assertIn(f'<h3>{safe}</h3><p>{safe}</p>', html)

    def test_gallery(self):
        html = read(GALLERY / "index.html")
        self.assertEqual(html, gallery(DATA))
        self.assertEqual(html.count('<button class="card"'), 48)
        self.assertEqual(re.findall(r'data-id="([^"]+)"', html), [t["id"] for t in DATA["themes"]])
        self.assertEqual(set(STUDIES), {t["id"] for t in DATA["themes"]})
        self.assertEqual(len({study["artStyle"] for study in STUDIES.values()}), 48)
        self.assertEqual(len({artwork(t) for t in DATA["themes"]}), 48)
        self.assertEqual({p.name for p in (GALLERY / "previews").glob("*.jpg")},
                         {f"{t['id']}.jpg" for t in DATA["themes"]})
        links = {"src": [], "href": []}

        class GalleryParser(HTMLParser):
            def handle_starttag(self, tag, attrs):
                for name, value in attrs:
                    if name in links:
                        links[name].append(value)

        parser = GalleryParser()
        parser.feed(html)
        parser.close()
        self.assertEqual(links["href"], ["https://github.com/Fanghj256/ppt-design-engineer"])
        self.assertEqual(links["src"], [t["preview"] for t in DATA["themes"]])
        for link in links["src"]:
            data = (GALLERY / link).read_bytes()
            self.assertLessEqual(len(data), 320000)
            self.assertEqual(jpeg_size(data), (1920, 1080))

    def test_pages_workflow(self):
        path = ROOT / ".github/workflows/pages.yml"
        self.assertTrue(path.is_file())
        workflow = read(path)
        for declaration in ("pages: write", "id-token: write", "path: gallery",
                            "uses: actions/upload-pages-artifact", "uses: actions/deploy-pages"):
            self.assertIn(declaration, workflow)

    def test_compose(self):
        listing = compose("--list")
        for theme in DATA["themes"]:
            self.assertIn(theme["id"], listing)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "deck 演示"
            css = Path(tmp) / "single.css"
            compose("--theme", "swiss-ikb", "--init", folder)
            compose("--theme", "swiss-ikb", "--css-out", css)
            expected = "\n".join(read(LIB / path) for path in
                                 ("chassis/_base.css", "chassis/swiss-grid.css", "themes/swiss-ikb.css"))
            self.assertEqual(read(css), expected)
            self.assertEqual(read(folder / "deck.css"), expected)
            html = read(folder / "index.html")
            self.assertIn(expected, html)
            for name in ("deck-stage.js", "deck-editor.js"):
                self.assertIn(read(folder / name), html)

    @unittest.skipUnless(os.getenv("PPTX_EXPORT_CHANNEL"), "Set PPTX_EXPORT_CHANNEL for Chrome/Edge")
    def test_all_showcases_and_layouts(self):
        # Reuse the gallery's populated slots. Exercise the remaining layouts
        # once per family, including both comparison and process endings.
        slots = {}
        with tempfile.TemporaryDirectory() as tmp:
            expected = {}
            for theme in DATA["themes"]:
                slides = showcase(theme)
                if theme["mode"] == "mixed":
                    self.assertEqual(re.findall(r'<section class="slide is-dark" data-layout="(L..)"', slides),
                                     ["L03", "L08" if STUDIES[theme["id"]].get("comparison") else "L09"])
                write_deck(Path(tmp) / theme["id"], bundle(DATA, theme), slides)
                expected[theme["id"]] = 4
                for section in re.findall(r"<section .*?</section>", slides, re.S):
                    code = re.search(r'data-layout="(L..)"', section)[1]
                    slots.setdefault(code, section.replace("slide is-dark", "slide").replace('id="steps"', f'id="{code}"'))

            frame = '<div class="shot-frame"><svg viewBox="0 0 500 300"><circle cx="250" cy="150" r="110"/></svg></div>'
            card = f'<figure class="media-card">{frame}<figcaption class="shot-caption">现场</figcaption></figure>'
            for code, body in {
                "L02": '<p class="sec-num">01</p><h2 class="sec-title">现场</h2><p class="sec-desc">观察动线</p>',
                "L04": f'<h2 class="slide-head">入口</h2><figure class="stage-media">{frame}</figure>',
                "L05": f'<h2 class="slide-head">记录</h2><div class="media-grid cols-3">{card*3}</div>',
                "L06": '<p class="quote-kicker">速记</p><p class="quote-text">先看路标</p><p class="quote-attr">访谈</p>',
                "L10": '<p class="closing-kicker">小结</p><h2 class="closing-title">下一站</h2>'
                       '<ul class="closing-points"><li>调整路标</li></ul><p class="closing-cta">复测</p>',
            }.items():
                slots[code] = f'<section class="slide" data-layout="{code}" id="{code}">{body}</section>'
            self.assertCountEqual(slots, LAYOUTS)
            for family in DATA["chassis"]:
                key = family["id"]
                theme = next(t for t in DATA["themes"] if t["chassis"] == key)
                write_deck(Path(tmp) / key, bundle(DATA, theme), "".join(slots[k] for k in LAYOUTS))
                expected[key] = 10

            script = """
            const { launch, validate } = require(process.argv[1]);
            const { join } = require("node:path");
            (async () => {
              const browser = await launch();
              try {
                for (const key of process.argv.slice(3)) {
                  const report = await validate(browser, join(process.argv[2], key, "index.html"));
                  console.log(JSON.stringify([key, report]));
                }
              } finally { await browser.close(); }
            })();
            """
            output = subprocess.check_output(["node", "-e", script, VALIDATE, tmp, *expected])
            reports = dict(json.loads(line) for line in output.splitlines())
            self.assertEqual(reports.keys(), expected.keys())
            for key, count in expected.items():
                with self.subTest(deck=key):
                    self.assertEqual(reports[key], dict(slides=count, states=count, errors=[], warnings=[]))

    @unittest.skipUnless(os.getenv("PPTX_EXPORT_CHANNEL"), "Set PPTX_EXPORT_CHANNEL for Chrome/Edge")
    def test_validator(self):
        with tempfile.TemporaryDirectory() as tmp:
            compose("--theme", "swiss-ikb", "--init", tmp)
            path = Path(tmp) / "index.html"

            def check(code):
                proc = subprocess.run(["node", VALIDATE, path, "--json"], capture_output=True)
                self.assertEqual(proc.returncode, code, (proc.stdout, proc.stderr))
                return json.loads(proc.stdout)

            self.assertEqual(check(0)["errors"], [])
            clean = read(path)
            wrapper = """
            <section id="wrapper" class="slide" data-layout="L04">
              <div style="position:absolute;inset:0;display:flex;align-items:start">Safe title</div>
              <footer class="slide-footer">Footer</footer>
            </section>
            """
            path.write_text(clean.replace("</deck-stage>", wrapper + "</deck-stage>"), encoding="utf-8")
            self.assertEqual(check(0)["warnings"], [])
            cases = """
            <section data-layout=" ">Missing ID</section>
            <section id="cover" data-layout="L03" style="opacity:0">Hidden</section>
            <section id="chart" class="slide" data-layout="L07">
              <svg style="position:absolute;top:0;left:0;overflow:visible" width="300" height="100">
                <text x="1950" y="60" id="offscreen">Label</text>
                <text x="200" y="1040"><tspan id="tiny" font-size="10">Value</tspan></text>
                <text x="40" y="40" aria-hidden="true" font-size="8" id="dot">•</text>
              </svg>
              <footer class="slide-footer">Footer</footer>
            </section>
            """
            path.write_text(clean.replace("</deck-stage>", cases + "</deck-stage>"), encoding="utf-8")
            report = check(1)
            warnings = "\n".join(report["warnings"])
            self.assertIn("Slide 2 step 0: Missing data-layout", warnings)
            self.assertEqual(warnings.count("unique slide id"), 3)
            errors = "\n".join(report["errors"])
            for issue in ("Active slide is invisible", "Outside stage offscreen",
                          "Tiny text tiny", "Footer collision tiny"):
                self.assertIn(issue, errors)
            self.assertNotIn("Tiny text dot", errors)

            path.write_text(clean.replace('class="cover-title"', 'class="cover-title" style="width:3000px"'),
                            encoding="utf-8")
            self.assertIn("Overflow", "\n".join(check(1)["errors"]))
            extra = """
            <section class="slide" id="broken" data-steps="1">
              <style>#broken[data-step="0"] div { display:none }</style>
              <div style="width:3000px;font-size:12px">Too wide</div>
              <div style="position:absolute;bottom:34px">Collision</div>
              <footer class="slide-footer">Footer</footer>
              <img src="missing.png" alt="missing">
            </section>
            """
            path.write_text(clean.replace("</deck-stage>", extra + "</deck-stage>"), encoding="utf-8")
            report = check(1)
            self.assertEqual(report["states"], 3)
            self.assertTrue(report["warnings"])
            errors = "\n".join(report["errors"])
            for issue in ("Overflow", "Outside stage", "Tiny text", "Footer collision", "Broken image"):
                self.assertIn("Slide 2 step 1: " + issue, errors)
            self.assertNotIn("Slide 2 step 0: Tiny text", errors)
