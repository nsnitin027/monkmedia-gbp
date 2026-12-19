"""Monk Media daily reel builder.

Usage:  python3 reel.py SPEC.json OUT.mp4 [--stills]
SPEC format: see ../README-reels.md
Needs: ffmpeg, pillow, numpy, piper-tts (pip). Downloads the Hindi voice on first run.
"""
import sys, os, re, json, math, wave, subprocess, warnings
warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from base import *          # drawing helpers, colours, fonts
import base as B

WORK = os.path.join(HERE, "_work")
VOICE_DIR = os.path.join(HERE, "_voice")
VOICE = "hi_IN-pratham-medium"
GAP = 0.3

# ---------------------------------------------------------------- TTS
def ensure_voice():
    onnx = f"{VOICE_DIR}/vits-piper-{VOICE}/{VOICE}.onnx"
    if not os.path.exists(onnx):
        os.makedirs(VOICE_DIR, exist_ok=True)
        tar = f"{VOICE_DIR}/v.tar.bz2"
        subprocess.check_call(["curl", "-sL", "-m", "600", "-o", tar,
            f"https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-{VOICE}.tar.bz2"])
        subprocess.check_call(["tar", "xjf", tar, "-C", VOICE_DIR]); os.remove(tar)
    return onnx

_V = None
def tts(text, out, ls=0.92):
    """Hindi (Devanagari) text; wrap English words as [en:S-E-O] for English pronunciation."""
    global _V
    from piper import PiperVoice, SynthesisConfig
    from piper.phonemize_espeak import EspeakPhonemizer
    if _V is None: _V = (PiperVoice.load(ensure_voice()), EspeakPhonemizer())
    V, E = _V
    text = text.replace("।", ".")
    ph = []
    for part in re.split(r"(\[en:[^\]]+\])", text):
        if not part.strip(): continue
        lang, t = ("en-us", part[4:-1]) if part.startswith("[en:") else ("hi", part)
        for s in E.phonemize(lang, t): ph += s + [" "]
    a = np.asarray(V.phoneme_ids_to_audio(V.phonemes_to_ids(ph), SynthesisConfig(length_scale=ls, noise_scale=0.6, noise_w_scale=0.7)), dtype=np.float32)
    idx = np.where(np.abs(a) > 0.02)[0]; a = a[max(0, idx[0] - 200):idx[-1] + 800]
    x = (np.clip(a / np.max(np.abs(a)) * 0.95, -1, 1) * 32767).astype(np.int16)
    sr = V.config.sample_rate
    w = wave.open(out, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(x.tobytes()); w.close()
    return len(x) / sr, sr

# ---------------------------------------------------------------- helpers
def fit(fnt_fn, size, s, maxw):
    while size > 20 and ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(s, font=fnt_fn(size)) > maxw: size -= 2
    return fnt_fn(size)

def head(im, t, lines, y=300, size=64, fn=None, col=WHITE):
    o = overlay(im); d = ImageDraw.Draw(o)
    fn = fn or MR
    f = min((fit(fn, size, l, 900) for l in lines), key=lambda x: x.size)
    lines_in(d, W // 2, y, lines, f, col, t, 0.0, lh=int(f.size * 1.28), anchor="ma")
    im.paste(o, (0, 0), o)

def gbig(im, y, s, size, p=1.0, scale=1.0):
    f = fit(UB, size, s, 940)
    grad_text(im, (W // 2, y), s, UB(max(2, int(f.size * scale))), "ma", p)

# ---------------------------------------------------------------- scene types
# each returns fn(t, seg_starts) ; seg_starts = voice segment start times inside the scene
def sc_search(S):
    def f(t, ss):
        t2 = ss[1] if len(ss) > 1 else 1.5
        im = background(t); o = overlay(im); d = ImageDraw.Draw(o); brand_tag(d)
        text(d, (W // 2, 300), S["line1"], fit(MR, 66, S["line1"], 900), WHITE, 1, "ma")
        text(d, (W // 2, 385), S["line2"], fit(MR, 66, S["line2"], 900), WHITE, 1, "ma")
        im.paste(o, (0, 0), o); o = overlay(im); d = ImageDraw.Draw(o)
        sc = 1 + 0.08 * (1 - ease(t / 0.35))
        gbig(im, 480, S["big1"], 104, 1, sc); gbig(im, 610, S["big2"], 104, 1, sc)
        by = 820; p = ease((t - 0.4) / 0.4)
        if p > 0:
            d.rounded_rectangle((90, by, W - 90, by + 120), 60, fill=(255, 255, 255, int(240 * p)))
            q = S["query"]; n = int(max(0, min(len(q), (t - t2) * 20)))
            fq = fit(MR7, 46, q, 760)
            text(d, (170, by + 60), q[:n], fq, (30, 30, 50), p, "lm")
            if int(t * 3) % 2 == 0:
                cx = 170 + int(d.textlength(q[:n], font=fq)) + 6
                d.rectangle((cx, by + 35, cx + 4, by + 85), fill=(30, 30, 50, int(255 * p)))
            d.ellipse((115, by + 42, 147, by + 74), outline=(120, 120, 140, int(255 * p)), width=5)
        for i, (nm, r) in enumerate(S["results"][:3]):
            p = ease((t - t2 - 1.2 - i * 0.2) / 0.35)
            if p <= 0: continue
            y = 1000 + i * 135 + int((1 - p) * 50)
            d.rounded_rectangle((90, y, W - 90, y + 115), 26, fill=(255, 255, 255, int(28 * p)), outline=(255, 255, 255, int(60 * p)), width=2)
            text(d, (130, y + 57), nm, fit(MR, 42, nm, 650), WHITE, p, "lm")
            text(d, (W - 130, y + 57), r + " ★", B.font_star, (255, 200, 60), p, "rm")
        if t > t2 + 2.8:
            p = min(1, back((t - t2 - 2.8) / 0.45)); y = 1415
            d.rounded_rectangle((90, y, W - 90, y + 115), 26, fill=(255, 70, 85, int(60 * p)), outline=RED + (255,), width=4)
            text(d, (130, y + 57), S["missing"][0], MR(42), WHITE, p, "lm")
            text(d, (W - 130, y + 57), S["missing"][1], MR(40), RED, p, "rm")
        im.paste(o, (0, 0), o); return im
    return f

def sc_pains(S):
    def f(t, ss):
        im = background(t + 8); o = overlay(im); d = ImageDraw.Draw(o); brand_tag(d); im.paste(o, (0, 0), o)
        head(im, t, S["title"], 300, 64, UB)
        o = overlay(im); d = ImageDraw.Draw(o)
        n = len(S["cards"]); seg = ss + [None]
        for k, (l1, l2, big) in enumerate(S["cards"][:2]):
            st = 0.3 if k == 0 else (ss[1] if len(ss) > 1 else 3.6)
            p = ease((t - st) / 0.45)
            if p <= 0: continue
            y = 580 + k * 470 + int((1 - p) * 60)
            d.rounded_rectangle((90, y, W - 90, y + 400), 40, fill=(255, 255, 255, int(22 * p)), outline=(255, 255, 255, int(70 * p)), width=2)
            text(d, (W // 2, y + 50), l1, fit(MR, 52, l1, 820), WHITE, p, "ma")
            text(d, (W // 2, y + 120), l2, fit(MR, 52, l2, 820), GREY, p, "ma")
            pb = back((t - st - 1.4) / 0.4)
            if pb > 0:
                ft = fit(UB, 92, big, 820)
                text(d, (W // 2, y + 285), big, UB(max(2, int(ft.size * max(.01, pb)))), RED, min(1, pb), "mm")
        im.paste(o, (0, 0), o); return im
    return f

def sc_twist(S):
    def f(t, ss):
        im = background(t + 15); o = overlay(im); d = ImageDraw.Draw(o); brand_tag(d)
        lines_in(d, W // 2, 380, [S["l1"]], fit(MR, 60, S["l1"], 900), WHITE, t, 0.0, anchor="ma")
        p = ease((t - 0.4) / 0.4)
        if p > 0:
            fs = fit(UB, 70, S["struck"], 860)
            text(d, (W // 2, 470), S["struck"], fs, GREY, p, "ma")
            sp = ease((t - 1.1) / 0.3); wdt = int(d.textlength(S["struck"], font=fs))
            if sp > 0: d.rectangle((W // 2 - wdt // 2 - 10, 470 + fs.size * 0.6, W // 2 - wdt // 2 - 10 + int((wdt + 20) * sp), 470 + fs.size * 0.6 + 12), fill=RED + (255,))
            text(d, (W // 2, 580), S.get("nahi", "NAHI"), UB(70), RED, ease((t - 1.1) / 0.3), "ma")
        im.paste(o, (0, 0), o); o = overlay(im); d = ImageDraw.Draw(o)
        p = ease((t - 1.9) / 0.4)
        if p > 0: text(d, (W // 2, 760), S["l2"], fit(MR, 58, S["l2"], 940), WHITE, p, "ma")
        tb = ss[1] if len(ss) > 1 else max(2.6, 0.6 * S["_dur"])
        p = back((t - tb) / 0.5)
        if p > 0:
            for i, s in enumerate(S["big"][:2]): gbig(im, 960 + i * 130, s, 110, min(1, p), max(.01, p))
            ay = 1300 + int(20 * math.sin(t * 6))
            d.polygon([(W // 2 - 50, ay), (W // 2 + 50, ay), (W // 2, ay + 60)], fill=MAG + (int(255 * min(1, p)),))
        im.paste(o, (0, 0), o); return im
    return f

def sc_card(S):
    def f(t, ss):
        dur = S["_dur"]; nb = len(S["bullets"])
        times = S.get("times") or [dur * (0.35 + 0.5 * i / max(1, nb)) for i in range(nb)]
        im = background(t + 20 + 6 * S.get("_i", 0)); o = overlay(im); d = ImageDraw.Draw(o); brand_tag(d); im.paste(o, (0, 0), o)
        o = overlay(im); d = ImageDraw.Draw(o)
        p = ease(t / 0.4)
        top = 330
        if S.get("num"): grad_text(im, (W // 2, 330 + int((1 - p) * 40)), S["num"], UB(220), "ma", p); top = 640
        ft = min((fit(UB, 62, l, 920) for l in S["title"]), key=lambda x: x.size)
        lines_in(d, W // 2, top, S["title"], ft, WHITE, t, 0.2, lh=86, anchor="ma")
        y0 = top + len(S["title"]) * 86 + 90
        col = {"bad": RED, "good": GREEN}.get(S.get("tone", "bad"), RED)
        for i, b in enumerate(S["bullets"][:4]):
            pp = ease((t - times[i]) / 0.4)
            if pp <= 0: continue
            y = y0 + i * 170 + int((1 - pp) * 50)
            d.rounded_rectangle((100, y, W - 100, y + 140), 30, fill=(255, 255, 255, int(22 * pp)), outline=col + (int(200 * pp),), width=3)
            d.ellipse((140, y + 50, 180, y + 90), fill=col + (int(255 * pp),))
            text(d, (215, y + 70), b, fit(MR, 44, b, 740), WHITE, pp, "lm")
        im.paste(o, (0, 0), o); return im
    return f

def sc_numbers(S):
    def f(t, ss):
        dur = S["_dur"]
        im = background(t + 38); o = overlay(im); d = ImageDraw.Draw(o); brand_tag(d)
        lines_in(d, W // 2, 330, [S["pre"]], fit(MR, 60, S["pre"], 900), GREY, t, 0.0, anchor="ma")
        im.paste(o, (0, 0), o); o = overlay(im); d = ImageDraw.Draw(o)
        p = ease((t - 0.6) / 0.4)
        if p > 0:
            gbig(im, 440, S["big"], 80, p)
            text(d, (W // 2, 560), S["sub"], fit(UB, 64, S["sub"], 920), WHITE, p, "ma")
        ta = dur * 0.45
        p = ease((t - ta) / 0.4)
        if p > 0: text(d, (W // 2, 760), S["ask"], fit(MR, 54, S["ask"], 940), WHITE, p, "ma")
        opts = S["options"][:3]
        for i, n in enumerate(opts):
            st = dur * 0.62 + i * 0.5; p = back((t - st) / 0.4)
            if p <= 0: continue
            cx = W // 2 + (i - (len(opts) - 1) / 2) * 290; cx = int(cx); cy = 1060; r = int(115 * max(.01, p))
            c = [CYAN, PUR, MAG][i]
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c + (int(235 * min(1, p)),))
            text(d, (cx, cy), n, fit(UB, int(110 * max(.01, p)), n, 2 * r - 30), WHITE, min(1, p), "mm")
        p = ease((t - dur * 0.85) / 0.4)
        if p > 0 and S.get("after"): text(d, (W // 2, 1250), S["after"], MR(54), GREY, p, "ma")
        im.paste(o, (0, 0), o); return im
    return f

def sc_statement(S):
    """Generic: small lines on top, big gradient words, optional sub line."""
    def f(t, ss):
        dur = S["_dur"]
        im = background(t + 30); o = overlay(im); d = ImageDraw.Draw(o); brand_tag(d); im.paste(o, (0, 0), o)
        head(im, t, S["lines"], 420, 60)
        o = overlay(im); d = ImageDraw.Draw(o)
        p = back((t - dur * 0.35) / 0.5)
        if p > 0:
            y = 420 + len(S["lines"]) * 80 + 120
            for i, s in enumerate(S.get("big", [])[:3]): gbig(im, y + i * 130, s, 110, min(1, p), max(.01, p))
            if S.get("sub"):
                text(d, (W // 2, y + len(S.get("big", [])) * 130 + 60), S["sub"], fit(MR, 50, S["sub"], 920), GREY, min(1, p), "ma")
        im.paste(o, (0, 0), o); return im
    return f

def sc_cta(S):
    def f(t, ss):
        dur = S["_dur"]
        im = background(t + 45); head(im, t, S.get("q", ["Chahiye FREE", "SEO audit?"]), 300, 64)
        o = overlay(im); d = ImageDraw.Draw(o)
        p = back((t - 0.6) / 0.5); pa = min(1, max(0, p))
        if t > 0.6:
            d.rounded_rectangle((90, 520, W - 90, 860), 44, fill=(255, 255, 255, int(20 * pa)), outline=MAG + (int(255 * pa),), width=4)
            grad_text(im, (W // 2, 575), "FREE", UB(max(2, int(120 * max(.01, p)))), "ma", pa)
            text(d, (W // 2, 730), "SEO AUDIT", UB(76), WHITE, pa, "ma")
        pp = ease((t - 2.2) / 0.4)
        if pp > 0:
            text(d, (W // 2, 960), "Comment karo", MR(56), WHITE, pp, "ma")
            pulse = 1 + 0.05 * math.sin(t * 7); bw, bh = int(560 * pulse), int(150 * pulse)
            d.rounded_rectangle((W // 2 - bw // 2, 1060, W // 2 + bw // 2, 1060 + bh), bh // 2, fill=MAG + (int(255 * pp),))
            text(d, (W // 2, 1060 + bh // 2), "AUDIT", UB(76), WHITE, pp, "mm")
        pp = ease((t - 3.4) / 0.4)
        if pp > 0: text(d, (W // 2, 1270), "ya humein DM karo", MR7(46), GREY, pp, "ma")
        pq = ease((t - 4.4) / 0.5)
        if pq > 0:
            text(d, (W // 2, 1400), "THE MONK MEDIA", UB(54), WHITE, pq, "ma")
            text(d, (W // 2, 1480), "Driving profits to your door", MR7(38), CYAN, pq, "ma")
            text(d, (W // 2, 1545), "themonkmedia.in", MR(40), WHITE, pq, "ma")
        im.paste(o, (0, 0), o); return im
    return f

TYPES = {"search": sc_search, "pains": sc_pains, "twist": sc_twist, "card": sc_card,
         "numbers": sc_numbers, "statement": sc_statement, "cta": sc_cta}
CTA_VOICE = "और अगर फ्री [en:S-E-O] ऑडिट चाहिए, तो कमेंट करो, ऑडिट। या हमें मैसेज करो।"

# ---------------------------------------------------------------- music
def music(T, path, bpm=100):
    sr = 44100; n = int(T * sr); t = np.arange(n) / sr; out = np.zeros(n); beat = 60 / bpm
    ch = [[220, 261.6, 329.6], [174.6, 220, 261.6], [130.8, 164.8, 196], [196, 246.9, 293.7]]
    for i in range(int(T / (beat * 4)) + 1):
        s = int(i * beat * 4 * sr); e = min(n, int((i + 1) * beat * 4 * sr))
        if s >= n: break
        tt = t[s:e] - t[s]; env = np.minimum(1, tt * 4) * np.exp(-tt * 0.25)
        for fr in ch[i % 4]: out[s:e] += 0.06 * env * (np.sin(2 * np.pi * fr * tt) + 0.3 * np.sin(2 * np.pi * 2 * fr * tt))
    for k in range(int(T / beat)):
        s = int(k * beat * sr); L = int(0.35 * sr); tt = np.arange(L) / sr
        if s + L > n: break
        fr = 50 + 90 * np.exp(-tt * 30); out[s:s + L] += 0.45 * np.sin(2 * np.pi * np.cumsum(fr) / sr) * np.exp(-tt * 9)
        h = int(s + beat / 2 * sr); HL = int(0.05 * sr)
        if h + HL < n: out[h:h + HL] += 0.07 * np.random.randn(HL) * np.exp(-np.arange(HL) / sr * 80)
    fade = int(2 * sr); out[-fade:] *= np.linspace(1, 0, fade); out = out / np.max(np.abs(out)) * 0.7
    w = wave.open(path, "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()

# ---------------------------------------------------------------- build
def build(spec, out, stills=False):
    os.makedirs(WORK, exist_ok=True)
    for f_ in os.listdir(WORK): os.remove(os.path.join(WORK, f_))
    scenes = spec["scenes"]
    if scenes[-1]["type"] != "cta": scenes.append({"type": "cta"})
    # Optional recorded voice (e.g. ElevenLabs / owner's recording): spec["voice_file"] + per-scene
    # "cuts": [[start, end], ...] in seconds, one pair per voice line. Then the CTA must have cuts too.
    vfile = spec.get("voice_file")
    if vfile and not os.path.isabs(vfile): vfile = os.path.join(SPEC_DIR, vfile)
    if not vfile and not spec.get("preview_silent") and spec.get("voice_engine") != "elevenlabs": scenes[-1]["voice"] = [CTA_VOICE]   # fixed CTA voice, never the brand name
    pad = spec.get("scene_pad", 0.0)
    paper_ = spec.get("style") == "paper"
    if paper_:
        import paper; paper.setup(spec); types_ = paper.TYPES
    else: types_ = TYPES
    plan, starts, tcur, k, sr = [], [], 0.0, 0, None
    for i, S in enumerate(scenes):
        ss, tt = [], 0.0
        if spec.get("voice_engine") == "elevenlabs":
            import eleven
            if "_vid" not in spec: spec["_vid"] = eleven.voice_id()
            cache = os.path.join(SPEC_DIR, "audio", "cache")
            for v in S["voice"]:
                k += 1; m_ = f"{WORK}/vo{k}.mp3"; o_ = f"{WORK}/vo{k}.wav"
                eleven.synth(v, m_, spec["_vid"], cache)
                subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", m_, "-ac", "1", "-ar", "44100",
                                       "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse", o_])
                w_ = wave.open(o_); d_, sr = w_.getnframes() / w_.getframerate(), w_.getframerate(); w_.close()
                ss.append(round(tt, 3)); starts.append((k, round(tcur + tt, 3))); tt += d_ + GAP
            tt += pad
        elif spec.get("preview_silent"):
            # preview without voice: line length estimated at Roger's pace (~10.4 chars/sec), music only
            from cuts import weight as _w
            for v in S["voice"]:
                k += 1; d_ = _w(v) / 10.4; sr = 44100; o_ = f"{WORK}/vo{k}.wav"
                w_ = wave.open(o_, "w"); w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(sr)
                w_.writeframes(b"\x00\x00" * int(d_ * sr)); w_.close()
                ss.append(round(tt, 3)); starts.append((k, round(tcur + tt, 3))); tt += d_ + GAP
            tt += pad
        elif vfile:
            for a_, b_ in S["cuts"]:
                k += 1; o_ = f"{WORK}/vo{k}.wav"
                subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", vfile, "-ss", str(a_), "-to", str(b_),
                                       "-ac", "1", "-ar", "44100", "-af", "afade=t=in:d=0.02,areverse,afade=t=in:d=0.04,areverse", o_])
                w_ = wave.open(o_); d_, sr = w_.getnframes() / w_.getframerate(), w_.getframerate(); w_.close()
                ss.append(round(tt, 3)); starts.append((k, round(tcur + tt, 3))); tt += d_ + GAP
            tt += pad
        else:
            for v in S["voice"]:
                k += 1; d_, sr = tts(v, f"{WORK}/vo{k}.wav")
                ss.append(round(tt, 3)); starts.append((k, round(tcur + tt, 3))); tt += d_ + GAP
        if i == len(scenes) - 1: tt += spec.get("end_hold", 1.2)
        dur = round(tt * FPS) / FPS
        S["_dur"] = dur; S["_i"] = i
        fn_ = types_[S["type"]](S)
        if S.get("art"):
            import art; fn_ = art.wrap(fn_, S["art"], dur)
        plan.append((fn_, dur, ss)); tcur += dur
    TOTAL = tcur
    print("total", round(TOTAL, 1), "sec")
    if stills:
        off = 0
        for i, (fn, dur, ss) in enumerate(plan):
            im = fn(dur - 0.3, ss); im.save(f"{out}_scene{i+1}.png")
        return
    off, files = 0.0, []
    for i, (fn, dur, ss) in enumerate(plan):
        tmp, fin = f"{WORK}/s{i}.tmp.mp4", f"{WORK}/s{i}.mp4"
        pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for j in range(round(dur * FPS)):
            t = j / FPS; im = fn(t, ss)
            if not paper_:
                if i > 0 and t < 0.2: im = Image.blend(Image.new("RGB", (W, H), BG), im, t / 0.2)
                progress(im, off + t, TOTAL)
            elif i > 0 and t < 0.12:
                im = Image.blend(prev_, im, t / 0.12)
            pr.stdin.write(im.tobytes())
        pr.stdin.close(); assert pr.wait() == 0
        if paper_: prev_ = fn(dur - 1 / FPS, ss)
        os.rename(tmp, fin); files.append(fin); off += dur; print("scene", i + 1, "done", flush=True)
    open(f"{WORK}/list.txt", "w").write("".join(f"file '{f_}'\n" for f_ in files))
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{WORK}/list.txt", "-c", "copy", f"{WORK}/v.mp4"])
    voice = np.zeros(int(TOTAL * sr) + sr)
    for kk, st in starts:
        w = wave.open(f"{WORK}/vo{kk}.wav"); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
        i0 = int(st * sr); voice[i0:i0 + len(a)] += a[:len(voice) - i0]
    voice = voice / max(1e-6, np.max(np.abs(voice))) * 0.9
    w = wave.open(f"{WORK}/voice.wav", "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((voice * 32767).astype(np.int16).tobytes()); w.close()
    music(TOTAL, f"{WORK}/music.wav", spec.get("bpm", 100))
    flt = ("[1:a]aresample=44100,apad,highpass=f=90,equalizer=f=250:t=q:w=1:g=-3,equalizer=f=3200:t=q:w=1.2:g=5,equalizer=f=8000:t=h:w=1:g=2,"
           "acompressor=threshold=-22dB:ratio=4:attack=5:release=90:makeup=4,asplit=2[v][sc];[2:a]apad,volume=0.09[m0];"
           "[m0][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[m];"
           f"[v][m]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1:LRA=9,afade=t=out:st={TOTAL-1.5:.2f}:d=1.5[a]")
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{WORK}/v.mp4", "-i", f"{WORK}/voice.wav", "-i", f"{WORK}/music.wav",
                           "-filter_complex", flt, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
                           "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", out + ".tmp.mp4"])
    os.rename(out + ".tmp.mp4", out); print("wrote", out)

if __name__ == "__main__":
    SPEC_DIR = os.path.dirname(os.path.abspath(sys.argv[1]))
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    build(spec, sys.argv[2], "--stills" in sys.argv)
