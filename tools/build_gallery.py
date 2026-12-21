"""Rebuild the offline gallery with Pillow, Node, playwright-core and Chrome/Edge."""
import argparse
import json
import subprocess
import tempfile
from html import escape
from pathlib import Path

from PIL import Image, ImageDraw
from compose_deck import GALLERY, ROOT, SKILL, asset, bundle, init, read, registry, validate_registry

VALIDATOR = SKILL / "scripts/validate_deck.cjs"

# Fictional studies. Each chart shows three successive observations of one rate.
STUDIES = {
    "swiss-ikb": ("CITY / TRANSIT", "换乘之间", "早高峰的八分钟", "站台分流后，换乘更快",
                  "将等候区移到扶梯两侧，给下车乘客留出一条直行通道。", "八分钟内换乘率", (52, 68, 86),
                  "沿着乘客的脚步改造站台", "计时|记录换乘用时", "分流|分开进出人流", "复测|对比高峰时段"),
    "swiss-red-ink": ("WORKS / 04", "精度之内", "装配线上的质量控制", "在装配前发现偏差",
                      "首件测量改到工位旁，操作员可以在整批开工前调整夹具。", "一次装配合格率", (74, 85, 96),
                      "把检测移到工位旁", "取样|保留首件样本", "校准|调整夹具间距", "复核|抽检后续批次"),
    "editorial-warm": ("THE BOOK REVIEW", "书店入夜", "街角书房的夜间实验", "打烊前的第二场相遇",
                       "晚八点，店员把长桌留给附近的读者。有人带来刚读完的书，也有人只来听。", "夜读座位使用率", (38, 56, 82),
                       "一场夜读的三个时刻", "入席|各自挑一本书", "共读|读出喜欢的一段", "散场|给下位读者留信"),
    "monocle-journal": ("THE COAST ISSUE", "沿岸慢行", "港口城市的周末指南", "渡船接上了步道",
                        "从码头到旧市集，沿岸新开的三处入口让旅客可以步行完成最后一公里。", "旅客步行到达率", (42, 55, 73),
                        "从早市走到灯塔", "清晨|在鱼市吃早餐", "正午|乘渡船到对岸", "日落|沿堤岸去灯塔"),
    "meridian-light": ("MERIDIAN / PAY", "每笔有据", "小团队的自动对账工具", "流水自动匹配票据",
                       "系统按金额和商户匹配记录，财务只需复核存疑的条目。", "票据自动匹配率", (46, 71, 93),
                       "一笔支出如何入账", "采集|导入银行流水", "匹配|关联原始票据", "确认|复核异常金额"),
    "apple-stage": ("SOUND / STUDIO", "听见细节", "口袋里的录音室", "让说话声更清楚",
                    "在咖啡馆里录一段采访。打开人声增强，杯碟碰撞的声音就退到了背景里。", "盲听辨词正确率", (58, 76, 94),
                    "从灵感到成片", "轻触|立即开始录音", "降噪|保留人声细节", "分享|导出剪辑片段"),
    "linear-obsidian": ("BUILD / PIPELINE", "合并之前", "持续集成流水线复盘", "复用未变更的构建",
                         "按依赖关系生成缓存键。只修改界面时，后端无需重新编译。", "构建缓存命中率", (35, 63, 91),
                         "让改动范围决定构建范围", "识别|找出变更文件", "追踪|解析依赖关系", "执行|按需构建模块"),
    "pulse-radar": ("EDGE / TELEMETRY", "边缘脉搏", "跨区网络的延迟观测", "请求就近抵达节点",
                    "路由器根据最近一分钟的实测延迟选择入口，拥塞时自动切换线路。", "低于 50 ms 的请求占比", (57, 74, 95),
                    "从探测到切换", "采样|记录往返延迟", "评估|比较可用线路", "切换|验证新路由"),
    "acid-code": ("OPEN SOURCE / JAM", "开源现场", "第一次提交挑战赛", "第一条评论来得更早",
                  "维护者轮流值班，帮新贡献者在活动结束前完成第一次修改。", "当天收到反馈的比例", (32, 59, 89),
                  "带上电脑，加入协作", "选题|认领一个问题", "提交|附上验证步骤", "合并|回应评审意见"),
    "tempo-vermilion": ("TEMPO / RUN CLUB", "跑进晨光", "城市十公里训练营", "跟着自己的配速跑",
                        "按日常配速重新分组，每组安排一名领跑员，减少后半程掉队。", "全程跟组完成率", (54, 72, 88),
                        "下一次晨跑，从这里出发", "热身|慢走活动关节", "起跑|跟随分组节奏", "收尾|记录分段用时"),
    "retro-os-window": ("DESKTOP / LAB", "桌面工坊", "给旧电脑换张脸", "拖一拖，图标就归位",
                        "让图标吸附到最近的网格点，第一次动手的同学也能排出整齐的桌面。", "独立完成作品的比例", (44, 67, 92),
                        "拼一套自己的桌面", "描边|勾出图标轮廓", "上色|挑选四色调色板", "打包|导出主题文件"),
    "overprint-dot": ("ARCADE / PLAYTEST", "像素闯关", "街机试玩日记", "让跳跃时机看得见",
                      "起跳前一拍，地砖会亮起。玩家可以跟着节奏跳过第一道沟。", "首轮通关率", (25, 48, 78),
                      "把第一关拆成三拍", "观察|辨认发光地砖", "准备|走到平台边缘", "起跳|落在下一格"),
}


