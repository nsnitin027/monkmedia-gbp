"""Illustration / icon / motion-graphics layer for reel scenes.

Add to any scene in the spec:  "art": [ {item}, ... ]
Item keys (all optional except the kind):
  e      : Fluent 3D emoji code (file tools/art/<code>.png), e.g. "1f64b-1f3fd-200d-2642-fe0f"
  bubble : text for a white speech bubble          typing: true -> bubble with animated "..."
  rays   : true -> rotating light rays (glow)       ring: true -> expanding ripple rings
  badge  : number/text in a red notification dot
  x, y   : centre (px, frame 1080x1920)            s: size px (default 240)
  at     : start time in scene (sec)   line: start at voice line N (+ at as delay)
  until  : hide after this time (sec in scene)
  anim   : pop (default) | bob | float | rise | slide-l | slide-r | drop | pulse | wiggle | write | blink
  flip   : true -> mirror horizontally             rot: base rotation degrees
  color  : bubble text colour [r,g,b]; tail: "l"|"r"|"none" (bubble tail side)
Images: Microsoft Fluent Emoji 3D (MIT license), copied into tools/art/.
People: use skin tone 1f3fc (wheatish, dark hair) or 1f3fe (darker) -- this pack renders 1f3fd as blonde.
See tools/art/ for available codes (people, phone, bulb, camera, pin, star, globe, chat, etc.).
"""
import os, math
from PIL import Image, ImageDraw, ImageFilter
from base import W, H, MR, WHITE, RED, MAG, CYAN, ease, back

ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), "art")
_SRC, _CACHE = {}, {}

