"""Render a Monk Media GBP post image (1200x900 PNG).

Usage:
  python3 tools/render.py post.json out.png

post.json fields:
  tag       short pill text, e.g. "Free SEO Audit"
  headline  main heading; wrap 1-3 words in <span>..</span> for gradient
  sub       one or two short sentences
  cta       button text, e.g. "Get Free Audit →"
  layout    one of: serp, maps, checklist, ads, website
  visual    dict of layout-specific values (see each builder below)

Rule: never put made-up client results or percentages in the visual.
"""
import json, sys, pathlib, html
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).parent.resolve()
NM = "node_modules"
ICON = lambda n: f"{NM}/lucide-static/icons/{n}.svg"
E = html.escape

CSS = f"""
@font-face{{font-family:Unbounded;font-weight:800;src:url({NM}/@fontsource/unbounded/files/unbounded-latin-800-normal.woff2)}}
@font-face{{font-family:Unbounded;font-weight:700;src:url({NM}/@fontsource/unbounded/files/unbounded-latin-700-normal.woff2)}}
@font-face{{font-family:Manrope;font-weight:500;src:url({NM}/@fontsource/manrope/files/manrope-latin-500-normal.woff2)}}
@font-face{{font-family:Manrope;font-weight:700;src:url({NM}/@fontsource/manrope/files/manrope-latin-700-normal.woff2)}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1200px;height:900px;overflow:hidden;background:#0d0b1a;font-family:Manrope;color:#fff;position:relative}}
.glow1{{position:absolute;width:760px;height:760px;border-radius:50%;background:radial-gradient(circle,#d4148a 0%,transparent 65%);top:-260px;right:-240px;opacity:.5}}
.glow2{{position:absolute;width:650px;height:650px;border-radius:50%;background:radial-gradient(circle,#00c8e8 0%,transparent 65%);bottom:-300px;left:-220px;opacity:.35}}
.left{{position:absolute;left:70px;top:70px;width:520px;height:760px;display:flex;flex-direction:column}}
.tag{{align-self:flex-start;font-family:Unbounded;font-weight:700;font-size:18px;letter-spacing:2px;text-transform:uppercase;padding:11px 22px;border-radius:40px;background:linear-gradient(90deg,#d4148a,#7b2ff7,#00c8e8)}}
h1{{font-family:Unbounded;font-weight:800;font-size:50px;line-height:1.14;margin-top:36px}}
h1 span{{background:linear-gradient(90deg,#ff3fae,#a66bff,#3fe0ff);-webkit-background-clip:text;color:transparent}}
p.sub{{font-size:24px;line-height:1.5;color:#cfcbe6;margin-top:26px}}
.foot{{margin-top:auto}}
.cta{{display:inline-block;font-family:Unbounded;font-weight:700;font-size:20px;padding:18px 28px;border-radius:14px;background:#fff;color:#0d0b1a}}
.brand{{font-family:Unbounded;font-weight:800;font-size:26px;margin-top:30px}}
.brand small{{display:block;font-family:Manrope;font-weight:500;font-size:18px;color:#a9a4c9;margin-top:5px}}
.right{{position:absolute;right:60px;top:95px;width:520px}}
.card{{background:#fff;border-radius:22px;box-shadow:0 30px 80px rgba(0,0,0,.55);overflow:hidden;color:#202124;transform:rotate(-2deg)}}
.bar{{background:#f1f3f4;padding:14px 18px;display:flex;gap:8px;align-items:center}}
.dot{{width:12px;height:12px;border-radius:50%}}
.search{{margin:18px 20px 10px;border:1px solid #dfe1e5;border-radius:30px;padding:13px 18px;display:flex;align-items:center;gap:12px;font-size:19px;box-shadow:0 1px 6px rgba(32,33,36,.15)}}
.search img{{width:20px;opacity:.6}}
.res{{padding:14px 22px;border-top:1px solid #eee;display:flex;gap:14px;align-items:flex-start}}
.rank{{font-family:Unbounded;font-weight:800;font-size:18px;width:40px;height:40px;border-radius:10px;display:flex;align-items:center;justify-content:center;flex:none;background:#eee;color:#888}}
.res.top{{background:linear-gradient(90deg,rgba(212,20,138,.08),rgba(0,200,232,.08))}}
.res.top .rank{{background:linear-gradient(135deg,#d4148a,#7b2ff7);color:#fff}}
.t{{font-size:19px;font-weight:700;color:#1a0dab}}
.u{{font-size:14px;color:#188038;margin-top:2px}}
.stars{{display:flex;align-items:center;gap:3px;margin-top:6px;font-size:14px;color:#70757a}}
.stars b{{color:#202124;margin-right:4px}}
.s{{width:15px;height:15px;background:#fbbc04;clip-path:polygon(50% 0,61% 35%,98% 35%,68% 57%,79% 91%,50% 70%,21% 91%,32% 57%,2% 35%,39% 35%)}}
.grey .t{{color:#9aa0a6}}
.line{{height:10px;border-radius:5px;background:#e8eaed;margin-top:8px}}
.chip{{position:absolute;background:#16132b;border:1px solid rgba(255,255,255,.12);border-radius:18px;padding:16px 20px;box-shadow:0 20px 50px rgba(0,0,0,.5);display:flex;gap:14px;align-items:center}}
.chip .ic{{width:46px;height:46px;border-radius:12px;display:flex;align-items:center;justify-content:center;background:linear-gradient(135deg,#d4148a,#7b2ff7)}}
.chip .ic.cy{{background:linear-gradient(135deg,#7b2ff7,#00c8e8)}}
.chip .ic img{{width:24px;filter:invert(1)}}
.chip .big{{font-family:Unbounded;font-weight:800;font-size:22px}}
.chip .sm{{font-size:15px;color:#a9a4c9}}
.c1{{left:-60px;top:540px}}.c2{{right:-20px;top:625px}}
.chk{{padding:26px 28px}}
.chk h3{{font-family:Unbounded;font-size:22px;margin-bottom:14px}}
.item{{display:flex;gap:14px;align-items:center;padding:13px 0;border-bottom:1px solid #eee;font-size:20px;font-weight:700}}
.box{{width:30px;height:30px;border-radius:8px;flex:none;display:flex;align-items:center;justify-content:center;color:#fff;font-size:18px}}
.ok{{background:linear-gradient(135deg,#7b2ff7,#00c8e8)}}.no{{background:#f3d2e4;color:#d4148a}}
.map{{height:250px;position:relative;background:#e8f0e9;overflow:hidden}}
.road{{position:absolute;background:#fff}}
.pin{{position:absolute;width:46px;height:46px;border-radius:50% 50% 50% 0;transform:rotate(-45deg);display:flex;align-items:center;justify-content:center}}
.pin i{{transform:rotate(45deg);font-style:normal;font-family:Unbounded;font-weight:800;font-size:16px;color:#fff}}
.adrow{{padding:16px 22px;border-top:1px solid #eee}}
.adlbl{{font-size:14px;font-weight:700;color:#202124}}
.btn{{display:inline-block;margin-top:10px;padding:10px 18px;border-radius:20px;background:#1a73e8;color:#fff;font-weight:700;font-size:16px}}
.laptop{{background:#1e1b33;border-radius:18px 18px 0 0;padding:14px;box-shadow:0 30px 80px rgba(0,0,0,.55)}}
.screen{{background:#fff;border-radius:8px;height:300px;overflow:hidden;color:#202124}}
.base{{height:22px;background:#2a2647;border-radius:0 0 26px 26px;margin:0 -30px}}
.hero{{height:120px;background:linear-gradient(135deg,#d4148a,#7b2ff7,#00c8e8);padding:22px;color:#fff;font-family:Unbounded;font-weight:800;font-size:20px}}
.speed{{position:absolute;left:-40px;top:430px;width:170px;height:170px;border-radius:50%;background:conic-gradient(#00c8e8 0 var(--p),#2a2647 var(--p) 100%);display:flex;align-items:center;justify-content:center;box-shadow:0 20px 50px rgba(0,0,0,.5)}}
.speed div{{width:130px;height:130px;border-radius:50%;background:#16132b;display:flex;flex-direction:column;align-items:center;justify-content:center;font-family:Unbounded;font-weight:800;font-size:34px}}
.speed small{{font-family:Manrope;font-size:13px;color:#a9a4c9;font-weight:500}}
"""

