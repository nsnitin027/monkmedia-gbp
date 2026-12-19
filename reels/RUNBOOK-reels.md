# Daily Instagram reels — runbook (v2, from 19 Dec 2026)

Business: The Monk Media — digital marketing agency, Sonipat (only real office). Website: https://themonkmedia.in/
Services: SEO, AI SEO / GEO, Google Business Profile, Google Ads / PPC, Meta Ads, social media, website design & development, white label, free SEO audit.
Buffer: organization "My organization" (id 6b09854f49dfaac5874f0ed8). Instagram channel `themonkmedia` id 6b1664c45ead0a865d411509 (business). Facebook page: not connected yet — if `list_channels` shows a facebook page, post the same reel there too (`metadata.facebook.type: "reel"`).

## Owner's rules (updated 19 Dec 2026)
- **Style: "paper"** for every reel (`"style": "paper"` in the spec → `tools/paper.py`): cream graph-paper + dark plum scenes, serif title with magenta italic keyword, animated UI mock-ups, rubber stamps, chapter bar, line-art skyline. Approved example: `reels/2026-12-19-pm.json`.
- **Voice: the owner's ElevenLabs voice ("Roger", same settings he used: Stability 50, Similarity 75).** NOT the built-in piper AI voice — never fall back to piper or to a silent reel. The owner generates the MP3 from the script we send and replies with it in the run's chat.
- 55–65 sec. Structure: question HOOK in first 3 sec → pain points asked as questions → twist/insight → 2–3 points → a viewer QUESTION asking them to comment → CTA.
- CTA is the last voice line, always exactly: `और अगर free SEO audit चाहिए, तो comment करो AUDIT, या हमें DM करो।` The `cta` scene shows "Free SEO Audit · Comment karo AUDIT · ya humein DM karo · THE MONK MEDIA · themonkmedia.in" automatically. **Voice never says the brand name or tagline.**
- Script text for ElevenLabs: Hindi in Devanagari, English words in English letters (post, reel, Google, SEO, website, AUDIT, DM). Simple words. Each voice line 1 sentence-ish. Total ≈ 140–160 words (Roger reads ~150 words in ~52 s).
- On-screen text: Hinglish (Roman), short. Never invent client results, stats, prices or awards. Only Sonipat office. Mock-ups use generic names ("Aapki Dukaan", generic handles), never a real business.
- Add 1–2 Fluent 3D people/icons per reel with the `art` layer (`tools/art.py`, codes in `tools/art/`, skin tone `1f3fc`/`1f3fe`), only in free space (usually y 1250–1450 at the left/right edge, next to the stamp). Don't clutter.

## Slots (2 reels a day)
- **Morning** `YYYY-MM-DD-am` → post **09:00 IST**. Topic: business/marketing tip from `reels/topics.md` (first line without `[done]`; if all done add 10 new varied ones).
- **Evening** `YYYY-MM-DD-pm` → post **20:30 IST**. Topic: **latest Google / SEO / AI-search update** (see "News reels").
Morning and evening reels on the same day must have different topics and hooks.

## Phase A — script (the scheduled run does this, then waits)
0. **Already done?** If `reels/SLOT.json` exists and `reels/log.md` shows it scheduled/sent, just `get_post` that Buffer id, confirm no error, finish.
1. Topic (morning: topics.md; evening: news research below). Quick WebSearch for a fresh hook angle if useful.
2. Write `reels/SLOT.json`: `style: "paper"`, `chapters` (6–8 short labels, e.g. HOOK · SAWAAL · IDEA · 01 · 02 · 03 · BATAO · AUDIT), `scene_pad: 0.45`, scenes with `type`, `ch`, `dark` (mix 2–3 dark scenes), `title` [plain, magenta part], `wm` (one big watermark word), `voice` lines, scene fields, optional `art`, `stamp`. Last scene `{"type": "cta", "voice": [CTA line]}`.
   Scene types (`tools/paper.py`): `compose` (Instagram composer + stamp), `chat` (incoming customer messages), `convert` (questions → REEL tags), `notes` (typed list), `phone` (recording a reel), `gbp` (Google profile Q&A + website FAQ), `comment` (comments typed), `search` (Google search box typing + optional AI Overview + results), `headline` (news card: tag, date, headline, points, source), `checklist` (rows ticked/crossed), `compare` (PEHLE vs AB), `cta`. Stamps: `stamp`, `stamp_kind` good|bad|tag|white, `stamp_line`/`stamp_at`. Vary the mix every day; don't reuse the same order as the last 2 reels.
