# -*- coding: utf-8 -*-
"""make_graphics.py — render transparent 1920x1080 title overlays for the VSE edit (host PIL)."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "05_edit", "graphics")
os.makedirs(OUT, exist_ok=True)
F_SERIF = os.path.join(ROOT, "02_assets", "fonts", "NotoSerifSC-SemiBold.otf")
F_SANS = os.path.join(ROOT, "02_assets", "fonts", "NotoSansSC-VF.ttf")
W, H = 1920, 1080
CREAM = (247, 238, 222)


def font(path, size, weight=None):
    f = ImageFont.truetype(path, size)
    if weight:
        try:
            f.set_variation_by_name(weight)
        except Exception:
            pass
    return f


def text_w(draw, txt, f, spacing=0):
    if spacing == 0:
        b = draw.textbbox((0, 0), txt, font=f)
        return b[2] - b[0]
    return sum(draw.textlength(ch, font=f) for ch in txt) + spacing * (len(txt) - 1)


def draw_spaced(draw, x, y, txt, f, fill, spacing=0, anchor_center=False):
    if anchor_center:
        total = text_w(draw, txt, f, spacing)
        x = x - total / 2.0
    if spacing == 0:
        draw.text((x, y), txt, font=f, fill=fill)
        return
    cx = x
    for ch in txt:
        draw.text((cx, y), ch, font=f, fill=fill)
        cx += draw.textlength(ch, font=f) + spacing


def make_overlay(name, layout):
    # layout: dict(cn_xy, en_y, line_y, tag_y, center_x or left, align)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f_cn = font(F_SERIF, 118)
    f_en = font(F_SANS, 34, "Medium")
    f_tag = font(F_SANS, 31, "Regular")
    cx = layout["cx"]
    center = layout["center"]
    y0 = layout["y0"]
    # optional soft dark shadow layer for legibility
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    # CN
    cn = "暖屿"
    wcn = text_w(ds, cn, f_cn)
    xcn = cx - wcn / 2.0 if center else cx
    ds.text((xcn + 2, y0 + 4), cn, font=f_cn, fill=(0, 0, 0, 150))
    ds.text((xcn + 1, y0 + 2), cn, font=f_cn, fill=(0, 0, 0, 150))
    en = "WARMISLE"
    ds_sp = 14
    wen = text_w(ds, en, f_en, ds_sp)
    xen = cx - wen / 2.0 if center else cx + 4
    yen = y0 + 158
    draw_spaced(ds, xen + 1, yen + 2, en, f_en, (0, 0, 0, 150), ds_sp)
    # line
    lw = 132
    lx0 = cx - lw / 2.0 if center else cx + 4
    ly = yen + 70
    ds.rectangle([lx0, ly + 2, lx0 + lw, ly + 4], fill=(0, 0, 0, 130))
    # tagline
    tag = "把温度，留在这一杯"
    sp_t = 3
    wt = text_w(ds, tag, f_tag, sp_t)
    xt = cx - wt / 2.0 if center else cx + 4
    yt = ly + 22
    draw_spaced(ds, xt + 1, yt + 2, tag, f_tag, (0, 0, 0, 150), sp_t)
    sh = sh.filter(ImageFilter.GaussianBlur(7))
    img = Image.alpha_composite(img, sh)
    d = ImageDraw.Draw(img)
    d.text((xcn, y0), cn, font=f_cn, fill=CREAM + (255,))
    draw_spaced(d, xen, yen, en, f_en, (240, 228, 208, 245), ds_sp)
    d.rectangle([lx0, ly, lx0 + lw, ly + 2], fill=(233, 208, 171, 235))
    draw_spaced(d, xt, yt, tag, f_tag, (241, 233, 220, 238), sp_t)
    p = os.path.join(OUT, name)
    img.save(p)
    print("saved", p, img.size, img.mode)
    return img


open_img = make_overlay("title_open.png", {"cx": 150, "center": False, "y0": 178})
end_img = make_overlay("title_end.png", {"cx": 960, "center": True, "y0": 72})

# quick composited proofs over actual render frames if available
frames = os.path.join(ROOT, "04_render")
for tag, fr, ov in (("proof_open", "shot_01/frame_0005.png", open_img), ("proof_end", "shot_03/frame_0432.png", end_img)):
    fp = os.path.join(frames, fr)
    if os.path.exists(fp):
        bg = Image.open(fp).convert("RGBA").resize((W, H), Image.LANCZOS)
        comp = Image.alpha_composite(bg, ov).convert("RGB").resize((1280, 720), Image.LANCZOS)
        outp = os.path.join(ROOT, "work", tag + ".jpg")
        comp.save(outp, quality=92)
        print("proof", outp)
