"""'Paper' reel style: cream graph-paper / dark plum scenes, serif titles with a magenta italic keyword,
animated UI mock-ups (chat, notes, Google profile, phone), rubber stamps, chapter bar, line-art skyline.

Use with reel.py by setting in the spec:  "style": "paper",  "chapters": ["HOOK", ...]
Every scene:  "type": one of TYPES below,  "ch": chapter index,  "dark": true|false,
              "title": ["plain part ", "magenta italic part"],  "wm": "BIG WATERMARK WORD"
Fonts: DM Serif Display, Anton, JetBrains Mono (SIL OFL) in tools/fonts/.
"""
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from base import W, H, FPS, ease, back, F

def _f(n, s): return ImageFont.truetype(F + n + ".ttf", max(2, int(s)))
SERIF = lambda s: _f("dmserif", s)
SERIF_I = lambda s: _f("dmserif-italic", s)
ANTON = lambda s: _f("anton", s)
MONO = lambda s: _f("jbmono", s)
MONO_B = lambda s: _f("jbmono-700", s)
SANS = lambda s: _f("manrope-800", s)
SANS7 = lambda s: _f("manrope-700", s)

CREAM = (240, 233, 221); GRID = (228, 219, 205); INK = (28, 24, 32); MUTE = (140, 128, 120)
MAG = (228, 28, 118); GREEN = (22, 150, 84); RED = (214, 38, 50); WHITE = (255, 255, 255)
PLUM1 = (40, 12, 32); PLUM2 = (104, 22, 68)
CHAPTERS = ["HOOK"]
HANDLE = "@THEMONKMEDIA"
LABEL = "THE MONK MEDIA   |   DIGITAL MARKETING"

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))

