# Daily Instagram reel — runbook

Business: The Monk Media — digital marketing agency, Sonipat (only real office). Website: https://themonkmedia.in/
Services: SEO, AI SEO / GEO, Google Business Profile, Google Ads / PPC, Meta Ads, social media, website design & development, white label, free SEO audit.
Buffer: organization "My organization" (id 6b09854f49dfaac5874f0ed8). Instagram channel `themonkmedia` id 6b1664c45ead0a865d411509 (business). Facebook page: not connected yet — if `list_channels` shows a facebook page, post the same reel there too (`metadata.facebook.type: "reel"`).

## Owner's rules (approved 7 Dec 2026)
- 55–65 sec vertical reel, Hindi/Hinglish male AI voiceover (piper `hi_IN-pratham-medium`, built into `tools/reel.py`).
- Structure: question HOOK in first 3 sec → business PAIN POINTS asked as questions to the viewer → twist/insight → 2–3 points (tips or mistakes) → a viewer QUESTION that asks them to comment a number/word → CTA.
- Ending is fixed and added automatically by `reel.py`: screen "FREE SEO AUDIT · Comment karo AUDIT · ya humein DM karo · THE MONK MEDIA · themonkmedia.in"; voice says only the CTA. **Voice never says the brand name or tagline.**
- Voice text: Devanagari, simple words. English words the voice garbles → write simple Hindi instead (पहचान not प्रेज़ेंस, धीमी not स्लो, वापस चला जाएगा not बैक बटन), no nukta letters (ज़/फ़). Brand-ish English terms in `[en:...]` (e.g. `[en:S-E-O]`, `[en:Google Ads]`). Never write "।"-only English.
- On-screen text: Hinglish (Roman), short. Never invent client results, stats, prices or awards; general, widely true points only. Only Sonipat office.

## Slots (2 reels a day)
- **Morning** slot: file name `YYYY-MM-DD-am`, post scheduled for **09:00 IST** (owners check phone before opening shop).
- **Evening** slot: file name `YYYY-MM-DD-pm`, post scheduled for **20:30 IST** (after shop closes).
The scheduled task's prompt says which slot. Morning and evening reels on the same day must have different topics and different hooks.

## Steps
0. **Already done?** If `reels/SLOTNAME.json` already exists for today's slot and `reels/log.md` shows it scheduled/sent (e.g. pre-scheduled by an earlier run on owner's request), do NOT make another reel: just `get_post` that Buffer id, confirm it's `scheduled`/`sent` with no error, and finish (notify only if there's a problem).
1. Research (10 min max): WebSearch 2–3 queries for what's working now in agency / local-business marketing reels and hooks (e.g. "digital marketing agency reel hooks", "instagram reels trends this week", "local business marketing mistakes"). Note 1–2 ideas. (Instagram itself can't be scraped — use articles.)
2. Topic: first line in `reels/topics.md` without `[done]`; if all done, add 10 new varied ones (SEO, GBP, Ads, website, social, AI search/GEO, white label) and use the first. Blend in today's research idea for the hook.
3. Write `reels/SLOTNAME.json` (e.g. `2026-12-08-am.json`) (IST date). Scene types in `tools/reel.py`: `search`, `pains`, `twist`, `card` (with `num`, `tone: bad|good`), `numbers`, `statement`, `cta` (last; voice is fixed). See `reels/2026-12-07.json` for the full approved example. Vary the scene mix day to day — don't copy the example every time. Keep each scene's voice to 1–2 sentences; total voice ≈ 55–60 sec.
4. Setup + render: `pip install --break-system-packages -q piper-tts pillow numpy` (ffmpeg must exist), then `cd reels && python3 tools/reel.py DATE.json /tmp/st/x --stills`, look at every still; fix any text overflow. Then `python3 tools/reel.py SLOTNAME.json SLOTNAME.mp4` (~3–4 min). Check duration with ffprobe (55–66 sec).
5. Commit + push `reels/SLOTNAME.json` + `reels/SLOTNAME.mp4` to `main`. Check `https://raw.githubusercontent.com/nsnitin027/monkmedia-gbp/main/reels/SLOTNAME.mp4` returns 200.
6. Post with Buffer `create_post`: Instagram channel above, `schedulingType: automatic`, `mode: customScheduled`, `dueAt` = today's slot time in IST (`2026-12-08T09:00:00+05:30` or `...T20:30:00+05:30`; if that time has already passed, use `mode: shareNow`), video asset = raw URL (`metadata.thumbnailOffset: 3500`), `metadata.instagram = {type: "reel", shouldShareToFeed: true, isAiGenerated: true}`. No `firstComment` (free plan rejects it).
7. Caption (Hinglish): hook line + emoji, 3–6 short lines of value, the viewer question, then always end with:
   `🎯 FREE SEO Audit chahiye? Comment karo "AUDIT" ya humein DM karo.` / `🌐 themonkmedia.in (link bio mein)` / 6–9 hashtags (#DigitalMarketing #SEO #Sonipat …).
8. Check with `get_post` that the post is `scheduled` (or `sent` if shareNow) with no error. Mark topic `[done DATE]` in `reels/topics.md`, add a row to `reels/log.md` (slot name, topic, Buffer post id, status), commit + push.

## If something fails
Never post a broken or half-made video. If Buffer rejects, retry once; if still failing, stop and report the error. If the voice model download fails, stop and report — don't swap to another voice without the owner.
