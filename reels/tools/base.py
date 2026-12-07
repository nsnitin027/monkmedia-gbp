import sys, subprocess, math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
import os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts") + "/"
def font(n, s): return ImageFont.truetype(F + n + ".ttf", max(2, int(s)))
UB = lambda s: font("unbounded-800", s)
UB6 = lambda s: font("unbounded-600", s)
MR = lambda s: font("manrope-800", s)
MR7 = lambda s: font("manrope-700", s)
font_star = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 40)

BG = (11, 10, 26); WHITE = (255, 255, 255); GREY = (170, 170, 195)
MAG = (255, 45, 149); PUR = (123, 47, 247); CYAN = (0, 212, 255); RED = (255, 70, 85); GREEN = (40, 220, 140)

def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def back(t):
    t = max(0, min(1, t)); c = 1.70158
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2

# background: dark with soft moving gradient blobs (pre-rendered blob)
def make_blob(color, r):
    pad = r
    im = Image.new("RGBA", (r * 2 + pad * 2, r * 2 + pad * 2), color + (0,))
    d = ImageDraw.Draw(im); d.ellipse((pad, pad, pad + r * 2, pad + r * 2), fill=color + (95,))
    return im.filter(ImageFilter.GaussianBlur(r // 3))
BLOBS = [(make_blob(MAG, 380), 0.0), (make_blob(PUR, 450), 2.0), (make_blob(CYAN, 330), 4.0)]

def background(t):
    im = Image.new("RGB", (W, H), BG)
    for i, (b, ph) in enumerate(BLOBS):
        x = int(W * (0.15 + 0.7 * (0.5 + 0.5 * math.sin(t * 0.35 + ph)))) - b.width // 2
        y = int(H * (0.2 + 0.6 * (0.5 + 0.5 * math.cos(t * 0.27 + ph * 1.3)))) - b.height // 2
        im.paste(b, (x, y), b)
    return im

def grad_bar(w, h):
    g = Image.new("RGB", (w, h))
    px = g.load()
    stops = [MAG, PUR, CYAN]
    for x in range(w):
        f = x / max(1, w - 1) * 2; i = min(1, int(f)); u = f - i
        c = tuple(int(stops[i][k] + (stops[i + 1][k] - stops[i][k]) * u) for k in range(3))
        for y in range(h): px[x, y] = c
    return g
GRAD = grad_bar(W, 40)

def grad_text(im, xy, text, fnt, anchor="la", alpha=1.0):
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).text(xy, text, font=fnt, fill=int(255 * alpha), anchor=anchor)
    bbox = mask.getbbox()
    if not bbox: return
    g = grad_bar(bbox[2] - bbox[0], bbox[3] - bbox[1])
    im.paste(g, bbox[:2], mask.crop(bbox))

def text(d, xy, s, fnt, fill, a=1.0, anchor="la"):
    d.text(xy, s, font=fnt, fill=fill + (int(255 * a),), anchor=anchor)

def lines_in(d, x, y, lines, fnt, fill, t, start, step=0.12, lh=None, anchor="la"):
    lh = lh or int(fnt.size * 1.22)
    for i, s in enumerate(lines):
        p = ease((t - start - i * step) / 0.4)
        if p <= 0: continue
        text(d, (x, y + i * lh + int((1 - p) * 60)), s, fnt, fill, p, anchor)

def overlay(im):
    return Image.new("RGBA", im.size, (0, 0, 0, 0))

def brand_tag(d, a=1.0):
    text(d, (W // 2, 170), "THE MONK MEDIA", UB6(30), WHITE, 0.75 * a, "ma")

def progress(im, t, total):
    w = int(W * min(1, t / total))
    if w > 0: im.paste(GRAD.crop((0, 0, w, 10)), (0, 0))

# ---------------- scenes ----------------
def _unused_s1(t):  # hook + search
    im = background(t + 0); o = overlay(im); d = ImageDraw.Draw(o)
    brand_tag(d)
    text(d, (W // 2, 300), "Google pe aapka", MR(66), WHITE, 1, "ma")
    text(d, (W // 2, 385), "business", MR(66), WHITE, 1, "ma")
    im.paste(o, (0, 0), o); o = overlay(im); d = ImageDraw.Draw(o)
    s = 1 + 0.08 * (1 - ease(t / 0.35))
    grad_text(im, (W // 2, 480), "DIKHTA HI", UB(int(104 * s)), "ma")
    grad_text(im, (W // 2, 610), "NAHI?", UB(int(104 * s)), "ma")
    # search bar
    by = 820; p = ease((t - 0.5) / 0.4)
    if p > 0:
        d.rounded_rectangle((90, by + int((1 - p) * 40), W - 90, by + 120 + int((1 - p) * 40)), 60, fill=(255, 255, 255, int(240 * p)))
        q = "best cafe near me"; n = int(max(0, min(len(q), (t - 0.8) * 22)))
        text(d, (170, by + 60), q[:n], MR7(46), (30, 30, 50), p, "lm")
        if int(t * 3) % 2 == 0:
            cx = 170 + int(d.textlength(q[:n], font=MR7(46))) + 6
            d.rectangle((cx, by + 35, cx + 4, by + 85), fill=(30, 30, 50, int(255 * p)))
        d.ellipse((115, by + 42, 147, by + 74), outline=(120, 120, 140, int(255 * p)), width=5)
    res = [("Competitor Cafe", "4.8", True), ("Competitor Bistro", "4.6", True), ("Competitor Bakers", "4.5", True)]
    for i, (nm, r, _) in enumerate(res):
        p = ease((t - 1.8 - i * 0.2) / 0.35)
        if p <= 0: continue
        y = 1000 + i * 135 + int((1 - p) * 50)
        d.rounded_rectangle((90, y, W - 90, y + 115), 26, fill=(255, 255, 255, int(28 * p)), outline=(255, 255, 255, int(60 * p)), width=2)
        text(d, (130, y + 57), nm, MR(42), WHITE, p, "lm")
        text(d, (W - 130, y + 57), r + " ★", font_star, (255, 200, 60), p, "rm")
    p = back((t - 2.7) / 0.45)
    if t > 2.7:
        y = 1415
        d.rounded_rectangle((90, y, W - 90, y + 115), 26, fill=(255, 70, 85, int(60 * min(1, p))), outline=RED + (255,), width=4)
        text(d, (130, y + 57), "Aapka business?", MR(42), WHITE, min(1, p), "lm")
        text(d, (W - 130, y + 57), "Kahin nahi", MR(40), RED, min(1, p), "rm")
    im.paste(o, (0, 0), o); return im

def s2(t):
    im = background(t + 4); o = overlay(im); d = ImageDraw.Draw(o)
    brand_tag(d)
    lines_in(d, W // 2, 640, ["Customer search kar raha hai,"], MR(56), WHITE, t, 0.0, anchor="ma")
    lines_in(d, W // 2, 720, ["call competitor ko ja rahi hai."], MR(56), GREY, t, 0.25, anchor="ma")
    im.paste(o, (0, 0), o); o = overlay(im); d = ImageDraw.Draw(o)
    p = back((t - 0.8) / 0.5)
    if p > 0:
        s = max(0.01, p)
        text(d, (W // 2, 930), "Wajah hain", MR(60), WHITE, min(1, p), "ma")
        grad_text(im, (W // 2, 1020), "3 GALTIYAN", UB(int(110 * s)), "ma", min(1, p))
        ay = 1230 + int(20 * math.sin(t * 6))
        d.polygon([(W // 2 - 50, ay), (W // 2 + 50, ay), (W // 2, ay + 60)], fill=MAG + (int(255 * min(1, p)),))
    im.paste(o, (0, 0), o); return im

def card(num, title, bullets, ph):
    def f(t):
        im = background(t + ph); o = overlay(im); d = ImageDraw.Draw(o)
        brand_tag(d)
        p = ease(t / 0.4)
        im.paste(o, (0, 0), o); o = overlay(im); d = ImageDraw.Draw(o)
        grad_text(im, (W // 2, 330 + int((1 - p) * 40)), num, UB(220), "ma", p)
        lines_in(d, W // 2, 640, title, UB(62), WHITE, t, 0.2, lh=86, anchor="ma")
        y0 = 640 + len(title) * 86 + 90
        for i, (b, col) in enumerate(bullets):
            pp = ease((t - 0.9 - i * 0.35) / 0.4)
            if pp <= 0: continue
            y = y0 + i * 170 + int((1 - pp) * 50)
            d.rounded_rectangle((100, y, W - 100, y + 140), 30, fill=(255, 255, 255, int(22 * pp)), outline=col + (int(200 * pp),), width=3)
            d.ellipse((140, y + 50, 180, y + 90), fill=col + (int(255 * pp),))
            text(d, (215, y + 70), b, MR(44), WHITE, pp, "lm")
        im.paste(o, (0, 0), o); return im
    return f

s3 = card("01", ["Google Business", "Profile adhoora"],
          [("Photos purani ya kam", RED), ("Reviews ka reply nahi", RED), ("Weekly posts band", RED)], 6)
s4 = card("02", ["Website slow,", "mobile pe kharab"],
          [("Load hone mein der", RED), ("Call button hi nahi", RED), ("Customer back dabata hai", RED)], 10)
s5 = card("03", ["Local keywords", "gayab"],
          [("'Best service' likha hai", RED), ("'Cafe in Sonipat' nahi", RED), ("Google confuse ho jata hai", RED)], 14)

def s6(t):
    im = background(t + 18); o = overlay(im); d = ImageDraw.Draw(o)
    lines_in(d, W // 2, 300, ["Apni galtiyan janna", "chahte ho?"], MR(64), WHITE, t, 0.0, lh=82, anchor="ma")
    im.paste(o, (0, 0), o); o = overlay(im); d = ImageDraw.Draw(o)
    p = back((t - 0.5) / 0.5); pa = min(1, max(0, p))
    if t > 0.5:
        d.rounded_rectangle((90, 520, W - 90, 860), 44, fill=(255, 255, 255, int(20 * pa)), outline=MAG + (int(255 * pa),), width=4)
        grad_text(im, (W // 2, 575), "FREE", UB(int(120 * max(.01, p))), "ma", pa)
        text(d, (W // 2, 730), "SEO AUDIT", UB(76), WHITE, pa, "ma")
    pp = ease((t - 1.3) / 0.4)
    if pp > 0:
        text(d, (W // 2, 960), "Comment karo", MR(56), WHITE, pp, "ma")
        pulse = 1 + 0.05 * math.sin(t * 7)
        bw, bh = int(560 * pulse), int(150 * pulse)
        d.rounded_rectangle((W // 2 - bw // 2, 1060, W // 2 + bw // 2, 1060 + bh), bh // 2, fill=MAG + (int(255 * pp),))
        text(d, (W // 2, 1060 + bh // 2), "AUDIT", UB(76), WHITE, pp, "mm")
        text(d, (W // 2, 1270), "ya DM karo — report 24 ghante mein", MR7(42), GREY, pp, "ma")
    pq = ease((t - 2.2) / 0.5)
    if pq > 0:
        text(d, (W // 2, 1400), "THE MONK MEDIA", UB(54), WHITE, pq, "ma")
        text(d, (W // 2, 1480), "Driving profits to your door", MR7(38), CYAN, pq, "ma")
        text(d, (W // 2, 1545), "themonkmedia.in", MR(40), WHITE, pq, "ma")
    im.paste(o, (0, 0), o); return im

