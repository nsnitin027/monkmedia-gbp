"""ElevenLabs text-to-speech for reels (owner's chosen voice: "Roger", Stability 50, Similarity 75).

The key comes ONLY from the environment variable ELEVENLABS_API_KEY (set in the cloud environment's
settings). Never put the key in code, specs, logs or git. api.elevenlabs.io must be in Allowed domains.

  python3 tools/eleven.py check            -> verifies key + network, prints the Roger voice id (no speech)
Used by reel.py when the spec has  "voice_engine": "elevenlabs"  (one request per voice line, cached).
"""
import os, sys, json, re, time, hashlib, urllib.request, urllib.error

API = "https://api.elevenlabs.io"
VOICE_NAME = "Roger"
DEFAULT_VOICE_ID = "CwhRBWXzGAHq8TQ4Fs17"   # ElevenLabs premade "Roger - Laid-Back, Casual, Resonant"
MODEL = "eleven_multilingual_v2"
SETTINGS = {"stability": 0.5, "similarity_boost": 0.75, "style": 0.0, "use_speaker_boost": True}

def _key():
    k = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not k: raise SystemExit("ELEVENLABS_API_KEY is not set in this environment")
    return k

def _req(path, data=None, accept="application/json"):
    h = {"xi-api-key": _key(), "Accept": accept}
    body = None
    if data is not None: body = json.dumps(data).encode(); h["Content-Type"] = "application/json"
    r = urllib.request.Request(API + path, data=body, headers=h, method="POST" if body else "GET")
    return urllib.request.urlopen(r, timeout=120)

def voice_id():
    vid = os.environ.get("ELEVENLABS_VOICE_ID", "").strip()
    if vid: return vid
    try:
        js = json.load(_req("/v1/voices"))
        for v in js.get("voices", []):
            if v.get("name", "").split(" ")[0].lower() == VOICE_NAME.lower(): return v["voice_id"]
    except Exception:
        pass
    return DEFAULT_VOICE_ID

def clean(text):
    return re.sub(r"\[en:([^\]]+)\]", r"\1", text).strip()

def synth(text, out_mp3, vid=None, cache_dir=None):
    """One line -> mp3. Cached by (voice, model, settings, text) so re-renders don't re-bill."""
    vid = vid or voice_id(); text = clean(text)
    key = hashlib.sha1(json.dumps([vid, MODEL, SETTINGS, text], ensure_ascii=False).encode()).hexdigest()[:16]
    if cache_dir:
        os.makedirs(cache_dir, exist_ok=True); cp = os.path.join(cache_dir, key + ".mp3")
        if os.path.exists(cp) and os.path.getsize(cp) > 1000:
            open(out_mp3, "wb").write(open(cp, "rb").read()); return out_mp3
    last = None
    for attempt in range(3):
        try:
            r = _req(f"/v1/text-to-speech/{vid}?output_format=mp3_44100_128",
                     {"text": text, "model_id": MODEL, "voice_settings": SETTINGS}, accept="audio/mpeg")
            data = r.read()
            if len(data) < 1000: raise RuntimeError("audio too small")
            open(out_mp3, "wb").write(data)
            if cache_dir: open(cp, "wb").write(data)
            return out_mp3
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}: {e.read()[:300]!r}"
            if e.code in (401, 403, 422): break
        except Exception as e:
            last = repr(e)
        time.sleep(3 * (attempt + 1))
    raise SystemExit(f"ElevenLabs TTS failed: {last}")

if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "check":
    try:
        u = json.load(_req("/v1/user/subscription"))
        print("key OK; plan:", u.get("tier"), "| characters used:", u.get("character_count"), "/", u.get("character_limit"))
    except urllib.error.HTTPError as e:
        raise SystemExit(f"key/network problem: HTTP {e.code}")
    except Exception as e:
        raise SystemExit(f"network problem (is api.elevenlabs.io allowed?): {e!r}")
    print("Roger voice id:", voice_id())