def chip(cls, icon, big, sm, cy=False):
    return (f'<div class="chip {cls}"><div class="ic{" cy" if cy else ""}"><img src="{ICON(icon)}"></div>'
            f'<div><div class="big">{E(big)}</div><div class="sm">{E(sm)}</div></div></div>')

def stars(r="4.9", n="120"):
    return f'<div class="stars"><b>{E(r)}</b>' + '<i class="s"></i>' * 5 + f'&nbsp;({E(n)})</div>'

DOTS = '<div class="bar"><div class="dot" style="background:#ff5f57"></div><div class="dot" style="background:#febc2e"></div><div class="dot" style="background:#28c840"></div></div>'

def serp(v):
    q = v.get("query", "best business near me sonipat")
    rows = "".join(f'<div class="res grey"><div class="rank">{i}</div><div style="flex:1"><div class="t">Competitor {c}</div><div class="line" style="width:{w}%"></div></div></div>'
                   for i, c, w in [(2, "A", 70), (3, "B", 55)])
    return (f'<div class="card">{DOTS}<div class="search"><img src="{ICON("search")}">{E(q)}</div>'
            f'<div class="res top"><div class="rank">1</div><div><div class="t">{E(v.get("title","Your Business — Sonipat"))}</div>'
            f'<div class="u">{E(v.get("url","yourbusiness.in"))}</div>{stars()}</div></div>{rows}'
            '<div class="res grey"><div class="rank">4</div><div style="flex:1"><div class="line" style="width:80%;margin-top:4px"></div><div class="line" style="width:45%"></div></div></div></div>'
            + chip("c1", "map-pin", v.get("chip1", "Top 3"), v.get("chip1_sub", "Google Maps pack"))
            + chip("c2", "mouse-pointer-click", v.get("chip2", "More clicks"), v.get("chip2_sub", "from page 1"), cy=True))

