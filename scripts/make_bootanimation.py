#!/usr/bin/env python3
"""Build the NewBeePi A7 TV bootanimation.

Design (build16, after user feedback on build14):
  * part0 holds the kernel logo frame untouched (1920x1080, logo_kernel.bmp 1672x941 centered)
    so SurfaceFlinger's first frame continues the kernel logo instead of flashing black.
  * part1 fades that logo out to black (15 frames, 0.25 s).
  * part2..part5 are the **stock Rockchip animation frames at their original 543x143 size**,
    centered on the 1920x1080 screen (no upscaling, exactly like the original bootanimation).

Usage:
  make_bootanimation.py --logo kernel-6.12/logo_kernel.bmp \
      --stock device/rockchip/common/bootanimation.zip \
      --out device/rockchip/rk3576/rk3576_newbeepi_a7_tv/bootanimation.zip
"""
import argparse
import os
import shutil
import tempfile
import zipfile

from PIL import Image

W, H, FPS = 1920, 1080, 60
LOGO_SIZE = (1672, 941)
LOGO_POS = ((W - LOGO_SIZE[0]) // 2, (H - LOGO_SIZE[1]) // 2)  # (124, 69)
FADE_FRAMES = 15


def load_logo_frame(logo_bmp):
    bg = Image.new("RGB", (W, H), (0, 0, 0))
    logo = Image.open(logo_bmp).convert("RGB")
    if logo.size != LOGO_SIZE:
        logo = logo.resize(LOGO_SIZE, Image.LANCZOS)
    bg.paste(logo, LOGO_POS)
    return bg


def center_original(img):
    """Composite a stock 543x143 frame at its native size in the centre of 1920x1080."""
    rgb = img.convert("RGBA")
    w, h = rgb.size
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    canvas.paste(rgb, ((W - w) // 2, (H - h) // 2), rgb)
    return canvas.convert("RGB")


def save_png(img, path, palettize=True):
    if palettize:
        img = img.convert("P", palette=Image.ADAPTIVE, colors=256)
    img.save(path, "PNG", optimize=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--logo", required=True)
    ap.add_argument("--stock", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    tmp = tempfile.mkdtemp(prefix="bootanim_")
    try:
        with zipfile.ZipFile(args.stock) as zf:
            zf.extractall(tmp)

        out_dir = os.path.join(tmp, "out")
        parts = ("part0", "part1", "part2", "part3", "part4", "part5")
        for part in parts:
            os.makedirs(os.path.join(out_dir, part), exist_ok=True)

        logo = load_logo_frame(args.logo)
        # part0: kernel logo frame (24-bit so it matches logo_kernel.bmp pixel for pixel)
        save_png(logo, os.path.join(out_dir, "part0", "0000.png"), palettize=False)

        # part1: fade the logo out to black
        black = Image.new("RGB", (W, H), (0, 0, 0))
        for i in range(FADE_FRAMES):
            alpha = (i + 1) / float(FADE_FRAMES)
            save_png(Image.blend(logo, black, alpha),
                     os.path.join(out_dir, "part1", "%04d.png" % i))

        # part2..part5: stock parts part1..part4, original size, centred
        for src_part, dst_part in (("part1", "part2"), ("part2", "part3"),
                                   ("part3", "part4"), ("part4", "part5")):
            src_dir = os.path.join(tmp, src_part)
            files = sorted(f for f in os.listdir(src_dir) if f.endswith(".png"))
            for i, name in enumerate(files):
                save_png(center_original(Image.open(os.path.join(src_dir, name))),
                         os.path.join(out_dir, dst_part, "%04d.png" % i))

        desc = (
            "%d %d %d\n"
            "c 1 45 part0\n"
            "p 1 0 part1\n"
            "c 1 0 part2\n"
            "c 0 0 part3\n"
            "c 1 64 part4\n"
            "c 1 15 part5\n" % (W, H, FPS)
        )
        with open(os.path.join(out_dir, "desc.txt"), "w") as fh:
            fh.write(desc)

        tmp_zip = args.out + ".tmp"
        with zipfile.ZipFile(tmp_zip, "w", zipfile.ZIP_STORED) as zf:
            zf.write(os.path.join(out_dir, "desc.txt"), "desc.txt")
            for part in parts:
                d = os.path.join(out_dir, part)
                for name in sorted(os.listdir(d)):
                    zf.write(os.path.join(d, name), "%s/%s" % (part, name))
        os.replace(tmp_zip, args.out)
        print("wrote", args.out, os.path.getsize(args.out), "bytes")
        print(desc)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