3. Validate the JSON loads (`python3 -c "import json;json.load(open(...))"`).
4. Commit + push the JSON (draft). Then send the owner the ElevenLabs text with **SendUserMessage AND PushNotification** (the notification is how he sees it): slot + post time, the full script as one copy-paste block (one voice line per line, in order, CTA last), and: "ElevenLabs → Roger voice, same settings → MP3 yahin chat mein bhejo, HH:MM tak (30 min before post time)". Then **end the turn and wait** for his reply in this chat.

## Phase B — when the MP3 arrives in this chat
5. Copy it to `reels/audio/SLOT.mp3`. `cd reels && python3 tools/cuts.py SLOT.json audio/SLOT.mp3` — check the printed plan (every line, in order). If it looks right, run again with `--write`. If the voice clearly doesn't match the script (missing/extra lines), tell the owner and ask for a new MP3.
6. `pip install --break-system-packages -q pillow numpy` (ffmpeg must exist). `mkdir -p /tmp/st && python3 tools/reel.py SLOT.json /tmp/st/x --stills` → look at every still, fix overlaps/overflow. Total must be 55–65 s: if short, raise `scene_pad` (max 0.9); if long, lower it (min 0.25).
7. `python3 tools/reel.py SLOT.json SLOT.mp4`; check with ffprobe (duration, 1080x1920, audio present) and look at 3–4 frames.
8. Commit + push `SLOT.json`, `SLOT.mp4`, `audio/SLOT.mp3`. Check `https://raw.githubusercontent.com/nsnitin027/monkmedia-gbp/main/reels/SLOT.mp4` returns 200 (`curl -s -o /dev/null -w "%{http_code}"`).
9. Buffer: `upload_asset` with that raw URL (direct PUT to uploads.buffer.com is blocked here) → `create_post`: Instagram channel, `schedulingType: automatic`, `mode: customScheduled`, `dueAt` = slot time `YYYY-MM-DDT09:00:00+05:30` / `T20:30:00+05:30`, video asset id (`metadata.thumbnailOffset: 3500`), `metadata.instagram = {type: "reel", shouldShareToFeed: true, isAiGenerated: true}`. No `firstComment`.
   **If the slot time has already passed** when the MP3 arrives: the owner is in the chat, so ask him "abhi post kar doon?" and use `mode: shareNow` only on his yes.
10. Caption (Hinglish): hook line + emoji, 3–6 short value lines, the viewer question, then always:
   `🎯 FREE SEO Audit chahiye? Comment karo "AUDIT" ya humein DM karo.` / `🌐 themonkmedia.in (link bio mein)` / 6–9 hashtags (#DigitalMarketing #SEO #Sonipat …; news reels add #GoogleUpdate #SEONews).
11. `get_post` → `scheduled`/`sent`, no error. Mark topic `[done SLOT]` in topics.md (morning) or add the news item to `reels/log.md`, add the log row (slot, topic, Buffer id, status), commit + push. Notify the owner: topic, hook line, scheduled time.

If no MP3 arrives, nothing is posted for that slot (no AI-voice or silent fallback). Log it as `skipped — no voice` when you next run.

## News reels (evening)
- Research the last 72 h (else last 2 weeks): Search Engine Land (primary), Search Engine Roundtable, Search Engine Journal, Google Search Central blog / Search Status Dashboard. Same kind of news as the owner's daily LinkedIn post: core/spam updates, AI Overviews / AI Mode changes, Google Business Profile changes, Search Console features, Google Ads changes, ChatGPT/Perplexity search changes.
- Pick one item not already covered in `reels/log.md`. Read the actual article. Explain for local business owners in simple Hinglish: kya badla → kisko farak padega → aaj kya karein (2–3 practical steps). Confirmed vs reported: label unconfirmed news as "report" both in voice and on screen. Never invent numbers, dates or quotes; on-screen `headline` card may show `"source": "<site name>"` and the date, no logos.
- Good scene mix: `search` / `headline` hook → `compare` (pehle vs ab) → `checklist` (aaj kya karein) → `comment` → `cta`.

## If something fails
Never post a broken or half-made video. If Buffer rejects, retry once; if still failing, stop and report the error. If anything fails twice, stop and report what failed.
