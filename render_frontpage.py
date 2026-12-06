#!/usr/bin/env python3
"""Render the 6 December 2026 world-news front page to entry.png.

Fresh build for make.fun bounty news-image-20261206. Draws a newspaper
front page with Pillow only; output is a deterministic function of this
file (no timestamps, no randomness, no network).
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 241, 227)   # warm newsprint
INK = (25, 25, 25)
RED = (158, 27, 27)
GREY = (90, 90, 90)
RULE = (25, 25, 25)
PANEL = (233, 226, 208)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SERIF = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, fnt, width):
    """Greedy word wrap; returns list of lines that fit `width`."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(d, x, y, text, fnt, width, fill=INK, leading=None):
    """Draw wrapped paragraph; return y after last line."""
    lh = leading or int(fnt.size * 1.32)
    for line in wrap(d, text, fnt, width):
        d.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def centre(d, cx, y, text, fnt, fill=INK):
    d.text((cx - d.textlength(text, font=fnt) / 2, y), text, font=fnt, fill=fill)


def rule(d, x0, x1, y, w=2, fill=RULE):
    d.line([(x0, y), (x1, y)], fill=fill, width=w)


# ---------------------------------------------------------------- art panels
def art_flag(d, x, y, w, h):
    """Half-mast flag over a dark panel (lead story)."""
    d.rectangle([x, y, x + w, y + h], fill=(34, 52, 92))
    # stripes
    fx, fy, fw, fh = x + 30, y + 34, w - 110, h - 68
    stripe = fh / 13
    for i in range(13):
        c = (178, 34, 52) if i % 2 == 0 else (240, 240, 235)
        d.rectangle([fx, fy + i * stripe, fx + fw, fy + (i + 1) * stripe], fill=c)
    d.rectangle([fx, fy, fx + fw * 0.42, fy + stripe * 7], fill=(34, 52, 92))
    for r in range(5):
        for c_ in range(6):
            sx = fx + 10 + c_ * (fw * 0.42 - 20) / 5
            sy = fy + 8 + r * (stripe * 7 - 16) / 4
            d.ellipse([sx, sy, sx + 5, sy + 5], fill=(240, 240, 235))
    # pole, flag at half mast
    d.line([(fx - 14, y + 12), (fx - 14, y + h - 12)], fill=(200, 190, 160), width=5)
    d.ellipse([fx - 18, y + 6, fx - 10, y + 14], fill=(200, 190, 160))


def art_tunnel(d, x, y, w, h):
    """Tunnel mouth with fire and smoke."""
    d.rectangle([x, y, x + w, y + h], fill=(43, 43, 43))
    # arch
    d.pieslice([x + w * 0.18, y + h * 0.08, x + w * 0.82, y + h * 1.1],
               180, 360, fill=(18, 18, 18))
    d.rectangle([x + w * 0.18, y + h * 0.55, x + w * 0.82, y + h], fill=(18, 18, 18))
    # road
    d.polygon([(x + w * 0.30, y + h), (x + w * 0.70, y + h),
               (x + w * 0.58, y + h * 0.72), (x + w * 0.42, y + h * 0.72)],
              fill=(70, 70, 70))
    # flames
    cx = x + w * 0.5
    base = y + h * 0.86
    for (dx, fh_, col) in [(0, 74, (192, 57, 43)), (-26, 54, (232, 106, 44)),
                           (26, 54, (232, 106, 44)), (0, 46, (242, 193, 78))]:
        d.polygon([(cx + dx - 22, base), (cx + dx + 22, base),
                   (cx + dx, base - fh_)], fill=col)
    # smoke
    for (sx, sy, r) in [(0.24, 0.22, 18), (0.70, 0.16, 20), (0.82, 0.32, 14)]:
        d.ellipse([x + w * sx - r, y + h * sy - r * 0.7,
                   x + w * sx + r, y + h * sy + r * 0.7], fill=(120, 120, 120))


