#!/usr/bin/env python3
"""Generate NewBeePi '全部应用' (All Apps) launcher icon + TV banner with PIL."""
import os
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.dirname(os.path.abspath(__file__))


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def gradient(size, c0, c1, diagonal=True):
    w, h = size
    img = Image.new("RGB", (w, h))
    px = img.load()
    for y in range(h):
        for x in range(w):
            t = ((x / max(w - 1, 1)) + (y / max(h - 1, 1))) / 2 if diagonal else y / max(h - 1, 1)
            px[x, y] = lerp(c0, c1, t)
    return img


def rounded_mask(size, radius):
    w, h = size
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    return m


TILES = [
    (0xFF, 0x5A, 0x5F), (0xFF, 0xB3, 0x3D), (0x36, 0xD3, 0x7A),
    (0x2D, 0xD4, 0xE8), (0x4F, 0x8D, 0xFF), (0xA7, 0x6B, 0xFF),
    (0xFF, 0x6D, 0xC7), (0xFF, 0xD1, 0x4D), (0x4D, 0xE6, 0xC1),
]


def draw_tv_mark(size, ss=4):
    """Transparent image (size x size) with a glossy TV + 3x3 app tile grid."""
    S = size * ss
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # TV body geometry (centered)
    tv_w, tv_h = int(S * 0.62), int(S * 0.42)
    tv_x = (S - tv_w) // 2
    tv_y = int(S * 0.25)
    body_r = int(tv_h * 0.11)
    bezel = int(S * 0.022)

    # stand / feet
    foot_w = int(tv_w * 0.10)
    foot_h = int(S * 0.055)
    foot_y = tv_y + tv_h + int(S * 0.012)
    d.rounded_rectangle([S // 2 - int(tv_w * 0.22), foot_y,
                         S // 2 - int(tv_w * 0.22) + foot_w, foot_y + foot_h],
                        radius=int(foot_h * 0.35), fill=(235, 240, 255, 235))
    d.rounded_rectangle([S // 2 + int(tv_w * 0.22) - foot_w, foot_y,
                         S // 2 + int(tv_w * 0.22), foot_y + foot_h],
                        radius=int(foot_h * 0.35), fill=(235, 240, 255, 235))
    d.rounded_rectangle([S // 2 - int(tv_w * 0.26), foot_y + int(foot_h * 0.72),
                         S // 2 + int(tv_w * 0.26), foot_y + foot_h + int(foot_h * 0.12)],
                        radius=int(foot_h * 0.16), fill=(220, 228, 250, 230))

    # TV outer frame (glassy white)
    d.rounded_rectangle([tv_x, tv_y, tv_x + tv_w, tv_y + tv_h], radius=body_r,
                        fill=(245, 248, 255, 245))
    # screen (dark)
    sx0, sy0 = tv_x + bezel, tv_y + bezel
    sx1, sy1 = tv_x + tv_w - bezel, tv_y + tv_h - bezel
    d.rounded_rectangle([sx0, sy0, sx1, sy1], radius=int(body_r * 0.72),
                        fill=(16, 22, 44, 255))
    # screen top gloss
    d.rounded_rectangle([sx0 + int(S * 0.012), sy0 + int(S * 0.008),
                         sx1 - int(S * 0.012), sy0 + int((sy1 - sy0) * 0.42)],
                        radius=int(body_r * 0.6), fill=(255, 255, 255, 22))

    # 3x3 tiles inside screen
    pad = int(S * 0.034)
    gap = int(S * 0.016)
    grid_x0 = sx0 + pad
    grid_y0 = sy0 + pad
    grid_w = (sx1 - sx0) - 2 * pad
    grid_h = (sy1 - sy0) - 2 * pad
    tile_w = (grid_w - 2 * gap) // 3
    tile_h = (grid_h - 2 * gap) // 3
    tile_r = int(min(tile_w, tile_h) * 0.26)
    for i in range(9):
        r, c = divmod(i, 3)
        tx = grid_x0 + c * (tile_w + gap)
        ty = grid_y0 + r * (tile_h + gap)
        col = TILES[i % len(TILES)]
        d.rounded_rectangle([tx, ty, tx + tile_w, ty + tile_h], radius=tile_r,
                            fill=col + (255,))
        # small glossy highlight in each tile
        hh = max(2, tile_h // 5)
        d.rounded_rectangle([tx + tile_w // 6, ty + tile_h // 8,
                             tx + tile_w - tile_w // 6, ty + tile_h // 8 + hh],
                            radius=hh // 2, fill=(255, 255, 255, 60))

    return img.resize((size, size), Image.LANCZOS)


def make_icon(path, size=512):
    ss = 4
    S = size * ss
    # background gradient (indigo -> teal), rounded squircle
    bg = Image.new("RGB", (S, S), (0, 0, 0))
    d = ImageDraw.Draw(bg)
    c0, c1 = (0x22, 0x1E, 0x6B), (0x0E, 0x8F, 0x9C)
    for y in range(S):
        for x in range(0, S, 8):
            t = (x / S + y / S) / 2
            col = lerp(c0, c1, t)
            d.rectangle([x, y, x + 7, y], fill=col)
    mask = rounded_mask((S, S), radius=int(S * 0.225))
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.paste(bg, (0, 0), mask)

    # subtle radial glow top-left
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-int(S * 0.35), -int(S * 0.45), int(S * 0.65), int(S * 0.45)],
               fill=(120, 190, 255, 55))
    glow = glow.filter(ImageFilter.GaussianBlur(int(S * 0.06)))
    out = Image.alpha_composite(out, Image.composite(glow, Image.new("RGBA", (S, S), (0, 0, 0, 0)), mask))

    # inner highlight border
    hl = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hl)
    hd.rounded_rectangle([int(S * 0.008), int(S * 0.008), S - 1 - int(S * 0.008), S - 1 - int(S * 0.008)],
                         radius=int(S * 0.225), outline=(255, 255, 255, 70),
                         width=max(2, int(S * 0.008)))
    out = Image.alpha_composite(out, hl)

    # TV mark with shadow (drawn at S x S; internally supersampled 2x more)
    mark = draw_tv_mark(S, 2)
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sh.paste((0, 0, 0, 110), (int(S * 0.008), int(S * 0.02)), mark.split()[3])
    sh = sh.filter(ImageFilter.GaussianBlur(int(S * 0.014)))
    out = Image.alpha_composite(out, Image.composite(sh, Image.new("RGBA", (S, S), (0, 0, 0, 0)), mask))
    out = Image.alpha_composite(out, mark)

    final = out.resize((size, size), Image.LANCZOS)
    final.save(path, "PNG", optimize=True)
    print("wrote", path, final.size)


def make_banner(path, size=(1280, 720)):
    w, h = size
    ss = 2
    W, H = w * ss, h * ss
    bg = gradient((W, H), (0x1B, 0x1A, 0x5E), (0x0C, 0x7F, 0x8C), diagonal=True).convert("RGBA")
    d = ImageDraw.Draw(bg)
    # soft decorative circles
    for cx, cy, r, a in [(0.12, 0.15, 0.22, 26), (0.9, 0.9, 0.35, 22), (0.78, 0.12, 0.12, 30)]:
        d.ellipse([int(W * (cx - r)), int(H * (cy - r)), int(W * (cx + r)), int(H * (cy + r))],
                  fill=(255, 255, 255, a))
    # TV mark on left
    tv_size = int(H * 0.78)
    mark = draw_tv_mark(tv_size, ss=2)
    mx = int(H * 0.16)
    my = (H - tv_size) // 2
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh.paste((0, 0, 0, 110), (mx + int(H * 0.012), my + int(H * 0.03)), mark.split()[3])
    sh = sh.filter(ImageFilter.GaussianBlur(int(H * 0.02)))
    bg = Image.alpha_composite(bg, sh)
    bg.paste(mark, (mx, my), mark)
    final = bg.convert("RGB").resize((w, h), Image.LANCZOS)
    final.save(path, "PNG", optimize=True)
    print("wrote", path, final.size)


if __name__ == "__main__":
    make_icon(os.path.join(OUT, "allapps_icon.png"), 512)
    make_banner(os.path.join(OUT, "allapps_banner.png"), (1280, 720))
