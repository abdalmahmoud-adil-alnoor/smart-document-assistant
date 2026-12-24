#!/usr/bin/env python3
"""Generate premium preview images with Pillow.

Developer: Abdalmahmoud Adil Alnoor Suliman / عبدالمحمود عادل النور سليمان
Run: python3 scripts-make-assets.py
"""
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ROOT, "assets")
W, H = 1600, 1000
NAVY = (7, 13, 26)
PANEL = (17, 27, 48)
PANEL2 = (23, 36, 63)
TEXT = (237, 242, 255)
MUTED = (159, 176, 208)
TEAL = (45, 212, 191)
BLUE = (56, 189, 248)
VIOLET = (139, 124, 246)
AMBER = (251, 191, 36)
ROSE = (251, 113, 133)
LINE = (52, 72, 112)


def font(size, bold=False, arabic=False):
    candidates = []
    if arabic:
        candidates += ["/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf",
                       "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"]
    if bold:
        candidates += ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                       "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"]
    candidates += ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                   "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def gradient(width, height):
    img = Image.new("RGB", (width, height), NAVY)
    px = img.load()
    for y in range(height):
        for x in range(0, width, 4):
            r = int(7 + 26 * (x / width) + 10 * (y / height))
            g = int(13 + 34 * (1 - y / height))
            b = int(26 + 62 * (x / width) * (1 - y / height) + 22 * (y / height))
            for dx in range(4):
                if x + dx < width:
                    px[x + dx, y] = (r, g, b)
    glow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-260, -300, 620, 420], fill=(14, 116, 144, 90))
    gd.ellipse([width - 560, height - 420, width + 240, height + 260],
               fill=(109, 40, 217, 85))
    from PIL import ImageFilter
    glow = glow.filter(ImageFilter.GaussianBlur(90))
    img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")
    d = ImageDraw.Draw(img)
    for gx in range(0, width, 46):
        d.line([(gx, 0), (gx, height)], fill=(24, 38, 64), width=1)
    for gy in range(0, height, 46):
        d.line([(0, gy), (width, gy)], fill=(24, 38, 64), width=1)
    return img


def card(d, box, radius=24, fill=PANEL, outline=LINE):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=2)


def pill(d, x, y, text, color=TEAL):
    f = font(21, bold=True)
    tw = d.textlength(text, font=f)
    d.rounded_rectangle([x, y, x + tw + 34, y + 42], radius=21,
                        fill=PANEL2, outline=color, width=2)
    d.text((x + 17, y + 8), text, font=f, fill=TEXT)
    return x + tw + 48


def credit(d, y=930):
    d.text((64, y), "Abdalmahmoud Adil Alnoor Suliman", font=font(25, bold=True), fill=TEXT)
    ar = "عبدالمحمود عادل النور سليمان"
    d.text((W - 64, y - 4), ar, font=font(28, bold=True, arabic=True),
           fill=TEAL, anchor="ra", direction="rtl", language="ar")


def header(d, eyebrow, title, subtitle):
    d.rounded_rectangle([64, 52, 136, 124], radius=20, fill=(37, 99, 235))
    d.text((100, 88), "SD", font=font(30, bold=True), fill=(255, 255, 255), anchor="mm")
    d.text((158, 58), eyebrow, font=font(21, bold=True), fill=TEAL)
    d.text((158, 86), title, font=font(43, bold=True), fill=TEXT)
    d.text((64, 148), subtitle, font=font(25), fill=MUTED)


def bars(d, x, y, w, h, values, labels):
    colors = [TEAL, BLUE, VIOLET, AMBER, ROSE, (52, 211, 153)]
    maxv = max(values)
    slot = w / len(values)
    for i, (value, label) in enumerate(zip(values, labels)):
        bh = max(18, value / maxv * (h - 70))
        bx = x + i * slot + 14
        by = y + h - 48 - bh
        d.rounded_rectangle([bx, by, bx + slot - 30, y + h - 48], radius=10,
                            fill=colors[i % len(colors)])
        d.text((bx + (slot - 30) / 2, by - 30), str(value),
               font=font(21, bold=True), fill=TEXT, anchor="ma")
        d.text((bx + (slot - 30) / 2, y + h - 38), label,
               font=font(19), fill=MUTED, anchor="ma")


