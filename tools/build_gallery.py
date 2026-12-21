"""Rebuild the offline gallery with Pillow, Node, playwright-core and Chrome/Edge."""
import argparse
import json
import subprocess
import tempfile
from html import escape
from math import cos, sin
from pathlib import Path

if __package__:
    from .compose_deck import GALLERY, ROOT, SKILL, asset, bundle, init, read, registry, validate_registry
else:
    from compose_deck import GALLERY, ROOT, SKILL, asset, bundle, init, read, registry, validate_registry

VALIDATOR = SKILL / "scripts/validate_deck.cjs"

STUDIES = json.loads(read(ROOT / "tools/gallery_studies.json"))


def cover_mark(key, palette):
    """Draw a 600-unit cover illustration with the theme's own inks."""
    a, b, c, g, s = (palette[k] for k in ("accent", "ink", "accentAlt", "ground", "surface"))
    parts = []

    def draw(tag, attrs, fill, stroke=None, width=1, angle=0, opacity=1):
        rotation = f' transform="rotate({angle} 300 300)"' if angle else ""
        line = f' stroke="{stroke}" stroke-width="{width}"' if stroke else ""
        parts.append(f'<{tag} {attrs} fill="{fill}"{line}{rotation} opacity="{opacity}"/>')

    def box(x, y, w, h, color, radius=0, **kw):
        draw("rect", f'x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}"', color, **kw)

    def dot(x, y, r, color, **kw):
        draw("circle", f'cx="{x}" cy="{y}" r="{r}"', color, **kw)

    def path(d, color="none", **kw):
        draw("path", f'd="{d}"', color, **kw)

    def line(d, color, width, **kw):
        path(d, stroke=color, width=width, **kw)

    if key == "grid-waves":
        box(30, 30, 540, 312, a)
        line("M100 186H490M374 72L488 186 374 300", g, 44)
        for y in range(395, 570, 45):
            line(f"M30 {y}q45 -36 90 0t90 0t90 0t90 0t90 0t90 0", b, 14)
    elif key == "blueprint-arch":
        for i in range(30, 580, 45):
            line(f"M30 {i}H570M{i} 30V570", a, 1, opacity=.32)
        for r in range(55, 230, 42):
            line(f"M{300-r} 525V280a{r} {r} 0 0 1 {2*r} 0V525", a, 8)
        line("M30 525H570M300 30V570M30 280H570", b, 3)
        for x in (77, 523):
            dot(x, 280, 10, g, stroke=b, width=3)
    elif key == "bars-stair":
        for i in range(6):
            box(40+i*89, 464-i*72, 74, 86+i*72, a if i < 5 else c)
            box(40+i*89, 422-i*72, 74, 12, b)
        line("M40 60H210M40 87H124", b, 10)
    elif key == "tufte-scatter":
        line("M60 44V540H560", b, 3)
        for i in range(10):
            line(f"M{80+i*50} 540v13M47 {70+i*50}h13", b, 3)
        for i in range(68):
            x = 85 + i*7
            dot(x, 481-i*5.4+90*sin(i*8)*cos(i*1.3), 7+i%4, c, opacity=.74)
        line("M80 489L560 106", a, 5)
        dot(424, 108, 23, g, stroke=a, width=6)
    elif key == "braun-dial":
        box(16, 16, 568, 568, s, 58)
        for i in range(60):
            line("M300 50V86" if i%5 == 0 else "M300 50V66", b, 7 if i%5 == 0 else 3, angle=i*6)
        dot(300, 300, 192, b)
        dot(300, 300, 159, c)
        line("M300 110V285", a, 24, angle=48)
        dot(300, 300, 28, a)
    elif key == "poster-blocks":
        box(30, 30, 540, 540, a)
        for i in range(3):
            path(f"M60 {60+i*165}h480l-155 142H60Z", g)
        dot(469, 459, 75, b)
    elif key == "botanical-arch":
        path("M78 560V260a222 222 0 0 1 444 0V560Z", s, stroke=c, width=5)
        line("M278 560Q337 314 288 136", c, 6)
        for i in range(4):
            y = 512-i*85
            path(f"M300 {y}q-140 -6 -165 -112q126 12 165 112", a)
            path(f"M307 {y-26}q130 -8 155 -120q-123 18 -155 120", a, opacity=.73)
        path("M295 183Q239 138 290 66Q348 126 295 183", c)
    elif key == "zen-circle":
        for i in range(15):
            line(f"M{425+i*2} 115C{100-i*3} -50 -32 510 310 {490+i*3}Q530 520 518 {225-i*5}", c, 5)
        box(411, 409, 108, 108, a)
        line("M435 431h60v64h-60zM465 432v62M435 462h60", g, 5)
    elif key == "book-spine":
        for i, h in enumerate((415, 493, 466, 390, 515, 440)):
            x = 43+i*87
            box(x, 556-h, 80, h, (b, c, a)[i%3], 6)
            line(f"M{x+9} 503h62m-62 13h62M{x+9} {598-h}h62", g, 4)
            dot(x+40, 644-h, 13, g)
    elif key == "gallery-frame":
        box(52, 35, 496, 530, s, stroke=b, width=10)
        box(122, 98, 356, 404, c)
        dot(300, 300, 142, a)
        path("M300 158A142 142 0 0 0 300 442Z", g)
        path("M300 158L442 300 300 442Z", b)
    elif key == "court-lines":
        box(105, 30, 390, 540, "none", stroke=b, width=6)
        line("M156 30V570M444 30V570M156 146H444M156 454H444M300 146V454M68 300H532", b, 5)
        dot(382, 222, 68, a)
        line("M348 165Q400 220 348 279M416 165Q364 220 416 279", g, 5)
    elif key == "warm-orbit":
        for i in range(24):
            box(284, 28, 32, 52, c, 4, angle=i*15)
        dot(300, 300, 231, g, stroke=c, width=24)
        for i in range(6):
            line("M300 300V80", c, 22, angle=i*60)
        dot(300, 300, 71, a)
        dot(300, 300, 29, g)
        line("M300 300L455 441", b, 32)
        dot(455, 441, 38, a)
    elif key == "broadsheet-cols":
        line("M34 45H566M34 137H566M34 553H566", b, 8)
        for x in range(44, 550, 43):
            box(x, 65, 32, 52, b)
        box(36, 163, 342, 189, a)
        path("M36 352L165 202 220 266 284 235 378 352Z", s)
        for i in range(3):
            for j in range(0 if i == 2 else 11, 21):
                box(36+i*182, 165+j*18, 110 if j%5 == 0 else 162, 6, b)
    elif key == "sky-layers":
        for i, color in enumerate((c, a, s)):
            path(f"M22 {365-i*88}l556 -128 -218 215 -112 -70Z", color, stroke=c, width=3)
        path("M248 206L578 61 303 237 269 326Z", c)
    elif key == "mist-petals":
        for i in range(12):
            draw("ellipse", 'cx="300" cy="181" rx="76" ry="151"', a if i%2 else c,
                 angle=i*30, opacity=.34, stroke=s, width=3)
        dot(300, 300, 63, s)
        dot(300, 300, 22, c)
    elif key == "glow-orb":
        for r in range(276, 125, -5):
            dot(300, 300, r, a, opacity=.045)
        dot(300, 300, 128, c)
        path("M300 181Q309 291 419 300Q309 309 300 419Q291 309 181 300Q291 291 300 181", s)
    elif key == "ice-cube":
        path("M300 30L540 164V432L300 570 60 432V164Z", s, stroke=c, width=7)
        path("M60 164L300 299 540 164V432L300 570 60 432Z", a, opacity=.23)
        for i in range(4):
            line(f"M60 {164+i*89}l240 135 240 -135", a, 5)
            line(f"M{60+i*80} {164+i*45}l240 -134M{540-i*80} {164+i*45}l-240 -134", c, 4)
        line("M300 299V570", c, 7)
    elif key == "violet-grid":
        for i in range(9):
            x, y = 118+i%3*182, 118+i//3*182
            box(x-80, y-80, 160, 160, a if i in (0, 4, 5, 7) else s, 44)
            if i in (0, 4, 5, 7):
                line(f"M{x-45} {y}l32 32 58 -65", g, 17)
            else:
                dot(x, y, 19, c)
    elif key == "notebook-cards":
        for angle, color in [(-14, c), (12, a), (0, s)]:
            box(114, 68, 372, 464, color, 18, angle=angle, stroke=b, width=5)
        for y in range(144, 484, 68):
            line(f"M94 {y}h48M224 {y}H440", b, 7)
            box(165, y-16, 32, 32, a if y<340 else g, stroke=b, width=3)
    elif key == "prism-ribbon":
        for i in range(15):
            path(f"M{30+i*11} 515L300 {46+i*8} 570 515Z", g, stroke=a if i<8 else c, width=5)
        path("M300 158L570 515H410Z", b)
    elif key == "command-keys":
        for angle, color in [(-15, a), (12, c), (0, s)]:
            box(90, 90, 420, 420, color, 88, angle=angle, stroke=b, width=4)
        line("M250 250H195a55 55 0 1 1 55 -55V405a55 55 0 1 1 -55 -55H405"
             "a55 55 0 1 1 -55 55V195a55 55 0 1 1 55 55Z", a, 25)
    elif key == "teal-nodes":
        for i in range(6):
            line("M300 300L300 66 502 183 300 300", a, 5, angle=i*60)
            dot(300, 66, 40, s, stroke=c, width=8, angle=i*60)
            dot(300, 66, 13, c, angle=i*60)
        dot(300, 300, 78, a)
        dot(300, 300, 41, g)
    elif key == "forest-halo":
        for r in range(112, 271, 9):
            dot(300, 290, r, "none", stroke=c, width=5, opacity=(280-r)/180)
        for x, y, h in [(128, 285, 230), (449, 222, 303), (300, 117, 440)]:
            path(f"M{x} {y}l{h*.34} {h}h{-h*.68}Z", g, stroke=a, width=6)
    elif key == "sensor-bars":
        for i in range(12):
            for j in range((4, 7, 11, 16, 13, 8, 6, 10, 13, 9, 5, 3)[i]):
                box(33+i*45, 530-j*32, 37, 24, c if j>11 else a, 3, opacity=.45+j*.035)
        line("M33 124H566", b, 4)
    elif key == "velo-wave":
        for i in range(13):
            line(f"M12 {360+i*14}h95l48 -95 66 132 95 -309 75 272h66l42 -97 50 97h40",
                 a if i else c, 6, opacity=1-i*.063)
    elif key == "star-chart":
        for r in (80, 165, 256):
            dot(300, 300, r, "none", stroke=a, width=2)
        for i in range(12):
            line("M300 24V65", c, 4, angle=30*i)
        for i in range(110):
            dot(300, 300-(i*97)%250, 1+i%4, b, angle=i*137)
        line("M104 309L214 188 321 284 405 120 472 349 330 440", a, 5)
        for x, y in [(104,309), (214,188), (321,284), (405,120), (472,349), (330,440)]:
            dot(x, y, 14, c)
    elif key == "sound-bars":
        for i in range(24):
            h = int(48+205*sin(i*.36)**2)
            box(11+24*i, 300-h, 18, 2*h, a if i%3 else b)
        box(0, 287, 600, 26, g)
    elif key == "brute-slash":
        for x in (22, 141, 260):
            path(f"M{x} 550l210 -500h104l-210 500Z", a)
        path("M22 365L578 162V230L22 433Z", b)
    elif key == "candy-blocks":
        for i, color in enumerate((a, c, b)):
            box(48+174*i, 65+i*69, 156, 338, color, 78)
            box(105+174*i, 403+i*69, 42, 49, b, 14)
            line(f"M84 {204+i*69}v-56q0 -46 46 -46", s, 13)
    elif key == "route-map":
        for i in range(5):
            line(f"M20 {90+i*105}H580M{90+i*105} 20V580", b, 2, opacity=.28)
        route = "M90 510V300H300V90H510V405"
        line(route, g, 56)
        line(route, c, 32)
        for x, y in [(90,510), (90,300), (300,300), (300,90), (510,90), (510,405)]:
            dot(x, y, 28, g, stroke=b, width=10)
        dot(510, 405, 15, c)
    elif key == "spectra-prism":
        for i in range(18):
            path("M300 300L570 214V286Z", a if i%2 else b, angle=20*i)
        dot(300, 300, 91, g)
        dot(300, 300, 53, b)
    elif key == "festival-stripes":
        for i in range(4):
            for j in range(4):
                x, y = 32+i*134, 32+j*134
                box(x, y, 134, 134, a if (i+j)%2 else c)
                for k in range(4):
                    d = f"M{x+16+34*k} {y}v134" if (i+j)%2 else f"M{x} {y+16+34*k}h134"
                    line(d, b if k == 0 else g, 12)
    elif key == "mosaic-tiles":
        for i in range(8):
            for j in range(8):
                x, y = 32+i*68, 32+j*68
                box(x, y, 63, 63, (a, b, c, s)[(i//2+j//2)%4])
                if (i+j)%2:
                    path(f"M{x} {y}h63v63Z", g)
    elif key == "halftone-ring":
        dot(300, 300, 275, a)
        for i in range(-12, 13):
            for j in range(-12, 13):
                radius = 13-2.7*abs(8-(i*i+j*j)**.5)
                if radius > 0:
                    dot(300+i*23, 300+j*23, radius, b)
    elif key == "arcade-rocket":
        rows = ("....c....", "...ccc...", "...aaa...", "..aaaaa..", "..abbba..", "..abgba..",
                "..abbba..", ".caaaaac.", "ccaaaaacc", "cc.aaa.cc", "c..ccc..c", "...cbc...", "....c....")
        for j, row in enumerate(rows):
            for i, bit in enumerate(row):
                if bit != ".":
                    box(111+i*42, 27+j*42, 42, 42, dict(a=a, b=b, c=c, g=g)[bit], angle=35)
        for x, y in [(90, 130), (480, 450), (278, 65), (330, 530)]:
            line(f"M{x-24} {y}h48m-24 -24v48", b, 12)
    elif key == "matrix-signal":
        for x in range(16):
            for y in range(16):
                hit = (x+2*y)%7 == 0 or (y%4 == 0 and x%4 == 0)
                dot(45+x*34, 45+y*34, 13, a if hit else c if x == 9 else s)
    else:
        raise ValueError(f"Unknown art style: {key}")
    return "".join(parts)


def artwork(theme):
    """Original vector marks in a square viewBox, ordered by registry ID."""
    key = STUDIES[theme["id"]]["artStyle"]
    a, b, c = (theme["palette"][k] for k in ("accent", "ink", "accentAlt"))
    if key == "swiss-ikb":
        shapes = ''.join(f'<path d="M{x} 0v210q0 90 90 90h110q90 0 90 90v210" '
                         f'fill="none" stroke="{a}" stroke-width="34"/>' for x in range(34, 305, 54))
    elif key == "swiss-red-ink":
        shapes = ''.join(f'<circle cx="300" cy="300" r="{r}" fill="none" stroke="{a if r>130 else b}" '
                         'stroke-width="18"/>' for r in range(30, 300, 32))
    elif key == "editorial-warm":
        shapes = f'<rect width="600" height="600" fill="{a}"/><circle cx="365" cy="200" r="136" fill="#F5F1E8"/>'
        shapes += ''.join(f'<path d="M0 {y} Q200 {y-170} 300 {y} Q440 {y-130} 600 {y} V600H0Z" '
                          f'fill="{b}" stroke="#F5F1E8" stroke-width="3"/>' for y in range(384, 600, 18))
    elif key == "monocle-journal":
        shapes = f'<circle cx="300" cy="240" r="180" fill="{a}"/>'
        shapes += ''.join(f'<path d="M0 {y}q75 -60 150 0t150 0t150 0t150 0" fill="none" '
                          f'stroke="{b}" stroke-width="15"/>' for y in range(300, 570, 34))
    elif key == "meridian-light":
        shapes = ''.join(f'<g transform="translate({x} {y}) rotate({r} 200 125)">'
                         f'<rect width="400" height="250" rx="30" fill="{color}"/>'
                         '<circle cx="62" cy="62" r="25" fill="#fff"/>'
                         '<path d="M40 195h170m40 0h100" stroke="#fff" stroke-width="14"/></g>'
                         for x, y, r, color in [(50, 88, -19, a), (142, 244, 12, c)])
    elif key == "apple-stage":
        shapes = ''.join(f'<rect x="{28+i*43}" y="{300-h}" width="30" height="{h*2}" rx="15" '
                         f'fill="hsl({200+i*5} 85% 55%)"/>' for i, h in enumerate(
                             (28, 77, 130, 64, 173, 272, 150, 98, 215, 147, 68, 94, 30)))
    elif key == "linear-obsidian":
        shapes = ''.join(f'<path d="M70 {y}l230 -106 230 106-230 106Z" fill="#15171D" '
                         f'stroke="{a}" stroke-width="4"/>' for y in range(460, 120, -34))
    elif key == "pulse-radar":
        shapes = ''.join(f'<circle cx="300" cy="300" r="{r}" fill="none" stroke="{a}" '
                         'stroke-width="2"/>' for r in range(52, 290, 52))
        shapes += f'<path d="M300 300V40A260 260 0 0 1 560 300Z" fill="{a}" opacity=".25"/>'
        shapes += ''.join(f'<circle cx="{x}" cy="{y}" r="12" fill="{c}"/>' for x, y in [(424, 224), (207, 460), (329, 117)])
    elif key in ("acid-code", "tempo-vermilion"):
        shapes = ''.join(f'<path d="M{x} 60l155 240-155 240" stroke="{a if key=="acid-code" else b}" '
                         'fill="none" stroke-width="60"/>' for x in (38, 204, 370))
    elif key in ("retro-os-window", "overprint-dot"):
        rows = ("0011111100", "0111111110", "1100110011", "1111111111", "0011111100", "0110000110", "1100000011")
        colors = [a, c, "#00E5FF", "#39FF14"] if key == "overprint-dot" else [b, c, a]
        shapes = ''.join(f'<rect x="{26+x*55}" y="{100+y*55}" width="50" height="50" fill="{colors[y%len(colors)]}"/>'
                         for y, row in enumerate(rows) for x, bit in enumerate(row) if bit == "1")
    else:
        shapes = cover_mark(key, theme["palette"])
    return f'<svg viewBox="0 0 600 600" aria-hidden="true">{shapes}</svg>'


def chart(theme, metric, values):
    metric = escape(metric)
    if not all(isinstance(v, (int, float)) and 0 <= v <= 100 for v in values):
        raise ValueError("Expected numeric percentages")
    if theme["chassis"] in ("dark-instrument", "editorial-magazine"):
        points = [(100+i*310, 520-v*4) for i, v in enumerate(values)]
        path = " ".join(f"{x},{y}" for x, y in points)
        dots = "".join(f'<circle cx="{x}" cy="{y}" r="13" fill="var(--signal)"/>'
                       f'<text x="{x}" y="{y-38}">{v}%</text>'
                       f'<text x="{x}" y="555">0{i+1}</text>'
                       for i, ((x, y), v) in enumerate(zip(points, values)))
        return f"""<svg viewBox="0 0 820 600" role="img" aria-label="{metric}">
        <path d="M54 490H766M54 330H766M54 170H766" stroke="var(--border)"/>
        <polygon points="100,490 {path} 720,490" fill="var(--signal)" opacity=".12"/>
        <polyline points="{path}" stroke="var(--signal)" stroke-width="8" fill="none"/>
        <g fill="currentColor" font-size="36" text-anchor="middle">{dots}</g></svg>"""
    if theme["chassis"] in ("modern-product", "retro-pixel"):
        progress = "".join(f'<circle cx="410" cy="300" r="{r}" stroke="{color}" '
                           f'pathLength="100" stroke-dasharray="{v} 100" fill="none" '
                           f'stroke-width="34" transform="rotate(-90 410 300)"/>'
                           for r, color, v in [(218, "var(--surface-2)", 100),
                                               (218, "var(--accent)", values[-1])])
        return f"""<svg viewBox="0 0 820 600" role="img" aria-label="{metric}">
        {progress}<g fill="currentColor" text-anchor="middle">
        <text x="410" y="318" font-size="104" font-weight="bold">{values[-1]}%</text>
        <text x="410" y="380" font-size="30">ROUND 03</text></g></svg>"""
    bars = []
    for i, value in enumerate(values):
        x, height = 92 + 240*i, value*4
        bars.append(f'<rect x="{x}" y="{500-height}" width="150" height="{height}" '
                    f'fill="var(--accent)" opacity="{0.5+i*.25}"/>'
                    f'<text x="{x+75}" y="{470-height}">{value}%</text>'
                    f'<text x="{x+75}" y="558">0{i+1}</text>')
    return f"""<svg viewBox="0 0 820 600" role="img" aria-label="{metric}">
    <path d="M44 500H776M44 300H776M44 100H776" stroke="var(--border)" fill="none"/>
    <g fill="currentColor" font-size="36" text-anchor="middle">{''.join(bars)}</g></svg>"""


def showcase(t):
    study = STUDIES[t["id"]]
    series, title, sub, finding, copy, metric, values, action, *steps = study["study"]
    graphic = chart(t, metric, values)
    series, title, sub, finding, copy, metric, action = map(escape, (series, title, sub, finding, copy, metric, action))
    alt = " is-dark" if t["mode"] == "mixed" else ""
    items = "".join(f'<div class="step-item"><h3>{escape(verb)}</h3><p>{escape(detail)}</p></div>'
                    for verb, detail in (s.split("|", 1) for s in steps))
    bars = "".join(f'<div class="bar-row"><span>第 {i} 轮</span><i style="--value:{v}%"></i>'
                   f'<b>{v}%</b></div>' for i, v in enumerate(values, 1))
    kpis = "".join(f'<div class="kpi-item"><b class="kpi-val">{v}</b><span class="kpi-label">{label}</span></div>'
                   for v, label in [(f"{values[-1]}%", "本轮结果"), (f"{values[0]}%", "首轮基准"),
                                    (f"+{values[-1]-values[0]}", "提升百分点")])
    layout, guide = "L09", f'<div class="step-track">{items}</div>'
    if study.get("comparison"):
        left, before, right, after = map(escape, study["comparison"])
        layout, action = "L08", f"{left}与{right}"
        guide = f"""<div class="compare-grid">
          <div class="compare-col"><p class="eyebrow">A / 01</p><h3>{left}</h3><p>{before}</p></div>
          <div class="compare-col is-highlight"><p class="eyebrow">B / 02</p><h3>{right}</h3><p>{after}</p></div>
        </div>"""
    return f"""
<section class="slide" data-layout="L01" id="cover">
  <p class="cover-kicker">{series}</p><h1 class="cover-title">{title}</h1>
  <p class="cover-sub">{sub}</p><p class="cover-meta">VOL. {escape(t['code'])}　 /　 示例研究</p>
  <div class="cover-media">{artwork(t)}</div>
</section>
<section class="slide{alt}" data-layout="L03" id="finding">
  <div class="split-grid">
    <div class="split-copy"><p class="eyebrow">01 / OBSERVATION</p><h2>{finding.replace("，", "<br>")}</h2><p>{copy}</p></div>
    <figure class="split-media"><div class="shot-frame is-browser" data-bar="{series}　 /　 {metric}">
      {graphic}</div><figcaption class="shot-caption">{metric}　 /　 模拟数据</figcaption></figure>
  </div>
</section>
<section class="slide" data-layout="L07" id="metrics">
  <header class="slide-head"><p class="eyebrow">02 / RESULTS</p><h2>{metric}</h2></header>
  <div class="kpi-row">{kpis}</div><div class="bar-list">{bars}</div>
  <footer class="slide-footer"><span class="footer-left">{series}　 /　 模拟数据</span><span class="footer-right">03 / 04</span></footer>
</section>
<section class="slide{alt}" data-layout="{layout}" id="steps">
  <header class="slide-head"><p class="eyebrow">03 / FIELD GUIDE</p><h2>{action}</h2></header>
  {guide}
</section>"""

def gallery(data):
    validate_registry(data)
    cards = []
    options = []
    for c in data["chassis"]:
        options.append(f'<option value="{escape(c["id"])}">{escape(c["name"])} · {escape(c["nameEn"])}</option>')
    for t in data["themes"]:
        colors = "".join(f'<i style="background:{escape(t["palette"][k])}"></i>'
                         for k in ("ground", "surface", "ink", "accent", "accentAlt"))
        cards.append(f"""<button class="card" data-mode="{escape(t['mode'])}" data-family="{escape(t['chassis'])}"
 data-tags="{escape(' '.join(t['tags']))}" data-id="{escape(t['id'])}" data-name="{escape(t['name'])}">
 <img src="{escape(t['preview'])}" alt="{escape(t['nameEn'])} 四页预览">
 <span class="info"><span class="title"><small>{escape(t['code'])}</small>{escape(t['name'])}
 <span class="colors">{colors}</span></span>
 <strong>{escape(t['nameEn'])}</strong><span class="note">{escape(t['bestFor'])}</span></span>
</button>""")
    return (read(ROOT / "templates/gallery.html")
            .replace("<!-- count -->", str(len(data["themes"])))
            .replace("<!-- families -->", "".join(options))
            .replace("<!-- cards -->", "\n".join(cards)))


def montage(folder, target):
    from PIL import Image, ImageDraw

    canvas = Image.new("RGB", (1920, 1080))
    for i in range(4):
        with Image.open(folder / f"{i}-0.png") as frame:
            canvas.paste(frame.resize((960, 540), Image.Resampling.LANCZOS), ((i%2)*960, (i//2)*540))
    pen = ImageDraw.Draw(canvas)
    pen.line((960, 0, 960, 1080), "#a4a4a4", 2)
    pen.line((0, 540, 1920, 540), "#a4a4a4", 2)
    for quality in range(94, 59, -2):
        canvas.save(target, quality=quality, optimize=True)
        if target.stat().st_size <= 320000:
            return
    raise ValueError(f"Preview too large: {target}")


# Reuse the validator's browser and take each screenshot in its measured state.
RENDER = """
const { launch, validate } = require(process.argv[1]);
const { join } = require("node:path");
const { pathToFileURL } = require("node:url");
(async () => {
  const browser = await launch();
  try {
    const [root, gallery, screenshot, ...ids] = process.argv.slice(2);
    for (const id of ids) {
      const dir = join(root,id);
      const report = await validate(browser, join(dir,"index.html"), dir);
      console.log(id, JSON.stringify(report));
      if (report.errors.length || report.warnings.length || report.slides !== 4 || report.states !== 4) process.exitCode = 1;
    }
    if (!ids.length) {
      const page = await browser.newPage({viewport:{width:1440,height:900}});
      await page.goto(pathToFileURL(gallery).href);
      await page.screenshot({path:screenshot});
    }
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
"""


def write_deck(folder, css, slides):
    init(folder, css)
    path = folder / "index.html"
    html = read(path)
    start = html.index(">", html.index("<deck-stage")) + 1
    path.write_text(html[:start] + slides + html[html.index("</deck-stage>"):], encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screenshot", type=Path, default=ROOT / "output/v04-views/gallery-home.png")
    args = parser.parse_args()
    data = registry()
    index = GALLERY / "index.html"
    (GALLERY / "previews").mkdir(parents=True, exist_ok=True)
    args.screenshot.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for theme in data["themes"]:
            write_deck(Path(tmp) / theme["id"], bundle(data, theme), showcase(theme))
        command = ["node", "-e", RENDER, VALIDATOR, tmp, index, args.screenshot]
        subprocess.run([*command, *(t["id"] for t in data["themes"])], check=True)
        for theme in data["themes"]:
            target = asset(GALLERY, theme["preview"])
            montage(Path(tmp) / theme["id"], target)
            print(target, target.stat().st_size)
        index.write_text(gallery(data), encoding="utf-8")
        subprocess.run(command, check=True)


if __name__ == "__main__":
    main()
