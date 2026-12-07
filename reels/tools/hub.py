"""Monk Media 'hub' style reel: warm beige background, central hub with 6 nodes,
camera zooms into each node, detail panel + chips pop in, big chunky bottom title.

Usage:  python3 hub.py SPEC.json OUT.mp4 [--stills]
Spec: see reels/2026-12-07-hub.json. Voice uses reel.py's piper voice + fixed CTA.
"""
import sys, os, json, math, wave, subprocess
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import base as B
import reel as R

W, H, FPS = B.W, B.H, B.FPS
WORK = os.path.join(HERE, "_work_hub")

@lru_cache(maxsize=4096)
def F(name, s): return ImageFont.truetype(B.F + name + ".ttf", max(2, int(s)))
UB = lambda s: F("unbounded-800", s)
MR = lambda s: F("manrope-800", s)
MR7 = lambda s: F("manrope-700", s)

ORANGE = (243, 112, 33); DEEP = (70, 38, 22); BROWN = (120, 80, 60); INK = (45, 35, 30)
OK = (30, 160, 90)
GLOW = {"blue": (90, 150, 255), "yellow": (255, 205, 70), "purple": (170, 120, 255),
        "red": (255, 110, 110), "pink": (255, 120, 190), "green": (80, 210, 150), "orange": (255, 150, 70)}
GRADS = {"orange": [(255, 214, 90), (255, 140, 30), (225, 70, 20)],
         "blue": [(150, 220, 255), (50, 130, 255), (40, 70, 210)],
         "purple": [(220, 170, 255), (150, 80, 255), (100, 40, 210)],
         "red": [(255, 170, 120), (240, 60, 50), (180, 20, 30)],
         "pink": [(255, 180, 220), (250, 70, 160), (190, 20, 110)],
         "green": [(170, 250, 170), (40, 200, 110), (10, 140, 80)]}