def donut(d, cx, cy, r, parts):
    total = sum(v for _, v, _ in parts)
    start = -90
    for label, value, color in parts:
        sweep = value / total * 360
        d.pieslice([cx - r, cy - r, cx + r, cy + r], start, start + sweep, fill=color)
        start += sweep
    d.ellipse([cx - r * 0.62, cy - r * 0.62, cx + r * 0.62, cy + r * 0.62], fill=PANEL)
    d.text((cx, cy - 26), str(total), font=font(46, bold=True), fill=TEXT, anchor="ma")
    d.text((cx, cy + 30), "documents", font=font(20), fill=MUTED, anchor="ma")
    ly = cy + r + 24
    for label, value, color in parts:
        d.rounded_rectangle([cx - 150, ly, cx - 128, ly + 22], radius=6, fill=color)
        d.text((cx - 116, ly - 2), label + "  " + str(value), font=font(21), fill=MUTED)
        ly += 34


def preview():
    img = gradient(W, H)
    d = ImageDraw.Draw(img)
    header(d, "PREMIUM DOCUMENT INTELLIGENCE", "Smart Document Assistant",
           "Arabic and English summaries, keywords, entities and cited answers. Local TF-IDF, honestly labelled.")
    x = 64
    for label in ("Extractive summary", "Ask your document", "Compare", "Export reports", "Arabic RTL"):
        x = pill(d, x, 196, label)
    kpis = [("5", "Sample documents"), ("557", "Sample words analysed"),
            ("47.5", "Avg sample readability"), ("100%", "Local and private")]
    for i, (value, label) in enumerate(kpis):
        bx = 64 + i * 372
        card(d, [bx, 268, bx + 348, 392])
        d.text((bx + 28, 292), value, font=font(52, bold=True), fill=TEAL if i % 2 == 0 else VIOLET)
        d.text((bx + 28, 356), label, font=font(22), fill=MUTED)
    card(d, [64, 424, 940, 892])
    d.text((96, 452), "Top keywords", font=font(30, bold=True), fill=TEXT)
    d.text((96, 492), "Term frequency across the demo library", font=font(21), fill=MUTED)
    bars(d, 96, 540, 800, 320, [6, 4, 4, 3, 3, 3],
         ["team", "revenue", "customers", "quarter", "customer", "launch"])
    card(d, [972, 424, 1536, 892])
    d.text((1004, 452), "Library mix", font=font(30, bold=True), fill=TEXT)
    donut(d, 1254, 640, 112,
          [("English", 4, TEAL), ("Arabic", 1, VIOLET)])
    credit(d)
    path = os.path.join(ASSETS, "premium-preview.png")
    img.save(path, optimize=True)
    return path


def features():
    img = gradient(W, H)
    d = ImageDraw.Draw(img)
    header(d, "EVERYTHING IN ONE PLATFORM", "Built for real document work",
           "Upload or paste, understand, question, compare and export. No fake external model claims.")
    items = [
        ("✦", "Extractive summary", "TF-IDF sentence scoring.\nOriginal sentences only.", TEAL),
        ("?", "Ask your document", "Retrieval answers with\ncited source sentences.", BLUE),
        ("⇄", "Compare documents", "Cosine similarity, shared\nand unique vocabulary.", VIOLET),
        ("◈", "Sentiment and tone", "Arabic and English lexicons\nwith negation handling.", AMBER),
        ("▦", "Entities and tables", "Dates, money, percentages,\nCSV column profiles.", ROSE),
        ("Aa", "Glossary helper", "Curated Arabic English terms.\nUnknowns stay unknown.", (52, 211, 153)),
        ("⇪", "Five file formats", "txt, md, csv, docx and\ntext based pdf extraction.", BLUE),
        ("◉", "Private by design", "SQLite locally, browser demo\nin local storage only.", TEAL),
        ("⬇", "Report export", "Polished HTML, Markdown\nand JSON reports.", VIOLET),
    ]
    for i, (icon, title, body, color) in enumerate(items):
        col, row = i % 3, i // 3
        bx = 64 + col * 496
        by = 218 + row * 218
        card(d, [bx, by, bx + 472, by + 192])
        d.ellipse([bx + 28, by + 28, bx + 92, by + 92], fill=PANEL2, outline=color, width=3)
        d.text((bx + 60, by + 60), icon, font=font(30, bold=True), fill=color, anchor="mm")
        d.text((bx + 112, by + 34), title, font=font(29, bold=True), fill=TEXT)
        d.multiline_text((bx + 112, by + 82), body, font=font(22), fill=MUTED, spacing=7)
    credit(d)
    path = os.path.join(ASSETS, "premium-features.png")
    img.save(path, optimize=True)
    return path


if __name__ == "__main__":
    os.makedirs(ASSETS, exist_ok=True)
    print(preview())
    print(features())
    print("Developer: Abdalmahmoud Adil Alnoor Suliman")