def art_mine(d, x, y, w, h):
    """Mountain ridge and a mine headframe."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 223, 200))
    d.ellipse([x + w - 62, y + 12, x + w - 22, y + 52], fill=(242, 193, 78))
    d.polygon([(x, y + h), (x + w * 0.30, y + h * 0.28), (x + w * 0.55, y + h)],
              fill=(107, 122, 94))
    d.polygon([(x + w * 0.38, y + h), (x + w * 0.68, y + h * 0.18),
               (x + w * 0.98, y + h)], fill=(78, 93, 67))
    d.polygon([(x + w * 0.30, y + h * 0.28), (x + w * 0.36, y + h * 0.40),
               (x + w * 0.24, y + h * 0.40)], fill=(245, 245, 240))
    # headframe
    hx, hy = x + w * 0.60, y + h * 0.52
    leg = h * 0.46
    d.line([(hx, hy + leg), (hx + 26, hy), (hx + 52, hy + leg)], fill=(40, 40, 40), width=5)
    d.line([(hx + 8, hy + leg * 0.73), (hx + 44, hy + leg * 0.73)], fill=(40, 40, 40), width=4)
    d.line([(hx + 14, hy + leg * 0.46), (hx + 38, hy + leg * 0.46)], fill=(40, 40, 40), width=4)
    d.rectangle([hx + 18, hy - 14, hx + 34, hy + 2], fill=(40, 40, 40))
    d.line([(hx + 26, hy - 14), (hx + 26, hy + leg)], fill=(40, 40, 40), width=3)


def art_skyline(d, x, y, w, h):
    """Night skyline, missile arc and intercept burst."""
    d.rectangle([x, y, x + w, y + h], fill=(46, 58, 74))
    for i in range(28):
        sx = x + 12 + (i * 37) % (w - 24)
        sy = y + 10 + (i * 53) % 26
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(240, 240, 220))
    base = y + h
    for (bx, bw, bh) in [(0.02, 0.14, 0.42), (0.18, 0.10, 0.60), (0.30, 0.16, 0.34),
                         (0.48, 0.09, 0.52), (0.59, 0.15, 0.30), (0.76, 0.11, 0.46),
                         (0.88, 0.10, 0.36)]:
        top = base - h * bh
        d.rectangle([x + w * bx, top, x + w * (bx + bw), base],
                    fill=(24, 32, 44))
        step = max(10, int(h * bh * 0.35))
        for wy in range(2):
            wy0 = top + 6 + wy * step
            if wy0 + 8 > base - 4:
                continue
            d.rectangle([x + w * bx + 6, wy0,
                         x + w * bx + 14, wy0 + 8],
                        fill=(242, 193, 78))
    # missile arc + burst
    cx, cy = x + w * 0.62, y + h * 0.30
    d.arc([x + w * 0.30, y - h * 0.35, x + w * 0.95, y + h * 0.75],
          300, 395, fill=(240, 240, 235), width=3)
    for k in range(8):
        ang = k * 3.14159 / 4
        r2 = max(12, int(h * 0.32))
        d.line([(cx, cy), (cx + r2 * (1 if k % 2 == 0 else 0.6) * math.cos(ang),
                 cy + r2 * (1 if k % 2 == 0 else 0.6) * math.sin(ang))],
               fill=(242, 193, 78), width=4)
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(242, 193, 78))


def art_podium(d, x, y, w, h):
    """Lectern, microphone and seal."""
    d.rectangle([x, y, x + w, y + h], fill=(239, 231, 214))
    # seal
    sx, sy, sr = x + w * 0.5, y + h * 0.30, max(10, int(h * 0.28))
    d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(34, 52, 92))
    d.ellipse([sx - sr + 4, sy - sr + 4, sx + sr - 4, sy + sr - 4],
              outline=(200, 190, 160), width=2)
    k = sr / 26
    d.polygon([(sx, sy - 13 * k), (sx + 4 * k, sy - 4 * k), (sx + 13 * k, sy - 3 * k),
               (sx + 6 * k, sy + 4 * k), (sx + 8 * k, sy + 13 * k), (sx, sy + 7 * k),
               (sx - 8 * k, sy + 13 * k), (sx - 6 * k, sy + 4 * k),
               (sx - 13 * k, sy - 3 * k), (sx - 4 * k, sy - 4 * k)], fill=(240, 240, 235))
    # lectern
    d.polygon([(x + w * 0.30, y + h * 0.62), (x + w * 0.70, y + h * 0.62),
               (x + w * 0.62, y + h), (x + w * 0.38, y + h)], fill=(107, 66, 38))
    d.rectangle([x + w * 0.26, y + h * 0.56, x + w * 0.74, y + h * 0.64],
                fill=(80, 48, 28))
    # microphone
    d.line([(x + w * 0.44, y + h * 0.58), (x + w * 0.40, y + h * 0.40)],
           fill=(40, 40, 40), width=3)
    d.ellipse([x + w * 0.40 - 9, y + h * 0.40 - 18, x + w * 0.40 + 9,
               y + h * 0.40], fill=(40, 40, 40))


def art_bars(d, x, y, w, h):
    """Casualty bars: 600,000+ killed of 1.6m+ casualties (scales with h)."""
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255))
    d.rectangle([x, y, x + w, y + h], outline=(180, 180, 170), width=2)
    f_lab = font(SANS_B, 12)
    f_num = font(SERIF_B, 16)
    d.text((x + 10, y + 5), "KILLED", font=f_lab, fill=INK)
    num = "600,000+"
    d.text((x + w - 10 - d.textlength(num, font=f_num), y + 3),
           num, font=f_num, fill=RED)
    d.rectangle([x + 10, y + 24, x + 10 + (w - 20) * 0.375, y + 33], fill=RED)
    d.text((x + 10, y + 37), "ALL CASUALTIES", font=f_lab, fill=INK)
    num2 = "1.6m+"
    d.text((x + w - 10 - d.textlength(num2, font=f_num), y + 35),
           num2, font=f_num, fill=INK)
    d.rectangle([x + 10, y + 56, x + w - 10, y + 65], fill=(90, 90, 90))


# ---------------------------------------------------------------- page
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX = 34  # margin

    # Masthead
    f_name = font(SERIF_B, 82)
    centre(d, W // 2, 22, "THE WORLD TODAY", f_name)
    rule(d, MX, W - MX, 118, 5)
    rule(d, MX, W - MX, 126, 2)
    f_date = font(SANS_B, 20)
    d.text((MX, 138), "SUNDAY, 6 DECEMBER 2026", font=f_date, fill=INK)
    right = "ONE DAY  ·  SIX STORIES"
    d.text((W - MX - d.textlength(right, font=f_date), 138), right,
           font=f_date, fill=RED)
    rule(d, MX, W - MX, 168, 2)

    # ---- Lead story: Fort Hood execution
    y = 186
    f_kick = font(SANS_B, 16)
    d.text((MX, y), "UNITED STATES  ·  JUSTICE", font=f_kick, fill=RED)
    f_head = font(SERIF_B, 40)
    y = para(d, MX, y + 26, "Firing squad executes Fort Hood gunman",
             f_head, 560, leading=48)
    f_body = font(SERIF, 20)
    y = para(d, MX, y + 10,
             "Nidal Hasan, the former Army major who killed 13 people at "
             "Fort Hood in 2009, was executed by firing squad on Saturday "
             "— the first U.S. military execution since 1961. His last "
             "appeals had failed.", f_body, 560, leading=27)
    art_flag(d, 622, 186, 368, 236)

    rule(d, MX, W - MX, 446, 2)

    # ---- Row A: two stories
    row_a = [
        ("CHINA  ·  DISASTER", "Tunnel fire kills 26 in Fujian",
         "A truck caught fire in the Jikeng tunnel on the Shenyang–Haikou "
         "expressway late on Friday, trapping drivers in smoke. State "
         "media said 26 people were killed.", art_tunnel),
        ("PAKISTAN  ·  SECURITY", "Eight killed in attack on gold mine",
         "Gunmen stormed Barrick's Reko Diq mine camp in Balochistan, "
         "killing eight people, among them three foreign hostages — "
         "Australian and South African nationals. All the attackers were "
         "killed, officials said.", art_mine),
    ]
    x = MX
    for kicker, head, body, art in row_a:
        art(d, x, 462, 462, 96)
        d.text((x, 566), kicker, font=f_kick, fill=RED)
        para(d, x, 588, head, font(SERIF_B, 27), 462, leading=31)
        para(d, x, 656, body, font(SERIF, 16), 462, leading=21)
        x += 462 + 28
    rule(d, MX, W - MX, 746, 2)

    # ---- Row B: three stories
    row_b = [
        ("MIDDLE EAST", "Missile aimed at Riyadh intercepted",
         "The Saudi-led coalition said it shot down a missile fired "
         "towards Riyadh as Houthi forces threatened the Saudi capital, "
         "and launched a response.", art_skyline),
        ("WASHINGTON", "Waltz named White House press secretary",
         "President Trump named UN Ambassador Mike Waltz, the former "
         "national security adviser, as his next press secretary. He "
         "starts on 1 January.", art_podium),
        ("UKRAINE WAR", "MI6: 600,000 Russian troops killed",
         "Britain's spy chief Blaise Metreweli told the Doha Forum that "
         "Russia has lost over 600,000 troops killed — 1.6 million "
         "casualties in all.",
         art_bars),
    ]
    x = MX
    for kicker, head, body, art in row_b:
        art(d, x, 762, 298, 64)
        d.text((x, 834), kicker, font=f_kick, fill=RED)
        y2 = para(d, x, 854, head, font(SERIF_B, 20), 298, leading=24)
        para(d, x, y2 + 4, body, font(SERIF, 14), 298, leading=18)
        x += 298 + 21

    # Footer
    rule(d, MX, W - MX, 990, 2)
    f_foot = font(SANS, 13)
    centre(d, W // 2, 1000, "Sources: AP · Reuters · CNN · BBC · Xinhua / Global Times · Dawn",
           f_foot, fill=GREY)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, format="PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