def sprite(code, size, flip=False, rot=0):
    size = max(8, int(size) // 4 * 4); rot = int(round(rot / 2.0) * 2)
    key = (code, size, flip, rot)
    if key not in _CACHE:
        if code not in _SRC:
            _SRC[code] = Image.open(os.path.join(ART, code + ".png")).convert("RGBA")
        im = _SRC[code].resize((size, size), Image.LANCZOS)
        if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
        if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
        if len(_CACHE) > 3000: _CACHE.clear()
        _CACHE[key] = im
    return _CACHE[key]

def _shadow(size):
    key = ("_sh", int(size) // 8 * 8)
    if key not in _CACHE:
        s = key[1]; im = Image.new("RGBA", (s, s // 3), (0, 0, 0, 0))
        ImageDraw.Draw(im).ellipse((s * 0.15, 0, s * 0.85, s // 3 - 2), fill=(0, 0, 0, 110))
        _CACHE[key] = im.filter(ImageFilter.GaussianBlur(s // 18 + 1))
    return _CACHE[key]

def _paste(im, spr, cx, cy, a=1.0):
    if a <= 0.01: return
    if a < 0.99:
        spr = spr.copy(); al = spr.getchannel("A").point(lambda v: int(v * a)); spr.putalpha(al)
    im.paste(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2)), spr)

def _rays(im, cx, cy, s, t, a):
    o = Image.new("RGBA", (int(s * 2), int(s * 2)), (0, 0, 0, 0)); d = ImageDraw.Draw(o); c = s
    for k in range(12):
        ang = t * 25 + k * 30
        a1, a2 = math.radians(ang - 6), math.radians(ang + 6)
        d.polygon([(c, c), (c + s * math.cos(a1), c + s * math.sin(a1)), (c + s * math.cos(a2), c + s * math.sin(a2))],
                  fill=(255, 220, 90, int(70 * a)))
    d.ellipse((c - s * 0.45, c - s * 0.45, c + s * 0.45, c + s * 0.45), fill=(255, 210, 80, int(90 * a)))
    o = o.filter(ImageFilter.GaussianBlur(10)); im.paste(o, (int(cx - c), int(cy - c)), o)

def _ring(im, cx, cy, s, t, a):
    o = Image.new("RGBA", (int(s * 2.2), int(s * 2.2)), (0, 0, 0, 0)); d = ImageDraw.Draw(o); c = s * 1.1
    for k in range(3):
        ph = ((t * 0.8) + k / 3) % 1; r = s * 0.4 + s * 0.7 * ph
        d.ellipse((c - r, c - r, c + r, c + r), outline=CYAN + (int(200 * (1 - ph) * a),), width=6)
    im.paste(o, (int(cx - c), int(cy - c)), o)

def _bubble(im, cx, cy, txt, s, a, sc, tail="l", color=(30, 30, 50), typing=False, t=0):
    if sc < 0.1: return
    f = MR(int(s * 0.36))
    d0 = ImageDraw.Draw(im)
    tw = 3 * s * 0.22 + 2 * s * 0.12 if typing else d0.textlength(txt, font=f)
    w, h = (tw + s * 0.7) * sc, s * 0.78 * sc
    if w < 4 or h < 4: return
    o = Image.new("RGBA", (int(w + 60), int(h + 60)), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    x0, y0 = 20, 10
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), int(h / 2), fill=(255, 255, 255, int(245 * a)))
    if tail != "none":
        tx = x0 + w * (0.25 if tail == "l" else 0.75)
        d.polygon([(tx - 18 * sc, y0 + h - 4), (tx + 18 * sc, y0 + h - 4), (tx + (-22 if tail == "l" else 22) * sc, y0 + h + 30 * sc)],
                  fill=(255, 255, 255, int(245 * a)))
    if sc > 0.85:
        if typing:
            for k in range(3):
                bz = 0.5 + 0.5 * math.sin(t * 9 - k * 0.9)
                r = s * 0.11 * (0.8 + 0.3 * bz); px = x0 + w / 2 + (k - 1) * s * 0.34
                d.ellipse((px - r, y0 + h / 2 - r - bz * 6, px + r, y0 + h / 2 + r - bz * 6), fill=(120, 120, 140, int(255 * a)))
        else:
            d.text((x0 + w / 2, y0 + h / 2), txt, font=MR(int(s * 0.36 * sc)), fill=tuple(color) + (int(255 * a),), anchor="mm")
    im.paste(o, (int(cx - (x0 + w / 2)), int(cy - (y0 + h / 2))), o)

def _badge(im, cx, cy, txt, s, a, sc):
    r = s / 2 * max(0.0, sc)
    if r < 3: return
    d = ImageDraw.Draw(im, "RGBA")
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=RED + (int(255 * a),), outline=(255, 255, 255, int(255 * a)), width=4)
    if sc > 0.6: d.text((cx, cy), str(txt), font=MR(int(s * 0.55 * sc)), fill=(255, 255, 255, int(255 * a)), anchor="mm")

def draw(im, items, t, ss, dur):
    for it in items:
        st = it.get("at", 0.0)
        if "line" in it: st += ss[it["line"]] if it["line"] < len(ss) else 0
        lt = t - st
        if lt < 0 or ("until" in it and t > it["until"]): continue
        x, y, s = it.get("x", W / 2), it.get("y", 1600), it.get("s", 240)
        anim = it.get("anim", "pop"); a, sc, rot = 1.0, 1.0, it.get("rot", 0)
        ph = it.get("phase", x * 0.01)
        if anim in ("pop", "bob", "pulse", "wiggle", "blink", "write"):
            sc = back(lt / 0.45) if lt < 0.45 else 1.0; a = min(1, lt / 0.15)
        if anim == "bob" or anim == "pop": y += math.sin((t + ph) * 2.6) * s * 0.035
        if anim == "float": a = ease(lt / 0.4); y += (1 - ease(lt / 0.5)) * 80 + math.sin((t + ph) * 2) * s * 0.06
        if anim == "rise":
            p = (lt % 2.2) / 2.2; y -= p * 260; x += math.sin(p * 6 + ph) * 25; a = min(1, p * 5) * (1 - p)
        if anim in ("slide-l", "slide-r"):
            p = ease(lt / 0.55); x += (-1 if anim == "slide-l" else 1) * (1 - p) * 500; a = p
            y += math.sin((t + ph) * 2.4) * s * 0.03
        if anim == "drop":
            p = min(1, lt / 0.6); y -= (1 - p) ** 2 * 500; a = min(1, lt / 0.2)
            if p >= 1: sc = 1 + 0.12 * math.exp(-(lt - 0.6) * 6) * math.cos((lt - 0.6) * 18)
        if anim == "pulse": sc *= 1 + 0.07 * math.sin((t + ph) * 5)
        if anim == "wiggle": rot += math.sin((t + ph) * 7) * 9
        if anim == "write": x += math.sin(lt * 5) * s * 0.18; y += math.cos(lt * 10) * s * 0.04
        if anim == "blink": a *= 1.0 if int(t * 2.5) % 2 == 0 else 0.25
        if "rays" in it: _rays(im, x, y, s, t, a); continue
        if "ring" in it: _ring(im, x, y, s, t, a); continue
        if "bubble" in it or it.get("typing"):
            _bubble(im, x, y, it.get("bubble", ""), s, a, sc, it.get("tail", "l"), it.get("color", (30, 30, 50)), it.get("typing", False), t); continue
        if "badge" in it: _badge(im, x, y, it["badge"], s, a, sc); continue
        sc = max(0.0, sc)
        if sc < 0.04: continue
        if it.get("shadow", True) and anim not in ("rise",) and s * sc >= 24:
            sh = _shadow(s * sc); _paste(im, sh, x, it.get("y", 1600) + s * 0.5, a * 0.9)
        _paste(im, sprite(it["e"], s * sc, it.get("flip", False), rot), x, y, a)
    return im

def wrap(fn, items, dur):
    def g(t, ss):
        im = fn(t, ss)
        if im.mode != "RGB": im = im.convert("RGB")
        return draw(im, items, t, ss, dur)
    return g
