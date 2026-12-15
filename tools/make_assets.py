#!/usr/bin/env python3
"""生成 YaoLang 对外物料：banner / terminal 截图 / 64卦图谱 / 海报。

依赖: Pillow + Noto CJK 字体。运行: python3 tools/make_assets.py
输出: docs/banner.png docs/terminal.png docs/hexagram-map.png docs/poster.png
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
sys.path.insert(0, str(ROOT))
from yao2 import HEX  # noqa: E402

SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
SANS = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
SANS_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

BG = (11, 16, 32)
PANEL = (18, 25, 48)
LINE = (38, 50, 84)
GOLD = (232, 180, 90)
JADE = (53, 196, 160)
TEXT = (232, 236, 245)
DIM = (140, 152, 180)

OP_COLOR = {
    "CREATE": (232, 180, 90),
    "STORE": (53, 196, 160),
    "TRANSF": (120, 160, 255),
    "ACT": (240, 110, 100),
    "INPUT": (190, 140, 255),
    "TEST": (90, 200, 230),
    "COMM": (245, 150, 90),
    "LOAD": (130, 180, 130),
}


def f(path: str, size: int, index: int = 0) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size, index=index)


def draw_hexagram(d: ImageDraw.ImageDraw, x: int, y: int, bits: str, w: int, h: int, gap: int, color) -> None:
    """画六爻（bits 从下到上）。实线=1 断线=0。"""
    n = len(bits)
    for i, b in enumerate(bits):
        yy = y + (n - 1 - i) * (h + gap)
        if b == "1":
            d.rounded_rectangle([x, yy, x + w, yy + h], radius=h // 2, fill=color)
        else:
            seg = (w - gap * 2) // 2
            d.rounded_rectangle([x, yy, x + seg, yy + h], radius=h // 2, fill=color)
            d.rounded_rectangle([x + seg + gap * 2, yy, x + w, yy + h], radius=h // 2, fill=color)


def banner() -> None:
    W, H = 1280, 640
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for i in range(0, W, 40):
        for j in range(0, H, 40):
            d.point((i, j), fill=(20, 28, 52))
    draw_hexagram(d, 940, 150, "111111", 260, 26, 22, GOLD)
    d.text((90, 150), "YaoLang", font=f(MONO_B, 132), fill=TEXT)
    d.text((92, 300), "爻语言", font=f(SERIF, 96, 2), fill=GOLD)
    d.text((94, 440), "64 hexagrams  =  64 instructions", font=f(MONO, 34), fill=JADE)
    d.text((94, 500), "六位卦象即一行代码 · 上卦管操作 · 下卦管修饰", font=f(SANS, 30, 2), fill=DIM)
    d.text((94, 570), "github.com/YOUOOE/yao-lang", font=f(MONO, 26), fill=DIM)
    img.save(DOCS / "banner.png")


def terminal() -> None:
    W, H = 1280, 760
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([40, 40, W - 40, H - 40], radius=18, fill=PANEL, outline=LINE, width=2)
    d.rounded_rectangle([40, 40, W - 40, 100], radius=18, fill=(24, 32, 58))
    for i, c in enumerate([(237, 106, 94), (244, 191, 79), (98, 197, 84)]):
        d.ellipse([70 + i * 34, 60, 88 + i * 34, 78], fill=c)
    d.text((W // 2 - 150, 62), "yao-lang — python3", font=f(MONO, 20), fill=DIM)
    lines = [
        ("$ python3 yao_cli.py run \"艮艮 离离 乾乾\" --data hello", TEXT),
        ("{", DIM),
        ("  \"hexagrams\": [\"艮艮\", \"离离\", \"乾乾\"],", TEXT),
        ("  \"results\": [", TEXT),
        ("    {\"inst\": \"001001\", \"name\": \"艮为山\", \"op\": \"STORE\",  \"mod\": \"ONE\",  \"out\": \"hello\"},", JADE),
        ("    {\"inst\": \"101101\", \"name\": \"离为火\", \"op\": \"TRANSF\", \"mod\": \"DIFF\", \"out\": \"hello\"},", JADE),
        ("    {\"inst\": \"111111\", \"name\": \"乾为天\", \"op\": \"CREATE\", \"mod\": \"ALL\",  \"out\": \"hello\"}", GOLD),
        ("  ]", TEXT),
        ("}", DIM),
        ("", TEXT),
        ("$ python3 yao_cli.py compile \"INPUT_ALL TRANSF_DIFF CREATE_ALL\" -o out.py", TEXT),
        ("$ python3 out.py", TEXT),
        ("olleh", GOLD),
    ]
    ft = f(MONO, 24)
    fmono_cn = f(SANS, 24, 2)
    y = 130
    for text, color in lines:
        if all(ord(ch) < 128 for ch in text):
            d.text((76, y), text, font=ft, fill=color)
        else:
            d.text((76, y), text, font=fmono_cn, fill=color)
        y += 40
    img.save(DOCS / "terminal.png")


def hexmap() -> None:
    W, H = 1500, 1120
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((60, 40), "YaoLang — 64 instructions", font=f(MONO_B, 46), fill=TEXT)
    d.text((60, 104), "row = operation (upper trigram)   column = modifier (lower trigram)", font=f(MONO, 22), fill=DIM)
    ops = ["CREATE", "COMM", "TRANSF", "ACT", "INPUT", "TEST", "STORE", "LOAD"]
    mods = ["ALL", "LINK", "DIFF", "NEW", "OLD", "DEEP", "ONE", "ZERO"]
    x0, y0 = 200, 200
    cw, ch = 150, 100
    for j, m in enumerate(mods):
        d.text((x0 + j * cw + 42, y0 - 40), m, font=f(MONO, 20), fill=DIM)
    for i, op in enumerate(ops):
        col = OP_COLOR[op]
        d.text((60, y0 + i * ch + 38), op, font=f(MONO_B, 22), fill=col)
        for j, m in enumerate(mods):
            hb = None
            for k, v in HEX.items():
                if v["op"] == op and v["mod"] == m:
                    hb, info = k, v
                    break
            x, y = x0 + j * cw, y0 + i * ch
            d.rounded_rectangle([x + 4, y + 4, x + cw - 4, y + ch - 4], radius=8, fill=PANEL, outline=LINE)
            d.text((x + 14, y + 14), hb, font=f(MONO, 18), fill=col)
            d.text((x + 14, y + 42), info.get("classic", info["name"]), font=f(SANS, 22, 2), fill=TEXT)
            d.text((x + 14, y + 70), f"{op}_{m}", font=f(MONO, 12), fill=DIM)
    img.save(DOCS / "hexagram-map.png")


def poster() -> None:
    W, H = 1080, 1440
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, W, 12], fill=GOLD)
    draw_hexagram(d, 760, 110, "101101", 200, 22, 20, GOLD)
    d.text((80, 120), "爻语言", font=f(SERIF, 150, 2), fill=TEXT)
    d.text((84, 320), "YaoLang", font=f(MONO_B, 84), fill=GOLD)
    d.text((84, 440), "64 卦 = 64 条指令", font=f(SANS_B, 48, 2), fill=TEXT)
    d.text((84, 510), "上卦管「做什么」，下卦管「怎么做」", font=f(SANS, 30, 2), fill=DIM)
    d.rectangle([84, 580, W - 84, 582], fill=LINE)
    # 8x8 迷你卦阵
    for i, op in enumerate(["CREATE", "COMM", "TRANSF", "ACT", "INPUT", "TEST", "STORE", "LOAD"]):
        col = OP_COLOR[op]
        d.text((84, 620 + i * 62 + 8), op, font=f(MONO_B, 22), fill=col)
        for j in range(8):
            hb = next(k for k, v in HEX.items() if v["op"] == op and v["mod"] == ["ALL", "LINK", "DIFF", "NEW", "OLD", "DEEP", "ONE", "ZERO"][j])
            x = 250 + j * 92
            y = 620 + i * 62
            d.rounded_rectangle([x, y, x + 82, y + 50], radius=6, fill=PANEL, outline=LINE)
            draw_hexagram(d, x + 20, y + 8, hb, 42, 4, 3, col)
    d.text((84, 1160), "一个六位卦象 = 一条指令", font=f(SANS_B, 40, 2), fill=GOLD)
    d.text((84, 1220), "python3 yao_cli.py run \"艮艮 离离 乾乾\" --data hello", font=f(SANS, 26, 2), fill=JADE)
    d.text((84, 1300), "github.com/YOUOOE/yao-lang", font=f(MONO, 32), fill=TEXT)
    d.text((84, 1350), "原创设计 · Original design by YOUOOE · 遵守 YaoLang License v1.0", font=f(SANS, 22, 2), fill=DIM)
    img.save(DOCS / "poster.png")


if __name__ == "__main__":
    DOCS.mkdir(exist_ok=True)
    banner()
    terminal()
    hexmap()
    poster()
    for p in DOCS.glob("*.png"):
        print(p.name, p.stat().st_size)
