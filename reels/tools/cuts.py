"""Auto-cut a recorded voice file (ElevenLabs / owner) into the spec's voice lines.

Usage: python3 tools/cuts.py SPEC.json AUDIO.mp3 [--write]
- Detects pauses with ffmpeg silencedetect, then picks one pause between every pair of consecutive voice
  lines (all scenes, in order, CTA included) so that boundaries land closest to where each line should end
  (proportional to its text length). Longer pauses are preferred.
- Prints the plan (line text + start/end) for checking; --write stores "voice_file" and per-scene "cuts".
Always check the printed plan: line count and order must match what the voice actually says.
"""
import sys, json, re, subprocess, os

def pauses(path, noise=-35, d=0.22):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", f"silencedetect=noise={noise}dB:d={d}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", out)]
    en = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", out)]
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                               capture_output=True, text=True).stdout.strip())
    ps = list(zip(st, en[:len(st)]))
    if len(en) < len(st): ps[-1] = (st[-1], dur)
    return ps, dur

def weight(s):
    s = re.sub(r"\[en:([^\]]+)\]", r"\1", s)
    return max(1, len(re.sub(r"[\s,.?!।]", "", s)))

def plan(spec, path):
    lines = [(i, v) for i, S in enumerate(spec["scenes"]) for v in S["voice"]]
    ps, dur = pauses(path)
    head = ps[0][1] if ps and ps[0][0] < 0.05 else 0.0
    tail = ps[-1][0] if ps and ps[-1][1] >= dur - 0.05 else dur
    inner = [p for p in ps if p[0] > head + 0.2 and p[1] < tail - 0.2]
    n = len(lines)
    if len(inner) < n - 1: raise SystemExit(f"only {len(inner)} pauses for {n} lines; check audio/script")
    w = [weight(v) for _, v in lines]; tot = sum(w); speech = tail - head
    exp, c = [], 0
    for k in range(n - 1): c += w[k]; exp.append(head + speech * c / tot)
    INF = 1e18; m = len(inner)
    cost = lambda k, j: abs((inner[j][0] + inner[j][1]) / 2 - exp[k]) - 2.5 * (inner[j][1] - inner[j][0])
    D = [[INF] * m for _ in range(n - 1)]; P = [[-1] * m for _ in range(n - 1)]
    for j in range(m): D[0][j] = cost(0, j)
    for k in range(1, n - 1):
        best, bj = INF, -1
        for j in range(m):
            if j - 1 >= 0 and D[k - 1][j - 1] < best: best, bj = D[k - 1][j - 1], j - 1
            if best < INF: D[k][j] = best + cost(k, j); P[k][j] = bj
    j = min(range(m), key=lambda j: D[n - 2][j]); sel = [j]
    for k in range(n - 2, 0, -1): j = P[k][j]; sel.append(j)
    sel = sel[::-1]
    bounds = [max(0.0, head - 0.05)]
    segs = []
    for k in range(n):
        a = bounds[-1]
        b = inner[sel[k]][0] + 0.12 if k < n - 1 else min(dur, tail + 0.15)
        segs.append((round(a, 2), round(b, 2)))
        if k < n - 1: bounds.append(inner[sel[k]][1] - 0.05)
    return lines, segs, dur

if __name__ == "__main__":
    sp, au = sys.argv[1], sys.argv[2]
    spec = json.load(open(sp, encoding="utf-8"))
    lines, segs, dur = plan(spec, au)
    for (i, v), (a, b) in zip(lines, segs): print(f"scene {i+1}  {a:6.2f}-{b:6.2f}  {v}")
    print("audio", round(dur, 1), "sec")
    if "--write" in sys.argv:
        spec["voice_file"] = os.path.relpath(os.path.abspath(au), os.path.dirname(os.path.abspath(sp)))
        k = 0
        for S in spec["scenes"]:
            S["cuts"] = [list(segs[k + j]) for j in range(len(S["voice"]))]; k += len(S["voice"])
        json.dump(spec, open(sp, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("wrote cuts to", sp)
