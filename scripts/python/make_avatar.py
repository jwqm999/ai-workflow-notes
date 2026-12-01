#!/usr/bin/env python3
"""make_avatar.py - generate a letter-mark avatar for GitHub.

用途
    用一个字母 + 配色主题生成正方形 PNG 头像；可选同时输出圆形裁剪预览
    （GitHub 会把头像裁成圆形，预览用于确认裁切后元素没有被切掉）。

依赖
    Python 3.9+
    Pillow >= 9  (pip install pillow)
    系统需有任意一款 TrueType 粗体字体；找不到时用 --font 指定 .ttf 路径。
    只依赖公开库，不读取任何密钥或私密配置。

最小可运行示例
    python make_avatar.py -l J -t graphite -o github-avatar.png --preview
    python make_avatar.py --help

参数说明
    -l / --letter   头像字母（只取第一个非空字符），默认 J
    -t / --theme    navy | teal | graphite，默认 navy
    -s / --size     输出边长（像素，64~2048），默认 512
    -o / --out      输出 PNG 路径，默认 github-avatar.png
    --preview       额外生成 <out 去扩展名>-circle-preview.png
    --font          手动指定 .ttf 字体路径
"""
import argparse
import os
from PIL import Image, ImageDraw, ImageFont

THEMES = {
    "navy": ("#0C447C", "#FFFFFF", "#2A6BAE"),
    "teal": ("#0F6E56", "#E1F5EE", "#1C8A6E"),
    "graphite": ("#2C2C2A", "#FAC775", "#55534D"),
}

FONT_CANDIDATES = (
    "C:/Windows/Fonts/arialbd.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
)


def find_font(explicit=None):
    if explicit:
        if not os.path.exists(explicit):
            raise SystemExit("字体文件不存在: " + explicit)
        return explicit
    for path in FONT_CANDIDATES:
        if os.path.exists(path):
            return path
    raise SystemExit("未找到 TrueType 字体，请用 --font 指定一个 .ttf 路径")


def draw_avatar(letter, theme, size, font_path):
    bg, fg, ring = THEMES[theme]
    s = size * 2
    font = ImageFont.truetype(font_path, int(s * 0.547))
    img = Image.new("RGB", (s, s), bg)
    d = ImageDraw.Draw(img)

    pad = int(s * 0.166)
    d.ellipse((pad, pad, s - pad, s - pad), outline=ring, width=max(2, int(s * 0.0137)))

    bb = d.textbbox((0, 0), letter, font=font)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    d.text(((s - w) / 2 - bb[0], (s - h) / 2 - bb[1] - s * 0.023), letter, font=font, fill=fg)

    bar_w = int(s * 0.068)
    bar_y = int(s * 0.744)
    d.rounded_rectangle(
        (s / 2 - bar_w, bar_y, s / 2 + bar_w, bar_y + int(s * 0.016)),
        radius=int(s * 0.008),
        fill=fg,
    )
    return img.resize((size, size), Image.LANCZOS)


def make_preview(img):
    s = img.size[0]
    mask = Image.new("L", (s * 4, s * 4), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, s * 4 - 1, s * 4 - 1), fill=255)
    mask = mask.resize((s, s), Image.LANCZOS)
    out = img.convert("RGBA")
    out.putalpha(mask)
    return out


def main():
    p = argparse.ArgumentParser(description="生成 GitHub 字母标识头像")
    p.add_argument("-l", "--letter", default="J", help="头像字母，默认 J")
    p.add_argument("-t", "--theme", choices=sorted(THEMES), default="navy", help="配色主题")
    p.add_argument("-s", "--size", type=int, default=512, help="输出边长，默认 512")
    p.add_argument("-o", "--out", default="github-avatar.png", help="输出 PNG 路径")
    p.add_argument("--preview", action="store_true", help="额外生成圆形裁剪预览")
    p.add_argument("--font", help="手动指定 .ttf 字体路径")
    args = p.parse_args()

    if args.size < 64 or args.size > 2048:
        p.error("--size 需在 64~2048 之间")
    if not args.letter.strip():
        p.error("--letter 不能为空")

    font_path = find_font(args.font)
    img = draw_avatar(args.letter.strip()[0], args.theme, args.size, font_path)

    out_dir = os.path.dirname(os.path.abspath(args.out))
    os.makedirs(out_dir, exist_ok=True)
    img.save(args.out, "PNG", optimize=True)
    print("avatar :", args.out, os.path.getsize(args.out), "bytes", img.size)

    if args.preview:
        root, ext = os.path.splitext(args.out)
        preview = root + "-circle-preview" + (ext or ".png")
        make_preview(img).save(preview, "PNG", optimize=True)
        print("preview:", preview, os.path.getsize(preview), "bytes")


if __name__ == "__main__":
    main()