def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def inout(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
back = B.back

# ------------------------------------------------------------ background
def make_bg():
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
    top = np.array([240, 214, 192]); bot = np.array([214, 168, 136])
    base = top * (1 - y[..., None]) + bot * y[..., None]
    base = np.broadcast_to(base, (H, W, 3)).copy()
    # window light in the middle-top
    d = np.exp(-(((x - 0.55) / 0.35) ** 2 + ((y - 0.38) / 0.28) ** 2))
    base += d[..., None] * np.array([22, 22, 22])
    v = 1 - 0.18 * (((x - 0.5) * 1.6) ** 2 + ((y - 0.5) * 1.2) ** 2)
    base *= v[..., None]
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    # faint window bars
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(o)
    for xx in (330, 750): dd.rectangle((xx, 0, xx + 26, H), fill=(255, 245, 235, 28))
    dd.rectangle((0, 760, W, 786), fill=(255, 245, 235, 22))
    o = o.filter(ImageFilter.GaussianBlur(18))
    im.paste(o, (0, 0), o); return im.convert("RGBA")
BG = None

@lru_cache(maxsize=16)
def glow_sprite(col):
    r = 420; im = Image.new("RGBA", (r * 2, r * 2), col + (0,))
    ImageDraw.Draw(im).ellipse((r // 2, r // 2, r * 3 // 2, r * 3 // 2), fill=col + (150,))
    return im.filter(ImageFilter.GaussianBlur(110))

# ------------------------------------------------------------ icons
def icon(d, kind, cx, cy, s, col, w=None):
    w = w or max(2, int(s * 0.11)); c = col + (255,) if len(col) == 3 else col
    if kind == "pin":
        r = s * 0.28; d.ellipse((cx - r, cy - s * 0.42, cx + r, cy - s * 0.42 + 2 * r), fill=c)
        d.polygon([(cx - r * 0.85, cy - s * 0.42 + r * 1.35), (cx + r * 0.85, cy - s * 0.42 + r * 1.35), (cx, cy + s * 0.42)], fill=c)
        rr = r * 0.42; d.ellipse((cx - rr, cy - s * 0.42 + r - rr, cx + rr, cy - s * 0.42 + r + rr), fill=(255, 255, 255, 255))
    elif kind == "search":
        r = s * 0.27; ox, oy = cx - s * 0.08, cy - s * 0.08
        d.ellipse((ox - r, oy - r, ox + r, oy + r), outline=c, width=w)
        d.line((ox + r * 0.7, oy + r * 0.7, cx + s * 0.38, cy + s * 0.38), fill=c, width=int(w * 1.3))
    elif kind == "spark":
        for k, sc in ((0, 1.0), (1, 0.45)):
            ox = cx - s * 0.08 + k * s * 0.3; oy = cy + s * 0.05 - k * s * 0.32; R_ = s * 0.4 * sc; r_ = R_ * 0.22
            pts = []
            for j in range(8):
                a = math.pi / 4 * j - math.pi / 2; rad = R_ if j % 2 == 0 else r_
                pts.append((ox + rad * math.cos(a), oy + rad * math.sin(a)))
            d.polygon(pts, fill=c)
    elif kind == "target":
        for k, rr in enumerate((0.4, 0.26, 0.11)):
            r = s * rr
            if k < 2: d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=c, width=w)
            else: d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c)
    elif kind == "camera":
        r = s * 0.38; d.rounded_rectangle((cx - r, cy - r, cx + r, cy + r), int(r * 0.5), outline=c, width=w)
        rr = r * 0.45; d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=c, width=w)
        d.ellipse((cx + r * 0.5 - w * 0.6, cy - r * 0.62 - w * 0.6, cx + r * 0.5 + w * 0.6, cy - r * 0.62 + w * 0.6), fill=c)
    elif kind == "web":
        rx, ry = s * 0.42, s * 0.33; d.rounded_rectangle((cx - rx, cy - ry, cx + rx, cy + ry), int(s * 0.07), outline=c, width=w)
        d.line((cx - rx, cy - ry * 0.4, cx + rx, cy - ry * 0.4), fill=c, width=w)
        for k in range(3):
            q = cx - rx + s * 0.1 + k * s * 0.1; d.ellipse((q - w * 0.5, cy - ry * 0.72 - w * 0.5, q + w * 0.5, cy - ry * 0.72 + w * 0.5), fill=c)
    elif kind == "shop":
        rx = s * 0.4; top = cy - s * 0.3
        for k in range(4):
            x0 = cx - rx + k * rx / 2; d.pieslice((x0, top, x0 + rx / 2, top + s * 0.3), 0, 180, fill=c)
        d.rectangle((cx - rx, top - s * 0.06, cx + rx, top + s * 0.15), fill=c)
        d.rectangle((cx - rx * 0.85, top + s * 0.25, cx + rx * 0.85, cy + s * 0.38), outline=c, width=w)
        d.rectangle((cx - s * 0.1, cy + s * 0.05, cx + s * 0.1, cy + s * 0.38), fill=c)
    elif kind == "star":
        pts = []
        for j in range(10):
            a = math.pi / 5 * j - math.pi / 2; rad = s * 0.42 if j % 2 == 0 else s * 0.18
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
        d.polygon(pts, fill=c)
    elif kind == "chat":
        rx, ry = s * 0.4, s * 0.28; d.rounded_rectangle((cx - rx, cy - ry - s * 0.06, cx + rx, cy + ry - s * 0.06), int(s * 0.12), fill=c)
        d.polygon([(cx - rx * 0.5, cy + ry * 0.6), (cx - rx * 0.1, cy + ry * 0.6), (cx - rx * 0.6, cy + s * 0.4)], fill=c)
        for k in (-1, 0, 1): d.ellipse((cx + k * s * 0.17 - w * 0.6, cy - s * 0.06 - w * 0.6, cx + k * s * 0.17 + w * 0.6, cy - s * 0.06 + w * 0.6), fill=(255, 255, 255, 255))
    elif kind == "phone":
        rx, ry = s * 0.24, s * 0.42; d.rounded_rectangle((cx - rx, cy - ry, cx + rx, cy + ry), int(s * 0.08), outline=c, width=w)
        d.line((cx - s * 0.06, cy + ry * 0.75, cx + s * 0.06, cy + ry * 0.75), fill=c, width=w)
    elif kind == "chart":
        for k, hh in enumerate((0.3, 0.5, 0.75)):
            x0 = cx - s * 0.36 + k * s * 0.26; d.rounded_rectangle((x0, cy + s * 0.38 - s * hh, x0 + s * 0.18, cy + s * 0.38), 3, fill=c)
    elif kind == "megaphone":
        d.polygon([(cx - s * 0.36, cy - s * 0.12), (cx + s * 0.3, cy - s * 0.38), (cx + s * 0.3, cy + s * 0.38), (cx - s * 0.36, cy + s * 0.12)], fill=c)
        d.rectangle((cx - s * 0.26, cy + s * 0.1, cx - s * 0.1, cy + s * 0.38), fill=c)
    elif kind == "calendar":
        r = s * 0.38; d.rounded_rectangle((cx - r, cy - r * 0.8, cx + r, cy + r), int(s * 0.07), outline=c, width=w)
        d.rectangle((cx - r, cy - r * 0.8, cx + r, cy - r * 0.3), fill=c)
        for i in range(3):
            for j in range(2): q = cx - r * 0.55 + i * r * 0.55; p = cy + j * r * 0.45; d.rectangle((q - w * .6, p - w * .6, q + w * .6, p + w * .6), fill=c)
    elif kind == "whatsapp":
        r = s * 0.36; d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=c, width=w)
        d.polygon([(cx - r * 0.75, cy + r * 0.55), (cx - r * 1.05, cy + r * 1.05), (cx - r * 0.45, cy + r * 0.85)], fill=c)
        icon(d, "phone_small", cx, cy, s * 0.5, col, w)
    elif kind == "phone_small":
        d.arc((cx - s * 0.35, cy - s * 0.35, cx + s * 0.35, cy + s * 0.35), 100, 260, fill=c, width=int(w * 1.4))