def artwork(theme):
    """Original vector marks in a square viewBox, ordered by registry ID."""
    key = theme["id"]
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
    else:
        rows = ("0011111100", "0111111110", "1100110011", "1111111111", "0011111100", "0110000110", "1100000011")
        colors = [a, c, "#00E5FF", "#39FF14"] if key == "overprint-dot" else [b, c, a]
        shapes = ''.join(f'<rect x="{26+x*55}" y="{100+y*55}" width="50" height="50" fill="{colors[y%len(colors)]}"/>'
                         for y, row in enumerate(rows) for x, bit in enumerate(row) if bit == "1")
    return f'<svg viewBox="0 0 600 600" aria-hidden="true">{shapes}</svg>'


def chart(theme, metric, values):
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


COMPARISONS = {
    "swiss-red-ink": ("整批送检", "生产结束后集中抽检，发现偏差时需要返查整批零件。",
                      "首件放行", "先检查第一件的尺寸，校准夹具后再启动批量生产。"),
    "apple-stage": ("原始录音", "保留咖啡馆的环境声，适合记录现场氛围。",
                    "人声增强", "降低持续的背景声，方便回听采访中的每一句话。"),
    "linear-obsidian": ("完整构建", "从头编译所有模块，用于正式发布前的全量验证。",
                        "增量构建", "只编译受影响的模块，缩短日常提交的反馈时间。"),
    "retro-os-window": ("自由摆放", "保留拖动结束时的位置，方便快速试排图案。",
                        "吸附网格", "松手后对齐到最近的交点，批量整理桌面图标。"),
}


def showcase(t):
    series, title, sub, finding, copy, metric, values, action, *steps = STUDIES[t["id"]]
    alt = " is-dark" if t["mode"] == "mixed" and t["id"] != "tempo-vermilion" else ""
    items = "".join(f'<div class="step-item"><h3>{verb}</h3><p>{detail}</p></div>'
                    for verb, detail in (s.split("|") for s in steps))
    bars = "".join(f'<div class="bar-row"><span>第 {i} 轮</span><i style="--value:{v}%"></i>'
                   f'<b>{v}%</b></div>' for i, v in enumerate(values, 1))
    kpis = "".join(f'<div class="kpi-item"><b class="kpi-val">{v}</b><span class="kpi-label">{label}</span></div>'
                   for v, label in [(f"{values[-1]}%", "本轮结果"), (f"{values[0]}%", "首轮基准"),
                                    (f"+{values[-1]-values[0]}", "提升百分点")])
    layout, guide = "L09", f'<div class="step-track">{items}</div>'
    if t["id"] in COMPARISONS:
        left, before, right, after = COMPARISONS[t["id"]]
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
      {chart(t, metric, values)}</div><figcaption class="shot-caption">{metric}　 /　 模拟数据</figcaption></figure>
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
      if (report.errors.length || report.states !== 4) process.exitCode = 1;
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
            folder = Path(tmp) / theme["id"]
            init(folder, bundle(data, theme))
            path = folder / "index.html"
            html = read(path)
            start = html.index(">", html.index("<deck-stage")) + 1
            path.write_text(html[:start] + showcase(theme) + html[html.index("</deck-stage>"):], encoding="utf-8")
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
