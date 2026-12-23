"""Build the two-page Chinese practice sheet from the final native score on Windows."""

import argparse
import csv
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

example = Path(__file__).resolve().parent


def draw(here, out):
    for name, f in [("UI", "msyh"), ("Bold", "msyhbd"), ("Semi", "msyh")]:
        pdfmetrics.registerFont(TTFont(name, "C:/Windows/Fonts/" + f + ".ttc", subfontIndex=0))
    labels = json.loads((example / "zh-CN.json").read_text(encoding="utf8"))["sections"]
    ink = "#1B282C"
    accent = "#096860"
    muted = "#465A5F"
    line = "#A9B9B9"
    light = "#ECF2F1"
    white = "#FFFFFF"
    W, H = A4
    scale = W / 840
    h = H / scale
    c = canvas.Canvas(str(out), pagesize=A4, pageCompression=1, invariant=1)
    c.setTitle("第9周　拨片的跨弦演奏")
    c.setAuthor("365togp")

    def text(x, y, t, size=12, f="UI", color=ink, align="left"):
        c.setFillColor(HexColor(color))
        c.setFont(f, size)
        {"left": c.drawString, "right": c.drawRightString, "center": c.drawCentredString}[align](
            x, h - y, t
        )

    def rect(x, y, w, hh, r=0, fill=None, outline=None, l=1):
        if fill:
            c.setFillColor(HexColor(fill))
        if outline:
            c.setStrokeColor(HexColor(outline))
        c.setLineWidth(l)
        c.roundRect(x, h - y - hh, w, hh, r, fill=bool(fill), stroke=bool(outline))

    def rule(x, y, x2, y2, color=line, width=1):
        c.setStrokeColor(HexColor(color))
        c.setLineWidth(width)
        c.line(x, h - y, x2, h - y2)

    items = [
        ("Daily", "0:00", "在⑥弦的低音与⑤弦、④弦、③弦之间交替拨弦，换弦时及时止音。"),
        ("Monday", "0:11", "从③弦直接跨到①弦，返回时保持上下交替拨弦。"),
        ("Tuesday", "0:24", "在⑤弦、④弦和②弦上重复同一指型，注意第３小节的把位变化。"),
        ("Wednesday", "0:37", "滑弦、勾弦时保持右手的节奏。最后一个音要弹足八分音符的时值。"),
        ("Thursday", "0:50", "从⑥弦和④弦换到⑤弦和③弦，注意每小节末尾的附点八分音符。"),
        ("Friday", "1:03", "滑向目标音时不要再次拨弦。第２、４小节末尾各有一个八分休止符。"),
        ("Saturday", "1:15", "每个和弦占两小节。后两小节延续前面的交替拨弦方式。"),
    ]
    with (example / "printed_tab.csv").open(encoding="utf8") as f:
        rows = list(csv.DictReader(f))
    count = 0

    def block(i, y):
        nonlocal count
        key, stamp, tip = items[i]
        day, title = labels[i]["day"], labels[i]["title"]
        daily = i == 0
        rect(32, y, 776, 236, 10, ink if daily else white, ink if daily else line, 1.25)
        rect(33, y + 1, 774, 48, 9, ink if daily else light)
        rect(33, y + 32, 774, 18, 0, ink if daily else light)
        rect(42, y + 9, 122, 32, 5, white if daily else ink)
        text(103, y + 30, day, 16, "Bold", ink if daily else white, "center")
        text(180, y + 31, title, 16, "Bold", white if daily else ink)
        fg = white if daily else muted
        text(572, y + 30, "音轨  " + stamp, 13, "Semi", fg)
        rule(652, y + 15, 652, y + 35, muted if daily else line)
        text(673, y + 30, ("120" if daily else "100") + " 拍/分", 13, "Bold", fg)
        rect(771, y + 16, 17, 17, 2, None, fg, 1.2)
        rect(40, y + 51, 760, 146, 3, white)
        path = here / f"print_{4 * i}.png"
        wi, he = Image.open(path).size
        dw = 742
        dh = dw * he / wi
        c.drawImage(str(path), 49, h - y - 124 - dh / 2, width=dw, height=dh)
        xy = json.loads((here / f"xy_{4 * i}.json").read_text())
        ref = [row for row in rows if row["exercise"] == key]
        for (x, finger), row in zip(xy, ref, strict=True):
            assert (str(finger) if finger > 0 else "-") == row["finger"]
            if row["chord"]:
                text(49 + x * dw / 1970 - 2, y + 65, row["chord"], 10.5, "Semi", ink)
            if finger > 0:
                text(49 + x * dw / 1970, y + 188, str(finger), 9, "Bold", accent, "center")
                count += 1
        if not daily:
            rule(49, y + 199, 791, y + 199, "#CFDAD9")
        text(49, y + 222, tip, 13.2, "Semi", white if daily else ink)

    def footer(p):
        rule(32, 1127, 808, 1127, ink, 1.8)
        text(32, 1151, "第 9 周　／　电吉他练习", 11, "Bold", muted)
        text(420, 1151, "制谱工具　alphaTab", 11, "UI", muted, "center")
        text(808, 1151, f"{p}   /   2", 12, "Bold", ink, "right")

    for p, indices in [(1, [0, 1, 2, 3]), (2, [4, 5, 6])]:
        c.scale(scale, scale)
        rect(32, 26, 98, 57, 7, ink)
        text(81, 63, "第 9 周", 22, "Bold", white, "center")
        text(148, 62, "拨片的跨弦演奏", 31, "Bold")
        text(149, 82, "右手强化　／　标准调弦", 14, "Semi", muted)
        text(808, 48, "音轨 09", 15, "Bold", accent, "right")
        text(808, 78, "每日必弹至周三" if p == 1 else "周四至周日", 15, "Semi", ink, "right")
        rule(32, 99, 808, 99, ink, 3)
        for j, i in enumerate(indices):
            block(i, 117 + j * 251)
        if p == 2:
            y = 870
            rect(32, y, 776, 236, 10, white, line)
            rect(42, y + 9, 122, 32, 5, ink)
            text(103, y + 30, "周日", 16, "Bold", white, "center")
            text(180, y + 31, "跨弦与扫拨技巧的特征比较", 18, "Bold")
            text(
                49,
                y + 70,
                "慢练周一的第一个小节。先用交替拨弦跨过②弦，再试着在相邻弦上连续扫拨。",
                15,
            )
            text(49, y + 93, "比较两种奏法的重音和连贯性，留意换弦时有没有多余的杂音。", 15)
            rule(49, y + 115, 791, y + 115)
            text(49, y + 140, "读谱说明", 12, "Bold", accent)
            text(49, y + 165, "六线谱下方的数字对应原书左手指法，原书没有标注的地方留空。", 14)
            text(
                49,
                y + 187,
                "1　食指　　　　2　中指　　　　3　无名指　　　　4　小指",
                14,
                "Semi",
                accent,
            )
            text(
                49,
                y + 212,
                "H　击弦　　　P　勾弦　　　sl.　滑弦　　　音轨时间沿用原书标记。",
                13.4,
                "Semi",
            )
        footer(p)
        c.showPage()
    assert count == 351
    c.save()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dest", nargs="?", type=Path, default=example.parents[1] / "output/week09_practice.pdf")
    parser.add_argument("--score", type=Path, default=example / "week_09 final.gp",
                        help="Native Week 9 score to render with the reviewed Week 9 labels and fingerings")
    args = parser.parse_args()
    dest = args.dest
    if dest.suffix.lower() != ".pdf":
        raise ValueError("Expected a PDF output path")
    if args.score.suffix.lower() != ".gp" or not args.score.is_file():
        parser.error("Expected an existing Week 9 .gp score")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as tmp:
        subprocess.run(["node", str(example / "print_systems.cjs"), tmp, str(args.score)], check=True)
        draw(Path(tmp), dest)
    print(dest)