def maps(v):
    roads = ('<div class="road" style="left:0;right:0;top:110px;height:18px"></div>'
             '<div class="road" style="top:0;bottom:0;left:210px;width:16px"></div>'
             '<div class="road" style="top:0;bottom:0;left:380px;width:12px;transform:rotate(18deg)"></div>')
    pins = ('<div class="pin" style="left:190px;top:40px;background:linear-gradient(135deg,#d4148a,#7b2ff7)"><i>1</i></div>'
            '<div class="pin" style="left:330px;top:150px;background:#9aa0a6;width:34px;height:34px"><i>2</i></div>'
            '<div class="pin" style="left:80px;top:170px;background:#9aa0a6;width:34px;height:34px"><i>3</i></div>')
    return (f'<div class="card">{DOTS}<div class="search"><img src="{ICON("search")}">{E(v.get("query","digital marketing near me"))}</div>'
            f'<div class="map">{roads}{pins}</div>'
            f'<div class="res top"><div class="rank">1</div><div><div class="t">{E(v.get("title","Your Business"))}</div>'
            f'{stars()}<div class="u" style="color:#70757a">Open · Sonipat · Call · Directions</div></div></div></div>'
            + chip("c2", "phone", v.get("chip2", "Calls"), v.get("chip2_sub", "straight from Maps"), cy=True))