# ------------------------------------------------------------------ static backgrounds
def _skyline(col):
    im = Image.new("RGBA", (W, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im); lw = 3
    g = 250
    d.line([(0, g), (W, g)], fill=col, width=lw)
    # buildings
    d.rectangle((30, 150, 120, g), outline=col, width=lw); d.rectangle((55, 200, 95, g), outline=col, width=lw)
    d.rectangle((140, 110, 250, g), outline=col, width=lw); d.arc((165, 150, 225, 210), 180, 360, fill=col, width=lw)
    d.line([(165, 180), (165, g)], fill=col, width=lw); d.line([(225, 180), (225, g)], fill=col, width=lw)
    d.pieslice((150, 60, 240, 150), 180, 360, outline=col, width=lw); d.line([(195, 40), (195, 60)], fill=col, width=lw)
    # clock tower
    d.rectangle((300, 70, 350, g), outline=col, width=lw); d.ellipse((310, 85, 340, 115), outline=col, width=lw)
    d.polygon([(295, 70), (325, 30), (355, 70)], outline=col, width=lw)
    d.rectangle((380, 170, 470, g), outline=col, width=lw)
    for x in (395, 430): d.rectangle((x, 190, x + 22, 215), outline=col, width=lw)
    # palm trees
    for px in (560, 900):
        d.line([(px, g), (px + 10, 150)], fill=col, width=lw)
        for a in (-150, -110, -70, -30):
            r = math.radians(a); d.arc((px + 10 - 60, 150 - 20, px + 10 + 60, 150 + 40), a - 25, a + 25, fill=col, width=lw)
        d.arc((px - 50, 120, px + 70, 200), 200, 340, fill=col, width=lw)
    # auto rickshaw
    ax = 650
    d.rounded_rectangle((ax, 190, ax + 110, 235), 14, outline=col, width=lw)
    d.arc((ax - 5, 160, ax + 115, 230), 190, 350, fill=col, width=lw)
    d.ellipse((ax + 10, 225, ax + 34, 249), outline=col, width=lw); d.ellipse((ax + 78, 225, ax + 102, 249), outline=col, width=lw)
    # house + hill
    d.arc((720, 200, 1180, 320), 180, 290, fill=col, width=lw)
    d.rectangle((980, 175, 1040, 225), outline=col, width=lw); d.polygon([(970, 178), (1010, 145), (1050, 178)], outline=col, width=lw)
    d.ellipse((800, 40, 880, 70), outline=col, width=lw)  # cloud-ish
    return im

def _paper_bg(dark):
    if dark:
        im = Image.new("RGB", (W, H), PLUM1)
        g = Image.linear_gradient("L").resize((W, H))
        top = Image.new("RGB", (W, H), PLUM1); bot = Image.new("RGB", (W, H), PLUM2)
        im = Image.composite(bot, top, g)
        gl = (120, 40, 90)
    else:
        im = Image.new("RGB", (W, H), CREAM); gl = GRID
    d = ImageDraw.Draw(im)
    for x in range(0, W, 54): d.line([(x, 0), (x, H)], fill=gl if not dark else tuple(int(c * 0.75) for c in PLUM2), width=1)
    for y in range(0, H, 54): d.line([(0, y), (W, y)], fill=gl if not dark else tuple(int(c * 0.75) for c in PLUM2), width=1)
    sk = _skyline((196, 178, 152) if not dark else (138, 62, 104))
    im.paste(sk, (0, H - 330), sk)
    return im

_BG = {}
def bg(dark):
    if dark not in _BG: _BG[dark] = _paper_bg(dark)
    return _BG[dark].copy()

random.seed(7)
SPARKS = [(random.randint(60, W - 60), random.randint(330, 1450), random.uniform(10, 22), random.uniform(0, 6)) for _ in range(16)]

def sparkle(d, x, y, r, col):
    d.polygon([(x, y - r), (x + r * 0.25, y - r * 0.25), (x + r, y), (x + r * 0.25, y + r * 0.25), (x, y + r),
               (x - r * 0.25, y + r * 0.25), (x - r, y), (x - r * 0.25, y - r * 0.25)], fill=col)

# ------------------------------------------------------------------ text helpers
def tw(d, s, f): return d.textlength(s, font=f)

def fit_title(d, a, b, maxw=960, size=96):
    while size > 40:
        fa, fb = SERIF(size), SERIF_I(size)
        if tw(d, a, fa) + tw(d, b, fb) <= maxw: return fa, fb
        size -= 4
    return SERIF(size), SERIF_I(size)

def rgba(c, a): return tuple(c[:3]) + (int(255 * clamp(a)),)

def shadow_box(im, box, r=22, blur=18, off=10, alpha=70):
    x0, y0, x1, y1 = [int(v) for v in box]
    pad = blur * 2
    sh = Image.new("RGBA", (x1 - x0 + pad * 2, y1 - y0 + pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((pad, pad, pad + x1 - x0, pad + y1 - y0), r, fill=(0, 0, 0, alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    im.paste(sh, (x0 - pad, y0 - pad + off), sh)

def window(im, box, title, dark=False, a=1.0, badge=None):
    """App window card. Returns inner top y."""
    x0, y0, x1, y1 = box
    shadow_box(im, box, alpha=int(80 * a))
    d = ImageDraw.Draw(im, "RGBA")
    body = (24, 20, 28) if dark else (252, 250, 246)
    d.rounded_rectangle(box, 22, fill=rgba(body, a), outline=rgba((70, 60, 70) if dark else (215, 205, 192), a), width=3)
    hc = (40, 34, 44) if dark else (238, 232, 222)
    d.rounded_rectangle((x0 + 3, y0 + 3, x1 - 3, y0 + 64), 20, fill=rgba(hc, a))
    d.rectangle((x0 + 3, y0 + 40, x1 - 3, y0 + 64), fill=rgba(hc, a))
    d.rounded_rectangle((x0 + 22, y0 + 20, x0 + 46, y0 + 44), 6, fill=rgba(MAG, a))
    d.text((x0 + 62, y0 + 33), title, font=MONO(26), fill=rgba((200, 190, 200) if dark else MUTE, a), anchor="lm")
    if badge: d.text((x1 - 26, y0 + 33), badge, font=MONO_B(24), fill=rgba(MAG, a), anchor="rm")
    return y0 + 64

def check(d, x, y, s, col, w=6):
    d.line([(x - s * 0.5, y), (x - s * 0.15, y + s * 0.35), (x + s * 0.55, y - s * 0.4)], fill=col, width=w, joint="curve")

def cross(d, x, y, s, col, w=8):
    d.line([(x - s / 2, y - s / 2), (x + s / 2, y + s / 2)], fill=col, width=w)
    d.line([(x - s / 2, y + s / 2), (x + s / 2, y - s / 2)], fill=col, width=w)

def stamp(im, txt, cx, cy, kind="bad", t=0.0, angle=-8, size=110):
    """Rubber stamp. kind: bad (red outline + X), good (green filled + check), tag (black small + check),
    white (white box, magenta text)."""
    if t <= 0: return
    p = clamp(t / 0.28); sc = 1.7 - 0.7 * ease(p); a = clamp(t / 0.12)
    f = ANTON(size)
    dd = ImageDraw.Draw(im)
    w_ = tw(dd, txt, f); icon = size * 0.62 if kind != "white" else 0
    bw, bh = int(w_ + icon + size * 0.9), int(size * 1.45)
    o = Image.new("RGBA", (bw + 40, bh + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    bx = (20, 20, 20 + bw, 20 + bh); tx = 20 + size * 0.42; ty = 20 + bh / 2
    if kind == "bad":
        d.rounded_rectangle(bx, 16, fill=(255, 250, 246, 255), outline=RED + (255,), width=9)
        d.rounded_rectangle((bx[0] + 14, bx[1] + 14, bx[2] - 14, bx[3] - 14), 10, outline=RED + (255,), width=3)
        d.text((tx, ty), txt, font=f, fill=RED + (255,), anchor="lm")
        cross(d, tx + w_ + icon * 0.75, ty, icon * 0.55, RED + (255,), 10)
    elif kind == "good":
        d.rounded_rectangle(bx, 16, fill=GREEN + (255,))
        d.text((tx, ty), txt, font=f, fill=WHITE + (255,), anchor="lm")
        check(d, tx + w_ + icon * 0.7, ty, icon * 0.7, WHITE + (255,), 10)
    elif kind == "tag":
        d.rounded_rectangle(bx, 10, fill=INK + (255,))
        d.text((tx, ty), txt, font=f, fill=WHITE + (255,), anchor="lm")
        check(d, tx + w_ + icon * 0.7, ty, icon * 0.7, WHITE + (255,), 7)
    else:
        d.rounded_rectangle((bx[0] + 10, bx[1] + 12, bx[2] + 10, bx[3] + 12), 18, fill=MAG + (255,))
        d.rounded_rectangle(bx, 18, fill=WHITE + (255,), outline=INK + (255,), width=6)
        d.text(((bx[0] + bx[2]) / 2, ty), txt, font=SERIF_I(size * 1.05), fill=MAG + (255,), anchor="mm")
    o = o.rotate(angle, Image.BICUBIC, expand=True)
    o = o.resize((max(2, int(o.width * sc)), max(2, int(o.height * sc))), Image.BICUBIC)
    if a < 1: o.putalpha(o.getchannel("A").point(lambda v: int(v * a)))
    im.paste(o, (int(cx - o.width / 2), int(cy - o.height / 2)), o)

def typed(s, t, cps=22): return s[: int(clamp(t * cps, 0, len(s)))]

# ------------------------------------------------------------------ common frame
def frame(S, t, dur):
    dark = S.get("dark", False)
    im = bg(dark)
    ink = WHITE if dark else INK
    d = ImageDraw.Draw(im, "RGBA")
    # watermark
    wm = S.get("wm")
    if wm:
        f = ANTON(400); wv = tw(d, wm, f)
        x = W / 2 - wv / 2 + 120 - t * 30
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).text((x, 640), wm, font=f, fill=(255, 255, 255, 22) if dark else (90, 60, 40, 20))
        im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB"); d = ImageDraw.Draw(im, "RGBA")
    # header
    d.text((W / 2, 72), LABEL, font=MONO_B(24), fill=rgba(ink, 0.85), anchor="mm")
    d.line([(60, 110), (W - 60, 110)], fill=rgba(ink, 0.35), width=2)
    # title
    a_, b_ = S.get("title", ["", ""])
    fa, fb = fit_title(d, a_, b_)
    p = ease(t / 0.4); yy = 205 + (1 - p) * 40
    wa, wb = tw(d, a_, fa), tw(d, b_, fb); x0 = W / 2 - (wa + wb) / 2
    d.text((x0, yy), a_, font=fa, fill=rgba(ink, p), anchor="ls")
    d.text((x0 + wa, yy), b_, font=fb, fill=rgba(MAG, p), anchor="ls")
    ul = ease((t - 0.25) / 0.4)
    if ul > 0: d.line([(x0 + wa, yy + 16), (x0 + wa + wb * ul, yy + 16)], fill=MAG, width=6)
    # sparkles
    for (sx, sy, r, ph) in SPARKS:
        k = 0.55 + 0.45 * math.sin(t * 2.2 + ph)
        sparkle(d, sx, sy, r * k, rgba(MAG, 0.85 * k))
    # chapter bar
    i = S.get("ch", 0); n = len(CHAPTERS); y = 1540; L, R = 70, W - 70; seg = (R - L) / n
    for k, nm in enumerate(CHAPTERS):
        cx = L + seg * k + 12
        cur = k == i; past = k < i
        col = ink if (cur or past) else rgba(ink, 0.4)
        d.text((cx, y), nm, font=MONO_B(26) if cur else MONO(24), fill=col if isinstance(col, tuple) and len(col) == 4 else rgba(col, 1.0 if cur else 0.75), anchor="ls")
        x1 = L + seg * k; x2 = L + seg * (k + 1) - 14
        if past: d.line([(x1, y + 20), (x2, y + 20)], fill=rgba(ink, 0.9), width=4)
        elif cur:
            d.line([(x1, y + 20), (x2, y + 20)], fill=rgba(ink, 0.25), width=4)
            d.line([(x1, y + 20), (x1 + (x2 - x1) * clamp(t / max(dur, 0.1)), y + 20)], fill=MAG, width=6)
        else: d.line([(x1, y + 20), (x2, y + 20)], fill=rgba(ink, 0.25), width=4)
    d.text((W / 2, 1620), HANDLE, font=MONO_B(24), fill=rgba(ink, 0.55), anchor="mm")
    return im

def card_in(t, st=0.15, dy=60):
    p = ease((t - st) / 0.45); return p, (1 - p) * dy

# ------------------------------------------------------------------ scene types
def sc_compose(S):
    """Hook: Instagram 'new post' composer stuck on empty caption + stamp."""
    def f(t, ss):
        im = frame(S, t, S["_dur"]); p, dy = card_in(t)
        if p <= 0: return im
        box = (110, 330 + dy, W - 110, 980 + dy)
        top = window(im, box, S.get("app", "instagram / new-post"), a=p, badge="draft")
        d = ImageDraw.Draw(im, "RGBA")
        d.rounded_rectangle((150, top + 30, 450, top + 330), 18, fill=rgba((228, 222, 212), p))
        d.polygon([(185, top + 290), (270, top + 170), (330, top + 250), (370, top + 200), (420, top + 290)], fill=rgba((200, 192, 180), p))
        d.ellipse((370, top + 70, 410, top + 110), fill=rgba((200, 192, 180), p))
        d.text((490, top + 60), "Caption", font=MONO_B(30), fill=rgba(INK, p), anchor="lm")
        d.rounded_rectangle((490, top + 95, W - 150, top + 330), 14, outline=rgba((205, 195, 182), p), width=3)
        ph = S.get("placeholder", "Aaj kya likhun...")
        shown = typed(ph, t - 0.8, 14)
        d.text((515, top + 140), shown, font=MONO(28), fill=rgba(MUTE, p), anchor="lm")
        if int(t * 2.5) % 2 == 0:
            cx = 515 + tw(d, shown, MONO(28)) + 4; d.rectangle((cx, top + 122, cx + 4, top + 160), fill=rgba(MAG, p))
        # disabled share button
        d.rounded_rectangle((W - 360, box[3] - 100, W - 150, box[3] - 40), 30, fill=rgba((215, 208, 198), p))
        d.text((W - 255, box[3] - 70), "Share", font=SANS(30), fill=rgba((160, 150, 140), p), anchor="mm")
        st = ss[1] + 0.2 if len(ss) > 1 else 2.5
        stamp(im, S.get("stamp", "IDEA ZERO"), W / 2, 1230, "bad", t - st, -7)
        return im
    return f

def sc_chat(S):
    """Customer chat: incoming bubbles one by one, unread badge, optional stamp."""
    def f(t, ss):
        im = frame(S, t, S["_dur"]); p, dy = card_in(t)
        if p <= 0: return im
        box = (110, 320 + dy, W - 110, 1060 + dy)
        msgs = S["msgs"]
        times = []
        for m in msgs:
            st = m.get("at", 0) + (ss[m["line"]] if "line" in m and m["line"] < len(ss) else 0); times.append(st)
        n_in = sum(1 for x in times if t >= x)
        top = window(im, box, S.get("app", "whatsapp / grahak"), dark=S.get("dark", False), a=p, badge=f"{n_in} new" if n_in else None)
        d = ImageDraw.Draw(im, "RGBA"); y = top + 40
        for m, st in zip(msgs, times):
            lt = t - st
            if lt < 0: continue
            q = back(clamp(lt / 0.35)); a = clamp(lt / 0.15) * p
            f_ = SANS7(36); txt = m["text"]; w_ = tw(d, txt, f_) + 150; h_ = 88
            x0 = 150 if not m.get("me") else W - 150 - w_
            col = (255, 255, 255) if not m.get("me") else (220, 248, 198)
            o = Image.new("RGBA", (int(w_) + 4, h_ + 4), (0, 0, 0, 0)); od = ImageDraw.Draw(o)
            od.rounded_rectangle((0, 0, w_, h_), 26, fill=col + (255,))
            od.text((30, h_ / 2), txt, font=f_, fill=INK + (255,), anchor="lm")
            od.text((w_ - 16, h_ - 14), m.get("time", ""), font=MONO(18), fill=MUTE + (255,), anchor="rs")
            sc = max(0.05, q); o = o.resize((max(2, int(o.width * sc)), max(2, int(o.height * sc))))
            if a < 1: o.putalpha(o.getchannel("A").point(lambda v: int(v * a)))
            im.paste(o, (int(x0 if not m.get("me") else x0 + w_ * (1 - sc)), int(y)), o)
            y += h_ + 26
        if S.get("stamp"):
            st = S.get("stamp_at", 0) + (ss[S["stamp_line"]] if "stamp_line" in S and S["stamp_line"] < len(ss) else 0)
            stamp(im, S["stamp"], W / 2 + 60, 1300, S.get("stamp_kind", "bad"), t - st, -6)
        return im
    return f

def sc_convert(S):
    """Questions on the left turn into REEL tags on the right."""
    def f(t, ss):
        im = frame(S, t, S["_dur"]); d = ImageDraw.Draw(im, "RGBA")
        items = S["items"]; t2 = ss[1] if len(ss) > 1 else 2.0
        for k, q in enumerate(items):
            lt = t - 0.3 - k * 0.25
            if lt < 0: continue
            a = clamp(lt / 0.3); y = 360 + k * 190
            shadow_box(im, (90, y, 560, y + 140), alpha=int(50 * a))
            d.rounded_rectangle((90, y, 560, y + 140), 20, fill=rgba((252, 250, 246), a), outline=rgba((215, 205, 192), a), width=3)
            d.text((120, y + 45), f"Q{k+1:02d}", font=MONO_B(24), fill=rgba(MUTE, a), anchor="lm")
            d.text((120, y + 95), q, font=SANS7(34), fill=rgba(INK, a), anchor="lm")
            lt2 = t - t2 - k * 0.35
            if lt2 > 0:
                pa = ease(lt2 / 0.35)
                d.line([(580, y + 70), (580 + 90 * pa, y + 70)], fill=MAG, width=6)
                if pa > 0.9: d.polygon([(670, y + 56), (692, y + 70), (670, y + 84)], fill=MAG)
                q2 = back(clamp((lt2 - 0.2) / 0.35))
                if q2 > 0:
                    bw = 270 * q2; cx = 860
                    d.rounded_rectangle((cx - bw / 2, y + 20, cx + bw / 2, y + 120), 18, fill=MAG)
                    if q2 > 0.8:
                        d.polygon([(cx - 92, y + 50), (cx - 92, y + 90), (cx - 62, y + 70)], fill=WHITE)
                        d.text((cx + 20, y + 70), f"REEL {k+1:02d}", font=ANTON(44), fill=WHITE, anchor="mm")
        st = t2 + 0.35 * len(items) + 0.4
        stamp(im, S.get("stamp", "AGLI 10 REELS"), W / 2, 1300, "good", t - st, -6)
        return im
    return f

def sc_notes(S):
    """Notes app: questions typed in one by one."""
    def f(t, ss):
        im = frame(S, t, S["_dur"]); p, dy = card_in(t)
        if p <= 0: return im
        box = (130, 330 + dy, W - 130, 1130 + dy)
        top = window(im, box, S.get("app", "notes / grahak-ke-sawaal"), a=p, badge="is hafte")
        d = ImageDraw.Draw(im, "RGBA"); lines = S["lines"]; y = top + 50
        for k, ln in enumerate(lines):
            lt = t - 0.6 - k * 0.9
            if lt < 0: break
            d.text((175, y), f"{k+1:02d}", font=MONO_B(30), fill=rgba(MAG, p), anchor="lm")
            s = typed(ln, lt, 26); d.text((240, y), s, font=MONO(34), fill=rgba(INK, p), anchor="lm")
            if len(s) < len(ln) and int(t * 3) % 2 == 0:
                cx = 240 + tw(d, s, MONO(34)) + 4; d.rectangle((cx, y - 20, cx + 4, y + 20), fill=MAG)
            d.line([(175, y + 45), (W - 175, y + 45)], fill=rgba((225, 216, 204), p), width=2)
            y += 110
        if S.get("stamp"):
            stamp(im, S["stamp"], W / 2 + 100, 1290, "tag", t - (0.6 + 0.9 * len(lines) + 0.2), 5, 80)
        return im
    return f

def sc_phone(S):
    """Phone recording a reel: REC, caption text, progress; left mini question card."""
    def f(t, ss):
        im = frame(S, t, S["_dur"]); d = ImageDraw.Draw(im, "RGBA")
        p, dy = card_in(t, 0.1)
        # question card
        a = clamp((t - 0.2) / 0.3)
        if a > 0:
            shadow_box(im, (80, 420, 470, 640), alpha=int(60 * a))
            d.rounded_rectangle((80, 420, 470, 640), 20, fill=rgba((252, 250, 246), a), outline=rgba((215, 205, 192), a), width=3)
            d.text((110, 465), "SAWAAL", font=MONO_B(24), fill=rgba(MUTE, a), anchor="lm")
            for k, ln in enumerate(S.get("q", ["Kitna time", "lagta hai?"])):
                d.text((110, 525 + k * 50), ln, font=SANS(36), fill=rgba(INK, a), anchor="lm")
            pa = ease((t - 0.7) / 0.4)
            if pa > 0:
                d.line([(485, 530), (485 + 80 * pa, 530)], fill=MAG, width=6)
                if pa > 0.9: d.polygon([(565, 516), (588, 530), (565, 544)], fill=MAG)
        if p > 0:
            px0, py0, px1, py1 = 610, 330 + dy, 1000, 1150 + dy
            shadow_box(im, (px0, py0, px1, py1), r=50, alpha=int(90 * p))
            d.rounded_rectangle((px0, py0, px1, py1), 50, fill=rgba((20, 18, 24), p))
            d.rounded_rectangle((px0 + 16, py0 + 16, px1 - 16, py1 - 16), 38, fill=rgba((58, 40, 60), p))
            d.rounded_rectangle((px0 + 140, py0 + 26, px1 - 140, py0 + 48), 11, fill=rgba((20, 18, 24), p))
            if int(t * 2.5) % 2 == 0: d.ellipse((px0 + 44, py0 + 76, px0 + 70, py0 + 102), fill=RED)
            d.text((px0 + 82, py0 + 89), "REC", font=MONO_B(26), fill=rgba(WHITE, p), anchor="lm")
            d.text((px1 - 44, py0 + 89), f"00:{int(t)%60:02d}", font=MONO(24), fill=rgba(WHITE, p), anchor="rm")
            cap = S.get("caption", ["Kitna time", "lagta hai?"])
            for k, ln in enumerate(cap):
                ca = clamp((t - 1.0 - k * 0.3) / 0.25)
                if ca > 0:
                    f_ = ANTON(64); w_ = tw(d, ln, f_)
                    cy = py0 + 470 + k * 92
                    d.rounded_rectangle(((px0 + px1) / 2 - w_ / 2 - 18, cy - 44, (px0 + px1) / 2 + w_ / 2 + 18, cy + 44), 12, fill=rgba(WHITE, ca))
                    d.text(((px0 + px1) / 2, cy), ln, font=f_, fill=rgba(INK, ca), anchor="mm")
            d.rounded_rectangle((px0 + 40, py1 - 70, px1 - 40, py1 - 60), 5, fill=rgba((255, 255, 255, 80), p))
            d.rounded_rectangle((px0 + 40, py1 - 70, px0 + 40 + (px1 - px0 - 80) * clamp(t / max(S["_dur"], 1)), py1 - 60), 5, fill=MAG)
        if S.get("stamp"):
            st = ss[1] if len(ss) > 1 else 2.0
            stamp(im, S["stamp"], 330, 1060, "good", t - st, -8, 90)
        return im
    return f

def sc_gbp(S):
    """Google Business Profile Q&A card + website FAQ card."""
    def f(t, ss):
        im = frame(S, t, S["_dur"]); p, dy = card_in(t)
        d = ImageDraw.Draw(im, "RGBA")
        if p > 0:
            box = (90, 320 + dy, W - 200, 900 + dy)
            top = window(im, box, "google / business-profile", a=p)
            d.text((130, top + 55), S.get("biz", "Aapki Dukaan"), font=SANS(44), fill=rgba(INK, p), anchor="lm")
            for k in range(5):
                sx = 140 + k * 46; sy = top + 115; sa = clamp((t - 0.6 - k * 0.1) / 0.2) * p
                r = 18; pts = []
                for j in range(10):
                    ang = math.radians(-90 + j * 36); rr = r if j % 2 == 0 else r * 0.45
                    pts.append((sx + rr * math.cos(ang), sy + rr * math.sin(ang)))
                d.polygon(pts, fill=rgba((250, 180, 20), sa))
            tabs = ["Overview", "Q&A", "Posts"]; tx = 130
            for k, tb in enumerate(tabs):
                fx = SANS7(30); d.text((tx, top + 185), tb, font=fx, fill=rgba(MAG if tb == "Q&A" else MUTE, p), anchor="lm")
                if tb == "Q&A": d.line([(tx, top + 210), (tx + tw(d, tb, fx), top + 210)], fill=MAG, width=4)
                tx += tw(d, tb, fx) + 50
            for k, (q, ans) in enumerate(S.get("qa", [])):
                lt = t - 1.2 - k * 0.8
                if lt < 0: continue
                a = clamp(lt / 0.3) * p; y = top + 255 + k * 110
                d.text((130, y), "Q: " + q, font=SANS7(32), fill=rgba(INK, a), anchor="lm")
                d.text((130, y + 45), "A: " + typed(ans, lt - 0.2, 30), font=SANS7(30), fill=rgba(GREEN, a), anchor="lm")
        st2 = ss[0] + 3.2
        p2 = ease((t - st2) / 0.45)
        if p2 > 0:
            box = (300, 960 + (1 - p2) * 60, W - 90, 1300 + (1 - p2) * 60)
            top = window(im, box, "website / faq", a=p2)
            d = ImageDraw.Draw(im, "RGBA")
            for k, ln in enumerate(S.get("faq", [])):
                d.text((340, top + 55 + k * 70), "+  " + ln, font=SANS7(32), fill=rgba(INK, p2), anchor="lm")
        if S.get("stamp"):
            stamp(im, S["stamp"], W / 2, 1410, "tag", t - (S["_dur"] - 1.8), -4, 66)
        return im
    return f

def sc_comment(S):
    """Comment box: question + typed comments + stamp."""
    def f(t, ss):
        im = frame(S, t, S["_dur"]); p, dy = card_in(t)
        if p <= 0: return im
        box = (110, 330 + dy, W - 110, 1110 + dy)
        top = window(im, box, "instagram / comments", a=p)
        d = ImageDraw.Draw(im, "RGBA")
        d.text((150, top + 60), S.get("ask", "Sabse zyada poocha gaya sawaal?"), font=SANS(36), fill=rgba(INK, p), anchor="lm")
        y = top + 150
        for k, (nm, c) in enumerate(S.get("comments", [])):
            lt = t - 1.0 - k * 0.9
            if lt < 0: continue
            a = clamp(lt / 0.25) * p
            col = [(255, 160, 60), (90, 180, 255), (120, 210, 120), (230, 110, 170)][k % 4]
            d.ellipse((150, y - 30, 210, y + 30), fill=rgba(col, a))
            d.text((180, y), nm[0].upper(), font=SANS(30), fill=rgba(WHITE, a), anchor="mm")
            d.text((235, y - 16), nm, font=SANS(26), fill=rgba(INK, a), anchor="lm")
            d.text((235, y + 20), typed(c, lt, 24), font=SANS7(32), fill=rgba((70, 64, 70), a), anchor="lm")
            y += 120
        d.rounded_rectangle((150, box[3] - 110, W - 150, box[3] - 40), 35, outline=rgba((210, 200, 188), p), width=3)
        d.text((185, box[3] - 75), "Add a comment...", font=SANS7(30), fill=rgba(MUTE, p), anchor="lm")
        st = ss[1] if len(ss) > 1 else 3.0
        stamp(im, S.get("stamp", "COMMENT KARO"), W / 2, 1300, "good", t - st, -6, 96)
        return im
    return f

def sc_cta(S):
    """Fixed ending: Free SEO audit — comment AUDIT or DM — themonkmedia.in"""
    def f(t, ss):
        S.setdefault("title", ["Free ", "SEO Audit"]); S.setdefault("dark", True)
        im = frame(S, t, S["_dur"]); p, dy = card_in(t, 0.1)
        d = ImageDraw.Draw(im, "RGBA")
        if p > 0:
            box = (120, 320 + dy, W - 120, 640 + dy)
            shadow_box(im, box, alpha=int(80 * p))
            d.rounded_rectangle(box, 20, fill=rgba((252, 250, 246), p))
            d.text((160, box[1] + 50), "KAISE MILEGA", font=MONO_B(24), fill=rgba(MUTE, p), anchor="lm")
            rows = ["Comment mein likho: AUDIT", "ya humein DM karo", "themonkmedia.in"]
            for k, r in enumerate(rows):
                a = clamp((t - 0.4 - k * 0.3) / 0.25) * p; y = box[1] + 115 + k * 62
                d.ellipse((160, y - 18, 196, y + 18), fill=rgba(MAG, a)); check(d, 178, y, 20, rgba(WHITE, a), 4)
                d.text((220, y), r, font=SANS(36), fill=rgba(INK, a), anchor="lm")
        stamp(im, "AUDIT", W / 2, 900, "white", t - 1.4, -5, 150)
        pa = back(clamp((t - 2.0) / 0.35))
        if pa > 0:
            w_ = 470 * pa
            d.rounded_rectangle((W / 2 - w_ / 2, 1085, W / 2 + w_ / 2, 1160), 38, fill=MAG)
            if pa > 0.8: d.text((W / 2, 1122), "Comment karo ya DM", font=SANS(34), fill=WHITE, anchor="mm")
        a = clamp((t - 2.4) / 0.3)
        d.text((W / 2, 1270), "THE MONK MEDIA", font=ANTON(78), fill=rgba(WHITE, a), anchor="mm")
        d.text((W / 2, 1350), "themonkmedia.in", font=SERIF_I(52), fill=rgba((255, 190, 220), a), anchor="mm")
        return im
    return f

TYPES = {"compose": sc_compose, "chat": sc_chat, "convert": sc_convert, "notes": sc_notes,
         "phone": sc_phone, "gbp": sc_gbp, "comment": sc_comment, "cta": sc_cta}

def setup(spec):
    global CHAPTERS
    CHAPTERS = spec.get("chapters", CHAPTERS)

# ------------------------------------------------------------------ generic types (news / tips)
def _start(S, ss, key_line="stamp_line", key_at="stamp_at", default=None):
    if key_line in S and S[key_line] < len(ss): return ss[S[key_line]] + S.get(key_at, 0)
    if key_at in S: return S[key_at]
    return default

def _stamp_auto(im, S, t, ss, x=W / 2, y=1300, kind="good", size=96, angle=-6):
    if not S.get("stamp"): return
    st = _start(S, ss, default=(ss[-1] + 0.6 if ss else 2.5))
    stamp(im, S["stamp"], S.get("stamp_x", x), S.get("stamp_y", y), S.get("stamp_kind", kind), t - st, S.get("stamp_angle", angle), S.get("stamp_size", size))

def sc_search(S):
    """Google search box typing a query, then result rows; optional 'AI Overview' box."""
    def f(t, ss):
        im = frame(S, t, S["_dur"]); d = ImageDraw.Draw(im, "RGBA"); p, dy = card_in(t, 0.1)
        if p <= 0: return im
        box = (90, 330 + dy, W - 90, 1150 + dy)
        shadow_box(im, box, alpha=int(80 * p)); d.rounded_rectangle(box, 26, fill=rgba((252, 250, 246), p))
        gx = 140; gy = box[1] + 70
        for k, (ch, col) in enumerate(zip("Google", [(66, 133, 244), (234, 67, 53), (251, 188, 5), (66, 133, 244), (52, 168, 83), (234, 67, 53)])):
            d.text((gx, gy), ch, font=SANS(52), fill=rgba(col, p), anchor="lm"); gx += tw(d, ch, SANS(52))
        sb = (130, box[1] + 120, W - 130, box[1] + 210)
        d.rounded_rectangle(sb, 45, fill=rgba(WHITE, p), outline=rgba((215, 208, 198), p), width=3)
        d.ellipse((sb[0] + 30, sb[1] + 28, sb[0] + 60, sb[1] + 58), outline=rgba(MUTE, p), width=5)
        d.line([(sb[0] + 56, sb[1] + 55), (sb[0] + 70, sb[1] + 69)], fill=rgba(MUTE, p), width=5)
        q = S.get("query", ""); s = typed(q, t - 0.5, 18); fq = SANS7(36)
        while tw(d, q, fq) > sb[2] - sb[0] - 140 and fq.size > 24: fq = SANS7(fq.size - 2)
        d.text((sb[0] + 95, (sb[1] + sb[3]) / 2), s, font=fq, fill=rgba(INK, p), anchor="lm")
        if len(s) < len(q) and int(t * 3) % 2 == 0:
            cx = sb[0] + 95 + tw(d, s, fq) + 3; d.rectangle((cx, sb[1] + 25, cx + 4, sb[3] - 25), fill=MAG)
        t0 = 0.5 + len(q) / 18 + 0.3; y = sb[3] + 40
        if S.get("ai"):
            a = clamp((t - t0) / 0.35) * p
            if a > 0:
                h = 70 + 52 * len(S["ai"])
                d.rounded_rectangle((130, y, W - 130, y + h), 22, fill=rgba((243, 236, 252), a), outline=rgba((190, 160, 240), a), width=3)
                sparkle(d, 170, y + 38, 16, rgba(PUR_, a))
                d.text((200, y + 38), S.get("ai_label", "AI Overview"), font=SANS(30), fill=rgba((90, 50, 170), a), anchor="lm")
                for k, ln in enumerate(S["ai"]):
                    d.text((160, y + 95 + k * 52), typed(ln, t - t0 - 0.3 - k * 0.6, 40), font=SANS7(30), fill=rgba(INK, a), anchor="lm")
                y += h + 30; t0 += 0.6
        for k, (title, url) in enumerate(S.get("results", [])):
            a = clamp((t - t0 - k * 0.35) / 0.3) * p
            if a <= 0 or y > box[3] - 90: continue
            hl = S.get("highlight") == k
            if hl: d.rounded_rectangle((120, y - 14, W - 120, y + 84), 14, fill=rgba((255, 230, 240), a), outline=rgba(MAG, a), width=3)
            d.text((150, y + 8), url, font=MONO(22), fill=rgba((40, 120, 60), a), anchor="lm")
            d.text((150, y + 50), title, font=SANS7(32), fill=rgba((30, 60, 170), a), anchor="lm")
            y += 120
        _stamp_auto(im, S, t, ss)
        return im
    return f
PUR_ = (130, 80, 230)

def sc_headline(S):
    """News card: source + date chip, headline typed, key line; stamp CONFIRMED / UPDATE etc."""
    def f(t, ss):
        im = frame(S, t, S["_dur"]); d = ImageDraw.Draw(im, "RGBA"); p, dy = card_in(t, 0.1)
        if p <= 0: return im
        box = (100, 340 + dy, W - 100, 1100 + dy)
        top = window(im, box, S.get("app", "seo-news / latest"), dark=S.get("dark", False), a=p, badge=S.get("date"))
        ink = WHITE if S.get("dark") else INK
        d.rounded_rectangle((140, top + 40, 140 + tw(d, S.get("tag", "GOOGLE UPDATE"), MONO_B(26)) + 40, top + 95), 26, fill=rgba(MAG, p))
        d.text((160, top + 68), S.get("tag", "GOOGLE UPDATE"), font=MONO_B(26), fill=rgba(WHITE, p), anchor="lm")
        y = top + 170
        for k, ln in enumerate(S.get("headline", [])):
            fh = SERIF(64)
            while tw(d, ln, fh) > box[2] - box[0] - 90 and fh.size > 36: fh = SERIF(fh.size - 2)
            d.text((140, y), typed(ln, t - 0.6 - k * 0.8, 30), font=fh, fill=rgba(ink, p), anchor="ls"); y += 82
        y += 20
        for k, ln in enumerate(S.get("points", [])):
            a = clamp((t - (ss[1] if len(ss) > 1 else 2.0) - k * 0.5) / 0.3) * p
            if a <= 0: continue
            d.ellipse((140, y - 14, 168, y + 14), fill=rgba(MAG, a))
            d.text((190, y), ln, font=SANS7(34), fill=rgba(ink, a), anchor="lm"); y += 64
        if S.get("source"):
            d.text((140, box[3] - 45), "Source: " + S["source"], font=MONO(22), fill=rgba(MUTE, p), anchor="lm")
        _stamp_auto(im, S, t, ss, y=1270, kind=S.get("stamp_kind", "tag"), size=80, angle=-5)
        return im
    return f

def sc_checklist(S):
    """Window with rows that get ticked (good) or crossed (bad) one by one."""
    def f(t, ss):
        im = frame(S, t, S["_dur"]); d = ImageDraw.Draw(im, "RGBA"); p, dy = card_in(t)
        if p <= 0: return im
        rows = S["rows"]; h = 64 + 60 + len(rows) * 110
        box = (110, 340 + dy, W - 110, 340 + dy + h)
        top = window(im, box, S.get("app", "checklist / aaj-hi-karo"), dark=S.get("dark", False), a=p, badge=f"{len(rows)} kaam")
        ink = WHITE if S.get("dark") else INK; y = top + 75
        step = S.get("step", 0.9); t0 = S.get("start", 0.6)
        for k, row in enumerate(rows):
            txt, ok = (row, True) if isinstance(row, str) else (row[0], row[1])
            lt = t - t0 - k * step
            a = clamp(lt / 0.3) * p
            if a <= 0: continue
            d.rounded_rectangle((150, y - 30, 210, y + 30), 12, outline=rgba(GREEN if ok else RED, a), width=4)
            if lt > 0.35:
                if ok: check(d, 180, y, 34, rgba(GREEN, a), 6)
                else: cross(d, 180, y, 28, rgba(RED, a), 6)
            fr = SANS7(36)
            while tw(d, txt, fr) > box[2] - 280 and fr.size > 24: fr = SANS7(fr.size - 2)
            d.text((240, y), txt, font=fr, fill=rgba(ink, a), anchor="lm")
            y += 110
        _stamp_auto(im, S, t, ss, y=min(1380, box[3] + 150))
        return im
    return f

def sc_compare(S):
    """Pehle vs Ab: two cards, left greyed/struck, right highlighted."""
    def f(t, ss):
        im = frame(S, t, S["_dur"]); d = ImageDraw.Draw(im, "RGBA")
        L, R = S.get("left", ["PEHLE", []]), S.get("right", ["AB", []])
        t2 = ss[1] if len(ss) > 1 else 2.0
        for side, (lab, rows) in enumerate([L, R]):
            st = 0.2 if side == 0 else t2
            p = ease((t - st) / 0.45)
            if p <= 0: continue
            x0 = 80 if side == 0 else 560; x1 = x0 + 440; y0 = 360 + (1 - p) * 60; y1 = y0 + 720
            shadow_box(im, (x0, y0, x1, y1), alpha=int(70 * p))
            body = (236, 230, 220) if side == 0 else (252, 250, 246)
            d.rounded_rectangle((x0, y0, x1, y1), 22, fill=rgba(body, p), outline=rgba(MAG if side else (200, 190, 178), p), width=4 if side else 3)
            d.rounded_rectangle((x0 + 30, y0 + 30, x0 + 30 + tw(d, lab, ANTON(44)) + 40, y0 + 100), 14, fill=rgba(MAG if side else (150, 140, 130), p))
            d.text((x0 + 50, y0 + 65), lab, font=ANTON(44), fill=rgba(WHITE, p), anchor="lm")
            yy = y0 + 170
            for k, r in enumerate(rows):
                a = clamp((t - st - 0.4 - k * 0.45) / 0.3) * p
                if a <= 0: continue
                fr = SANS7(32)
                lines = []; cur = ""
                for wd in r.split():
                    if tw(d, (cur + " " + wd).strip(), fr) > 360: lines.append(cur); cur = wd
                    else: cur = (cur + " " + wd).strip()
                lines.append(cur)
                for ln in lines:
                    d.text((x0 + 40, yy), ln, font=fr, fill=rgba(INK if side else (120, 110, 104), a), anchor="lm")
                    if side == 0: d.line([(x0 + 40, yy + 2), (x0 + 40 + tw(d, ln, fr), yy + 2)], fill=rgba(RED, a * 0.8), width=3)
                    yy += 46
                yy += 30
        _stamp_auto(im, S, t, ss, y=1250)
        return im
    return f

TYPES.update({"search": sc_search, "headline": sc_headline, "checklist": sc_checklist, "compare": sc_compare})

def sc_stat(S):
    """Big real statistic: number counts up, label lines, optional progress ring, source line (mandatory).
    Fields: num ("76%", "4 mein se 3", "46%"), label [lines], source "Name, Year", ring: 0-100 (optional)."""
    import re as _re
    def f(t, ss):
        im = frame(S, t, S["_dur"]); d = ImageDraw.Draw(im, "RGBA")
        dark = S.get("dark", False); ink = WHITE if dark else INK
        num = S["num"]; m = _re.search(r"\d+(\.\d+)?", num)
        p = ease((t - 0.3) / 1.2)
        if m:
            v = float(m.group()); dec = len(m.group().split(".")[1]) if "." in m.group() else 0
            cur = f"{v * p:.{dec}f}"; shown = num[:m.start()] + cur + num[m.end():]
        else: shown = num
        a = clamp((t - 0.2) / 0.3)
        cy = 640
        ring = S.get("ring")
        if ring is not None:
            r = 300; bb = (W / 2 - r, cy - r, W / 2 + r, cy + r)
            d.arc(bb, 0, 360, fill=rgba((255, 255, 255) if dark else (220, 210, 196), a * 0.6), width=34)
            if p > 0: d.arc(bb, -90, -90 + 360 * ring / 100 * p, fill=MAG, width=34)
        fn = ANTON(230)
        while tw(d, shown, fn) > (520 if ring is not None else 940) and fn.size > 80: fn = ANTON(fn.size - 8)
        d.text((W / 2, cy), shown, font=fn, fill=rgba(MAG if ring is None else ink, a), anchor="mm")
        y = cy + (360 if ring is not None else 190)
        for k, ln in enumerate(S.get("label", [])):
            la = clamp((t - 0.9 - k * 0.25) / 0.3)
            fl = SANS(52)
            while tw(d, ln, fl) > 940 and fl.size > 30: fl = SANS(fl.size - 2)
            d.text((W / 2, y), ln, font=fl, fill=rgba(ink, la), anchor="mm"); y += 70
        sa = clamp((t - 1.4) / 0.3)
        src = "Source: " + S["source"]
        d.rounded_rectangle((W / 2 - tw(d, src, MONO(26)) / 2 - 24, y + 10, W / 2 + tw(d, src, MONO(26)) / 2 + 24, y + 66), 28,
                            fill=rgba((255, 255, 255) if not dark else (60, 20, 50), sa), outline=rgba(MAG, sa), width=2)
        d.text((W / 2, y + 38), src, font=MONO(26), fill=rgba(ink, sa), anchor="mm")
        _stamp_auto(im, S, t, ss, y=min(1420, y + 190))
        return im
    return f

TYPES["stat"] = sc_stat
