#!/usr/bin/env python3
"""
Generate PWA icons and favicons for the DOCX to JSON Converter: a white
document with a folded corner and JSON braces on a blue rounded square.
The same artwork is in docx-json.svg; keep the two in step.

Draws at high resolution with Pillow (no SVG rasterizer needed) and
downsamples for crispness. Outputs:
  - icon-192.png, icon-512.png                   (PWA, standard)
  - icon-192-maskable.png, icon-512-maskable.png (PWA, full-bleed, safe-zone padded)
  - apple-touch-icon.png (180)
  - favicon-16.png, favicon-32.png, favicon-48.png
  - favicon.ico (16/32/48 multi-size)
  - app.ico (16-256 multi-size, for Windows shortcuts)

Run:  python3 generate_icons.py
"""
from PIL import Image, ImageDraw
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SS = 4  # supersample factor for anti-aliasing

BG_TOP = (59, 130, 246)    # #3b82f6
BG_BOT = (30, 64, 175)     # #1e40af
WHITE = (255, 255, 255, 255)
FOLD = (191, 219, 254, 255)   # #bfdbfe
BRACE = (29, 78, 216, 255)    # #1d4ed8


def vgrad(size, top, bot):
    img = Image.new("RGB", (1, size), 0)
    for y in range(size):
        t = y / max(1, size - 1)
        img.putpixel((0, y), tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))
    return img.resize((size, size))


def cubic(p0, p1, p2, p3, steps=24):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1 - t
        pts.append((
            mt ** 3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t ** 3 * p3[0],
            mt ** 3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t ** 3 * p3[1],
        ))
    return pts


def brace(mirror):
    """Points of a "{" in the 512 frame (or "}" when mirrored about x=256)."""
    segs = [
        cubic((224, 214), (206, 214), (200, 222), (200, 239)),
        [(200, 239), (200, 268)],
        cubic((200, 268), (200, 279), (193, 286), (180, 286)),
        cubic((180, 286), (193, 286), (200, 293), (200, 304)),
        [(200, 304), (200, 333)],
        cubic((200, 333), (200, 350), (206, 358), (224, 358)),
    ]
    pts = [p for seg in segs for p in seg]
    return [(512 - x if mirror else x, y) for x, y in pts]


def draw_icon(size, maskable=False):
    S = size * SS
    canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0))

    # Background: rounded square, or full-bleed for maskable icons (the OS crops them)
    grad = vgrad(S, BG_TOP, BG_BOT).convert("RGBA")
    mask = Image.new("L", (S, S), 0)
    md = ImageDraw.Draw(mask)
    if maskable:
        md.rectangle([0, 0, S, S], fill=255)
    else:
        md.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 112 / 512), fill=255)
    grad.putalpha(mask)
    canvas.alpha_composite(grad)

    d = ImageDraw.Draw(canvas)

    # Map the 512 artwork frame to pixels; maskable art shrinks into the safe zone
    inset = 0.12 if maskable else 0.0
    pad = inset * S
    scale = (S - 2 * pad) / 512

    def P(x, y):
        return (pad + x * scale, pad + y * scale)

    def L(v):
        return v * scale

    # Document body with folded corner
    r = L(20)
    x0, y0 = P(128, 88)
    x1, y1 = P(384, 424)
    fx, fy = P(312, 160)
    d.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=WHITE)
    # Cut the folded corner back to background, then draw the fold
    corner = [P(312, 88), (x1 + 1, y0 - 1), P(384, 160)]
    cut = Image.new("L", (S, S), 0)
    ImageDraw.Draw(cut).polygon(corner, fill=255)
    canvas.paste(grad, (0, 0), cut)
    d = ImageDraw.Draw(canvas)
    d.polygon([P(312, 88), (fx, fy), P(384, 160)], fill=FOLD)

    # Braces: stamp a round brush along the path (Pillow's wide-line joins are jagged)
    radius = L(22) / 2
    step = max(1.0, radius / 4)
    for mirror in (False, True):
        pts = [P(x, y) for x, y in brace(mirror)]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            n = max(1, int(((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5 / step))
            for i in range(n + 1):
                cx, cy = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
                d.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=BRACE)

    return canvas.resize((size, size), Image.LANCZOS)


def save(img, name):
    img.save(os.path.join(HERE, name))
    print("wrote", name, img.size)


def main():
    save(draw_icon(192), "icon-192.png")
    save(draw_icon(512), "icon-512.png")
    save(draw_icon(192, maskable=True), "icon-192-maskable.png")
    save(draw_icon(512, maskable=True), "icon-512-maskable.png")
    save(draw_icon(180), "apple-touch-icon.png")

    f16, f32, f48 = draw_icon(16), draw_icon(32), draw_icon(48)
    save(f16, "favicon-16.png")
    save(f32, "favicon-32.png")
    save(f48, "favicon-48.png")
    f48.save(os.path.join(HERE, "favicon.ico"), format="ICO", sizes=[(16, 16), (32, 32), (48, 48)])
    print("wrote favicon.ico")

    # Windows shortcut / Start menu icon (needs the large sizes)
    sizes = [16, 24, 32, 48, 64, 128, 256]
    draw_icon(256).save(os.path.join(HERE, "app.ico"), format="ICO",
                        sizes=[(n, n) for n in sizes],
                        append_images=[draw_icon(n) for n in sizes[:-1]])
    print("wrote app.ico")


if __name__ == "__main__":
    main()
