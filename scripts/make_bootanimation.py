#!/usr/bin/env python3
"""Build a seamless Android TV bootanimation for the NewBeePi A7.

Background (see docs/fixes/boot-logo-bootanimation.md):
  * U-Boot / kernel show logo.bmp / logo_kernel.bmp (1672x941) centered on a 1920x1080
    screen and never change the HDMI mode, so the static logo is seamless up to the point
    where SurfaceFlinger takes over the display.
  * Rockchip's stock bootanimation.zip has 543x143 frames whose first part is a black frame
    followed by a fade-in from black, so the screen goes black right after the logo and the
    tiny animation is drawn unscaled in the middle of a 1080p panel.

This script generates a 1920x1080 animation whose first part is pixel-identical to the kernel
logo (same position/size), then cross-fades into the stock dot animation (upscaled and
centered), so SurfaceFlinger's first frame continues the kernel logo instead of flashing black.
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
ANIM_SCALE = 1600.0 / 543.0
TRANSITION_FRAMES = 16


def load_logo_frame(logo_bmp):
    bg = Image.new("RGB", (W, H), (0, 0, 0))
    logo = Image.open(logo_bmp).convert("RGB")
    if logo.size != LOGO_SIZE:
        logo = logo.resize(LOGO_SIZE, Image.LANCZOS)
    bg.paste(logo, LOGO_POS)
    return bg


def make_frame(img):
    """Return a 1920x1080 RGB frame with black background and the scaled stock frame centered."""
    rgb = img.convert("RGBA")
    w = int(round(rgb.size[0] * ANIM_SCALE))
    h = int(round(rgb.size[1] * ANIM_SCALE))
    rgb = rgb.resize((w, h), Image.LANCZOS)
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    canvas.paste(rgb, ((W - w) // 2, (H - h) // 2), rgb)
    return canvas.convert("RGB")


def save_png(img, path, palettize=True):
    if palettize:
        img = img.convert("P", palette=Image.ADAPTIVE, colors=256)
    img.save(path, "PNG", optimize=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--logo", required=True, help="path to logo_kernel.bmp")
    ap.add_argument("--stock", required=True, help="path to stock bootanimation.zip")
    ap.add_argument("--out", required=True, help="output bootanimation.zip")
    args = ap.parse_args()

    tmp = tempfile.mkdtemp(prefix="bootanim_")
    try:
        with zipfile.ZipFile(args.stock) as zf:
            zf.extractall(tmp)

        stamp = sorted(f for f in os.listdir(os.path.join(tmp, "part2")) if f.endswith(".png"))
        part2_first = Image.open(os.path.join(tmp, "part2", stamp[0]))

        out_dir = os.path.join(tmp, "out")
        for part in ("part0", "part1", "part2", "part3", "part4"):
            os.makedirs(os.path.join(out_dir, part), exist_ok=True)

        logo = load_logo_frame(args.logo)
        # part0: exactly what the kernel logo looks like on a 1080p screen (24-bit, no
        # palette loss so it matches logo_kernel.bmp pixel for pixel)
        save_png(logo, os.path.join(out_dir, "part0", "0000.png"), palettize=False)

        # part1: cross-fade from the logo to the first steady frame of the stock loop
        steady = make_frame(part2_first)
        for i in range(TRANSITION_FRAMES):
            alpha = (i + 1) / float(TRANSITION_FRAMES)
            frame = Image.blend(logo, steady, alpha)
            save_png(frame, os.path.join(out_dir, "part1", "%04d.png" % i))

        # part2/part3/part4: stock frames upscaled + centered on 1920x1080
        for part in ("part2", "part3", "part4"):
            src_dir = os.path.join(tmp, part)
            files = sorted(f for f in os.listdir(src_dir) if f.endswith(".png"))
            for i, name in enumerate(files):
                save_png(make_frame(Image.open(os.path.join(src_dir, name))),
                         os.path.join(out_dir, part, "%04d.png" % i))

        desc = (
            "%d %d %d\n"
            "c 1 60 part0\n"
            "p 1 0 part1\n"
            "c 0 0 part2\n"
            "c 1 64 part3\n"
            "c 1 15 part4\n" % (W, H, FPS)
        )
        with open(os.path.join(out_dir, "desc.txt"), "w") as fh:
            fh.write(desc)

        # bootanimation requires PNG frames to be STORED (not deflated)
        tmp_zip = args.out + ".tmp"
        with zipfile.ZipFile(tmp_zip, "w", zipfile.ZIP_STORED) as zf:
            zf.write(os.path.join(out_dir, "desc.txt"), "desc.txt")
            for part in ("part0", "part1", "part2", "part3", "part4"):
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