# ------------------------------------------------------------ sprites (drawn big once, resized per frame)
SP = 2.4
def shadowed(card, rad, pad):
    """card: RGBA image of the card. returns card with soft shadow, pad px each side."""
    w, h = card.size; out = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((pad, pad + pad * 0.35, pad + w, pad + h + pad * 0.35), rad, fill=(90, 45, 20, 70))
    sh = sh.filter(ImageFilter.GaussianBlur(pad * 0.45)); out.alpha_composite(sh); out.alpha_composite(card, (pad, pad)); return out

@lru_cache(maxsize=64)
def node_sprite(ic, label, num, focus, size=190):
    s = int(size * SP); rad = int(s * 0.2)
    card = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rounded_rectangle((0, 0, s - 1, s - 1), rad, fill=(255, 255, 255, 255), outline=ORANGE + (255,) if focus else (235, 215, 200, 255), width=int(s * (0.035 if focus else 0.012)))
    icon(d, ic, s // 2, int(s * 0.33), int(s * 0.3), ORANGE)
    lines = label.split("/")
    f = UB(int(s * 0.095))
    for k, l in enumerate(lines):
        while d.textlength(l.strip(), font=f) > s * 0.86: f = UB(f.size - 2)
    for k, l in enumerate(lines):
        d.text((s // 2, int(s * 0.62) + k * int(f.size * 1.25)), l.strip(), font=f, fill=INK + (255,), anchor="ma")
    pad = int(s * 0.12); out = shadowed(card, rad, pad)
    if num:
        d2 = ImageDraw.Draw(out); r = int(s * 0.1); cx, cy = pad + s - int(s * 0.05), pad + int(s * 0.05)
        d2.ellipse((cx - r, cy - r, cx + r, cy + r), fill=ORANGE + (255,), outline=(255, 255, 255, 255), width=int(r * 0.18))
        d2.text((cx, cy), str(num), font=UB(int(r * 1.05)), fill=(255, 255, 255, 255), anchor="mm")
    return out, pad

@lru_cache(maxsize=64)
def chip_sprite(ic, label, col, size=96):
    s = int(size * SP); rad = int(s * 0.24)
    card = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rounded_rectangle((0, 0, s - 1, s - 1), rad, fill=(248, 250, 255, 255), outline=col + (255,), width=int(s * 0.04))
    icon(d, ic, s // 2, s // 2, int(s * 0.52), col)
    pad = int(s * 0.12); out = shadowed(card, rad, pad)
    # label pill under the card
    f = MR(int(s * 0.17)); tw = int(ImageDraw.Draw(out).textlength(label, font=f))
    full = Image.new("RGBA", (max(out.width, tw + 60), out.height + int(s * 0.32)), (0, 0, 0, 0))
    full.alpha_composite(out, ((full.width - out.width) // 2, 0)); d = ImageDraw.Draw(full)
    y = pad + s + int(s * 0.04)
    d.rounded_rectangle((full.width // 2 - tw // 2 - 14, y, full.width // 2 + tw // 2 + 14, y + int(f.size * 1.4)), int(f.size * 0.6), fill=(255, 255, 255, 210))
    d.text((full.width // 2, y + int(f.size * 0.7)), label, font=f, fill=INK + (255,), anchor="mm")
    return full, (full.width // 2, pad + s // 2)

@lru_cache(maxsize=4)
def hub_sprite(label, size=170):
    s = int(size * SP); out = Image.new("RGBA", (int(s * 2.2), int(s * 1.75)), (0, 0, 0, 0)); cx, cy = out.width // 2, int(s * 0.62)
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((cx - s // 2, cy - s // 2 + 18, cx + s // 2, cy + s // 2 + 18), fill=(150, 60, 10, 110))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(30)))
    disc = Image.new("RGBA", (s, s), (0, 0, 0, 0)); g = np.linspace(0, 1, s)[:, None]
    arr = np.zeros((s, s, 4), np.uint8); c1, c2 = np.array([255, 170, 70]), np.array([235, 80, 20])
    arr[..., :3] = (c1 * (1 - g[..., None]) + c2 * g[..., None]).astype(np.uint8); disc = Image.fromarray(arr, "RGBA")
    m = Image.new("L", (s, s), 0); ImageDraw.Draw(m).ellipse((0, 0, s - 1, s - 1), fill=255); disc.putalpha(m)
    out.alpha_composite(disc, (cx - s // 2, cy - s // 2)); d = ImageDraw.Draw(out)
    d.ellipse((cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2), outline=(255, 255, 255, 255), width=int(s * 0.04))
    icon(d, "shop", cx, cy, int(s * 0.55), (255, 255, 255))
    if not label: return out, (cx, cy)
    f = UB(int(s * 0.16)); tw = d.textlength(label, font=f); y = cy + s // 2 + int(s * 0.12)
    d.rounded_rectangle((cx - tw / 2 - 30, y, cx + tw / 2 + 30, y + f.size * 1.6), int(f.size * 0.8), fill=(40, 25, 18, 235), outline=ORANGE + (255,), width=5)
    d.text((cx, y + f.size * 0.8), label, font=f, fill=(255, 255, 255, 255), anchor="mm")
    return out, (cx, cy)

def put(im, spr, anchor_xy, ax, ay, scale, alpha=1.0):
    """paste sprite so that sprite point (ax,ay) lands on anchor_xy; scale relative to SP-size"""
    k = scale / SP
    if k <= 0.01 or alpha <= 0.01: return
    w, h = max(1, int(spr.width * k)), max(1, int(spr.height * k))
    sp = spr.resize((w, h), Image.BILINEAR)
    if alpha < 1: a = sp.getchannel("A").point(lambda v: int(v * alpha)); sp.putalpha(a)
    x, y = int(anchor_xy[0] - ax * k), int(anchor_xy[1] - ay * k)
    if x > W or y > H or x + w < 0 or y + h < 0: return
    im.alpha_composite(sp, (x, y)) if x >= 0 and y >= 0 and x + w <= W and y + h <= H else _paste_clip(im, sp, x, y)

def _paste_clip(im, sp, x, y):
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + sp.width), min(H, y + sp.height)
    if x1 <= x0 or y1 <= y0: return
    im.alpha_composite(sp.crop((x0 - x, y0 - y, x1 - x, y1 - y)), (x0, y0))

# ------------------------------------------------------------ chunky text
@lru_cache(maxsize=64)
def grad_img(w, h, key):
    stops = GRADS[key]; y = np.linspace(0, 1, h)[:, None]
    a = np.zeros((h, w, 3))
    for c in range(3):
        a[..., c] = np.interp(y, [0, 0.5, 1], [stops[0][c], stops[1][c], stops[2][c]])
    return Image.fromarray(a.astype(np.uint8)).convert("RGBA")

def chunky(im, xy, s, size, fill="white", alpha=1.0, scale=1.0, maxw=980, anchor="mm"):
    f = UB(size)
    dm = ImageDraw.Draw(Image.new("L", (1, 1)))
    while dm.textlength(s, font=f) > maxw and f.size > 20: f = UB(f.size - 2)
    f = UB(max(4, int(f.size * scale)))
    sw = max(2, int(f.size * 0.07))
    bb = dm.textbbox((0, 0), s, font=f, stroke_width=sw, anchor=anchor)
    w, h = bb[2] - bb[0] + 40, bb[3] - bb[1] + 60
    L = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L); o = (20 - bb[0], 20 - bb[1])
    # 3D extrude / shadow
    for k in range(int(f.size * 0.09), 0, -1):
        d.text((o[0], o[1] + k), s, font=f, fill=DEEP + (255,), stroke_width=sw, stroke_fill=DEEP + (255,), anchor=anchor)
    d.text(o, s, font=f, fill=(255, 255, 255, 255), stroke_width=sw, stroke_fill=DEEP + (255,), anchor=anchor)
    if fill != "white":
        m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).text(o, s, font=f, fill=255, anchor=anchor)
        g = grad_img(w, h, fill).copy(); g.putalpha(m); L.alpha_composite(g)
    if alpha < 1: L.putalpha(L.getchannel("A").point(lambda v: int(v * alpha)))
    _paste_clip(im, L, int(xy[0] - o[0]), int(xy[1] - o[1]))

# ------------------------------------------------------------ build timeline
NODE_R = 370
ANG = [-120, -60, 0, 60, 120, 180]
def npos(i): a = math.radians(ANG[i]); return (NODE_R * math.cos(a), NODE_R * math.sin(a) * 0.92)

def build(spec, out, stills=False):
    global BG
    BG = make_bg()
    global BANDS
    a = np.zeros((H, 1), np.float32); a[:250] = 1; a[250:390] = np.linspace(1, 0, 140)[:, None]
    top = BG.copy(); top.putalpha(Image.fromarray((np.broadcast_to(a, (H, W)) * 255).astype(np.uint8)))
    b = np.zeros((H - 1380, 1), np.float32); b[:110] = np.linspace(0, 0.92, 110)[:, None]; b[110:] = 0.92
    bot = BG.crop((0, 1380, W, H)); bot.putalpha(Image.fromarray((np.broadcast_to(b, (H - 1380, W)) * 255).astype(np.uint8)))
    BANDS = (top, bot)
    os.makedirs(WORK, exist_ok=True)
    for f_ in os.listdir(WORK): os.remove(os.path.join(WORK, f_))
    nodes = spec["nodes"]; scenes = spec["scenes"]
    if scenes[-1]["type"] != "cta": scenes.append({"type": "cta"})
    scenes[-1]["voice"] = [R.CTA_VOICE]
    starts, tcur, k, sr = [], 0.0, 0, None
    for i, S in enumerate(scenes):
        ss, tt = [], 0.0
        for v in S["voice"]:
            k += 1; d_, sr = R.tts(v, f"{WORK}/vo{k}.wav")
            ss.append(round(tt, 3)); starts.append((k, round(tcur + tt, 3))); tt += d_ + R.GAP
        if i == len(scenes) - 1: tt += 1.4
        S["_t0"] = tcur; S["_dur"] = round(tt * FPS) / FPS; S["_ss"] = ss; tcur += S["_dur"]
    TOTAL = tcur; print("total", round(TOTAL, 1), "sec")

    def cam_target(S):
        ty = S["type"]
        if ty in ("hook", "pains"): return (0, 0, 1.65, 900)
        if ty == "node": x, y = npos(S["node"]); return (x, y, 1.9, 720)
        if ty == "question": return (0, 0, 0.86, 930)
        if ty == "cta": return (0, 0, 0.7, 1000)
        return (0, 0, 1.0, 1000)
    targets = [cam_target(S) for S in scenes]

    def camera(t):
        for i, S in enumerate(scenes):
            if t < S["_t0"] + S["_dur"] or i == len(scenes) - 1:
                cur = targets[i]; prev = targets[i - 1] if i else cur
                p = inout((t - S["_t0"]) / 0.75)
                return tuple(prev[j] + (cur[j] - prev[j]) * p for j in range(4)), i
        return targets[-1], len(scenes) - 1

    twist = next((S for S in scenes if S["type"] == "twist"), scenes[0])
    def node_appear(i):
        return twist["_t0"] + 0.4 + i * 0.28
    focus_start = {S["node"]: S["_t0"] for S in scenes if S["type"] == "node"}

    def frame(t):
        (cx, cy, s, ay), si = camera(t); S = scenes[si]; lt = t - S["_t0"]; dur = S["_dur"]
        im = BG.copy()
        P = lambda x, y: (540 + (x - cx) * s, ay + (y - cy) * s)
        cta_fade = 1.0
        if S["type"] == "cta": cta_fade = 1 - ease(lt / 0.6)
        # glow behind focused node
        if S["type"] == "node":
            n = nodes[S["node"]]; g = glow_sprite(GLOW[n.get("glow", "orange")]); pa = ease(lt / 0.8)
            gx, gy = P(*npos(S["node"])); gg = g.copy(); gg.putalpha(gg.getchannel("A").point(lambda v: int(v * pa)))
            _paste_clip(im, gg, int(gx - g.width / 2), int(gy - g.height / 2))
        elif S["type"] in ("hook", "pains"):
            g = glow_sprite(GLOW["orange"]); x, y = P(0, 0); _paste_clip(im, g, int(x - g.width / 2), int(y - g.height / 2))
        o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
        hx, hy = P(0, 0)
        # lines hub -> nodes
        for i in range(6):
            pa = ease((t - node_appear(i)) / 0.5) * cta_fade
            if pa <= 0: continue
            nx, ny = P(*npos(i)); ex, ey = hx + (nx - hx) * pa, hy + (ny - hy) * pa
            d.line((hx, hy, ex, ey), fill=BROWN + (int(150 * pa),), width=max(2, int(3 * s)))
        # rotating rays around hub
        rot = t * 0.6
        for j in range(16):
            a = rot + j * math.pi / 8; r0, r1 = 105 * s, (135 + 12 * math.sin(t * 3 + j)) * s
            d.line((hx + r0 * math.cos(a), hy + r0 * math.sin(a), hx + r1 * math.cos(a), hy + r1 * math.sin(a)), fill=ORANGE + (int(150 * cta_fade),), width=max(2, int(9 * s)))
        # traveling dot to focused node
        if S["type"] == "node" and lt > 0.3:
            nx, ny = P(*npos(S["node"])); u = ((lt - 0.3) * 0.6) % 1
            px, py = hx + (nx - hx) * u, hy + (ny - hy) * u; r = 8 * s
            d.ellipse((px - r, py - r, px + r, py + r), fill=(255, 255, 255, 255), outline=ORANGE + (255,), width=max(2, int(3 * s)))
        im.alpha_composite(o)
        # hub
        hs, (hax, hay) = hub_sprite(spec.get("hub_label", "AAPKA BUSINESS") if S["type"] != "node" else "")
        pop = back(t / 0.5); put(im, hs, (hx, hy), hax, hay, s * 0.98 * max(0.01, pop) * (1 + 0.03 * math.sin(t * 4)), cta_fade)
        # nodes + chips
        for i, n in enumerate(nodes):
            p = back((t - node_appear(i)) / 0.45)
            if p <= 0: continue
            focused = S["type"] == "node" and S["node"] == i
            nx, ny = P(*npos(i))
            # chips while focused
            if focused:
                for j, (ic, lab, dx, dy) in enumerate(n.get("chips", [])):
                    cp = back((lt - 0.7 - j * 0.35) / 0.4)
                    if cp <= 0: continue
                    qx, qy = P(npos(i)[0] + dx, npos(i)[1] + dy)
                    od = ImageDraw.Draw(im); od.line((nx, ny, qx, qy), fill=GLOW[n.get("glow", "orange")] + (200,), width=max(2, int(2.5 * s)))
                    spr, (ax_, ay_) = chip_sprite(ic, lab, tuple(int(c * 0.8) for c in GLOW[n.get("glow", "orange")]))
                    put(im, spr, (qx, qy), ax_, ay_, s * min(1.1, cp))
            spr, pad = node_sprite(n["icon"], n["label"], i + 1, focused)
            put(im, spr, (nx, ny), spr.width / 2, spr.height / 2, s * max(0.01, min(1.15, p)), cta_fade)
        # fade bands behind header and bottom title
        im.alpha_composite(BANDS[0]); im.alpha_composite(BANDS[1], (0, 1380))
        # screen-space content
        o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
        if S["type"] == "node":
            panel(im, S, nodes[S["node"]], lt, dur)
        if S["type"] == "pains":
            for j, (l1, tag) in enumerate(S["cards"]):
                st = S["_ss"][j] if j < len(S["_ss"]) else 0.3 + j * 1.5
                p = back((lt - st) / 0.45)
                if p <= 0: continue
                y = 1170 + j * 150 + int((1 - min(1, p)) * 40)
                card_row(im, 110, y, 860, 125, l1, tag, (215, 50, 40), min(1, p))
        if S["type"] == "question":
            opts = S.get("options", ["0", "1", "2", "3", "4", "5", "6"])
            for j, nm in enumerate(opts):
                p = back((lt - dur * 0.35 - j * 0.12) / 0.4)
                if p <= 0: continue
                cxp = 540 + (j - (len(opts) - 1) / 2) * 138; r = 58 * min(1.1, p)
                d.ellipse((cxp - r, 1395 - r, cxp + r, 1395 + r), fill=ORANGE + (255,), outline=(255, 255, 255, 255), width=5)
                d.text((cxp, 1395), nm, font=UB(int(56 * min(1.1, p))), fill=(255, 255, 255, 255), anchor="mm")
        im.alpha_composite(o)
        if S["type"] == "cta": cta(im, lt)
        # header (fixed)
        hd = spec["header"]
        chunky(im, (540, 120), hd[0], 66, "white", maxw=960)
        chunky(im, (540, 205), hd[1], 74, "orange", maxw=960)
        pill = S.get("pill") or (f"{S['node']+1:02d} / 06  {nodes[S['node']]['name']}" if S["type"] == "node" else spec.get("pill", ""))
        if pill:
            f = UB(34); dd = ImageDraw.Draw(im); tw = dd.textlength(pill, font=f)
            dd.rectangle((540 - tw / 2 - 22, 272, 540 + tw / 2 + 22, 330), fill=(35, 22, 16, 255), outline=ORANGE + (255,), width=4)
            dd.text((540, 301), pill, font=f, fill=(255, 255, 255, 255), anchor="mm")
        # bottom title
        if S["type"] != "cta" and S.get("small"):
            p1 = ease((lt - 0.15) / 0.35); p2 = back((lt - 0.35) / 0.45)
            if p1 > 0: chunky(im, (540, 1545), S["small"], 50, "white", alpha=p1)
            if p2 > 0: chunky(im, (540, 1650), S["big"], 118, S.get("color", "orange"), alpha=min(1, p2 * 1.5), scale=max(0.05, p2), maxw=1000)
        return im.convert("RGB")

    if stills:
        for i, S in enumerate(scenes):
            frame(S["_t0"] + S["_dur"] - 0.3).save(f"{out}_scene{i+1}.png")
        return
    n = round(TOTAL * FPS)
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", f"{WORK}/v.mp4"], stdin=subprocess.PIPE)
    for j in range(n):
        pr.stdin.write(frame(j / FPS).tobytes())
        if j % 150 == 0: print("frame", j, "/", n, flush=True)
    pr.stdin.close(); assert pr.wait() == 0
    voice = np.zeros(int(TOTAL * sr) + sr)
    for kk, st in starts:
        w = wave.open(f"{WORK}/vo{kk}.wav"); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
        i0 = int(st * sr); voice[i0:i0 + len(a)] += a[:len(voice) - i0]
    voice = voice / np.max(np.abs(voice)) * 0.9
    w = wave.open(f"{WORK}/voice.wav", "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((voice * 32767).astype(np.int16).tobytes()); w.close()
    R.music(TOTAL, f"{WORK}/music.wav", spec.get("bpm", 104))
    flt = ("[1:a]aresample=44100,apad,highpass=f=90,equalizer=f=250:t=q:w=1:g=-3,equalizer=f=3200:t=q:w=1.2:g=5,equalizer=f=8000:t=h:w=1:g=2,"
           "acompressor=threshold=-22dB:ratio=4:attack=5:release=90:makeup=4,asplit=2[v][sc];[2:a]apad,volume=0.09[m0];"
           "[m0][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[m];"
           f"[v][m]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1:LRA=9,afade=t=out:st={TOTAL-1.5:.2f}:d=1.5[a]")
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{WORK}/v.mp4", "-i", f"{WORK}/voice.wav", "-i", f"{WORK}/music.wav",
                           "-filter_complex", flt, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
                           "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", out + ".tmp.mp4"])
    os.rename(out + ".tmp.mp4", out); print("wrote", out)

def card_row(im, x, y, w, h, txt, tag, col, a):
    o = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    d.rounded_rectangle((20, 20, 20 + w, 20 + h), 28, fill=(255, 255, 255, int(245 * a)), outline=col + (int(255 * a),), width=4)
    f = MR(44)
    while d.textlength(txt, font=f) > w - 260 and f.size > 24: f = MR(f.size - 2)
    d.text((60, 20 + h // 2), txt, font=f, fill=INK + (int(255 * a),), anchor="lm")
    if tag:
        ft = UB(34); tw = d.textlength(tag, font=ft)
        d.rounded_rectangle((20 + w - tw - 60, 20 + h // 2 - 32, 20 + w - 24, 20 + h // 2 + 32), 18, fill=col + (int(40 * a),))
        d.text((20 + w - 42, 20 + h // 2), tag, font=ft, fill=col + (int(255 * a),), anchor="rm")
    _paste_clip(im, o, x - 20, y - 20)

def panel(im, S, n, lt, dur):
    rows = n["rows"]; p = ease((lt - 0.55) / 0.4)
    if p <= 0: return
    x0, y0, w = 90, 985 + int((1 - p) * 50), 900; h = 100 + len(rows) * 92
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 14, x0 + w, y0 + h + 14), 34, fill=(90, 45, 20, int(60 * p)))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(o)
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 34, fill=(255, 255, 255, int(250 * p)))
    ft = MR(34); title = n["panel"]
    while d.textlength(title, font=ft) > w - 80 and ft.size > 20: ft = MR(ft.size - 2)
    d.text((x0 + 40, y0 + 52), title, font=ft, fill=ORANGE + (int(255 * p),), anchor="lm")
    rs = n.get("row_times") or [0.9 + (dur - 1.6) * j / max(1, len(rows)) for j in range(len(rows))]
    for j, (txt, tag) in enumerate(rows):
        q = ease((lt - rs[j]) / 0.35)
        if q <= 0: continue
        y = y0 + 100 + j * 92 + int((1 - q) * 20)
        d.rounded_rectangle((x0 + 28, y, x0 + w - 28, y + 76), 20, fill=(250, 238, 228, int(255 * q)))
        d.ellipse((x0 + 52, y + 24, x0 + 80, y + 52), fill=OK + (int(255 * q),))
        d.line((x0 + 59, y + 38, x0 + 65, y + 45, x0 + 74, y + 31), fill=(255, 255, 255, int(255 * q)), width=4)
        f = MR(38)
        while d.textlength(txt, font=f) > w - 330 and f.size > 22: f = MR(f.size - 2)
        d.text((x0 + 100, y + 38), txt, font=f, fill=INK + (int(255 * q),), anchor="lm")
        if tag: d.text((x0 + w - 56, y + 38), tag, font=MR(34), fill=OK + (int(255 * q),), anchor="rm")
    im.alpha_composite(o)

def cta(im, lt):
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    p = ease((lt - 0.3) / 0.4)
    if p > 0: chunky(im, (540, 470), "Chahiye FREE", 62, "white", alpha=p)
    pb = back((lt - 0.6) / 0.5)
    if pb > 0:
        a = min(1, pb); bx = ImageDraw.Draw(im)
        bx.rounded_rectangle((110, 560, 970, 860), 44, fill=(255, 255, 255, int(235 * a)), outline=ORANGE + (int(255 * a),), width=6)
        chunky(im, (540, 650), "FREE", 120, "orange", alpha=a, scale=max(0.05, pb))
        chunky(im, (540, 790), "SEO AUDIT", 80, "white", alpha=a)
    pp = ease((lt - 2.0) / 0.4)
    if pp > 0:
        d.text((540, 960), "Comment karo", font=MR(58), fill=INK + (int(255 * pp),), anchor="mm")
        pulse = 1 + 0.05 * math.sin(lt * 7); bw, bh = int(560 * pulse), int(150 * pulse)
        d.rounded_rectangle((540 - bw // 2, 1030, 540 + bw // 2, 1030 + bh), bh // 2, fill=ORANGE + (int(255 * pp),), outline=(255, 255, 255, int(255 * pp)), width=6)
    im.alpha_composite(o); o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    if pp > 0:
        pulse = 1 + 0.05 * math.sin(lt * 7); bh = int(150 * pulse)
        d.text((540, 1030 + bh // 2), "AUDIT", font=UB(80), fill=(255, 255, 255, int(255 * pp)), anchor="mm")
    pq = ease((lt - 3.2) / 0.4)
    if pq > 0: d.text((540, 1250), "ya humein DM karo", font=MR(50), fill=BROWN + (int(255 * pq),), anchor="mm")
    im.alpha_composite(o)
    pz = ease((lt - 4.2) / 0.5)
    if pz > 0:
        chunky(im, (540, 1420), "THE MONK MEDIA", 64, "white", alpha=pz)
        dd = ImageDraw.Draw(im)
        dd.text((540, 1510), "Driving profits to your door", font=MR(40), fill=ORANGE, anchor="mm")
        dd.rounded_rectangle((300, 1560, 780, 1640), 40, fill=(40, 25, 18, 235))
        dd.text((540, 1600), "themonkmedia.in", font=MR(44), fill=(255, 255, 255), anchor="mm")

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    build(spec, sys.argv[2], "--stills" in sys.argv)