def checklist(v):
    items = v.get("items", [])
    rows = "".join(f'<div class="item"><div class="box {"ok" if ok else "no"}">{"✓" if ok else "✕"}</div>{E(t)}</div>' for t, ok in items)
    return (f'<div class="card"><div class="chk"><h3>{E(v.get("title","Checklist"))}</h3>{rows}</div></div>'
            + chip("c2", v.get("icon", "list-checks"), v.get("chip2", "Free check"), v.get("chip2_sub", "by The Monk Media"), cy=True))

def ads(v):
    return (f'<div class="card">{DOTS}<div class="search"><img src="{ICON("search")}">{E(v.get("query","web design company sonipat"))}</div>'
            f'<div class="adrow"><div class="adlbl">Sponsored</div><div class="t" style="margin-top:4px">{E(v.get("title","Your Business — Get a Quote Today"))}</div>'
            f'<div class="u">{E(v.get("url","yourbusiness.in"))}</div>'
            f'<div style="font-size:15px;color:#4d5156;margin-top:6px">{E(v.get("desc","Trusted local service. Call now for a free quote."))}</div>'
            '<span class="btn">Call now</span></div>'
            '<div class="res grey"><div style="flex:1"><div class="line" style="width:75%"></div><div class="line" style="width:50%"></div></div></div>'
            '<div class="res grey"><div style="flex:1"><div class="line" style="width:65%"></div><div class="line" style="width:40%"></div></div></div></div>'
            + chip("c1", "target", v.get("chip1", "Right audience"), v.get("chip1_sub", "Google & Meta Ads"))
            + chip("c2", "indian-rupee", v.get("chip2", "Pay per click"), v.get("chip2_sub", "control your budget"), cy=True))

def website(v):
    p = int(v.get("score", 95))
    return (f'<div style="margin-top:30px"><div class="laptop"><div class="screen"><div class="hero">{E(v.get("hero","Your Business"))}<div style="font-family:Manrope;font-size:14px;font-weight:500;margin-top:8px;opacity:.9">Fast · Mobile-friendly · SEO-ready</div></div>'
            '<div style="padding:20px"><div class="line" style="width:80%"></div><div class="line" style="width:60%"></div><div style="display:flex;gap:12px;margin-top:18px">'
            + '<div style="flex:1;height:70px;border-radius:10px;background:#f1f3f4"></div>' * 3 +
            '</div></div></div></div><div class="base"></div></div>'
            f'<div class="speed" style="--p:{p}%"><div>{p}<small>Speed score</small></div></div>'
            + chip("c2", "smartphone", v.get("chip2", "Mobile-first"), v.get("chip2_sub", "most visitors use phones"), cy=True))

LAYOUTS = {"serp": serp, "maps": maps, "checklist": checklist, "ads": ads, "website": website}

def build(d):
    vis = LAYOUTS[d.get("layout", "serp")](d.get("visual", {}))
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>'
            '<div class="glow1"></div><div class="glow2"></div>'
            f'<div class="left"><div class="tag">{E(d["tag"])}</div><h1>{d["headline"]}</h1><p class="sub">{E(d["sub"])}</p>'
            f'<div class="foot"><div class="cta">{E(d["cta"])}</div>'
            '<div class="brand">The Monk Media<small>Driving profits to your door · Sonipat</small></div></div></div>'
            f'<div class="right">{vis}</div></body></html>')

if __name__ == "__main__":
    data = json.loads(pathlib.Path(sys.argv[1]).read_text())
    out = pathlib.Path(sys.argv[2]).resolve()
    tmp = HERE / "_render.html"
    tmp.write_text(build(data))
    with sync_playwright() as p:
        kw = {}
        if pathlib.Path("/usr/bin/google-chrome").exists():
            kw["executable_path"] = "/usr/bin/google-chrome"
        b = p.chromium.launch(**kw)
        pg = b.new_page(viewport={"width": 1200, "height": 900})
        pg.goto(tmp.as_uri()); pg.wait_for_timeout(700)
        pg.screenshot(path=str(out)); b.close()
    print("saved", out)
